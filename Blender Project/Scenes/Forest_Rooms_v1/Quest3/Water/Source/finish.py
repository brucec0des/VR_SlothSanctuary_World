"""Revise the initial trial in a new file. Preserve the Q3-04 scene."""
from pathlib import Path
import bpy,sys,math,json,numpy as np
D=Path(__file__).resolve().parent;root=D.parent
assert Path(bpy.data.filepath)==root/'Water_Q3.blend'
sys.dont_write_bytecode=True;sys.path.insert(0,str(D))
import shading
S=bpy.context.scene;bpy.context.preferences.filepaths.save_version=0
S.objects['ENV_06_negative_edge'].location.y+=.122
spa=S.objects['ARC_06_geothermal_spa']
ids={v for p in spa.data.polygons[-78:] for v in p.vertices}
assert all(abs(spa.data.uv_layers.active.data[p.loop_start].uv.x*1024-946)<.01 for p in spa.data.polygons[-78:])
for i in ids:spa.data.vertices[i].co.z+=.017
spa.data.update()
# Profile the skin into the taper with < 1 mm of overlap, sealing the original gap.
for n in ['ENV_06_spa_water','FX_06_Glimmer_Spa']:
 o=S.objects[n]
 for v in o.data.vertices:
    v.co.x*=1.8993/1.897;v.co.y*=1.5693/1.565
 o.data.update()
def get(name):
 im=bpy.data.images['TEX_Q3_'+name+'.png'];a=np.empty(512*512*4,'f');im.pixels.foreach_get(a);return a.reshape(512,512,4)
def write(key,a):
 p=D/'Maps'/('TEX_Q3_'+key+'.png')
 if p.is_file():
    im=bpy.data.images.load(str(p));im.pack();im.filepath='//Water/Maps/'+p.name;return im
 img=bpy.data.images.new(key,width=512,height=512,float_buffer=False,alpha=True)
 img.colorspace_settings.name='Non-Color'
 img.pixels.foreach_set(np.clip(a,0.,1.).astype('f').ravel());img.filepath_raw=str(p);img.file_format='PNG';img.save()
 bpy.data.images.remove(img);im=bpy.data.images.load(str(p));im.colorspace_settings.name='sRGB';im.pack();im.filepath='//Water/Maps/'+p.name
 return im
# Keep the focused filaments visible at the edges without a bright repeated grid.
a=get('Caustic');a[:,:,:3]=.66+(a[:,:,:3]-.66)*.33
soft=write('Soft',a)
inter=bpy.data.materials['MAT_Q3_Interior']
for node in inter.node_tree.nodes:
 if node.type=='TEX_IMAGE':node.image=soft
# Tinted silver ripples over a bed of dark wave facets. All samples share the PBR UV.
u,v=np.meshgrid(np.arange(512)*math.tau/512,np.arange(512)*math.tau/512)
norm=get('RippleN')[:,:,:2]*2-1
x=norm[:,:,0];y=norm[:,:,1]
w=u+3.3*x;h=v+4.3*y
sky=.5+.17*np.sin(2*w+h)+.17*np.sin(h*4-w)+.15*np.sin(w+7*h)
crest=np.clip((-.55*x+.94*y-.065)*9,0,1)**2
q=np.clip(.32+.32*sky+.52*crest,.16,1)
water=np.stack([.065+.15*q+.72*crest,.27+.46*q+.29*crest,.29+.445*q+.25*crest,.72+.23*sky+.23*crest],axis=2)
base=write('Skin',water)
surface=bpy.data.materials['MAT_Q3_Surface'];n=surface.node_tree.nodes;link=surface.node_tree.links.new
bs=n['Principled BSDF'];bs.inputs['Roughness'].default_value=.115
n['Normal Map'].inputs['Strength'].default_value=1.17
t=n.new('ShaderNodeTexImage');t.location=(-830,565);t.image=base;link(n['Offset'].outputs[0],t.inputs[0])
tint=n.new('ShaderNodeMixRGB');tint.location=(-180,270);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1
link(n['Tint'].outputs[0],tint.inputs[1]);link(t.outputs[0],tint.inputs[2]);link(tint.outputs[0],bs.inputs['Base Color'])
a=n.new('ShaderNodeMath');a.operation='MULTIPLY';a.location=(200,530)
link(n['Opacity'].outputs[0],a.inputs[0]);link(t.outputs[1],a.inputs[1]);link(a.outputs[0],n['Mix Shader'].inputs[0])
# Thin reflected sky fill stands in for the baked probe sample during Cycles review.
link(tint.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.19
# Smooth the mist factor only. Its stochastic background rays otherwise speckle transparent pixels.
tree=S.compositing_node_group;mix=tree.nodes['Mix'];sock=next(i for i in mix.inputs if i.name=='Factor' and i.is_linked)
src=sock.links[0].from_socket
blur=tree.nodes.new('CompositorNodeBlur');blur.location=(mix.location.x-215,mix.location.y+205)
for i in blur.inputs:
 if i.name=='Size':
    try:i.default_value=(4.,4.)
    except:i.default_value=4.
tree.links.new(src,blur.inputs[0]);tree.links.new(blur.outputs[0],sock)
d=shading.specs;d['Surface'].update(_BaseMap='Skin',_Smoothness=.885,_BumpScale=1.17,Day=[.88,.89,.84,.68],Night=[.33,.48,.65,.59])
d['Interior'].update(_BaseMap='Soft',Day=[.98,1.,.87,1],Night=[.13,.60,.87,1])
for key,desc in d.items():
 mat=bpy.data.materials['MAT_Q3_'+key]
 mat['presets']=json.dumps(desc)
data=json.loads((D/'Exchange/Materials.json').read_text());data['slots']={'MAT_Q3_'+k:v for k,v in d.items()}
(D/'Exchange/Water_Settings.json').write_text(json.dumps(data,indent=1))
shading.settime('Day')
S.frame_set(1);S.cycles.samples=9
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Forest_Water.blend'),compress=True,relative_remap=False)
