"""Run on a freshly opened original in background mode. Save only to the sibling Mobile workspace."""
import bpy,sys,math,hashlib,json,bmesh,random,re,collections
from pathlib import Path
from mathutils import Vector as V,Matrix
import numpy as np
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
import meshkit as kit,bakes
root=here.parent;src=Path(bpy.data.filepath).parent
assert root!=src and hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==json.loads((root/'Checks/Preservation.json').read_text())['benchmark']
bpy.context.preferences.filepaths.save_version=0
S=bpy.context.scene;S.name='Forest Rooms | Mobile';S['Status']='Mobile art and import study, pending independent validation';S.render.filepath='//Views/'
S['Review']='Compare cameras 03, 04, 05, 06. Use the separate FBX files for the integration study.'
paths=json.loads((src/'Checks/Paths.json').read_text())
(root/'Checks/Paths.json').write_text(json.dumps(paths,indent=1))
def group(n):
 c=bpy.data.collections.new(n);S.collection.children.link(c);return c
def put(o,g):
 for c in list(o.users_collection):c.objects.unlink(o)
 groups[g].objects.link(o);o['zone']=g
groups={k:group(k+' | '+n) for k,n in [('06','Rill terrace'),('07','Seedwing'),('11','Garden'),('A','Western bridge'),('B','Eastern bridge'),('C','Southern bridge'),('Near','Overstory'),('Far','Forest edge'),('Land','Watershed'),('Control','Walk surfaces and reserves'),('Studio','Views and key')]}
def tri(m):return len(m.loop_triangles)
def clean(m,triangulate=False):
 b=bmesh.new();b.from_mesh(m)
 if triangulate:bmesh.ops.triangulate(b,faces=list(b.faces))
 bad=[f for f in b.faces if f.calc_area()<1e-9]
 if bad:bmesh.ops.delete(b,geom=bad,context='FACES')
 bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS')
 b.to_mesh(m);b.free();m.update()
def setdata(o,m,z,role):
 o.data=m;o['surface']=role;put(o,z)
L=V((-17,-11,3.05));U=V((0,11,3.5));G=V((15,-10,2.9))
def nearest(p):
 return min((p-t).length for t in [L,U,G,V((-10,-1,4)),V((8,0,4)),V((0,-10,4))])
def region(o):
 p=o.location
 if o.get('room'):return o.get('room')
 return 'Near' if nearest(p)<15 else 'Far'
def deleted(o):bpy.data.objects.remove(o,do_unlink=True)
def component(n,parts):
 return any(k in n for k in parts.split())
def reductions(o,m):
 n=o.name;T=tri(m)
 if n.startswith('INT_Seedwing_Swing'):return .36
 if component(n,'Seedwing_FixedBearings'):return .32
 if component(n,'Rainwater rainwater spa_water merbau heartwood_boardwalk PalmWeave warped_sill carved_pool_bowl negative_edge spa_stairs'):return 1.
 if component(n,'DoubleOgee laminated_vault curled curling_leaf stepped_basalt geothermal'):return .47
 if component(n,'Seedwing_ScribedTeak overflow_skirt'):return .32
 if component(n,'Secondary'):return .103
 if component(n,'Falling'):return .155
 if component(n,'Arenal'):return .174
 if component(n,'Folded'):return .16
 if component(n,'Ceiba'):return .176
 if component(n,'Liana'):return .13
 if component(n,'amethyst lapis torch'):return .358
 if n.startswith('VEG_11'):return .214
 if component(n,'glow moss'):return .26
 if component(n,'Hammock shell_stool sunlounger tea_wall Firefruit KnottedRail'):return .32
 if T<90:return 1.
 return .206
