"""Local checks of the garden model. Invoke with Blender -b --factory-startup -P garden_check.py."""
from pathlib import Path
from collections import Counter
import sys
import hashlib
import json
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
base = Path(__file__).resolve().parent
sys.path.insert(0,str(base))
import garden

def volume_test(half_width,height,ribbon,obstacle,xyz,labels,vertex_labels):
    # Test the shell of each swept convex segment and vertices of obstacles inside it.
    # Together these catch both crossing faces and obstacles entirely inside a segment.
    bad=set()
    up=Vector((0,0,height))
    low=Vector((0,0,.006))
    old=None
    shell=[]
    faces=[]
    for a,b in ribbon:
        side=(a-b).normalized()*half_width
        ctr=(a+b)/2
        current=[ctr+side,ctr-side]
        if old:
            poly=old+current[::-1]
            k=len(shell)
            shell.extend(p+low for p in poly)
            shell.extend(p+up for p in poly)
            for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
                faces.append(tuple(k+j for j in f))
            a=np.array(poly)[:,:2]
            indexes=np.flatnonzero((xyz[:,2]>.006)&(xyz[:,2]<height)&(xyz[:,0]>a[:,0].min())&
                     (xyz[:,0]<a[:,0].max())&(xyz[:,1]>a[:,1].min())&(xyz[:,1]<a[:,1].max()))
            pts=xyz[indexes,:2]
            if len(pts):
                delta=(np.roll(a,-1,axis=0)-a)
                origin=pts[:,None,:]-a[None,:,:]
                inward=origin[:,:,1]*delta[None,:,0]-origin[:,:,0]*delta[None,:,1]
                bad.update(vertex_labels[j] for j in indexes[np.all(inward>=0,axis=1)])
        old=current
    probe=BVHTree.FromPolygons(shell,faces)
    bad.update(labels[j] for j,i in obstacle.overlap(probe))
    return sorted(bad)

def inspect(g):
    bpy.context.view_layer.update()
    objs=list(g.all_objects)
    col=next(o for o in objs if o.name.startswith('COL_'))
    corners=[v.co for v in col.data.vertices]
    ribbon=list(zip(corners[::2],corners[1::2]))
    hearts=[(a+b)*.5 for a,b in ribbon]
    size=[(a-b).length for a,b in ribbon]
    length=sum((a-b).length for a,b in zip(hearts,hearts[1:]))
    vert=[];faces=[];labels=[];vlabels=[]
    for ob in objs:
        if ob.hide_render or ob.type!='MESH':continue
        k=len(vert)
        vert.extend(ob.matrix_world@p.co for p in ob.data.vertices)
        faces.extend(tuple(i+k for i in f.vertices) for f in ob.data.loop_triangles)
        labels.extend([ob.name]*len(ob.data.loop_triangles))
        vlabels.extend([ob.name]*len(ob.data.vertices))
    xyz=np.array(vert)
    obstacle=BVHTree.FromPolygons(vert,faces,all_triangles=True)
    deck=BVHTree.FromPolygons(corners,[f.vertices[:] for f in col.data.polygons])
    reports=[]
    for width in [2.4,2.8]:
        misses=0;count=0
        for (a,b),(c,d) in zip(ribbon,ribbon[1:]):
            for j in range(5):
                t=(j+.5)/5
                left=a.lerp(c,t);right=b.lerp(d,t)
                across=(left-right).normalized()
                for k in range(-14,15):
                    count+=1
                    start=(left+right)*.5+across*k*width/28+garden.Z*.05
                    if deck.ray_cast(start,-garden.Z,.10)[0] is None:misses+=1
        hits=volume_test(width*.5,2.5,ribbon,obstacle,xyz,labels,vlabels)
        reports.append(dict(width_m=width,height_m=2.5,collider_probes=count,
                            missing_floor=misses,objects_intersecting_sweep=hits,passed=not(misses or hits)))
    meshes={ob.data for ob in objs if ob.type=='MESH'}
    return dict(scope='Garden in local coordinates. Separate from adjacent forest and bridge tests. No physics or headset run.',
        method='Static deck collider sampled at five stations per span with 29 offsets. Triangulated garden geometry tested against closed swept prisms and for contained vertices. A 6 mm floor allowance accommodates brass fastener heads.',
        garden_source_sha256=hashlib.sha256((base/'garden.py').read_bytes()).hexdigest(),
        portals_m=[list(hearts[0]),list(hearts[-1])],path_m=round(length,4),minimum_collider_width_m=round(min(size),4),
        max_grade_pct=round(100*max(abs((a-b).normalized().z) for a,b in zip(hearts,hearts[1:])),4),
        downward_facing_collider_triangles=sum(t.normal.z<0 for t in col.data.loop_triangles),
        unique_meshes=len(meshes),objects=len(objs),unique_triangles_including_collision=sum(len(m.loop_triangles) for m in meshes),
        visible_triangles_including_instances=len(faces),collider_triangles=len(col.data.loop_triangles),
        unique_degenerate_triangles=sum(t.area<1e-10 for m in meshes for t in m.loop_triangles),
        materials=sorted(set(mat.name for m in meshes for mat in m.materials)),sweeps=reports)

if __name__=='__main__':
    # Standalone geometry checks need only tagged material slots.
    for key in 'Teak Darkwood Bamboo Brass Moss Stone Bark'.split():
        name='MAT_'+key
        if name not in bpy.data.materials:bpy.data.materials.new(name)
    result=inspect(garden.build())
    text=json.dumps(result,indent=2)
    (base.parent/'Checks'/'Garden.json').write_text(text+'\n')
    print(text)
    if not result['sweeps'][0]['passed'] or result['downward_facing_collider_triangles']:raise RuntimeError('Garden sweep failed')
