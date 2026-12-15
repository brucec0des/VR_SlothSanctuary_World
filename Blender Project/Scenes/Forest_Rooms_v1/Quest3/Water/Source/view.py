"""Render the changed look only. Run from the saved daytime file using -- Night 03 960 4 91."""
import bpy,sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.dont_write_bytecode=True;sys.path[:0]=[str(D),str(D.parent/'Source')]
import shading,lighting
S=bpy.context.scene
mode,cam,width,spp,frame,*flags=sys.argv[sys.argv.index('--')+1:]
assert mode in ('Day','Night')
S.frame_set(int(frame));S.camera=S.objects[cam]
lighting.setlook(S,mode=='Night');shading.settime(mode)
if 'shine' in flags:
 for ob in S.objects:
    if ob.get('water')=='Glimmer':ob.hide_render=False
S.render.resolution_x=int(width);S.render.resolution_y=round(int(width)*.625);S.cycles.samples=int(spp);S.render.resolution_percentage=100
S.render.use_stamp=False;S.render.image_settings.file_format='PNG';S.render.compositor_device='CPU'
path=D/'Views'/(('Final_' if Path(bpy.data.filepath).stem=='Forest_Water' else '')+cam+'_'+mode+('_glints' if 'shine' in flags else '')+'.png')
if not path.exists():
 S.render.filepath=str(path);bpy.ops.render.render(write_still=True)
