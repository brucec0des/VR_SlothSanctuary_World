"""Build separate geometry and collision FBX files. Validate the fresh imports in memory."""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parent;out=root/'Exchange';checks=root/'Checks'
def save(path,d):path.write_text(json.dumps(d,indent=1)+'\n')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
S=bpy.context.scene
def info(o):
 w=o.matrix_world
 d=dict(parent=o.parent.name if o.parent else '',pivot=list(w.translation))
 if o.type=='MESH':
    m=o.data
    a=np.array([w@Vector(v) for v in o.bound_box])
    d.update(bounds=[a.min(0).tolist(),a.max(0).tolist()],tris=len(m.loop_triangles),uv=len(m.uv_layers),colors=len(m.color_attributes),mat=[m.name for m in m.materials])
 return d
art=[o for o in S.objects if o.type=='MESH' and (o.get('zone')=='06' or o.name=='ENV_Land_Cliff') and not o.hide_render]
gl=[o for o in S.objects if o.get('water')=='Glimmer']
coll=[o for o in S.objects if o.name.startswith('COL_06')]
assert len(gl)==2 and len(coll)==11
for o in gl+coll:
 o.hide_viewport=False;o.hide_set(False);o.hide_render=False
for o in coll:o.data.materials.clear()
for m in {ob.data.materials[0] for ob in art+gl}:
 m.node_tree.nodes.clear()
# Preserve the same triangle layout and one shared mesh per linked source.
sources={o.data for o in art if o.name.startswith(('ARC_06_Lodge','ENV_Land_Cliff','FUR_06_carafe','FUR_06_shell_stool','FUR_06_sunlounger'))}
for m in sorted(sources,key=lambda a:a.name):
 new=bpy.data.meshes.new(m.name+'_tri')
 idx=[i for t in m.loop_triangles for i in t.loops]
 coords=[m.vertices[m.loops[i].vertex_index].co[:] for i in idx]
 new.from_pydata(coords,[],[(i,i+1,i+2) for i in range(0,len(idx),3)])
 new.materials.append(m.materials[0])
 new.uv_layers.new(name='SurfaceUV').data.foreach_set('uv',np.array([m.uv_layers.active.data[i].uv[:] for i in idx],'f').ravel())
 new.color_attributes.new(name='BakedAO',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',np.array([m.color_attributes[0].data[i].color[:] for i in idx],'f').ravel())
 new.update()
 new.normals_split_custom_set_from_vertices([m.corner_normals[i].vector[:] for i in idx])
 for ob in art:
    if ob.data==m:ob.data=new
bpy.context.view_layer.update()
def tally(g):
 ms=[o.data for o in g if o.type=='MESH'];return dict(meshes=len(ms),materials=len({m for a in ms for m in a.materials}),placed=sum(len(m.loop_triangles) for m in ms),unique=sum(len(m.loop_triangles) for m in set(ms)))
r=dict(source=digest(root.parent/'Forest_Water.blend'),exports={})
# Write only the scene basename in the native-file metadata of the two FBX files.
# Temporary process-local wrapper for Blender 5.3.1. Never edit installed add-on files.
from io_scene_fbx import export_fbx_bin as writer
compound=writer.elem_props_compound
def portable(*args,**kwargs):
 put=compound(*args,**kwargs)
 def prop(*a,**k):
    if len(a)==3 and a[1]==b'ApplicationNativeFile':a=(a[0],a[1],Path(a[2]).name)
    return put(*a,**k)
 return prop
writer.elem_props_compound=portable
todo=[('Terrace',art),('Optional_Glints',gl),('Collisions',coll)]
if '--retry-terrace' in sys.argv:
 old=json.loads((checks/'Exchange.json').read_text())
 assert old['source']==r['source']
 for name in ['Optional_Glints','Collisions']:
    item=old['exports'][name]
    assert item['passed'] and item['sha256']==digest(out/('Q3_'+name+'.fbx'))
 todo=todo[:1]
for name,obs in todo:
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0]
 f=out/('Q3_'+name+'.fbx')
 src={o.name:info(o) for o in obs}
 assert set(src)=={o.name for o in bpy.context.selected_objects}
 r['exports'][name]=dict(total=tally(obs),nodes=src)
 bpy.ops.export_scene.fbx(filepath=str(f),use_selection=True,object_types={'MESH','EMPTY'},axis_forward='-Z',axis_up='Y',bake_anim=False,add_leaf_bones=False,use_mesh_modifiers=False,use_triangles=(name=="Collisions"),mesh_smooth_type='OFF',path_mode='STRIP',use_custom_props=False,colors_type='LINEAR',apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS')
 r['exports'][name]['sha256']=digest(f)
 assert bpy.data.filepath.encode() not in f.read_bytes()
writer.elem_props_compound=compound
for name,d in r['exports'].items():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(out/('Q3_'+name+'.fbx')),use_anim=False,colors_type='LINEAR')
 objects=bpy.context.scene.objects
 errors=[];mx=0
 actual={o.name:info(o) for o in objects}
 assert set(actual)==set(d['nodes']),set(actual)^set(d['nodes'])
 for k,row in d['nodes'].items():
    for key,v in row.items():
        a=actual[k][key]
        if key in ('bounds','pivot'):mx=max(mx,float(np.abs(np.array(a)-v).max()))
        elif name=='Collisions' and key in ('uv','colors','mat'):continue
        elif v!=a:errors.append([k,key,v,a])
    if name!='Collisions' and 'tris' in row and not(row['uv'] and row['colors'] and len(row['mat'])==1):errors.append([k,'missing channel'])
 d.update(max_error_m=mx,errors=errors,passed=not errors and mx<.0001,imported_nodes=len(actual))
 print(name,d['total'],mx,len(errors),errors[:4],flush=True)
if '--retry-terrace' in sys.argv:
 for k in ['Optional_Glints','Collisions']:r['exports'][k]=old['exports'][k]
r['passed']=all(d['passed'] for d in r['exports'].values())
save(checks/'Exchange.json',r)
assert r['passed']
