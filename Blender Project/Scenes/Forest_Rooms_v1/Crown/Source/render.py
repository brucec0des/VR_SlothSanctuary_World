import bpy,sys,math
from pathlib import Path
S=bpy.context.scene;S.render.use_stamp_filename=False;S.render.compositor_device='CPU';root=Path(bpy.data.filepath).parent;out=root/'Views';t=bpy.data.objects
name,camera,w,h,samples,mode=sys.argv[sys.argv.index('--')+1:]
S.camera=t[camera];S.render.resolution_x=int(w);S.render.resolution_y=int(h);S.cycles.samples=int(samples)
if camera=='Studio':S.camera.data.shift_y=-.086
sun=t['Study sun'];bg=S.world.node_tree.nodes.get('Background')
if mode in ('plate','plan'):
 for c in S.collection.children:
  if c.name[:2] in ('04','05') or (mode=='plan' and c.name[:2]=='03'):c.hide_render=True
 S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';bg.inputs[1].default_value=.91
 S.view_settings.exposure=.45
elif mode=='night':
 bg.inputs[0].default_value=(.095,.24,.64,1);bg.inputs[1].default_value=.38
 sun.data.energy=1.1;sun.data.color=(.44,.66,1);sun.rotation_euler=(.64,.53,.4)
 S.view_settings.exposure=.54
 for mat in bpy.data.materials:
  if not mat.use_nodes:continue
  bs=mat.node_tree.nodes.get('Principled BSDF');k=mat.name[4:]
  if bs:bs.inputs['Emission Strength'].default_value={'Canopy':2.25,'Amber':10,'Iris':1.04,'Mint':.91,'Orchid':1.3,'Cyan':1.5,'Falls':1.0,'Lagoon':.81,'Sky':1.35,'Culm':.1,'Fiber':.08,'Teak':.064}.get(k,0)
 # Optical bloom on the review render only.
 tree=bpy.data.node_groups.new('Study glow','CompositorNodeTree');S.compositing_node_group=tree
 tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
 comp=tree.nodes.new('NodeGroupOutput');gl=tree.nodes.new('CompositorNodeGlare');gl.inputs['Type'].default_value='Fog Glow';gl.inputs['Quality'].default_value='High'
 if gl.inputs.get('Threshold'):gl.inputs['Threshold'].default_value=.9
 if gl.inputs.get('Size'):gl.inputs['Size'].default_value=.42
 rl=tree.nodes.new('CompositorNodeRLayers');tree.links.new(rl.outputs[0],gl.inputs[0]);tree.links.new(gl.outputs[0],comp.inputs[0])
else:S.view_settings.exposure=.35
S.render.filepath=str(out/(name+'.png'))
bpy.ops.render.render(write_still=True)
