"""Generate the editable review model with Blender 5.3. Run with --factory-startup."""
import bpy,sys,os,random,hashlib,collections
from pathlib import Path
from mathutils import Vector,Matrix
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from layout import *
root=here.parent; work=root.parent/'work'; work.mkdir(exist_ok=True)
repo=Path(sys.argv[sys.argv.index('--')+1])
kit=repo/'Blender Project/Models/Bamboo_Construction_Kit_v1'
for folder,idx in [(kit,'checksums.json'),(repo,'Documentation/Optimization/policy_checksums.json')]:
 checks=json.loads((folder/idx).read_text())
 for name,item in checks.get('files',checks).items():
  assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==item['sha256']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
S=bpy.context.scene;S.name='The Canopy Crown | III'
S.unit_settings.system='METRIC';S.unit_settings.scale_length=1;S.unit_settings.length_unit='METERS'
S['Design stage']='Blockout for owner and independent review';S['Elevation zero']='Hub rim, 30 m above valley';S['North']='+Y'
random.seed(43);rand=random.uniform
def group(name,parent=None):
 c=bpy.data.collections.new(name);(parent or S.collection).children.link(c);return c
arc=group('01   ARCHITECTURE   /   SS 01–14')
zones={i:group('SS-%02d   %s'%(i,o['title']),arc) for i,o in D.items()}
net=group('02   CIRCULATION');rgs=[group(s,net) for s in ['A   Outer loop','B   Hub spokes','C   Forest branches']]
sub=group('03   ROOTS & STRUCTURE');forest=group('04   RAINFOREST');land=group('05   VALLEY & WATER')
mov=group('06   MOVING ASSEMBLIES');col=group('07   COLLISION PROXIES   /   hidden');guide=group('08   CLEARANCES & ANCHORS   /   hidden')
camg=group('09   REVIEW CAMERAS')
pal={'Culm':'C59454','Iroko':'795033','Fiber':'B8A07C','Moss':'496B38','Basalt':'45494B','Amber':'FFB65C','Cyan':'27E8ED','Orchid':'F45BD8','Iris':'9654F4','Mint':'20E5AE','Night':'071B2B','Lagoon':'269B9F','Teak':'AE7345','Bark':'462F26','Ivory':'FFE1AC','Fern':'287254','Jade':'73A741','Rain':'123F38','Clay':'A64427','Sky':'A8CAFF','Falls':'97E3DF','Mist':'446967','Ridge':'416476'}
def rgb(h):
 return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
mats={}
for k,h in pal.items():
 mat=bpy.data.materials.new('MAT_'+k);mats[k]=mat;mat.diffuse_color=rgb(h);mat.use_nodes=True
 bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=rgb(h);bs.inputs['Roughness'].default_value=.76 if k!='Lagoon' else .24
 bs.inputs['Emission Color'].default_value=rgb(h)
 bs.inputs['Emission Strength'].default_value={'Amber':2.8,'Falls':.25,'Orchid':.28,'Mint':.22,'Cyan':.24,'Iris':.28}.get(k,0)
# Bring in the verified low LOD shapes locally. No external texture dependencies.
with bpy.data.libraries.load(str(kit/'Bamboo_Construction_Kit.blend'),link=False) as (src,dst):
 dst.objects=[n for n in src.objects if n in ['ARC_Bamboo_Column_LOD2','ARC_Bamboo_Curved_LOD2','ARC_Bamboo_Straight_LOD2','ARC_Bamboo_Railing_LOD2']]
templates={}
for ob in dst.objects:
 templates[ob.name.split('_')[2]]=([tuple(v.co) for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons])
 bpy.data.objects.remove(ob,do_unlink=True)
assert len(templates)==4
Z=V(0,0,1);X=V(1,0,0);Y=V(0,1,0)
def p3(p,z):return V(p[0],p[1],z)
def rel(a,b,t):return a+(b-a)*t
def transform(o,x=0,y=0,z=0):return p3(o['C']+x*o['v']+y*o['u'],o['z']+z)
def objmesh(name,vs,fs,ms,collection,origin,cat='architecture'):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata((np.array(vs)-origin).tolist(),[],fs);mesh.update()
 keys=list(dict.fromkeys(ms))
 for k in keys:mesh.materials.append(mats[k])
 mesh.polygons.foreach_set('material_index',np.array([keys.index(k) for k in ms],dtype=np.int32))
 # Meter-scaled box UVs. Only a first material channel, no lightmap claims.
 uv=mesh.uv_layers.new(name='Metric UV')
 points=np.array(vs);ind=np.empty(len(mesh.loops),np.int32);mesh.loops.foreach_get('vertex_index',ind)
 N=np.empty(len(fs)*3,np.float32);mesh.polygons.foreach_get('normal',N)
 axes=np.repeat(np.argmax(abs(N.reshape(-1,3)),axis=1),[len(f) for f in fs])
 uv.data.foreach_set('uv',np.stack((points[ind,(axes+1)%3],points[ind,(axes+2)%3]),axis=1).astype('f').ravel()/3)
 ob=bpy.data.objects.new(name,mesh);collection.objects.link(ob);ob.location=origin;ob['budget']=cat
 if collection==col:ob.display_type='WIRE';ob.hide_render=True
 return ob
class G:
 def __init__(self):self.v=[];self.f=[];self.m=[]
 def face(self,p,k):
  a=len(self.v);self.v.extend(p);self.f.append(tuple(range(a,len(self.v))));self.m.append(k)
 def geo(self,p,faces,k):
  a=len(self.v);self.v.extend(p);self.f.extend([tuple(j+a for j in f) for f in faces]);self.m.extend([k]*len(faces))
 def skin(self,A,B,k,loop=False,flip=False):
  for i in range(len(A) if loop else len(A)-1):
   j=(i+1)%len(A);f=[A[i],A[j],B[j],B[i]];self.face(f[::-1] if flip else f,k)
 def slab(self,p,d,k='Teak',side='Iroko'):
  p=np.array(p);b=p-Z*d;self.face(p,k);self.face(b[::-1],side);self.skin(b,p,side,True)
 def box(self,c,s,k='Teak',t=0):
  x=p3(pol(t),0)*s[0]/2;y=p3(turn(pol(t)),0)*s[1]/2
  self.slab([np.array(c)+j+Z*s[2]/2 for j in (-x-y,x-y,x+y,-x+y)],s[2],k,k)
 def tube(self,a,b,r,k='Culm',n=6,r2=None,caps=True):
  a=np.array(a);b=np.array(b);v=unit(b-a)
  x=unit(np.cross(v,Z if abs(v[2])<.93 else Y));y=np.cross(v,x)
  R=[x*cos(i*2*pi/n)+y*sin(i*2*pi/n) for i in range(n)]
  A=[a+r*f for f in R];B=[b+(r if r2==None else r2)*f for f in R]
  self.geo(A+B,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+([tuple(reversed(range(n))),tuple(range(n,n*2))] if caps else []),k)
 def path(self,ps,r,k='Culm',n=5,closed=False):
  for a,b in zip(ps, list(ps[1:])+([ps[0]] if closed else [])):
   if norm(b-a)>.001:self.tube(a,b,r,k,n,caps=False)
 def kit(self,a,b,kind='Column',k='Culm',factor=1):
  data,faces=templates[kind];d=b-a;rot=np.array(Vector(d).to_track_quat('Z','Y').to_matrix())
  self.geo(a+(np.array(data)*[factor,factor,norm(d)/(1.4 if kind=='Railing' else 3)])@rot.T,faces,k)
 def oval(self,c,w,d,h,k='Culm',n=16):
  self.slab([np.array(c)+V(w*cos(t)/2,d*sin(t)/2,h/2) for t in np.arange(n)*2*pi/n],h,k,k)
 def rock(self,c,size,k='Basalt',n=7):
  rows=[]
  for j,(z,w) in enumerate([(-.5,.54),(-.12,1),(.24,.85),(.5,.38)]):
   rows.append([np.array(c)+V(w*cos(t),w*sin(t),2*z)*np.array(size)*.5*rand(.86,1.12) for t in (np.arange(n)+j*.31)*2*pi/n])
  self.face(rows[0][::-1],k);self.face(rows[-1],k)
  for a,b in zip(rows,rows[1:]):self.skin(a,b,k,True)
 def done(self,name,c,origin=None,cat='architecture',room=None):
  if not self.v:return
  pts=np.array(self.v)
  if room!=None:
   pts=pts@np.array([p3(room['v'],0),p3(room['u'],0),Z])+transform(room)
   origin=transform(room,*origin) if origin is not None else transform(room)
  if origin is None:origin=np.mean(pts,axis=0)
  ob=objmesh(name,pts,self.f,self.m,c,origin,cat)
  if room is not None:ob['area']=room['id']
  return ob
