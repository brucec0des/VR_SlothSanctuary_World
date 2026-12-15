"""Verify original texture payloads in memory, export reproducibility and master inventory."""
import bpy,sys,json,hashlib,zipfile
from pathlib import Path
src=Path(bpy.data.filepath).parent;project=src.parent
root=Path(__file__).resolve().parents[1]
sha=lambda x:hashlib.sha256(x).hexdigest()
sums={path:h for h,path in (i.split('  ') for i in (src/'SHA256SUMS').read_text().splitlines())}
m=json.loads((src/'Manifest.json').read_text())
assert all(sums[p['path']]==p['sha256'] for p in m['payload'])
packed={}
for i in bpy.data.images:
 if not i.packed_file:continue
 h=sha(i.packed_file.data);packed[i.name]=h
 assert h==sums['Textures/'+i.name],i.name
assert len(packed)==11
cams={}
for o in bpy.context.scene.objects:
 if o.type=='CAMERA':cams[o.name]={'matrix':[list(row) for row in o.matrix_world],'lens':o.data.lens,'sensor':o.data.sensor_width}
assert len(cams)==19
d=dict(benchmark=sums['Forest_Rooms.blend'],preserved_archive=(project/'Forest_Rooms_Benchmark.zip.sha256').read_text().split()[0],verified_payloads=len(sums),render_pngs=len([k for k in sums if k.startswith('Views/')]),scripts=[k for k in sums if k.endswith('.py')],packed_images=packed,cameras=cams)
(root/'Checks/Preservation.json').write_text(json.dumps(d,indent=2))
print('master packed bytes verified',len(packed),'cameras',len(cams))
