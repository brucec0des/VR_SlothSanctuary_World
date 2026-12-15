"""Integrated route, sweep, view, and rendering budget audit on a reopened benchmark."""
from pathlib import Path
import json,hashlib,bpy,sys,collections,numpy as np
from mathutils import Vector as V,Matrix
from math import *
from mathutils.bvhtree import BVHTree
root=Path(bpy.data.filepath).parent;checks=root/'Checks'
repo=Path(sys.argv[-1])/'Blender Project';sys.path.insert(0,str(repo/'Scripts'));sys.dont_write_bytecode=True
from validate_asset import inspect_asset
S=bpy.context.scene
def output(k,d):
    (checks/(k+'.json')).write_text(json.dumps(d,indent=1)+'\n')
report=inspect_asset(json.loads((repo/'Optimization/asset_policy.json').read_text()))
output('Validation',report)
print({k:v if k!='warnings' else v[:5] for k,v in report.items() if k not in ['objects','textures']})
O=[o for o in S.objects if o.type=='MESH']
def tag(o):
    if o.hide_render:return 'Proxies'
    if o.get('room'):return o['room']
    return {'20':'Bridges','30':'Trees','31':'Foliage','32':'Distant forest','40':'Watershed'}.get(o.users_collection[0].name[:2],'Other')
def counts(T):
    sources={o.data for o in T}
    return dict(objects=len(T),sources=len(sources),unique=sum(len(m.loop_triangles) for m in sources),evaluated=sum(len(o.data.loop_triangles) for o in T),materials=len(set(mat.name for m in sources for mat in m.materials)),slots=sum(len(o.data.materials) for o in T),degenerate={m.name:n for m in sources if (n:=sum(f.area<1e-10 for f in m.loop_triangles))})
visible=[o for o in O if not o.hide_render]
budget={k:counts([o for o in O if tag(o)==k]) for k in sorted(set(map(tag,O)))}
budget['All visible']=counts(visible);budget['All mesh']=counts(O);budget['light_count']=len([o for o in S.objects if o.type=='LIGHT'])
budget['textures']={i.name:[*i.size,i.colorspace_settings.name,bool(i.packed_file)] for i in bpy.data.images if i.users and i.type=='IMAGE'}
budget['materials']={m.name:sum(m in list(o.data.materials) for o in visible) for m in bpy.data.materials if m.users}
output('Budget',budget);print('Budget',budget['All visible'],flush=True)
def mesh(o,mx=None):
    m=o.data
    return BVHTree.FromPolygons([(mx or o.matrix_world)@v.co for v in m.vertices],[f.vertices[:] for f in m.loop_triangles],all_triangles=True)
Z=V((0,0,1))
routes=json.loads((checks/'Paths.json').read_text())
obs={}
for o in visible:
    if o.name=='FX_Fireflies':continue
    box=np.array([o.matrix_world@V(v) for v in o.bound_box])
    if box[:,2].min()>6.2 or box[:,2].max()<2.60:continue
    obs[o]=(box.min(0),box.max(0))
def near(lo,hi):
    return [o for o,(a,b) in obs.items() if np.all(a<=hi) and np.all(b>=lo)]
def vec(v):return V(v[:3])
def direction(p):return p.cross(Z).normalized()
floors={o.name:mesh(o) for o in O if o.name.startswith(('COL_11','COL_06_walk','COL_Seedwing_Walk','COL_A_Walk','COL_B_Walk','COL_C_Walk'))}
print('walk surfaces',list(floors))
cache={}
def collider(o):
    if o not in cache:cache[o]=mesh(o)
    return cache[o]
def collides(pairs):
    vs=[];ff=[]
    for left,right in zip(pairs,pairs[1:]):
        a=len(vs);v=[*left,*right[::-1]]
        vs.extend(p+Z*.012 for p in v);vs.extend(p+Z*2.5 for p in v)
        for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:ff.append([a+j for j in f])
    arr=np.array(vs)
    shell=BVHTree.FromPolygons(vs,ff)
    return sorted(o.name for o in near(arr.min(0),arr.max(0)) if shell.overlap(collider(o)))