def proxy(g,name,origin,room=None):return g.done('COL_'+name,col,origin,'proxy',room)
marks=[]
def mark(name,pos,sz=(.22,.22,.22),yaw=0,parent=None,typ='CUBE'):
 o=bpy.data.objects.new('INT_'+name,None);guide.objects.link(o);o.empty_display_type=typ;o.empty_display_size=1
 o.location=pos;o.scale=np.array(sz)*.5;o.rotation_euler.z=yaw
 if parent:o.parent=parent;o.location=np.array(pos)-np.array(parent.location)
 marks.append(dict(label=name,center=list(pos),size=list(sz),yaw=yaw));return o
def rails(g,b,ps,interval=2.72,lit=True,mid=True,slim=False):
 # Open timber parapet with a separately editable collision curtain.
 ps=np.array(ps);g.path(ps+Z*(1.07 if slim else 1.053),.03 if slim else .047,'Culm',4)
 if mid:g.skin(ps+Z*.434,ps+Z*.469,'Iroko')
 b.skin(ps,ps+Z*1.10,'Fiber')
 L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ps,axis=0),axis=1))]
 for j,d in enumerate(np.linspace(0,L[-1],m.ceil(L[-1]/interval)+1)):
  if L[-1]<.32 and j:continue
  a=V(*[np.interp(d,L,x) for x in ps.T]);g.tube(a-Z*.1,a+Z*1.08,.067,'Iroko',4,caps=False)
  if lit and j%3==0:g.tube(a+Z*.86,a+Z*1.01,.081,'Amber',4,caps=False)
def tripod(g,pt,spread=2,base=-30):
 p=np.array(pt);foot=V(p[0],p[1],base)
 g.tube(foot,p-Z*.26,spread*.42,'Bark',6,spread*.22,False)
 for t in np.arange(3)*2*pi/3+.44:
  u=p3(pol(t),0);g.tube(foot+u*spread*1.5,rel(foot,p,.44),.25*spread,'Iroko',4,.16*spread,False)
  g.tube(p-Z*min(6,(p[2]-base)*.6),p+u*spread-Z*.3,spread*.12,'Iroko',4,.08*spread,False)
openings=collections.defaultdict(list);floors={};bridges={};frames={}
for idx,r in enumerate(routes):
 key=r['key'];P,H,z=r['P'],r['H'],r['z'];w=r['w'];c=group(key+('   flights' if r['steps'] else '   ramp'),rgs[0 if idx<9 else 1 if idx<18 else 2])
 for k,t in [('i',0),('j',-1)]:openings[r[k]].append((angle(P[t]-D[r[k]]['p']),norm(H[t])))
 g=G();b=G();f=G();a=G();br=G();org=p3(P[0],z[0])
 if r['steps']:
  u=unit(P[1]-P[0]);n=H[0];path=[];prev=0;F=r['flight']
  for x,y,h in F['spans']:
   l=org+p3(u*x,h);q=org+p3(u*y,h);v=p3(n,0)
   g.slab([l-v,q-v,q+v,l+v],.24,'Teak','Iroko')
   b.face([l-v,q-v,q+v,l+v],'Teak')
   if h>prev:
    b.face([l-v-Z*(h-prev),l+v-Z*(h-prev),l+v,l-v],'Teak')
    g.face([l-v,l+v,l+v-Z*.045,l-v-Z*.045],'Ivory')
   if y-x>1:path.extend([l,q])
   else:path.append(l)
   prev=h
  path=np.array(path)
  for sign in (-1,1):
   pp=path+sign*v*.953
   # Only changes in pitch require a new rail segment.
   ss=[pp[0]]+[u for t,u,d in zip(pp,pp[1:],pp[2:]) if norm(unit(u-t)-unit(d-u))>.002]+[pp[-1]]
   ss=[t for j,t in enumerate(ss) if not j or norm(t[:2]-ss[j-1][:2])>.0001]
   rails(a,br,ss)
   a.path(np.array(ss)-Z*.24,.15,'Bark',5)
 else:
  left=[p3(p+t,h) for p,t,h in zip(P,H,z)];right=[p3(p-t,h) for p,t,h in zip(P,H,z)]
  for j in range(len(P)-1):
   q=[right[j],right[j+1],left[j+1],left[j]]
   g.face(q,'Fiber' if abs(z[j]-z[j+1])<.00001 else 'Teak' if idx<9 else 'Iroko');g.face((np.array(q)-Z*.22)[::-1],'Bark');b.face(q,'Teak')
  for side in [-1,1]:
   strip=np.array([p3(p+side*t,h) for p,t,h in zip(P,H,z)])
   g.skin(strip-Z*.22,strip,'Iroko',flip=side==1)
   line=[p3(p+side*t*(1-.05/(w/2+.1)),h) for p,t,h in zip(P,H,z)]
   rails(a,br,line,interval=2.51 if key=='01-07' else 2.72)
   g.skin(strip-Z*.16+np.array([p3(t,0)*side*.002 for t in H]),strip-Z*.085+np.array([p3(t,0)*side*.002 for t in H]),'Culm')
 for j in ([0,-1] if not r['steps'] else []):
  x=p3(P[j]-H[j],z[j]);y=p3(P[j]+H[j],z[j]);g.face([x,y,y-Z*.22,x-Z*.22],'Iroko')
 ob=g.done('ARC_Walk_'+key,c,org);ob['clear width m']=w;ob['route']=key
 a.done('ARC_Rails_'+key,c,org)
 proxy(b,'Walk_'+key,org);proxy(br,'Guard_'+key,org)
 bridges[key]=ob.name
 # Tree core and spokes support every winding flight without intruding on its lower pass.
 if r['spiral']:
  x,y,radius,sg,n=r['spiral'];p=V(x,y,max(z)-.1)
  tripod(f,p,2.15)
  for j,v in enumerate(P):
   if j%5==2 and abs(norm(v-V(x,y))-radius)<.05:
    u=unit(v-V(x,y));pt=p3(v-u*(w*.5+.14),z[j]-.15)
    f.tube(V(x,y,z[j]-2.6),pt,.20,'Iroko',6,.12)
    f.tube(V(x,y,z[j]-.3),pt,.12,'Bark',5)
 else:
  length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
  for d in np.linspace(0,length[-1],m.ceil(length[-1]/14)+1)[1:-1]:
   pt=V(*(np.interp(d,length,v) for v in (*P.T,z)))
   if r["steps"]:pt[2]=min(top for l,h,top in F["spans"] if l-1.05<=d<=h+1.05)
   tripod(f,pt,.88)
 f.done('ARC_Bents_'+key,sub,org)
