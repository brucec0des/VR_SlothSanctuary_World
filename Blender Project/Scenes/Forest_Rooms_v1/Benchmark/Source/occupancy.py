"""Static occupancy supplement. Open the saved benchmark and run -P occupancy.py.

All geometry reads are in world coordinates. Only Checks/Occupancy.json is written.
"""
import bpy
import json
import math
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector

CHECKS=Path(bpy.data.filepath).parent/'Checks'
ROUTES=json.loads((CHECKS/'Paths.json').read_text())
SCENE=bpy.context.scene
UP=Vector((0,0,1))
FLOOR=.012
HEAD=2.5
EPS=1e-6


def unit(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)


def transverse(d):
    return unit(np.stack([d[...,1],-d[...,0],np.zeros_like(d[...,0])],axis=-1))


def world_points(o):
    n=len(o.data.vertices)
    p=np.empty(n*3,dtype=np.float32)
    o.data.vertices.foreach_get('co',p)
    m=np.array(o.matrix_world)
    return p.reshape((-1,3))@m[:3,:3].T + m[:3,3]


def portals(key):
    line=np.array(ROUTES[key])[:,:3]
    if key=='11':
        ob=next(o for o in SCENE.objects if o.name.startswith('COL_11'))
        p=world_points(ob)
        a,b=p[::2],p[1::2]
        return (a+b)*.5,unit(a-b)
    if len(ROUTES[key][0])==6:
        return line,unit(np.array(ROUTES[key])[:,3:])
    return line,transverse(np.gradient(line,axis=0))


def geometry():
    visible=[]
    bounds=[]
    floors=[]
    for o in SCENE.objects:
        if o.type!='MESH' or o.name=='FX_Fireflies':
            continue
        if o.hide_render:
            if o.name.startswith(('COL_11','COL_06_walk','COL_Seedwing_Walk',
                                  'COL_A_Walk','COL_B_Walk','COL_C_Walk')):
                p=world_points(o)
                floors.append(BVHTree.FromPolygons(p,[f.vertices[:] for f in o.data.loop_triangles],
                                                  all_triangles=True))
            continue
        b=np.array([o.matrix_world@Vector(v) for v in o.bound_box])
        visible.append(o)
        bounds.append((b.min(0),b.max(0)))
    return visible,np.array(bounds),floors


OBJECTS,BOUNDS,FLOORS=geometry()
CACHE={}


def cached(i):
    if i not in CACHE:
        o=OBJECTS[i]
        p=world_points(o)
        b=BVHTree.FromPolygons(p,[f.vertices[:] for f in o.data.loop_triangles],all_triangles=True)
        CACHE[i]=(p,b)
    return CACHE[i]


def candidates(lo,hi):
    return np.nonzero(np.all(BOUNDS[:,0]<=hi+EPS,axis=1)&
                      np.all(BOUNDS[:,1]>=lo-EPS,axis=1))[0]


def triangle_points(v,a,b,c,base,head):
    # Barycentric coordinates on the horizontal projection. Evaluate the
    # sloping floor at the vertex, not at the nearest centreline station.
    x,y=v[:,0]-a[0],v[:,1]-a[1]
    p,q=b-a,c-a
    det=p[0]*q[1]-p[1]*q[0]
    if abs(det)<1e-11:
        raise ValueError('Collapsed sweep cell')
    u=(x*q[1]-y*q[0])/det
    w=(y*p[0]-x*p[1])/det
    dz=v[:,2]-a[2]-u*p[2]-w*q[2]
    return (u>=-EPS)&(w>=-EPS)&(u+w<=1+EPS)&(dz>=base-EPS)&(dz<=head+EPS)


