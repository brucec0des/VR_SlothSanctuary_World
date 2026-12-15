"""Create the editable water study from the unchanged mobile scene, never from a previous output."""
from pathlib import Path
import bpy,sys,math,bmesh,json,hashlib
import numpy as np
from mathutils import Vector as V
D=Path(__file__).resolve().parent;root=D.parent;S=bpy.context.scene
sys.dont_write_bytecode=True;sys.path[:0]=[str(D),str(root/'Source')]
import layout,shading,bakes
assert Path(bpy.data.filepath)==root/'Forest_Mobile.blend'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==json.loads((root/'Checks/Mobile.json').read_text())['sha256']
bpy.context.preferences.filepaths.save_version=0
S.render.fps=30;S.render.fps_base=1;S.frame_start=1;S.frame_end=720;S.frame_set(1)
S.cycles.transparent_max_bounces=6
Z=V((0,0,1))
def group(n):
 c=bpy.data.collections.new(n);S.collection.children.link(c);return c
W=group('06 | Water study');G=group('06 | Optional moving glints')
def assign(o,key):
 o.data.materials.clear();o.data.materials.append(M[key]);o['water']=key;o['zone']='06'
 for f in o.data.polygons:f.material_index=0
def move(o,c):
 for cc in list(o.users_collection):cc.objects.unlink(o)
 c.objects.link(o)