res={}
for key,L in routes.items():
    half=1.2 if key not in ['07.1','07.2','07.3'] else .6
    axis=[vec(p) for p in L]
    if key=='11':
        ob=next(o for o in O if o.name.startswith('COL_11'))
        vv=[ob.matrix_world@v.co for v in ob.data.vertices]
        normals=[(u-v).normalized() for u,v in zip(vv[::2],vv[1::2])]
        axis=[(u+v)*.5 for u,v in zip(vv[::2],vv[1::2])]
    elif len(L[0])==6:normals=[V(p[3:]) for p in L]
    else:normals=[direction(axis[min(len(L)-1,i+1)]-axis[max(0,i-1)]) for i in range(len(L))]
    pairs=[(p-u*half,p+u*half) for p,u in zip(axis,normals)]
    assert len(pairs)==len(axis)
    maxgrade=0;miss=0;hits=0;length=0;minwidth=999;deflection=0
    for i,(p,q) in enumerate(zip(axis,axis[1:])):
        n=ceil((p-q).length/.095)
        length+=(p-q).length
        for f in (-1,0,1):
            edge=q-p+half*f*(normals[i+1]-normals[i])
            maxgrade=max(maxgrade,degrees(asin(abs(edge.normalized().z))))
        for j in range(n):
            t=(j+.5)/n
            N=normals[i].lerp(normals[i+1],t)
            minwidth=min(minwidth,N.length*half*2)
            for a in range(-10,11):
                start=p.lerp(q,t)+N*half*a/10
                hits+=1
                if not any(b.ray_cast(start+Z*.025,-Z,.05)[0] is not None for b in floors.values()):miss+=1
    blocked=collides(pairs)
    res[key]=dict(metres=round(length,4),worst_edge_degrees=round(maxgrade,4),width_nominal_m=2*half,minimum_interpolated_width=round(minwidth,4),obstacles=blocked,floor_probes=hits,unsupported=miss)
    print(key,res[key],flush=True)
joins=[['06',0,'A',0],['A',-1,'07.0',0],['07.0',-1,'C',0],['C',-1,'11',0],['11',-1,'B',-1],['B',0,'06',-1]]
join_error=[(vec(routes[a][i])-vec(routes[b][j])).length for a,i,b,j in joins]
swing={}
for side in 'AB':
    chair=bpy.data.objects['INT_Seedwing_Swing_'+side];conflicts=set()
    for angle in range(-15,16):
        mx=chair.matrix_world@Matrix.Rotation(radians(angle),4,'X')
        box=np.array([mx@V(v) for v in chair.bound_box]);b=mesh(chair,mx)
        for o in near(box.min(0),box.max(0)):
            if o!=chair and b.overlap(collider(o)):conflicts.add(o.name)
    swing[side]=sorted(conflicts)
    print('swing',side,swing[side],flush=True)
views={}
for id,a,b in [('Volcano',(2.,8.8,5.1),(-14,156,58)),('Falls',(1.3,14,5.1),(12,31,11)),('Overflow',(0,11,5.1),(0,34,4.18)),('Chairs',(-17.37,-6.85,4.66),(-20.1,-12.65,4.21)),('Garden',(9.14,-10.2,4.51),(15,-10,6.9))]:
    hit,loc,_,_,o,_=S.ray_cast(bpy.context.evaluated_depsgraph_get(),V(a),(V(b)-V(a)).normalized(),distance=(V(b)-V(a)).length)
    views[id]=dict(eye=a,target=b,first_hit=o.name if hit else None,metres=round((loc-V(a)).length,3) if hit else None)
print(views)
output('Routes',dict(scope='Static Blender mesh test. Floors probed on 21 lines at <=95 mm station intervals. Cross sections follow route normals. 12 mm floor allowance. Closed swept shells to 2.50 m vs visible triangles except firefly motes. Objects wholly inside a single cell can evade shell tests. Unoccupied chair sweeps every degree on X, -15 through +15. No runtime collision or avatar claims.',paths=res,connections=joins,metres_join_error=join_error,swing_overlaps=swing,views=views))