def occupied(cells,base=FLOOR,head=HEAD):
    """Independent containment and boundary crossing tests on closed cells."""
    vertices=[]
    faces=[]
    inside={}
    for cell in cells:
        lo=cell.min(0)+[0,0,base]
        hi=cell.max(0)+[0,0,head]
        n=len(cell)
        first=len(vertices)
        vertices.extend(cell+[0,0,base])
        vertices.extend(cell+[0,0,head])
        for i in range(1,n-1):
            faces.append((first,first+i,first+i+1))
            faces.append((first+n,first+n+i+1,first+n+i))
        for i in range(n):
            a,b=first+i,first+(i+1)%n
            faces.append((a,b,b+n))
            faces.append((a,b+n,a+n))
        for k in candidates(lo,hi):
            p,_=cached(k)
            ids=np.nonzero(np.all(p>=lo-EPS,axis=1)&np.all(p<=hi+EPS,axis=1))[0]
            if not ids.size:
                continue
            v=p[ids]
            found=np.zeros(len(v),dtype=bool)
            for i in range(1,n-1):
                found|=triangle_points(v,cell[0],cell[i],cell[i+1],base,head)
            if found.any():
                name=OBJECTS[k].name
                inside.setdefault(name,set()).update(ids[found].tolist())
    hull=BVHTree.FromPolygons(vertices,faces,all_triangles=True)
    crossings=[]
    v=np.array(vertices)
    for k in candidates(v.min(0),v.max(0)):
        _,other=cached(k)
        if hull.overlap(other):
            crossings.append(OBJECTS[k].name)
    return {'cells':len(cells),
            'contained_vertices':{name:len(ids) for name,ids in sorted(inside.items())},
            'boundary_contacts':sorted(crossings),
            'clear':not inside and not crossings}


def strip(axis,normals,half,full=False):
    ts=transverse(np.diff(axis,axis=0))
    widths=np.full(len(axis),float(half))
    if full:
        # Require the true cross-track component at each end of each
        # adjoining segment. The offset rails are linear within the span.
        for offset in (0,1):
            sl=slice(offset,offset+len(ts))
            dot=np.abs((normals[sl]*ts).sum(1))
            widths[sl]=np.maximum(widths[sl],half/dot)
    a=axis-normals*widths[:,None]
    b=axis+normals*widths[:,None]
    return [np.array([a[i],b[i],b[i+1],a[i+1]]) for i in range(len(a)-1)]


def rounded(axis,half):
    # Flat terraces. Each segment gets a constant-width prism, plus a
    # circumscribed polygon at the turns so no angular wedge is skipped.
    cells=[]
    for a,b in zip(axis,axis[1:]):
        n=transverse(b-a)*half
        cells.append(np.array([a-n,a+n,b+n,b-n]))
    phi=(np.arange(48)+.5)*math.tau/48
    contour=np.stack([np.cos(phi),np.sin(phi),np.zeros_like(phi)],axis=1)
    for p in axis[1:-1]:
        cells.append(p+contour*half/math.cos(math.pi/48))
    return cells


def grid(cells,spacing=.075):
    # Probe the complete offset strips and the rounded corners, including
    # perimeter traces. A join may be supported by either adjacent proxy.
    for c in cells:
        if len(c)==4:
            a,b,d,e=c
            n=math.ceil(max(np.linalg.norm(a-e),np.linalg.norm(b-d))/spacing)
            m=math.ceil(max(np.linalg.norm(a-b),np.linalg.norm(e-d))/spacing)
            t=np.linspace(0,1,m+1)[:,None]
            for q in np.linspace(0,1,n+1):
                yield from ((a*(1-t)+b*t)*(1-q)+(e*(1-t)+d*t)*q)
        else:
            p=c.mean(0)
            for a,b in zip(c,np.roll(c,-1,axis=0)):
                n=math.ceil(np.linalg.norm(a-b)/spacing)
                m=math.ceil(np.linalg.norm(p-a)/spacing)
                for t in np.arange(n)/n:
                    u=np.linspace(0,1,m+1)[:,None]
                    yield from p+((1-t)*a+t*b-p)*u