# Thresholds are trimmed to chords at both ends. No walks terminate under a room.
portals=[];outline={};perimeters={}
for code,o in rooms.items():
 i=o['id'];u=o['u'];v=o['v'];z=o['z'];w=o['w'];d=o['d']
 if i in (10,12,13):continue
 h=.85 if i in (2,14) else 1.30;opening=(angle(u),h);openings[i].append(opening)
 A=p3(o['p']+u*sqrt(o['r']**2-h**2),z);B=transform(o,0,-d/2)
 portals.append(dict(code=code,A=A,B=B,h=h))
 g=G();b=G();q=G();off=p3(v*h,0)
 g.slab([A-off,A+off,B+off,B-off],.28);b.face([A-off,A+off,B+off,B-off],'Teak')
 for sign in (-1,1):rails(g,q,[A+sign*off*.95,B+sign*off*.95],lit=False)
 g.done('ARC_Sill_'+code,zones[i],A);proxy(b,'Sill_'+code,A);proxy(q,'Edge_'+code,A)
 # Rounded floorplate with a straight, fully supported sill
 g=G();b=G();j=G();e=G()
 corner={2:3,3:5.7,4:3.4,5:4.65,6:1.45,7:3.45,8:5.8,9:3.85,11:3.8,14:3.25}[i]
 path=[V(h,-d/2,0)]
 for k,(sx,sy) in enumerate(((1,-1),(1,1),(-1,1),(-1,-1))):
  for t in np.linspace((k-1)*pi/2,k*pi/2,7):
   path.append(V(sx*(w/2-corner)+corner*cos(t),sy*(d/2-corner)+corner*sin(t),0))
 path.append(V(-h,-d/2,0))
 if path[1][0]<h:
  path=path[1:-1];path[0]=V(h,-d/2,0);path[-1]=V(-h,-d/2,0)
 path=np.array(path)
 if i in (5,9):
  for t in path:
   if t[1]>0:t[0]*=1-.45*(t[1]/(d/2))**2
 if i==6:
  # Through-open basins. Split the surrounding deck into side strips and five infill slabs.
  def patch(p):
   pt=[V(x,y,0) for x,y in p];g.slab(pt,.35);b.face(pt,'Teak')
  def panel(l,r,s,t):patch([(l,s),(r,s),(r,t),(l,t)])
  patch([(-8,-7),(-8,7)]+[tuple(p[:2]) for p in path if p[0]<-8])
  patch([(8,7),(8,-7)]+[tuple(p[:2]) for p in path if p[0]>8])
  panel(-8,8,-7,-1);panel(-8,8,5.9,7);panel(-8,-7,-1,5.9);panel(-3,-1,-1,5.9);panel(7.8,8,-1,5.9)
  panel(-7,-3,-1,.2);panel(-7,-3,4.2,5.9)
  for n,l,r,s,t,depth in [('Infinity',-1,7.8,-1,5.9,1.35),('Spa',-7,-3,.2,4.2,.8)]:
   water=G();basin=G();coll=G();surf=[V(x,y,-.1) for x,y in [(l,s),(r,s),(r,t),(l,t)]]
   water.slab(surf,.035,'Lagoon','Lagoon');basin.slab(np.array(surf)-Z*(depth-.1),.15,'Basalt','Basalt')
   basin.skin(np.array(surf)-Z*(depth-.1),np.array(surf)+Z*.1,'Falls',True,True)
   coll.box(((l+r)/2,(t+s)/2,-depth/2),(r-l,t-s,depth),'Lagoon')
   for ob,nm in [(water,'ENV_Water_'),(basin,'ENV_Basin_')]:ob.done(nm+n,zones[i],((l+r)/2,(t+s)/2,0),'terrain',o)
   proxy(coll,n,((l+r)/2,(t+s)/2,0),o)
 else:g.slab(path,.36);b.face(path,'Teak')
 g.path(path-Z*.21,.10,'Culm',4,True)
 rails(j,e,path*.995,lit=i!=9)
 g.done('ARC_Platform_'+code,zones[i],room=o);j.done('ARC_Parapet_'+code,zones[i],room=o)
 proxy(b,'Platform_'+code,(0,0,0),o);proxy(e,'Parapet_'+code,(0,0,0),o)
 outline[code]=[transform(o,*p) for p in path]
 f=G();tripod(f,transform(o),min(d,w)*.37)
 for t in np.arange(7)*2*pi/7:
  f.tube(transform(o,0,0,-7.2),transform(o,w*.41*cos(t),d*.41*sin(t),-.34),.33,'Iroko',7,.15)
 f.done('ARC_Banyan_'+code,sub,transform(o))
