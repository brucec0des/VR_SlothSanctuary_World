"""Run on a fresh saved daytime scene. Optional last argument redirects test renders."""
import bpy,sys
from pathlib import Path
root=Path(bpy.data.filepath).parent
sys.path.insert(0,str(root/'Source'));sys.dont_write_bytecode=True
import climate
S=bpy.context.scene
mode,cams,width,samples,*folder=sys.argv[sys.argv.index('--')+1:]
if mode=='Night':climate.look(S,True)
# Elevated review cut through the upper crowns. Pedestrian views use all layers.
shell=[o for o in S.objects if (o.name.startswith(('VEG_Crown_','VEG_TreeFern_','VEG_Rainchain_','VEG_Calathea_')) and o.location.z>8.5 and o.location.y<21) or o.name.startswith('VEG_Secondary') or (o.name.startswith(('VEG_Ceiba','VEG_Liana')) and o.location.y<16)]
S.cycles.samples=int(samples);S.render.resolution_x=int(width);S.render.resolution_y=round(int(width)*.625)
S.render.use_stamp_filename=False;S.render.use_persistent_data=True;S.render.compositor_device='CPU'
for k in cams.split(','):
    S.world.mist_settings.start=52 if k=='01' else 5
    for o in shell:o.visible_camera=k!='01'
    S.camera=bpy.data.objects[k];S.render.filepath=str((Path(folder[0]).resolve() if folder else root/'Views')/(k+'_'+mode+'.png'))
    bpy.ops.render.render(write_still=True)
