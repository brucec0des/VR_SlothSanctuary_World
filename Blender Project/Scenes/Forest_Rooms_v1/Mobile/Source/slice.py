"""Create an integration-only section. Source and full mobile assembly remain unchanged."""
import sys,bpy,json,hashlib,math,re
from pathlib import Path
import numpy as np
from mathutils import Vector as V,Matrix
from collections import defaultdict
from mathutils.bvhtree import BVHTree
root=Path(bpy.data.filepath).parent;out=root/'Integration';S=bpy.context.scene
sys.dont_write_bytecode=True;sys.path.insert(0,str(root/'Source'))
from meshkit import Part,vec,X,Y,Z
bpy.context.preferences.filepaths.save_version=0
origin=V((-17,-11,3.05))
def write(name,x):(root/'Checks'/(name+'.json')).write_text(json.dumps(x,indent=1))
def grp(n):
 c=bpy.data.collections.new(n);S.collection.children.link(c);return c
C=grp('Test | Collision');H=grp('Test | Markers');D=grp('Test | Turnaround');F=grp('Test | Forest LODs')
def create(n,m,p,c):
 o=bpy.data.objects.new(n,m);c.objects.link(o);o.location=p;return o
def marker(n,p):return create('INT_'+n,None,p,H)
def remove(o):bpy.data.objects.remove(o,do_unlink=True)
def section(p):
 a=math.hypot(p.x,p.y)
 for x,y in [(4,5),(6,10),(10,14),(11,17)]:a=min(a,math.hypot(p.x-x,p.y-y))
 return a
def hide(o):o.hide_render=True;o.hide_set(True);o.display_type='WIRE'
def bake_part(p,n,c,material,ghost=False):
 # Procedural test edge geometry uses the same packed trim sheet as the bridge.
 m=bpy.data.meshes.new(n);m.from_pydata(p.v,[],p.f);m.update()
 m.materials.append(bpy.data.materials['MAT_Mobile_'+material])
 layer=m.uv_layers.new(name='SurfaceUV')
 for f,k in zip(m.polygons,p.k):
    a=max(range(3),key=lambda a:abs(f.normal[a]));offset=vec()
    for j in f.loop_indices:
        pt=m.vertices[m.loops[j].vertex_index].co
        if k=='Amber':u,v=(793/1024,793/1024)
        else:
            x,y=(pt[(a+i)%3]*.53 for i in (1,2))
            u=.02+.45*(1-abs(x%2-1));v=.02+.45*(1-abs(y%2-1))
        layer.data[j].uv=(u,v)
 vc=m.color_attributes.new(name='BakedAO',type='BYTE_COLOR',domain='CORNER')
 vc.data.foreach_set('color',np.ones(len(m.loops)*4,'f'))
 ob=create(n,m,vec(),c)
 if ghost:hide(ob)
 return ob
def box(p,a,b,k='Teak'):
 x,y,z=a;u,v,w=b
 i=p.ring([vec(x,y,z),vec(u,y,z),vec(u,v,z),vec(x,v,z)])
 j=p.ring([vec(x,y,w),vec(u,y,w),vec(u,v,w),vec(x,v,w)])
 p.join(i,j,k);p.face(i[::-1],k);p.face(j,k)
def boundary(p,a,b):
 d=(b-a).cross(Z).normalized()*.045
 x=p.ring([a-d,b-d,b+d,a+d]);y=p.ring([p.v[i]+Z*1.12 for i in x])
 p.face(x,'Teak');p.face(y[::-1],'Teak');p.join(x[::-1],y[::-1],'Teak')
# Existing mesh origins remain meaningful after moving the whole section.
panels=defaultdict(list);stats=[];placement=[]
for o in list(S.objects):
 n=o.name
 if o.type=='CAMERA':
    if n not in ('05','07','10','17'):remove(o)
    else:o.location-=origin
    continue
 if o.type=='LIGHT':continue
 if n.startswith(('COL_Seedwing_Walk','COL_A_','INT_Seedwing_')) or o.get('zone') in ['07','A']:
    if not o.parent:o.location-=origin
    continue
 if o.get('zone') in ('Land','Near','Far') and o.type=='MESH':
    o.location-=origin;p=o.location
    if 'family' in o:
        d=section(p)
        if d<15.8 and -7<p.z<22 and (p-vec(11,17,.45)).length>2.55 and (d<11 or int(o.name[-1])%2==0 if o.name[-1].isdigit() else d<11):
            panels[math.floor((p.x+1)/10),math.floor((p.y+1)/10)].append(o)
            placement.append(dict(prototype=o['family'],lod=o['lod'],p=list(p),rotation_z=o.rotation_euler.z))
        else:remove(o)
    elif n.startswith(('VEG_Ceiba','VEG_Liana')) and (section(p)>11.2 or (p-vec(11,17,.45)).length<2.9):remove(o)
    elif n.startswith('FX_'):remove(o)
    continue
 remove(o)