# Deck aprons, the three spur terminals and the open central bowl
for i,o in D.items():
 c=zones[i];R=o['r'];org=p3(o['p'],o['z']);g=G();b=G();j=G();e=G();f=G()
 ports=sorted([(t%(2*pi),m.asin(h/R)) for t,h in openings[i]])
 edge=[]
 for (t,da),(tt,db) in zip(ports,ports[1:]+[(ports[0][0]+2*pi,ports[0][1])]):
  assert tt-db>t+da
  pp=[]
  for a in np.linspace(t+da,tt-db,m.ceil((tt-db-t-da)/.19)+1):
   p=pol(a)*R
   if i==12:p[0]+=2*p[0]/R*min(1,max(0,(R-1.1-p[1])/3))
   pp.append(org+p3(p,0))
  edge.extend(pp);rails(j,e,pp,lit=i not in (1,13),mid=i!=13,slim=i==8)
 perimeters[i]=edge
 if i==1:
  # A 260 mm drop with a flush west approach across the inner annulus
  T=sorted(set([round(angle(x-org)%(2*pi),7) for x in edge]+[round(rad(k),7) for k in range(0,360,5)]))
  ring=lambda r,h:np.array([org+p3(pol(t)*r,h) for t in T])
  inner=ring(5.2,0);floor=ring(1.75,-.26)
  outer=[]
  for t in T:
   r=8
   for a,da in ports:
    if cos(t-a)>cos(da):r=min(r,8*cos(da)/cos(t-a))
   outer.append(org+p3(pol(t)*r,0))
  for gg in (g,b):
   gg.skin(outer,inner,'Teak',True);gg.skin(inner,floor,'Iroko',True);gg.face(floor,'Basalt')
  g.skin(np.array(outer)-Z*.46,outer,'Bark',True);g.face((np.array(outer)-Z*.46)[::-1],'Bark')
  seat=G()
  for k,(a1,a2) in enumerate([(19,73),(105,158),(199,251),(290,341)]):
   ts=np.linspace(rad(a1),rad(a2),11)
   def arch(r,h):return np.array([p3(pol(t)*r,h) for t in ts])
   for r0,r1,h1,h2,mat in [(3.6,4.45,-.15,.32,'Iroko'),(3.55,4.48,.32,.41,'Fiber'),(4.40,4.64,-.14,.68,'Iroko')]:
    seat.skin(arch(r1,h2),arch(r0,h2),mat);seat.skin(arch(r1,h1),arch(r1,h2),mat);seat.skin(arch(r0,h1),arch(r0,h2),mat,flip=True)
    for t in (ts[0],ts[-1]):seat.face([p3(pol(t)*r,h) for r,h in [(r0,h1),(r1,h1),(r1,h2),(r0,h2)]],mat)
   for v,t in enumerate(ts[1::3]):mark(f'Fire circle {k+1}.{v+1}',p3(pol(t)*4,.41),yaw=t+pi/2,typ='ARROWS')
  seat.oval((0,0,-.09),2.6,2.6,.34,'Basalt',24)
  for t in np.arange(9)*2*pi/9:
   seat.tube(p3(pol(t)*.75,.07),p3(pol(t+.38)*.17,1.05+.34*cos(3*t)),.19,'Amber',5,.028)
  seat.box((0,-4.78,.44),(3.55,.68,1.02),'Iroko');seat.box((0,-4.78,1),(3.8,.86,.12),'Culm')
  seat.done('FUR_Fire circle and bar',c,V(0,0,0),'furnishings')
  # Strings are anchored between openings and clear the entire walking surface.
  posts=[p3(pol((t+da+tt-db)*.5)*7.85,3.75) for (t,da),(tt,db) in zip(ports,ports[1:]+[(ports[0][0]+2*pi,ports[0][1])])]
  for p,q in zip(posts,posts[1:]+posts[:1]):
   g.kit(p-Z*3.78,p,'Straight')
   line=[rel(p,q,t)-Z*.52*sin(pi*t) for t in np.linspace(0,1,9)]
   g.path(line,.02,'Bark',4)
   for pt in line[1::2]:g.tube(pt-Z*.18,pt,.077,'Amber',6,.038)
 else:g.slab(edge,.32,'Teak');b.face(edge,'Teak')
 g.path(np.array(edge)-Z*.21,.085,'Culm',3,True)
 g.done('ARC_Landing_%02d'%i,c,org)
 j.done('ARC_Rim_%02d'%i,c,org)
 proxy(b,'Landing_%02d'%i,org);proxy(e,'Rim_%02d'%i,org)
 tripod(f,org,R*.52);f.done('ARC_Pier_%02d'%i,sub,org)
# Architectural masses and reservations, in each room's own outward-facing frame
swings=[]
def canopy(g,w,d,mode,cy=0):
 rows=[]
 for t in np.linspace(-1,1,13):
  a=t*pi/2
  if mode=='Shell':
   row=[V(w*.5*sin(a)+.9*v,cy+d*.5*v,.35+5.2*cos(a)**.78+.7*v+1.35*t+.95*v*v) for v in np.linspace(-1,1,9)]
  elif mode=='Wing':
   row=[V(w*.5*t,cy+d*.5*v,3.7+2*t*t+.9*cos(pi*v/2)-.6*v+.6*t*v) for v in np.linspace(-1,1,9)]
  elif mode=='Blade':
   row=[V(w*.5*t*(1-.49*v*v),cy+d*.5*v,3.3+2.4*(1-abs(t))+.6*v+.62*v*v) for v in np.linspace(-1,1,9)]
  else:
   row=[V(w*.5*sin(a)*(1-.36*v*v),cy+d*.5*v,.3+(4.6+v)*cos(a)**.73+.5*v*v) for v in np.linspace(-1,1,9)]
  rows.append(row)
 arr=np.array(rows)
 if mode=='Shell':arr[:,:,2]=np.maximum(arr[:,:,2],.15)
 for idx,(a,b) in enumerate(zip(arr,arr[1:])):g.skin(a,b,'Fiber' if idx%3 else 'Culm',flip=True)
 for arr1 in arr[::4]:g.path(arr1,.105,'Iroko',7)
 for q in arr.transpose(1,0,2)[::2]:g.path(q,.135,'Culm',7)
 for q in (arr[:,0],arr[:,-1]):g.path(q-Z*.1,.056,'Amber',5)
 for a in [arr[0],arr[-1]]:
  for pt in [a[2],a[6]]:
   if pt[2]>.2:g.kit(pt*V(.86,.9,0),pt,'Column')
def seat(g,x,y,t=0,label='Chair',wide=1.1):
 v=p3(turn(pol(t)),0);p=V(x,y,0)
 g.box(p+Z*.23,(wide,.94,.36),'Iroko',t);g.box(p+Z*.44,(wide+.04,.95,.1),'Ivory',t)
 g.box(p-v*.405+Z*.78,(wide,.15,.65),'Fiber',t)
 anchor(label,x,y,.49,t)
def anchor(label,x,y,z,t=0):
 mark(code+' '+label,transform(o,x,y,z),yaw=angle(o['v'])+t,typ='ARROWS')
def reserve(label,x,y,z,s):
 mark(code+' '+label,transform(o,x,y,z),s,angle(o['v']))
def hearth(g,x,y):
 g.box((x,y,1.22),(2,.63,2.44),'Basalt')
 g.box((x,y-.33,.85),(1.46,.06,1.10),'Bark')
 g.box((x,y-.4,.66),(1.28,.15,.42),'Amber')
def petals(g,count,r,kind):
 for j in range(count):
  t=(j+.5)*2*pi/count
  lines=[]
  for a,b,h in [(.31,.1,4.4),(.63,.89,5.1),(.87,1.,4.7),(1,.62,4.5),(1.07,.03,5.8)]:
   line=[p3(pol(t+u*b*pi/count)*a*r,h-.46*u*u) for u in np.linspace(-1,1,5)]
   lines.append(line)
  for a,b in zip(lines,lines[1:]):g.skin(a,b,kind)
  for row in list(np.array(lines).transpose(1,0,2))[::2]:g.path(row,.075,'Culm')
  p=p3(pol(t)*r*.8,0);g.kit(p,lines[2][2],'Curved',factor=1.5)
  g.path([a[2]-Z*.13 for a in lines],.045,'Amber')
