import bpy,json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
def bounds(o):
 pts=list(zip(*[o.matrix_world@Vector(v) for v in o.bound_box]))
 return [[round(fn(v),4) for v in pts] for fn in [min,max]]
obs={}
for o in bpy.context.scene.objects:
 if o.type=='MESH' and (o.get('zone')=='06' or '06_' in o.name or 'Falling' in o.name or o.get('surface')=='Water'):
    obs[o.name]=[o.get('zone'),o.get('surface'),len(o.data.loop_triangles),bounds(o),[m.name for m in o.data.materials]]
    if '06_' not in o.name or any(t in o.name for t in ['water','Falling','negative','bowl','spa','Lodge','submerged','COL_']):print(o.name,obs[o.name][:4])
(root/'Checks'/('Sources_'+Path(bpy.data.filepath).stem+'.json')).write_text(json.dumps(obs,indent=1))