def drop(o):bpy.data.objects.remove(o,do_unlink=True)
def remove_faces(o,ids):
 bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table()
 bmesh.ops.delete(bm,geom=[bm.faces[i] for i in ids],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
def local(o,j):return o.matrix_world@o.data.vertices[j].co
def points(o,f):return [local(o,i) for i in f.vertices]
def tri(o):return len(o.data.loop_triangles)
def stats():
 v=[o for o in S.objects if o.type=='MESH' and not o.hide_render];ms={o.data for o in v}
 return dict(triangles=sum(tri(o) for o in v),unique=sum(len(m.loop_triangles) for m in ms),materials=len({t for m in ms for t in m.materials}),objects=len(v))
before=stats();M=shading.setup()
spa,hb,he=layout.hq();lodge=S.objects['ARC_06_Lodge'];bowl=S.objects['ENV_06_carved_pool_bowl'];edge=S.objects['ENV_06_negative_edge']
matched=layout.classify(lodge,spa);assert len(matched)==1442
remove_faces(lodge,matched);assert tri(lodge)==12257-1442
move(spa,W);spa['zone']='06';spa['surface']='Lodge'
drop(S.objects['FX_06_submerged_lights'])
def part(prefix,key,faces):
 xyz=[];ff=[];uv=[];clr=[]
 for ps,us,cs in faces:
    ff.append(list(range(len(xyz),len(xyz)+len(ps))));xyz.extend(ps);uv.extend(us);clr.extend(cs)
 mesh=bpy.data.meshes.new(prefix);mesh.from_pydata(xyz,[],ff);mesh.update()
 assert not mesh.validate()
 o=bpy.data.objects.new(prefix,mesh);W.objects.link(o);assign(o,key)
 mesh.uv_layers.new(name='WaterUV').data.foreach_set('uv',np.array(uv,'f').ravel())
 mesh.color_attributes.new(name='WaterBake',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',np.clip(np.array(clr,'f'),0,1).ravel())
 return o
def record(ps,cs=None,us=None):
 return (ps,us if us is not None else [(p.x*.38,p.y*.38) for p in ps],cs if cs is not None else [(1,1,1,1)]*len(ps))
def loop(a,b):return [[a[i],a[(i+1)%len(a)],b[(i+1)%len(a)],b[i]] for i in range(len(a))]
def skin(n,spa):
 o=S.objects[n];move(o,W);assign(o,'Surface');o['surface']='Surface'
 layer=o.data.uv_layers.active
 for j,lp in enumerate(o.data.loops):
    p=local(o,lp.vertex_index);layer.data[j].uv=(p.x/3.6,p.y/3.6)
 gl=o.copy();gl.data=o.data.copy();G.objects.link(gl);gl.name='FX_06_Glimmer_'+('Spa' if spa else 'Rill');assign(gl,'Glimmer')
 gl.location.z+=.002;gl.hide_render=True;gl.hide_set(True)
 return o
s1=skin('ENV_06_rainwater_skin',False);s2=skin('ENV_06_spa_water',True)
# Draw the pool interior from the exact original topology. The retained outside faces keep their shared UVs.
assert len(bowl.data.polygons)==len(hb.data.polygons)
for o,h in [(bowl,hb),(edge,he)]:
 for a,b in zip(o.data.polygons,h.data.polygons):
    assert ((o.matrix_world@a.center)-(h.matrix_world@b.center)).length<.0001
ports=[];housings=[];logs=[]
def resurface(o,h,top,which,selections):
 faces=[];erase=[];lamps=[];bath=which=='Spa';r=.058 if bath else .075;depth=.014
 def add(ps):faces.append(ps)
 counter=0
 for f in h.data.polygons:
    role=h.data.materials[f.material_index].name
    if role=='MAT_Amber' and bath:erase.append(f.index);continue
    if role!='MAT_Turquoise':continue
    erase.append(f.index)
    ps=points(h,f)
    if len(ps)>30 and f.center.z+o.location.z<(3.54 if bath else 2.0) and f.normal.z>.9:
        # Concentric strips keep the true curved outline and support a smooth depth ramp.
        c=sum(ps,V())/len(ps)
        assert min((a-c).cross(b-c).z for a,b in zip(ps,ps[1:]+ps[:1]))>0
        for j in range(1,(nr:=5 if bath else 11)+1):
            ring=[c.lerp(p,j/nr) for p in ps]
            if j==1:
                for a,b in zip(ring,ring[1:]+ring[:1]):add([c,a,b])
            else:faces.extend(loop(prev,ring))
            prev=ring
        continue
    if len(ps)==4 and min(v.z for v in ps)<top-(.65 if bath else 1.4) and max(v.z for v in ps)>top-.02:
        # The inner wall runs from the waterline downwards. Preserve its shallow taper.
        a,b,c,d=ps;norm=(b-a).cross(d-a).normalized()
        assert abs(norm.z)<.1
        s=counter;counter+=1
        if s in selections:
            v=(top-(.215 if bath else .324)-a.z)/(d.z-a.z)
            center=a.lerp(d,v).lerp(b.lerp(c,v),.5)
            x=(b-a).normalized();y=norm.cross(x)
            assert (b-a).length>r*2.1 and y.z<-.98
            ring=lambda radius,offset:[center+norm*offset+radius*(math.cos(t)*x+math.sin(t)*y) for t in [(-3+i)*math.pi/4 for i in range(8)]]
            outer=ring(r,0);inner=ring(r*.75,.001);rear=ring(r*.73,-depth)
            border=[a,(a+b)*.5,b,(b+c)*.5,c,(c+d)*.5,d,(d+a)*.5]
            faces.extend(loop(border,outer))
            for pp in loop(outer,inner)+loop(inner,rear):housings.append(record(pp,[(.14,.24,.24,1)]*4))
            ports.append(record(rear));lamps.append(center)
            logs.append(dict(room=which,wall=s,center=list(center),inward=list(norm),diameter_m=2*r,recess_m=depth))
        else:
            K=4 if bath else 6
            for j in range(K):
                t=j/K;u=(j+1)/K;add([a.lerp(d,t),b.lerp(c,t),b.lerp(c,u),a.lerp(d,u)])
    else:add(ps)
 assert len(lamps)==len(selections),(counter,len(lamps),which)
 remove_faces(o,erase)
 # Falloff on the tiled floor, step treads and wall uses actual light positions.
 def bake(p):
    z=max(top-p.z,0);d2=min((p-a).length_squared for a in lamps)
    near=math.exp(-d2*(2.35 if bath else 1.25))
    foot=math.exp(-min((p.xy-a.xy).length_squared for a in lamps)*.65)
    q=math.exp(-z*.82);w=.20+.50*q
    k=.99+.034*math.sin(p.x*4+p.y*2)
    return (.014+.093*q+.22*near,(w+.56*near+.12*foot)*k,(.343+.32*q+.46*near+.19*foot)*k,1.)
 result=[]
 for ps in faces:
    # Oblique projection carries the animated pattern down both vertical walls.
    us=[((p.x+.59*p.z)*.415,(p.y+.81*p.z)*.415) for p in ps]
    result.append(record(ps,[bake(p) for p in ps],us))
 return part('ENV_06_'+which+'_Lining','Interior',result)
pool=resurface(bowl,hb,3.443,'Rill',[4,11,18,25,30,44,50,56,61])
tub=resurface(spa,spa,4.19,'Spa',[2,9,16,23,30,37])
# Reuse the packed timber and basalt tiles for the retained high-detail tub.
bakes.pal=json.loads((root/'Checks/Bake.json').read_text())['palette']
bakes.mapmesh(spa.data,'Lodge',False);spa.data.materials.clear();spa.data.materials.append(bpy.data.materials['MAT_Mobile_Lodge'])
for f in spa.data.polygons:f.material_index=0
part('FX_06_Recessed_lenses','Ports',ports)
bez=part('ARC_06_Bezels','Interior',housings)
# A shared static metal finish for all recessed surrounds.
bez.data.materials.clear();bez.data.materials.append(bpy.data.materials['MAT_Mobile_Lodge'])
for item in bez.data.uv_layers.active.data:item.uv=(895/1024,793/1024)
bez.data.color_attributes.active_color.name='BakedAO';bez['water']='Bezels'
# Use V up on the waterfall and the infinity lip. Spillway UVs continue around its bend.
sheets=[];take=[]
for f in he.data.polygons:
 if he.data.materials[f.material_index].name!='MAT_Water':continue
 take.append(f.index);ps=points(he,f)
 shades=[(.17+.30*max(0,1-(3.443-v.z)*4),.79,.92,1) for v in ps]
 sheets.append(record(ps,shades,[(p.x*.71,(p.z-3.443)*.78) for p in ps]))
remove_faces(edge,take);part('ENV_06_Infinity_flow','Runoff',sheets)
land=S.objects['ENV_Land_Cliff'];m=land.data;uv=m.uv_layers.active;take=[];sheets=[]
for f in m.polygons:
 u,v=[round(x*1024) for x in uv.data[f.loop_start].uv]
 if (u,v) not in [(793,895),(895,844)]:continue
 ps=points(land,f);take.append(f.index)
 col=(.48,.85,.95,1) if u==793 else (.083,.52,.61,1)
 sheets.append(record(ps,[col]*len(ps),[(p.x*.45,p.z*.14+.04*p.y) for p in ps]))
assert len(sheets)==2356
remove_faces(land,take);part('ENV_06_Ribbons','Falls',sheets)
drop(hb);drop(he)
S.camera=S.objects['03'];S.frame_set(1)
S['Status']='Quest 3 water material experiment. Resource and device tests outstanding.'
S['Review']='Day preset, 24 seconds at 30 fps. Use Water/view.py for Night. Optional sheen hidden.'
bpy.data.orphans_purge(do_recursive=True);bpy.context.view_layer.update()
rs=dict(baseline=before,active=stats(),lights=logs,parts={o.name:tri(o) for o in S.objects if o.get('water') or o==spa})
(D/'Checks/Basin.json').write_text(json.dumps(rs,indent=1))
print(rs['active'],rs['parts'],flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Water_Q3.blend'),compress=True,relative_remap=False)