def nest(g,r,H,hidden=False):
 # Interlaced ribs around two opposing panoramic cutouts.
 for j in range(16):
  t=j*pi/8
  if abs(cos(t))<.48:continue
  a=[p3(pol(t)*r*s,H*h) for h,s in [(0,.78),(.24,1),(.55,.97),(.85,.72),(1,.3)]]
  g.path(a,.148 if not hidden else .21,'Iroko' if hidden else 'Culm',6)
 for h in np.linspace(.07,.92,12):
  R=r*np.interp(h,[0,.24,.55,.85,1],[.78,1,.97,.72,.3])
  for t in (0,pi):
   span=pi/2 if h*H>3.31 else (1.12 if not hidden else 1.02)
   g.path([p3(pol(v)*(R+.06*sin(8*v)),h*H+.085*sin(6*v+8*h)) for v in np.linspace(t-span,t+span,10)],.065 if not hidden else .155,'Bark' if hidden else 'Iroko',4)
 for q1,q2 in [(.51,.82),(.82,1.0)]:
  def cap(h):
   return [p3(pol(t)*r*np.interp(h,[.51,.82,1],[.99,.78,.29]),h*H) for t in np.arange(24)*pi/12]
  g.skin(cap(q1),cap(q2),'Moss' if hidden else 'Fiber',True)
 g.oval((0,0,H),r*.61,r*.61,.14,'Moss')
def plant(g,p,r,k='Fern',flowers=False):
 p=np.array(p)
 for l in range(7):
  a=l*2.4;u=p3(pol(a),0);v=p3(turn(pol(a)),0);s=r*(.82+.24*sin(l*4))
  mid=p+(u*.42+Z*.62)*s
  tip=p+(u*.93+Z*(.27+.43*cos(l)))*s
  for side in [-1,1]:g.face([p,mid+v*side*s*.23,tip,mid+Z*.11*s],k if side==1 else 'Jade' if k=='Fern' else k)
 if flowers:g.rock(p+Z*r*.85,(.44*r,.44*r,.72*r),random.choice(['Iris','Orchid','Amber']),5)
def swing(x,y,n,chair=True):
 name=code+'-'+str(n);top=3.25;seatH=.48
 for sign in (-1,1):
  a=V(x+sign*1.10,y,top)
  for side in (-1,1):g.kit(V(a[0],y+side*.82,0),a,'Column',factor=.76)
 g.kit(V(x-1.38,y,top),V(x+1.38,y,top),'Column')
 v=G();v.box((x,y,.425),(1.16,.65,.11),'Culm')
 for t in (-.5,.5):v.tube(V(x+t,y,.46),V(x+t,y,top),.034,'Fiber')
 if chair:
  v.oval((x,y,.525),1.15,.82,.09,'Fiber')
  for a in np.linspace(pi,2*pi,10):
   pt=V(x+.55*cos(a),y+.35*sin(a),.43)
   v.path([pt,pt+V(.09*cos(a),.16*sin(a),.58),V(x+.50*cos(a),y-.12,1.74)],.037,'Iroko')
  seatH=.57
 parent=v.done('INT_Swing_'+name,mov,(x,y,top),'interactive',o)
 parent['axis']='Local X';parent['review_limit_deg']=15.;parent['role']='Moving only, rotate around origin'
 # World-aligned mesh origin at the hinge. Set local axes to the frame.
 R=Matrix.Rotation(angle(o['v']),4,'Z');parent.data.transform(R.inverted());parent.rotation_euler.z=angle(o['v'])
 seatpoint=mark(name+' seat',transform(o,x,y,seatH),parent=parent,typ='ARROWS')
 seatpoint.rotation_euler.z=pi if not chair else 0
 p=transform(o,x,y,0);yaw=angle(o['v'])
 reserve('Sweep '+str(n),x,y,1.53,(1.65,3.65,3.02));reserve('Board '+str(n),x,y-2.55,1.25,(1.55,1.36,2.5))
 side=-1 if x<0 else 1
 reserve('Exit '+str(n),x+side*1.65,y-2.55,1.25,(1.45,1.36,2.5))
 cc=G();cc.box((x,y,.425),(1.16,.65,.11),'Teak')
 co=proxy(cc,'Swing_'+name,(x,y,top),o);co.data.transform(R.inverted());co.parent=parent;co.location=(0,0,0)
 swings.append(dict(name=name,pos=p,yaw=yaw,seat=seatH,object=parent.name))
