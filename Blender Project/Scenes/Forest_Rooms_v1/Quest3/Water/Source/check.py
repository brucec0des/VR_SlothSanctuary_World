"""Inspect only changed water geometry, compare unchanged intake and circulation guides."""
import json,sys,hashlib,math
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;root=D.parent;S=bpy.context.scene
sha=lambda b:hashlib.sha256(b).hexdigest()
W=[o for o in S.objects if o.get('water') or o.name in ['ENV_06_carved_pool_bowl','ENV_06_negative_edge','ARC_06_geothermal_spa','ARC_06_Lodge','ENV_Land_Cliff']]
def tree(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[t.vertices[:] for t in o.data.loop_triangles],all_triangles=True)
def geom(o):
 return sha(np.array([o.matrix_world@v.co for v in o.data.vertices],'f').tobytes()+np.array([list(t.vertices) for t in o.data.loop_triangles],'i').tobytes())
checks={}
mats={}
for o in W:
 m=o.data
 checks[o.name]=dict(triangles=len(m.loop_triangles),degenerate=sum(t.area<1e-10 for t in m.loop_triangles),uv=len(m.uv_layers),col=len(m.color_attributes),slot=[t.name for t in m.materials])
checks['overlaps']={}
T={o.name:tree(o) for o in W}
for a,b in [('ENV_06_Rill_Lining','ENV_06_negative_edge'),('FX_06_Recessed_lenses','ENV_06_carved_pool_bowl'),('FX_06_Recessed_lenses','ARC_06_geothermal_spa'),('FX_06_Recessed_lenses','ENV_06_Rill_Lining'),('FX_06_Recessed_lenses','ENV_06_Spa_Lining'),('ENV_06_rainwater_skin','ENV_06_negative_edge'),('ENV_06_spa_water','ARC_06_geothermal_spa')]:
 checks['overlaps'][a+' vs '+b]=len(T[a].overlap(T[b]))
lenses=[]
for lamp in json.loads((D/'Checks/Basin.json').read_text())['lights']:
 p=V(lamp['center']);n=V(lamp['inward']);level=3.443 if lamp['room']=='Rill' else 4.19
 probe=p+n*.14
 samples={k:t.ray_cast(probe,-n,.22)[3] for k,t in T.items() if k not in ('FX_06_Glimmer_Rill','FX_06_Glimmer_Spa')}
 samples={k:d for k,d in samples.items() if d is not None}
 front=min(samples,key=samples.get) if samples else ''
 lens=samples.get('FX_06_Recessed_lenses',0)
 lenses.append(dict(wall=lamp['wall'],room=lamp['room'],first=front,depth_m=round(level-p.z,5),inset_m=round(lens-.14,5),clear=front=='FX_06_Recessed_lenses' and abs(lens-.154)<.0002))
checks['ports']=lenses
checks['maps']={}
for im in bpy.data.images:
 if im.packed_file:
    f=root/im.filepath[2:];checks['maps'][im.name]=f.exists() and sha(im.packed_file.data)==sha(f.read_bytes())
checks['motion']={}
for key in ['Interior','Glimmer','Runoff','Falls']:
 m=bpy.data.materials['MAT_Q3_'+key];vals=[]
 for f in (1,31,91):
    S.frame_set(f);bpy.context.view_layer.update()
    vals.append([round(v,6) for v in m.node_tree.nodes['Offset'].inputs[1].default_value[:2]])
 checks['motion'][key]=vals
orig={o.name:geom(o) for o in S.objects if o.name.startswith('COL_') and o.type=='MESH'}
checks['source_sha256']=sha(Path(bpy.data.filepath).read_bytes())
print('angles',[(k,v['degenerate']) for k,v in checks.items() if type(v)==dict and v.get('degenerate',0)])
print('overlap',checks['overlaps'],'ports',sum(v['clear'] for v in lenses),[v for v in lenses if not v['clear']][:3])
print('motion',checks['motion'],'packed',sum(checks['maps'].values()))
with bpy.data.libraries.load(str(root/'Forest_Mobile.blend')) as (src,dst):dst.objects=list(orig)
for o in dst.objects:S.collection.objects.link(o)
bpy.context.view_layer.update()
checks['unchanged_colliders']={n:geom(o)==orig[n] for n,o in zip(orig,dst.objects)}
print('proxies',sum(checks['unchanged_colliders'].values()),len(orig))
(D/'Checks'/(Path(bpy.data.filepath).stem+'.json')).write_text(json.dumps(checks,indent=1))
