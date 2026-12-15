"""Static section sweep including every replacement mesh and collision walls."""
from pathlib import Path
import bpy,json,sys,numpy as np
from mathutils import Vector
root=Path(bpy.data.filepath).parents[1];checks=root/'Checks'
lib=(root.parent/'Benchmark/Source/occupancy.py').read_text()
lib=lib.replace("Path(bpy.data.filepath).parent/'Checks'","Path(bpy.data.filepath).parents[1]/'Checks'").replace("'COL_C_Walk'","'COL_C_Walk','COL_Test_Return'")
for o in bpy.context.scene.objects:
 if o.name.startswith(('VEG_Grove','COL_Test_Barriers','COL_Test_Furnishings','COL_A_Edge','COL_Test_Cushion')):o.hide_render=False
ns={'__name__':'section'}
exec(compile(lib,'occupancy.py','exec'),ns)
r={}
for k in ('07.0','07.1','07.2','07.3','A','landing'):
 if k=='landing':cells=ns['rounded'](np.array([[11,16,.45],[11,17.69,.45],[11,17.75,.45]]),1.2)
 else:
    p,n=ns['portals'](k);p=p-[-17,-11,3.05]
    if k=='07.0':p=p[:-1] # stop before closed gate
    cells=ns['strip'](p,n,1.2,True) if k=='A' else ns['rounded'](p,1.2 if k=='07.0' else .6)
 r[k]=ns['full_check'](cells)
r.update(ns['reservations']())
for k,row in r.items():
 if not row['clear']:print(k,row,flush=True)
for o in bpy.context.scene.objects:
 if o.name.startswith('COL_'):
    print(o.name,len(o.data.polygons),sum(f.normal.z>.8 for f in o.data.polygons),sum(f.normal.z<-.8 for f in o.data.polygons),[round(x,2) for x in o.dimensions])
report=dict(checks=r,mesh_count=len(ns['OBJECTS']),probes=sum(v['floor_probes'] for v in r.values()),passed=all(v['clear'] for v in r.values()) and len(ns['FLOORS'])==3)
print('section',report['passed'],report['probes'])
(checks/'Section.json').write_text(json.dumps(report,indent=1))