for code,o in rooms.items():
 i=o['id'];c=zones[i];g=G();f=G();a=G();veg=G()
 if i==2:
  canopy(g,18.2,8.3,'Shell',-.47)
  for x in (-4.9,1.6):g.box((x,-2.55,1.45),(1.64,.20,2.9),'Iroko')
  g.box((-2.45,-2.55,1.55),(3.52,.2,3.1),'Iroko')
  for x in [-5.7,-4.7,-3.7,-2.7,-1.7,4.7,5.7]:
   f.box((x,-4.8,1.21),(.93,.75,2.42),'Fiber')
  f.box((-2.7,-.65,.37),(4,3.5,.74),'Iroko');f.box((-2.7,-.67,.78),(3.86,3.39,.22),'Ivory')
  for x in (-3.6,-1.8):f.box((x,-1.8,1),(1.43,.7,.22),'Fiber')
  g.box((2.58,.39,1.58),(.23,5.15,3.16),'Fiber')
  hearth(f,-6.65,1.2);f.oval((5.7,.5,.44),3.5,2.15,.88,'Basalt');f.oval((5.7,.5,.88),3.11,1.73,.07,'Lagoon')
  f.box((6,-2.04,.49),(2.6,.83,.98),'Iroko')
  for x in (-6,0):seat(f,x,4.4,label='Balcony')
  for n,x in enumerate((.15,3.25)):
   v=G();v.box((x-1.38,-2.73,1.36),(1.35,.11,2.72),'Culm')
   v.done('INT_Suite_slider_'+str(n+1),mov,(x-2.055,-2.73,0),'interactive',o)
   reserve('Pocket door '+str(n+1),x,-2.58,1.4,(2.8,.45,2.8))
  reserve('Closet passage',.45,-3.64,1.3,(7.2,1.28,2.6))
  reserve('Private threshold',0,-5.5,1.3,(1.65,1.75,2.6))
 elif i==3:
  nest(g,5.63,8.0)
  for side in (-1,1):
   for y in (-2.6,0,2.6):
    x=side*(4.38-.16*abs(y))
    f.box((x,y,2.19),(.44,2.21,4.38),'Bark')
    for z in np.arange(.49,4.26,.66):f.box((x-side*.24,y,z),(.53,2.28,.10),'Culm')
   for y in (-.45,.45):f.kit(V(side*3.08,y,0),V(side*4,y,4.27),'Straight')
   for t in np.arange(.1,.99,.1):f.tube(V(side*(3.08+t*.92),-.45,t*4.27),V(side*(3.08+t*.92),.45,t*4.27),.04)
  seat(f,-1.75,.5,-.54);seat(f,1.75,.5,.54);hearth(f,-2.2,3.42)
  f.box((1.32,3.5,.51),(2.25,.84,1.02),'Iroko');f.box((1.32,3.64,1.48),(1.12,.12,.68),'Night')
  reserve('Computer desk',1.32,2.66,1.15,(1.7,1.15,2.3))
 elif i==4:
  canopy(g,16.9,9.35,'Wing')
  a.box((0,4.43,2.33),(8.8,.18,4.27),'Night');a.box((0,4.31,2.35),(8.4,.055,3.8),'Sky')
  for j in range(3):
   for k in [-3,-2,-1,1,2,3]:
    x=k*1.55;seat(f,x,.68-j*1.6+.043*x*x,x*.064,'Row %d'%(j+1),1.33)
  for n,(x,title) in enumerate([(-6.4,'Popcorn'),(-5.55,'Soda'),(5.7,'Candy')]):
   f.box((x,-3.15,.47),(.79,.8,.94),'Culm')
   v=G();v.tube(V(x,-3.15,.95),V(x,-3.15,1.31),.14,['Ivory','Lagoon','Clay'][n],8,.2)
   v.done('INT_'+title,mov,(x,-3.15,1.12),'interactive',o)
   reserve(title+' reach',x,-2.3,1,(.8,.8,2))
  reserve('Media plane',0,4.28,2.33,(8.84,.35,4.3))
 elif i==5:
  canopy(g,15,8.6,'Blade',-1.12)
  for x in (-5.5,5.5):
   f.box((x,-1,.56),(1.06,5.2,1.12),'Iroko');f.box((x,-1,1.13),(1.22,5.28,.11),'Fiber')
  f.box((0,-1.62,.54),(5.1,2,1.08),'Iroko');f.box((0,-1.62,1.1),(5.28,2.18,.14),'Basalt')
  reserve('Island reach',0,-3.43,1.26,(5.3,1.34,2.52))
  f.oval((0,2.85,.77),5.3,1.58,.17,'Culm')
  for x in (-1.6,0,1.6):
   f.tube(V(x,2.85,0),V(x,2.85,.71),.135,'Iroko')
   for s in [-1,1]:seat(f,x,2.85+1.26*s,pi if s==1 else 0,'Dining',.9)
 elif i==6:
  f.box((-6,-3.32,.59),(5,.84,1.18),'Iroko');f.box((-6,-3.32,1.2),(5.33,1.05,.11),'Culm')
  for x in (2,4,6):
   f.box((x,-3.6,.27),(1.33,2.96,.54),'Fiber');f.box((x,-4.55,.62),(1.33,.85,.42),'Ivory');anchor('Sunbed',x,-3.6,.54)
  for x,y in [(-8,4),(8.8,4.6),(-8,-5),(8,-5)]:
   g.kit(V(x,y,0),V(x,y,2.14),'Straight');g.tube(V(x,y,2.14),V(x,y,2.51),.18,'Amber',6,.025)
  reserve('Wet entry',.06,-1.98,1.3,(1.6,1.54,2.6))
 elif i==7:
  swing(-2.15,.32,1);swing(2.15,.32,2)
  for x in (-2.5,2.5):
   for s in (-1,1):g.kit(V(x+s*1.96,3.26,0),V(x+s*1.96,3.26,2.1),'Column')
   lines=[]
   for y in np.linspace(-.60,.60,5):
    lines.append([V(x+u*1.96,3.26+y*(1-u*u),.59+1.15*u*u+.3*y*y) for u in np.linspace(-1,1,13)])
   for l in lines:f.path(l,.043,'Fiber')
   for l in np.array(lines).transpose(1,0,2)[1:-1]:f.path(l,.04,'Culm')
   anchor('Suspended net',x,3.26,.64)
 elif i==8:
  petals(g,8,5.45,'Fiber')
  f.oval((0,2.92,.31),3.32,2.52,.62,'Basalt')
  for pos,size,mat in [((0,2.92,1.33),(1.74,1.1,1.82),'Basalt'),((0,2.8,2.59),(1.86,1.41,1.58),'Basalt'),((0,2.21,2.6),(1.56,.34,1.1),'Fiber'),((0,1.95,2.55),(.31,.23,.24),'Night')]:
   f.rock(pos,size,mat,10)
  for s in [-1,1]:
   f.rock((s*.34,2,2.66),(.43,.17,.29),'Bark');f.rock((s*.83,2.52,1.05),(1.1,1.21,.72),'Basalt')
   f.oval((s*3.4,0,.13),1.65,4,.26,'Lagoon' if s==1 else 'Ivory')
   f.tube(V(2.32*s,2.7,0),V(2.32*s,2.7,.67),.34,'Basalt');f.tube(V(2.32*s,2.7,.67),V(2.32*s,2.7,1.36),.26,'Amber',6,.03)
  for x,y in [(-1.58,-1.3),(1.58,-1.3),(0,.04)]:f.oval((x,y,.21),1.16,1.16,.42,'Fiber');anchor('Pouf',x,y,.42)
 elif i==9:
  swing(1.95,.35,1,False)
  f.oval((-2.5,.55,.32),1.2,1.2,.64,'Basalt')
  reserve('Volcano sighting',-2,-1.4,1.3,(2.2,1.7,2.6))
 elif i==10:
  nest(g,2.33,5.35,True)
  for x in (-.87,.87):f.oval((x,0,.23),1.18,1.18,.46,'Fiber');anchor('Nest',x,0,.46)
  f.oval((0,0,3.08),.53,.53,.53,'Amber')
 elif i==11:
  path=[V(1.8*sin(t*2*pi),-5.94+t*10.85,-.014) for t in np.linspace(0,1,23)]
  chain=np.array(path)+Z*.026
  width=np.array([p3(unit(-turn((chain[min(k+1,22)]-chain[max(k-1,0)])[:2])),0)*.825 for k in range(23)])
  g.skin(chain+width,chain-width,'Fiber')
  g.path(chain+width,.017,'Culm',4);g.path(chain-width,.017,'Culm',4)
  for j in range(63):
   x=rand(-5.5,5.5);y=rand(-4.6,4.7)
   if min(norm(p[:2]-V(x,y)) for p in path)>1.85:plant(veg,(x,y,.01),rand(.51,1.42),random.choice(['Cyan','Mint','Fern']),True)
  for x,y,h in [(-4.3,2.6,6.02),(4,-1.6,4.32)]:
   veg.tube(V(x,y,0),V(x,y,h),.19,'Moss',7,.09)
   for k in range(12):
    u=p3(pol(k*pi/6),0);p=V(x,y,h);end=p+2.28*u-Z*.62
    veg.face([p,end,p+p3(pol((k+1)*pi/6),0)*2.28-Z*.62],'Iris')
    veg.tube(end,end-Z*rand(1,2.5),.032,'Cyan',4)
 elif i==12:
  f.oval((1,-1.45,.11),7.55,4.48,.23,'Basalt');f.oval((1,-1.45,.245),7.1,4.16,.05,'Lagoon')
  for x,y in [(5.6,1.5),(6,-1),(4,-3.5),(1,-4.3),(-2.1,-4.1),(-4.6,-2.9)]:
   h=rand(3,8);g.rock((x,y,h*.41),(3,2.9,h),'Basalt')
   plant(veg,(x*.76,y*.86,.26),1.45,'Mint',True)
  for j in range(6):
   x=1+j*.46;p=V(x,-3.15,6.8+.38*sin(j));q=V(x+.17,-2.13,.26)
   g.box(p-Z*3.6-Y*.57,(.75,1.61,7.1),'Basalt');a.tube(p,q,.32,'Falls',6,.25)
  reserve('Lagoon edge',-.55,1.78,1.25,(3.7,1.5,2.5))
 elif i==13:
  for x in (-2.6,-.9,.9,2.6):
   f.box((x,.65,.29),(1.3,2.78,.58),'Fiber')
   f.box((x,1.54,.71),(1.3,.89,.43),'Ivory');anchor('Sky recliner',x,.2,.58,pi)
 elif code=='14a':
  canopy(g,7.4,6.35,'Husk')
  f.box((-.78,.3,.34),(2.85,2.64,.68),'Fiber');f.box((-.78,-.6,.8),(2.4,.62,.25),'Ivory');seat(f,1.68,1.6)
 elif code=='14b':
  for t in np.linspace(0,2*pi,11)[:-1]:
   p=p3(pol(t),0);g.kit(p*3.24,p*3.55+Z*3.28,'Straight',factor=1.8)
   q=p3(pol(t+pi/5),0);g.face([p*3.93+Z*3.25,q*3.93+Z*3.25,V(.8,0,5.6)],'Fiber')
   g.tube(p*3.93+Z*3.25,V(.8,0,5.6),.095)
  f.oval((.52,.39,.39),3,3,.78,'Fiber');seat(f,-1.9,1.45)
 if i in (2,3,4,5,8,10,14):
  for x in [-1,1]:
   pt=V(x*o['w']*.24,.34,3 if i!=10 else 2.75)
   g.tube(pt,pt+Z*.43,.145,'Amber',8,.23)
   g.tube(pt+Z*.43,pt+Z*({2:2.19,3:4.35,4:2.22,5:1.71,8:1.59,10:.97,14:1.34}.get(i,1.3)),.025,'Bark',4)
 g.done('ARC_Form_'+code,c,room=o)
 f.done('FUR_Setting_'+code,c,cat='furnishings',room=o)
 a.done(('ENV_Cascade_' if i==12 else 'INT_Screen_')+code,c,cat='terrain' if i==12 else 'interactive',room=o)
 veg.done('VEG_Orchids_'+code,c,cat='vegetation',room=o)
