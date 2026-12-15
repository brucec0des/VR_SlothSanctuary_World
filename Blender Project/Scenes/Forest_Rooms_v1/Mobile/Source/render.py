"""Matched mobile previews, with a single directional light, ambient and fog. No optical glow."""
import sys,bpy
from pathlib import Path
root=Path(bpy.data.filepath).parent
sys.path.insert(0,str(root/'Source'));sys.dont_write_bytecode=True
import lighting
S=bpy.context.scene;mode,cams,width,samples,folder=sys.argv[sys.argv.index('--')+1:]
lighting.setlook(S,mode=='Night')
S.render.resolution_x=int(width);S.render.resolution_y=round(int(width)*.625);S.render.use_stamp_filename=False;S.cycles.samples=int(samples)
S.render.use_persistent_data=True;S.render.compositor_device='CPU'
for cam in cams.split(','):
 S.camera=bpy.data.objects[cam];S.render.filepath=str(Path(folder).resolve()/(cam+'_'+mode+'.png'));bpy.ops.render.render(write_still=True)