def supported(cells):
    count=0
    misses=0
    sample=None
    for p in grid(cells):
        count+=1
        origin=Vector(p)+UP*.025
        if not any(f.ray_cast(origin,-UP,.05)[0] is not None for f in FLOORS):
            misses+=1
            if sample is None:
                sample=np.round(p,5).tolist()
    return {'floor_probes':count,'unsupported':misses,'first_miss':sample}


def full_check(cells):
    r=occupied(cells)
    r.update(supported(cells))
    r['clear']=r['clear'] and not r['unsupported']
    return r


def reservations():
    result={}
    for key in ('Board','Dismount'):
        for side in 'AB':
            name='INT_Seedwing_'+key+'_'+side
            v=world_points(SCENE.objects[name])
            a,b=v.min(0),v.max(0)
            box=np.array([a,[b[0],a[1],a[2]],[b[0],b[1],a[2]],[a[0],b[1],a[2]]])
            r=occupied([box],.001,b[2]-a[2])
            r.update(supported([box]))
            r['clear']=r['clear'] and not r['unsupported']
            r['min_xyz']=np.round(a,5).tolist()
            r['max_xyz']=np.round(b,5).tolist()
            result[name]=r
    return result


def joins():
    data={}
    for a,i,b,j in [('06',0,'A',0),('A',-1,'07.0',0),('07.0',-1,'C',0),
                    ('C',-1,'11',0),('11',-1,'B',-1),('B',0,'06',-1)]:
        x,n=portals(a)
        y,m=portals(b)
        u,v=n[i],m[j]
        if u@v<0:
            v=-v
        left=strip(x,n,1.2,True)[i]
        right=strip(y,m,1.2,True)[j]
        r=full_check([left,right])
        r['centre_gap_m']=round(float(np.linalg.norm(x[i]-y[j])),6)
        r['edge_gap_m']=round(max(float(np.linalg.norm(x[i]-y[j]+sign*1.2*(u-v))) for sign in [-1,1]),6)
        r['clear']=r['clear'] and r['centre_gap_m']<.0001 and r['edge_gap_m']<.0001
        data[a+' / '+b]=r
    return data


def run():
    paths={}
    for key in ROUTES:
        p,n=portals(key)
        half=.6 if key in ('07.1','07.2','07.3') else 1.2
        initial=occupied(strip(p,n,half))
        flat=key=='06' or key.startswith('07')
        cells=rounded(p,half) if flat else strip(p,n,half,True)
        retest=full_check(cells)
        paths[key]={'width_m':2*half,'original_envelope':initial,
                    'full_width':retest,'clear':initial['clear'] and retest['clear']}
        print(key,paths[key],flush=True)
    boxes=reservations()
    seams=joins()
    return {
        'scope':'Assembled Blender scene, world metres. Raw static meshes with both seats at rest. See Swing.json for motion.',
        'method':[
            'Vertex containment inside triangulated vertical prisms, plus BVH boundary intersections. Visible meshes include all forest layers. Excludes hidden proxies and FX_Fireflies.',
            'Paths use 12 mm above floor through 2.50 m. Board and exit boxes use 1 mm above floor through their actual top.',
            'Original envelopes follow route normals. Full width uses perpendicular strips plus circumscribed 48-sided turns on 06 and 07. Other offsets are widened to ensure the requested perpendicular component at every segment end.',
            'Each join checks both adjoining spans, centreline alignment and nominal 2.4 m edge alignment.',
            'Support on six walking proxies by grid rays within 25 mm of expected surface. Grid parameter intervals at most 75 mm.'
        ],
        'limits':'Static visual geometry and sampled support only. No physics, avatar clearance, dynamic motion or runtime certification.',
        'visible_meshes_tested':len(OBJECTS),'floor_proxies':len(FLOORS),
        'routes':paths,'joins':seams,'reservations':boxes,
        'pass':len(FLOORS)==6 and all(t['clear'] for group in (paths,seams,boxes) for t in group.values())
    }


if __name__=='__main__':
    results=run()
    (CHECKS/'Occupancy.json').write_text(json.dumps(results,indent=2)+'\n')
    print('Occupancy',results['pass'])
