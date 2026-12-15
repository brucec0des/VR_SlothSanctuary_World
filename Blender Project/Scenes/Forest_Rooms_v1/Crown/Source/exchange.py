"""Temporary visual-only Blender exchange test, no SDK or Unity actions."""
from pathlib import Path
import bpy,hashlib,json
import numpy as np
file=Path(bpy.data.filepath);root=file.parent;dst=root.parent/'work/Geometry_check.fbx'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inspect():
 meshes=[x for x in bpy.context.scene.objects if x.type=='MESH' and not x.hide_render]
 counts={o.name:len(o.data.loop_triangles) for o in meshes}
 b=np.array([tuple(o.matrix_world@__import__('mathutils').Vector(c)) for o in meshes for c in o.bound_box])
 return dict(objects=len(meshes),triangles=sum(counts.values()),unique_meshes=len(set(o.data.name for o in meshes)),empty_slots=sum(1 for o in meshes if not o.material_slots or any(not s.material for s in o.material_slots)),canopy_bindings=sum(1 for o in meshes if any(s.material and s.material.name=='MAT_Canopy' for s in o.material_slots)),canopy_attributes=sum(1 for o in meshes if 'NightMask' in o.data.color_attributes and 'Canopy' in o.data.color_attributes),missing_uv=sum(1 for o in meshes if not o.data.uv_layers),bounds=[b.min(0).round(4).tolist(),b.max(0).round(4).tolist()]),counts
src,m=inspect();bpy.ops.object.select_all(action='DESELECT')
for o in bpy.context.view_layer.objects:
 if o.type=='MESH' and not o.hide_render:o.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(dst),use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False,use_mesh_modifiers=False,use_triangles=False,mesh_smooth_type='OFF',path_mode='STRIP',use_custom_props=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(dst),use_anim=False)
re,n=inspect()
diff={k:[m.get(k),n.get(k)] for k in set(m)|set(n) if m.get(k)!=n.get(k)}
ans={ 'material_note':'Exporter reports repeated shared canopy material index warnings. Check attributes and shader assignment in a later integration test.', 'scope':'Temporary visual-only polygon FBX. Blender export and reimport. Excludes anchors, guides, colliders and cameras. No material or platform equivalence inferred.','before':src,'after':re,'mesh_triangle_differences':diff,'source_sha256':sha(file),'temporary_fbx_sha256':sha(dst)}
ans['geometry_check']='PASS' if not diff and src['objects']==re['objects'] and re['missing_uv']==0 and np.allclose(src['bounds'],re['bounds'],atol=.001) else 'REVIEW'
(root/'Checks/Exchange.json').write_text(json.dumps(ans,indent=2))
print(src,re,ans['geometry_check'])
