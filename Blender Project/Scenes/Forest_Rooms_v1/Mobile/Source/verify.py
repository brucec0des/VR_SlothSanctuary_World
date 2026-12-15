"""Evaluate the new copy, moving pieces against all visible fixed scenery, and map bindings."""
import bpy,sys,json,hashlib,math,collections
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Matrix
import numpy as np
root=Path(bpy.data.filepath).parent;checks=root/'Checks'
def save(k,data):(checks/(k+'.json')).write_text(json.dumps(data,indent=1))
S=bpy.context.scene
V=[o for o in S.objects if o.type=='MESH' and not o.hide_render]
N=[o for o in S.objects if o.type=='MESH' and o.hide_render]
def geo(o,mx=None):
 p=[(mx if mx is not None else o.matrix_world)@v.co for v in o.data.vertices]
 return p,BVHTree.FromPolygons(p,[t.vertices[:] for t in o.data.loop_triangles],all_triangles=True)
def swings():
 res={}
 for letter in 'AB':
    o=S.objects['INT_Seedwing_Swing_'+letter];c=o.location;seat=S.objects['INT_Seedwing_Seat_'+letter]
    other=[]
    for ob in V:
        if ob==o:continue
        box=np.array([ob.matrix_world@Vector(v) for v in ob.bound_box])
        if np.all(box.min(0)<np.array(c)+[1.2,2,.5]) and np.all(box.max(0)>np.array(c)-[1.2,2,4]):other.append((ob.name,geo(ob)[1]))
    floor=99;hits={};delta=0;error=0
    for deg in range(-15,16):
        o.rotation_euler.x=math.radians(deg);bpy.context.view_layer.update()
        xyz,tree=geo(o);floor=min(floor,min(v.z for v in xyz)-3.05)
        for name,b in other:
            if tree.overlap(b):hits.setdefault(name,[]).append(deg)
        delta=max(delta,(seat.matrix_world.translation-o.matrix_world@seat.location).length)
        error=max(error,abs(o.matrix_world.to_euler().x-math.radians(deg)))
    o.rotation_euler.x=0;bpy.context.view_layer.update()
    res[letter]=dict(min_floor_m=floor,intersections=hits,max_anchor_error_m=delta,max_angle_error_rad=error,poses=31)
 return res
q=swings();print('chairs',q,flush=True)
if '--chairs' in sys.argv:sys.exit(0)
sys.path.insert(0,str(Path(sys.argv[-1])/'Blender Project/Scripts'));sys.dont_write_bytecode=True
from validate_asset import inspect_asset
report=inspect_asset(json.loads((Path(sys.argv[-1])/'Blender Project/Optimization/asset_policy.json').read_text()))
save('Validation',report);print(report['status'],report['warnings'][:4],report['errors'][:4])
def count(obs):
 ms={o.data for o in obs}
 return dict(objects=len(obs),mesh_sources=len(ms),unique=sum(len(m.loop_triangles) for m in ms),placed=sum(len(o.data.loop_triangles) for o in obs),slots=sum(len(o.data.materials) for o in obs),materials=len({mt for m in ms for mt in m.materials}),degenerate={m.name:n for m in ms if (n:=sum(f.area<1e-10 for f in m.loop_triangles))})
totals={z:count([o for o in V if o['zone']==z]) for z in sorted({o['zone'] for o in V})}
totals['visible']=count(V);totals['guides']=count(N)
d=json.loads((checks/'Preservation.json').read_text())
assert all(np.allclose(S.objects[k].matrix_world,a['matrix']) and S.objects[k].data.lens==a['lens'] for k,a in d['cameras'].items())
lod=json.loads((checks/'LOD.json').read_text());unused={bpy.data.meshes[v['mesh']] for f in lod.values() for v in f}-{o.data for o in V}
totals['extras']=dict(unplaced_LOD_meshes=len(unused),extra_triangles=sum(len(m.loop_triangles) for m in unused))
light=[o.name for o in S.objects if o.type=='LIGHT']
textures={}
for im in bpy.data.images:
 if not im.packed_file:continue
 p=root/'Textures'/im.name
 assert p.read_bytes()==im.packed_file.data
 w,h=im.size;pixels=astc=0
 while True:
    pixels+=w*h;astc+=math.ceil(w/6)*math.ceil(h/6)*16
    if max(w,h)==1:break
    w=max(w//2,1);h=max(h//2,1)
 textures[im.name]=dict(size=list(im.size),color=im.colorspace_settings.name,rgba8_with_mips=pixels*4,astc6_with_mips=astc,bytes=p.stat().st_size)
assert len(textures)==5
save('Mobile',dict(totals=totals,chairs=q,matched_cameras=len(d['cameras']),lights=light,textures=textures,instance_placement_counts=dict(collections.Counter(o.get('lod',-1) for o in V)),sha256=report['source_sha256']))
print(totals['visible'],totals['extras'])