# Valley, river corridor and distant relief. No imported imagery.
g=G();g.box((0,0,-31.36),(250,250,2.72),'Rain')
for n in range(2):
 p=[V(64+9*sin(y*.062)+n*10,y,-29.74) for y in np.linspace(-125,125,54)]
 if n:g.skin(q,p,'Lagoon',flip=True)
 q=p
for x,y in [(66,-49),(75,26),(75,65)]:
 for k in range(6):
  h=rand(12,28);g.rock((x+rand(.2,6),y+rand(-6,6),-30+h*.4),(10,10,h),'Basalt')
 for k in range(5):g.tube(V(x,y+k*.75,-9),V(x-5,y+k*.82,-29.6),.66,'Falls',6,.49)
g.done('ENV_River valley 250m',land,V(0,0,-30),'terrain')
g=G()
for i in range(38):
 t=i*2*pi/38
 if abs(t-pi/2)<.4:continue
 r=rand(134,184);h=rand(37,86)
 g.rock((r*cos(t),r*sin(t),-31+h*.33),(rand(62,121),rand(60,130),h),'Ridge' if i%3 else 'Mist',9)
g.done('ENV_Horizon',land,V(0,0,-30),'terrain')
g=G();ctr=V(-1,203,0);U=np.arange(28)*2*pi/28
for n,(r,h) in enumerate([(114,-31),(83,-1),(48,20),(24,49),(9,72),(7,71),(4,65)]):
 ps=[ctr+p3(pol(t)*r*rand(.9,1.1),h+rand(-1.52,1.52)) for t in U]
 if n:
  for j in range(28):
   k=(j+1)%28;g.face([last[j],last[k],ps[k],ps[j]],('Moss' if j%3 else 'Rain') if n<3 else ('Mist' if n==3 and j%2 else 'Basalt' if n<5 else 'Clay'))
 last=ps
g.face(ps,'Amber');g.done('ENV_Volcano',land,ctr,'terrain')
def tree(kind):
 g=G();r=rand(4.1,5.95);h=[17,26,34,39,43,22][kind]
 g.tube(V(0,0,-1),V(.32,.1,h),r*.145,'Bark',7,r*.074)
 for j in range(4):
  v=p3(pol(j*2.4),0);c=v*r*.68+Z*(h-rand(.8,4.1))
  g.tube(Z*(h-9),c,.31,'Iroko',5,.12)
  g.rock(c,(r*1.58,r*1.64,r*.93),['Fern','Moss','Rain','Fern','Moss','Rain'][kind],6)
 g.rock((0,0,h),(r*1.8,r*1.7,r*1.12),'Jade' if kind%2==0 else 'Fern',7)
 for j in range(4):
  p=p3(pol(j*1.57)*r*.86,h-3.6)
  g.tube(p,p-Z*rand(3.2,7.4),.09,'Mint' if j==1 else 'Moss',4,.015)
 return g.done('VEG_Crown_%d'%kind,forest,V(0,0,0),'vegetation')
trees=[tree(k) for k in range(6)]
def instance(base,pos,t):
 ob=bpy.data.objects.new(base.name,base.data);forest.objects.link(ob);ob.location=pos;ob.rotation_euler.z=t;ob['budget']='vegetation'
for k,t in enumerate(trees):t.location=(95,k*11,-30)
for x in range(-117,120,11):
 for y in range(-117,120,11):
  a=x+rand(-3.8,3.8);b=y+rand(-3.8,3.8)
  if abs(a-69-9*sin(b*.062))<7 or max(abs(a),abs(b))<60 or (b< -58 and abs(a)<55 and random.random()<.50):continue
  k=random.randrange(1,5) if b> -50 else random.choice([0,1,5])
  if a>56 and abs(b)<25:k=5
  if abs(a)<16 and b>50:k=random.choice([0,1,5])
  instance(trees[k],(a,b,-30),rand(0,6.28))
for x in range(-54,55,10):
 for y in range(-54,55,10):
  p=V(x+rand(-3,3),y+rand(-3,3))
  if norm(p-V(27,-38))<18:continue
  instance(trees[random.choice([0,1,5])],p3(p,-30-rand(.25,2.5)),rand(0,6.28))
# Small understorey clusters make the walkways read as suspended in foliage.
for k in range(3):
 g=G()
 for j in range(6):
  t=j*2.4;plant(g,p3(pol(t)*rand(.6,2.2),0),rand(1.2,2.8),'Fern' if j!=1 else ['Cyan','Iris','Mint'][k],j%3==1)
 ob=g.done('VEG_Glow clump '+str(k),forest,V(0,0,0),'vegetation');ob.location=(62+k*4,5,-29.6)
 for idx in range(16):
  pt=V(rand(-54,54),rand(-54,54))
  if norm(pt-V(29,-40))<18:continue
  closest=min([q for q in forest.objects if q.name.startswith('VEG_Crown')],key=lambda q:norm(np.array(q.location)[:2]-pt))
  ht=[17,26,34,39,43,22][int(closest.name[10])]+closest.location.z
  if ht<-1:instance(ob,p3(np.array(closest.location)[:2],ht+1.2),rand(0,6.28))