bpy.context.view_layer.update()
# Build aligned LOD batches. Shared prototypes in the cluster, static cell batches in the integration set.
library=json.loads((root/'Checks/LOD.json').read_text())
def batch(obs,n,mid,level):
 xyz=[];faces=[];uv=[];clr=[]
 for o in obs:
    lod=min(2,o['lod']+level)
    if level and o['lod']==2 and len(obs)>5 and o['family'].split('_')[0] not in ('Crown','TreeFern'):continue
    if level==2 and len(obs)>5 and o['family'].split('_')[0] in ('Bromeliad','Dew','Star','Rainchain'):continue
    if level==2 and len(obs)>5 and int(o.name[-1])%2==0 and o['family'].startswith('Crown'):continue
    if level==2 and len(obs)>5 and o['family'].startswith('Calathea') and o['lod']!=0:continue
    # Prevent a replacement LOD from broadening into the landing or walking band.
    m=bpy.data.meshes[library[o['family']][lod]['mesh']]
    start=len(xyz);xyz.extend([o.matrix_world@v.co-mid for v in m.vertices]);faces.extend([tuple(i+start for i in f.vertices) for f in m.polygons])
    uv.extend([t.uv[:] for t in m.uv_layers.active.data]);clr.extend([t.color[:] for t in m.color_attributes['BakedAO'].data])
 if not faces:return None
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(xyz,[],faces);mesh.update()
 mesh.materials.append(bpy.data.materials['MAT_Mobile_Forest'])
 mesh.uv_layers.new(name='SurfaceUV').data.foreach_set('uv',np.array(uv,'f').ravel())
 mesh.color_attributes.new(name='BakedAO',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',np.array(clr,'f').ravel())
 for f in mesh.polygons:f.use_smooth=True
 return create(n,mesh,mid,F)
for ix,((x,y),members) in enumerate(sorted(panels.items())):
 name='VEG_Grove_%02d'%ix;mid=vec(x*10+4,y*10+4,3)
 layers=[]
 for i in range(3):
    ob=batch(members,name+'_LOD'+str(i),mid,i)
    if ob is None:break
    count=len(ob.data.loop_triangles)
    if layers and count>=layers[-1]['tris']:remove(ob);break
    if i:hide(ob)
    layers.append(dict(name=ob.name,tris=count))
 stats.append(dict(cell=name,origin=list(mid),instances=len(members),levels=layers))
 for o in members:remove(o)
write('SliceVegetation',dict(cells=stats,source_placements=placement))
# Terminal landing and the closed east portal are removable test elements.
deck=Part();deckcol=Part();rails=Part();obstacles=Part()
for j in range(12):
 y=16+.27*j;box(deck,(9.52,y,.33),(12.48,y+.264,.45))
box(deckcol,(9.52,16,.26),(12.48,19.24,.45))
for a,b in [(vec(9.56,16,.45),vec(9.56,19.2,.45)),(vec(9.56,19.2,.45),vec(12.44,19.2,.45)),(vec(12.44,19.2,.45),vec(12.44,16,.45)),(vec(6.93,-1.5),vec(6.93,1.5))]:
 boundary(rails,a,b)
 for z in (.16,.61,1.06):deck.pipe([a+Z*z,b+Z*z],.049,'Teak',6)
 for t in (0,.5,1):
    p=a.lerp(b,t);deck.pipe([p,p+Z*1.12],.071,'Teak',6,True);deck.gem(p+Z*1.22,.097,.129,'Amber',6)
# Orient both one-sided collision walls inward and close the short corner returns.
edge=S.objects['COL_A_Edge'].data
assert len(edge.polygons)==100
for f in list(edge.polygons)[50:]:f.flip()
edge.update()
for sign in [-1,1]:
 boundary(rails,vec(4+sign*1.36,5),vec(4+sign*1.51,5))
 boundary(rails,vec(11+sign*1.36,16,.45),vec(11+sign*1.44,16,.45))
walk=S.objects['COL_Seedwing_Walk']
f=max(walk.data.polygons,key=lambda f:f.center.z if len(f.vertices)>20 else -999)
P=[walk.matrix_world@walk.data.vertices[j].co for j in f.vertices]
for a,b in zip(P,P[1:]+P[:1]):
 if (a-b).length<2.9:boundary(rails,a,b)
for a,b in [((-1.62,-2.04,0),(-.78,-1.26,.55)),((3.81,-4.72,0),(6.11,-1.41,1.31)),((-5.73,-3.94,0),(-4.45,-.44,2.6)),((2.29,-3.65,0),(3.36,-.51,2.55))]:box(obstacles,a,b)
bake_part(deck,'ARC_Test_Return',D,'Bridge')
bake_part(deckcol,'COL_Test_Return',C,'Bridge',True)
bake_part(rails,'COL_Test_Barriers',C,'Bridge',True)
bake_part(obstacles,'COL_Test_Furnishings',C,'Bridge',True)
for letter in 'AB':
 sw=S.objects['INT_Seedwing_Swing_'+letter]
 p=Part();box(p,(-.58,-.35,-3.29),(.58,.45,-3.07))
 chair=bake_part(p,'COL_Test_Cushion_'+letter,C,'Seat',True);chair.parent=sw
 marker('Facing_'+letter,sw.location+vec(0,1.122,.589-3.65))
marker('Test_Spawn',vec(4,3.78,.025));marker('Test_Look',vec(4,4.78,.025));marker('Test_Return',vec(11,17.69,.45))
marker('Datum_Up',vec(0,0,1));marker('Datum_East',vec(1,0,0))
bpy.context.view_layer.update()
for c in list(S.collection.children):
 if not c.all_objects:S.collection.children.unlink(c)
for m in bpy.data.meshes:m.use_fake_user=False
S.name='Seedwing | A | Test section';S.camera=S.objects['05'];S['Status']='Standalone import section only. Separately assign native SDK interaction and physics.'
for im in bpy.data.images:
 if im.packed_file:im.filepath='//../Textures/'+im.name
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Seedwing.blend'),compress=True,relative_remap=False)
print('slice',len(placement),len(stats),len(S.objects),flush=True)
