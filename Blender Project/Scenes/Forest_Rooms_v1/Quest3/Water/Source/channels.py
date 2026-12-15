"""Compare exchanged corner attributes by nearest world position and UV, independent of face order."""
import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils.kdtree import KDTree
D=Path(__file__).resolve().parent;reports={}
def extract(o):
 m=o.data
 xyz=np.array([o.matrix_world@v.co for v in m.vertices])
 idx=np.array([l.vertex_index for l in m.loops]);uv=np.array([a.uv[:] for a in m.uv_layers.active.data])
 vc=m.color_attributes[0];c=np.array([t.color[:] for t in vc.data])
 if vc.domain=='POINT':c=c[idx]
 return xyz[idx],np.column_stack([uv,c[:,:3]])
def compare(src,dst):
 p,a=src;q,b=dst;kd=KDTree(len(p))
 for i,v in enumerate(p):kd.insert(v,i)
 kd.balance()
 errors=[]
 for r,x in zip(q,b):
    ids=[j for _,j,_ in kd.find_range(r,.00009)]
    if not ids:errors.append([1.,1.]);continue
    v=np.abs(a[ids]-x);e=v[np.argmin(v.max(1))]
    errors.append([e[:2].max(),e[2:].max()])
 return list(map(float,np.max(errors,0)))
e=json.loads((D/'Checks/Exchange.json').read_text())
src={n:extract(bpy.data.objects[n]) for k in ['Terrace','Optional_Glints'] for n in e['exports'][k]['nodes']}
for k in ('Terrace','Optional_Glints'):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(D/'Exchange'/('Q3_'+k+'.fbx')),use_anim=False,colors_type='LINEAR')
 for o in bpy.context.scene.objects:reports[o.name]=compare(src[o.name],extract(o))
failed={k:v for k,v in reports.items() if v[0]>.0001 or v[1]>.01}
print('sampled',len(reports),'max',np.max(list(reports.values()),0),'outside tolerance',len(failed),list(failed.items())[:2])
(D/'Checks/Channels.json').write_text(json.dumps(dict(per_mesh_max_uv_linear_rgb=reports,outside_tolerance=failed),indent=1))