random.seed(753)
gen={};todo={};owners=collections.defaultdict(list);lods={};old=list(S.objects);lamps=[]
for o in old:
 n=o.name
 if o.type=='LIGHT' and o.data.type!='SUN':
    lamps.append((list(o.location),o.data.get('night',0),list(o.data.color)))
    deleted(o);continue
 if o.type!='MESH':
    put(o,'Control' if o.type=='EMPTY' else 'Studio');continue
 if o.hide_render:
    put(o,'Control');o.hide_set(True);continue
 m=o.data;mn=m.name
 if n.startswith(('ARC_A_','ARC_B_','ARC_C_')):
    if 'Teak slats' in n:
        k=n[4];o.name='ARC_'+k+'_Woven'
        setdata(o,kit.bridge(k,paths[k],o.location),k,'Bridge')
    else:deleted(o)
    continue
 match=re.match(r'VEG_(Crown|Calathea|TreeFern|Rainchain|Dew|Star orchid|Bromeliad)[ _](\d)',mn)
 if match:
    k=match[1].split()[0];idx=int(match[2]);p=o.location;d=nearest(p);u=random.random()
    if k=='Crown':
        if d>32 and u<.65 or d>18 and u<.43 or d>10 and u<.23:deleted(o);continue
        lod=0 if d<9 else 1 if d<17 else 2
    else:
        if d>21 and (k not in ['TreeFern','Calathea'] or u<.69) or d>12 and u<.45 or d>7.4 and u<.13:deleted(o);continue
        lod=0 if d<6.65 else 1 if d<11.4 else 2
    key=k,idx,lod
    if key not in gen:gen[key]=kit.sprig(*key)
    o['family']=k+'_'+str(idx);o['lod']=lod
    setdata(o,gen[key],region(o),'Forest');continue
 if n=='FX_Fireflies':
    f=kit.Part()
    for i in range(138):
        q=V((random.uniform(-24,23),random.uniform(-17,17),random.uniform(.5,10)))
        f.gem(q,.027,.03,'Star' if i%2 else 'Mint',3)
    setdata(o,f.make('FX_Motes',o.location),'Near','Forest');continue
 if n.startswith('VEG_Liana_') and int(n[-2:])%2:deleted(o);continue
 if n.startswith('VEG_11') and component(n,'sea azure sword waxcaps') and random.random()<.27:deleted(o);continue
 if n.startswith('FUR_06_carafe') and random.random()<.51:deleted(o);continue
 flower='Petal' in m.color_attributes and any(t.name=='MAT_Garden' for t in m.materials)
 z=region(o)
 if n.startswith('ENV_') and not o.get('room'):z='Land'
 if n.startswith('VEG_Ceiba') or n.startswith('VEG_Liana'):z='Near'
 if n.startswith('VEG_Secondary'):z='Far'
 role='Flowers' if flower else 'Seat' if n.startswith('INT_Seedwing_Swing') else 'Water' if 'water' in n else 'Forest' if n.startswith('VEG_') else 'Cliff' if z=='Land' or 'moss' in n or 'spur' in n else 'Lodge'
 o['surface']=role;put(o,z)
 owners[m].append(o)
 if m not in todo:
    f=reductions(o,m);todo[m]=(o,f)
    if f<1:
        mod=o.modifiers.new('Mobile reduction','DECIMATE');mod.ratio=f;mod.use_collapse_triangulate=True
        if n.startswith('INT_Seedwing_Swing'):
            # Hold the pivot sleeve and bearing bore.
            g=o.vertex_groups.new(name='Protect pivot')
            g.add([v.index for v in m.vertices if v.co.z<-.21],1,'REPLACE')
            mod.vertex_group=g.name;mod.vertex_group_factor=12
print('reducing',len(todo),len(gen),flush=True)
graph=bpy.context.evaluated_depsgraph_get()
result={}
for m,(o,f) in todo.items():
 new=bpy.data.meshes.new_from_object(o.evaluated_get(graph),depsgraph=graph,preserve_all_data_layers=True) if f<1 else m.copy()
 clean(new,o['surface']=='Flowers')
 assert tri(new)>0,o.name
 result[m]=new
