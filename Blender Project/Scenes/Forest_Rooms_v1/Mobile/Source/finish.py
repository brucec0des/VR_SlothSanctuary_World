"""Refine surface coordinates, baking and preview illumination without changing any geometry."""
from pathlib import Path
import bpy,sys,numpy as np
root=Path(bpy.data.filepath).parent;sys.path.insert(0,str(root/'Source'));sys.dont_write_bytecode=True
import lighting
S=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
for o in S.objects:
 if o.type!='MESH' or o.get('surface')!='Water':continue
 m=o.data;uv=m.uv_layers.active
 p=np.array([v.co[:] for v in m.vertices])[:,:2]
 xy=((p-p.min(0))/np.maximum(.01,np.ptp(p,0))*236+[10,778])/1024
 for l in m.loops:uv.data[l.index].uv=xy[l.vertex_index]
# Keep the back frond outside the chair bay, then bake local warm falloff into static colours.
S.objects['VEG_TreeFern_3.063'].location.y=-19.2
from mathutils import Vector
for o in S.objects:
 if o.type!='MESH' or o.hide_render or o.get('surface') not in ('Bridge','Lodge') or o.data.users!=1:continue
 mesh=o.data;vc=mesh.color_attributes.get('BakedAO')
 if not vc:continue
 # Sample the placement of the modelled lamp cores from the colour sheet.
 xy=np.empty((len(mesh.loops),2),'f');mesh.uv_layers.active.data.foreach_get('uv',xy.ravel())
 import json
 pal=json.loads((root/'Checks/Bake.json').read_text())['palette'];i=pal['Amber']
 where=(np.array([768+i%5*51+25,768+i//5*51+25]))/1024
 idx=np.empty(len(mesh.loops),'i');mesh.loops.foreach_get('vertex_index',idx)
 xyz=np.array([v.co[:] for v in mesh.vertices])
 points=xyz[idx[np.linalg.norm(xy-where,axis=1)<.008]]
 if not len(points):continue
 centers=np.unique(np.round(points*1.8)/1.8,axis=0)
 val=np.ones((len(mesh.loops),4),'f');vc.data.foreach_get('color',val.ravel())
 dist=np.full(len(xyz),100.)
 for ctr in centers:dist=np.minimum(dist,np.linalg.norm(xyz-ctr,axis=1))
 amount=np.exp(-dist[idx]*.74)
 val[:,:3]*=np.array([.68,.63,.59])+amount[:,None]*np.array([.73,.47,.22])
 vc.data.foreach_set('color',np.clip(val,0,1).ravel())
lighting.setlook(S,False)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Forest_Mobile.blend'),compress=True,relative_remap=False)