# A few high canopy landmarks in negative spaces. Keep radial views to the bowl open.
for x,y,h in [(-43,23,31),(-23,6,25),(9,28,33),(31,24,25),(13,3,23),(-33,-8,28),(-4,24,25),(-9,-31,29),(0,52,24),(43,-16,24),(-33,-46,28),(52,18,27)]:
 instance(trees[2],(x,y,h-64),rand(0,6))
# Hanging vine masses hung beneath the outside of most aprons. Separate from the walk zone.
for code,o in rooms.items():
 if o['id'] in (10,12,13):continue
 g=G();path=outline[code]
 for n in (4,7,12,16,22):
  p=path[n]-Z*.22;d=rand(1.55,4.55)
  u=p3(unit((p-transform(o))[:2]),0)
  for j in [-1,0,1]:
   q=p+V(u[1],-u[0],0)*.29*j
   t=q-Z*d*(1-.3*abs(j))
   g.tube(q,t,.063,'Moss',4,.018)
   for v in (.25,.54,.78):
    tip=rel(q,t,v)
    g.face([tip,tip+.46*u-Z*.25,tip-Z*.62,tip-.25*u-Z*.26],'Fern' if j else 'Mint')
   if not j:g.tube(t,t-Z*.28,.11,'Cyan' if n%2 else 'Orchid',5,.02)
 g.done('VEG_Tendrils_'+code,forest,transform(o),'vegetation')
# Low-cost colour sets on repeated rainforest meshes. All geometry stays local.
leafmat=bpy.data.materials.new('MAT_Canopy');leafmat.use_nodes=True;leafmat.diffuse_color=rgb('32734C')
nd=leafmat.node_tree;bs=nd.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.85
color=nd.nodes.new('ShaderNodeVertexColor');color.layer_name='Canopy';color.location=(-380,270)
glow=nd.nodes.new('ShaderNodeVertexColor');glow.layer_name='NightMask';glow.location=(-380,-30)
nd.links.new(color.outputs[0],bs.inputs['Base Color']);nd.links.new(glow.outputs[0],bs.inputs['Emission Color'])
bs.inputs['Emission Strength'].default_value=.17
for mesh in set(obj.data for obj in forest.objects if obj.name.startswith(('VEG_Crown','VEG_Glow'))):
 palette=[x.name[4:] for x in mesh.materials]
 for layer in ('Canopy','NightMask'):
  attr=mesh.color_attributes.new(name=layer,type='BYTE_COLOR',domain='CORNER')
  for f in mesh.polygons:
   c=palette[f.material_index];rgba=rgb(pal[c]) if layer=='Canopy' or c in ('Mint','Orchid','Iris','Amber','Cyan') else (0.,0.,0.,1.)
   for k in f.loop_indices:attr.data[k].color=rgba
 mesh.materials.clear();mesh.materials.append(leafmat)
# Model cameras and one offline daylight rig. Rim views can be inspected from the saved file.
def camera(name,eye,target,lens=44,ortho=0):
 data=bpy.data.cameras.new(name);obj=bpy.data.objects.new(name,data);camg.objects.link(obj);obj.location=eye
 obj.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 data.lens=lens;data.clip_end=1100
 if ortho:data.type='ORTHO';data.ortho_scale=ortho
 return obj
S.camera=camera('Review | Crown',(-51,-151,110),(2,0,-3),42)
camera('Plan',(0,0,200),(0,0,0),ortho=119)
camera('Front',(0,-200,-6),(0,0,-6),ortho=119)
camera('Side',(200,0,-6),(0,0,-6),ortho=119)
camera('Axon',(-91,-151,101),(0,0,-5),ortho=151)
camera('Hub',(-8,-13,7),(1,4,1.4),26)
camera('Valley',(-3,45,14.1),(-1,203,45),32)
camera('Overlook',(5,-38,10.65),(0,4,7.65),26)
camera('Firelight',(-6.55,-5.1,3.45),(1,2.5,1.52),24)
camera('Panorama',(0,-84,32),(0,0,11),23)
camera('Studio',(-82,-116,70),(5,0,-6),32)
camera('Lagoon',(25,-46.5,-10.03),(31,-51,-9.3),22)
camera('Library',(-27,28,10),(-37,44,8.2),28)
camera('Hammocks',(-16,-40.4,6),(-16,-49,5.3),22)
camera('Garden',(37.5,-22.6,4.1),(45,-19,4.35),20)
camera('Crown light',(-40,-83,53),(0,7,1),31)
light=bpy.data.lights.new('Study sun','SUN');sun=bpy.data.objects.new('Study sun',light);camg.objects.link(sun)
sun.rotation_euler=(rad(34),rad(-28),rad(-20));light.energy=3.4;light.angle=.145;light.color=(1,.823,.62)
world=bpy.data.worlds.new('Canopy skylight');S.world=world;world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.52,.74,.98,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=.54
S.render.engine='CYCLES';S.cycles.samples=10;S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.cycles.diffuse_bounces=2
S.render.resolution_x=1920;S.render.resolution_y=1200;S.render.resolution_percentage=100
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.shading.color_type='MATERIAL';v.shading.light='STUDIO';v.shading.show_cavity=True
  v.clip_end=1200;v.region_3d.view_distance=151;v.region_3d.view_rotation=S.camera.rotation_euler.to_quaternion();v.overlay.show_extras=False;v.overlay.show_floor=False;v.overlay.show_axis_x=False;v.overlay.show_axis_y=False
for c in (guide,col):c.hide_render=True
bpy.context.view_layer.update()
for c in (guide,col):bpy.context.view_layer.layer_collection.children[c.name].hide_viewport=True
bpy.data.orphans_purge(do_recursive=True)
for mtr in list(bpy.data.images):
 if mtr.type not in ('RENDER_RESULT','COMPOSITING'):bpy.data.images.remove(mtr)
S.render.filepath='//Views/Study.png'
guidebook=bpy.data.texts.new('START HERE')
guidebook.write("""THE CANOPY CROWN   /   Sloth Sanctuary   /   III
Architectural blockout for review. Metres. North +Y. Rim 0. Valley -30.
01 holds individual areas. Isolate a collection with Shift-H after selecting its objects.
02 holds numbered connections. The four stair spokes are optional shortcuts.
03–05 separate the structure, linked vegetation and terrain.
06 contains moving forms. Rotate a swing around LOCAL X within ±15 degrees for inspection.
Use the eye on 07 for proxy surfaces and on 08 for seat axes and clearance boxes.
09 contains review cameras and an offline sun. Select a camera and use Ctrl Numpad 0.
The preview lighting is conceptual. No player logic, approvals or device tests are implied.
""")
path=root/'Canopy_Crown_III.blend'
data=dict(areas=D,rooms=rooms,routes=routes,portals=portals,perimeters=perimeters,outlines=outline,reservations=marks,swings=swings)
(root/'Checks'/'Setout.json').write_text(json.dumps(data,indent=1,default=serial))
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
print('Saved',len(S.objects),'objects')
stats=collections.Counter()
for obj in S.objects:
 if obj.type=='MESH':stats[obj['budget']]+=len(obj.data.loop_triangles)
print(stats)