for m,(o,f) in todo.items():
 o.modifiers.clear()
 if len(o.vertex_groups):o.vertex_groups.clear()
 for ob in owners[m]:ob.data=result[m]
 result[m].name=m.name+'_Mobile'
# Complete the three reusable LOD levels even for sparsely distributed families.
for k,idx in sorted({(a,b) for a,b,l in gen}):
 for lod in range(3):
    key=k,idx,lod
    if key not in gen:gen[key]=kit.sprig(*key)
    gen[key].use_fake_user=True
 lods[k+'_'+str(idx)]=[dict(mesh=gen[(k,idx,l)].name,triangles=tri(gen[k,idx,l])) for l in range(3)]
(root/'Checks/LOD.json').write_text(json.dumps(lods,indent=2))
def inventory():
 stats=collections.defaultdict(lambda:[set(),0,0]);allmeshes=set()
 for o in S.objects:
    if o.type!='MESH' or o.hide_render:continue
    row=stats[o['zone']];row[0].add(o.data);row[1]+=tri(o.data);row[2]+=1;allmeshes.add(o.data)
 total=0
 for k,(ms,count,n) in stats.items():
    print(k,sum(map(tri,ms)),count,n);total+=count
 print('VISIBLE',sum(map(tri,allmeshes)),total,flush=True)
inventory()
bakes.initialise()
unq={o.data:o['surface'] for o in S.objects if o.type=='MESH' and not o.hide_render}
for m in gen.values():unq[m]='Forest'
flowers=[]
for m,role in unq.items():
 t=bakes.mapmesh(m,role,role in ['Lodge','Seat','Bridge'])
 if role=='Flowers':flowers.append(t)
print('charts',len(bakes.charts),flush=True)
surface=bakes.surface();bloom=bakes.botanical(flowers)
mats={r:bakes.material(r,bloom if r=='Flowers' else surface) for r in sorted(set(unq.values()))}
for m,role in unq.items():
 m.materials.clear();m.materials.append(mats[role])
 for p in m.polygons:p.material_index=0
for o in S.objects:
 if o.type=='MESH' and o.hide_render:
    o.data.materials.clear();o.data.materials.append(mats['Lodge'])
    for p in o.data.polygons:p.material_index=0
# Consolidate static single-use opaque parts by destination. Keep discrete assemblies and prototype instances.
for z in ('06','07','11','Land','Near'):
 for role in ('Lodge','Cliff','Forest'):
    arr=[o for o in groups[z].objects if o.get('surface')==role and o.data.users==1 and not o.name.startswith(('VEG_Ceiba','VEG_Liana','VEG_Secondary','FX_','INT_','ENV_06'))]
    if len(arr)<2:continue
    bpy.ops.object.select_all(action='DESELECT')
    for o in arr:o.hide_set(False);o.select_set(True)
    bpy.context.view_layer.objects.active=arr[0];bpy.ops.object.join()
    a=bpy.context.view_layer.objects.active;a.name=('ARC_' if role=='Lodge' else 'ENV_')+z+'_'+role;a.data.name=a.name
for c in list(S.collection.children):
 if c not in groups.values():S.collection.children.unlink(c)
for m in list(bpy.data.materials):
 if m not in mats.values():m.use_fake_user=False
for im in list(bpy.data.images):im.use_fake_user=False
for c in list(bpy.data.collections):
 if c not in groups.values():c.use_fake_user=False
bpy.data.orphans_purge(do_recursive=True)
S.camera=bpy.data.objects['05'];S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1;S.cycles.transmission_bounces=0;S.cycles.glossy_bounces=1;S.cycles.samples=6
S.render.compositor_device='CPU'
import lighting
lighting.setlook(S,False)
bpy.data.orphans_purge(do_recursive=True)
inventory()
print('surfaces',len(bpy.data.materials),len(bpy.data.images))
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Forest_Mobile.blend'),compress=True,relative_remap=False)
