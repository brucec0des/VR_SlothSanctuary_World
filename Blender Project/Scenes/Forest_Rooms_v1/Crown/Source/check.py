"""Reopen the model in Blender and run geometric screening, independent of the generator."""
import bpy,math,sys,collections,json,csv,hashlib,os
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Matrix
from math import sin,cos,pi,ceil,atan,degrees,radians
scene=bpy.context.scene
file=Path(bpy.data.filepath);root=file.parent;out=root/'Checks'
meta=json.loads((out/'Setout.json').read_text());routes=meta['routes'];A=meta['areas'];rooms=meta['rooms']
repo=Path(sys.argv[sys.argv.index('--')+1])
sys.path.insert(0,str(repo/'Blender Project/Scripts'))
from validate_asset import inspect_asset
for group in bpy.context.view_layer.layer_collection.children:group.hide_viewport=False
bpy.context.view_layer.update()
policy=json.loads((repo/'Blender Project/Optimization/asset_policy.json').read_text())
report=inspect_asset(policy)
def dump(name,d):
 (out/(name+'.json')).write_text(json.dumps(d,indent=1,default=lambda v:v.tolist() if hasattr(v,'tolist') else str(v)))
dump('Asset_inspection',report)
print('Inspection',report['status'],report['errors'][:3],report['warnings'][:3])
def table(name,rows):
 with (out/(name+'.csv')).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
V=lambda *x: np.array(x,float)
Z=V(0,0,1)
def p3(x,z):return V(*x[:2],z)
norm=np.linalg.norm
objects=[x for x in scene.objects if x.type=='MESH']
seen=set();count=collections.defaultdict(collections.Counter);materials=collections.Counter()
visual=[o for o in objects if not o.hide_render];proxy=[o for o in objects if o.hide_render]
geom={};empty=[];bad=[];dg=bpy.context.evaluated_depsgraph_get()
for o in objects:
 mesh=o.evaluated_get(dg).data;mesh.calc_loop_triangles()
 tris=len(mesh.loop_triangles);C=count[o['budget']]
 C['instances']+=1;C['evaluated']+=tris;C['slots']+=len(mesh.materials)
 if not o.hide_render:
  for ma in mesh.materials:materials[ma.name]+=1
 if mesh.name not in seen:
  seen.add(mesh.name);C['meshes']+=1;C['unique']+=tris
  if any(t.area<1e-10 for t in mesh.loop_triangles):bad.append(o.name)
 if not mesh.uv_layers or not mesh.materials:empty.append(o.name)
 xyz=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',xyz)
 pts=xyz.reshape(-1,3).astype(float)@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation)
 t=np.empty(tris*3,np.int32);mesh.loop_triangles.foreach_get('vertices',t)
 geom[o.name]=(pts,t.reshape(-1,3))
assert not empty
print('Zero area',len(bad),bad[:20]);print(count)
def bvh(names):
 xyz=[];tri=[];labels=[];n=0
 for name in names:
  p,f=geom[name];xyz.append(p);tri.append(f+n);labels.extend([name]*len(f));n+=len(p)
 return BVHTree.FromPolygons(np.concatenate(xyz).tolist(),np.concatenate(tri).tolist(),all_triangles=True),labels
world,ids=bvh([o.name for o in visual]);floors,flabel=bvh([o.name for o in proxy if o.name.startswith(('COL_Walk','COL_Landing','COL_Platform','COL_Sill'))])
bounds=np.concatenate([geom[o.name][0] for o in visual if o.name.startswith(('ARC_Walk','ARC_Platform','ARC_Landing','ARC_Sill'))])
print('Setout',bounds.min(0),bounds.max(0))
budget=dict(per_category=count,visual_material_slots=materials,zero_area_sources=bad,walk_extent=[bounds.min(0),bounds.max(0)],linked_libraries=len(bpy.data.libraries),texture_images=report['textures'],source_sha256=report['source_sha256'])
dump('Budget',budget)
def ray(a,b):
 d=b-a;l=norm(d)
 q,n,j,t=world.ray_cast(a,d/l,float(l-.002))
 return (ids[j],t) if j!=None else ('',None)
# A vertical corridor grid. Evaluate the authored walk height on the proxy top and verify visible support too.
issues=collections.Counter();locs={};samples=collections.Counter();headroom={};support=collections.Counter()
def problem(k,pt):
 issues[k]+=1;locs.setdefault(k,np.round(pt,2).tolist())
def probe(label,p,tol=.035):
 samples[label]+=1
 pt,_,idx,d=floors.ray_cast(p+Z*.22,-Z,.46)
 if pt==None or abs(pt.z-p[2])>tol:
  problem(label+' floor gap',p);return
 p=V(p[0],p[1],pt.z)
 a,n,j,t=world.ray_cast(p+Z*.031,-Z,.06)
 if j is None:problem(label+' model gap',p)
 else:support[label]+=1
 a,n,j,t=world.ray_cast(p+Z*.036,Z,7.)
 if j!=None:
  headroom[label]=min(headroom.get(label,8),t+.036)
  if t+.036<2.499:problem(label+' vs '+ids[j],p)
def sample_path(label,A,B,L,R,tol=.035):
 for f in (np.arange(max(1,ceil(norm(A-B)/.135)))+.5)/max(1,ceil(norm(A-B)/.135)):
  for s in [-1,-.67,-.33,0,.33,.67,1]:probe(label,(A+L*s)*(1-f)+(B+R*s)*f,tol)
def tire(k,x,y):
 p=p3(A[str(k)]['p'],A[str(k)]['z']);a=x-p;d=norm(a);u=a/d;off=V(-u[1],u[0],0)*.48
 if k==1:p=p+u*6.57
 elif k in (10,12,13):p=p+u*2.14
 sample_path('Pad %02d'%k,p,x,off,off)
def incline(p,f):
 q=p[f];N=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);return np.degrees(np.arctan2(norm(N[:,:2],axis=1),abs(N[:,2])))
data=[];graph=collections.defaultdict(set);allsteps=[];elev=[]
for num,r in enumerate(routes):
 k=r['key'];P=np.array(r['P']);H=np.array(r['H']);z=r['z'];s=r['steps']
 for j,ix in [(r['i'],0),(r['j'],-1)]:tire(j,p3(P[ix],z[ix]),r['w'])
 p,f=geom['COL_Walk_'+k];g=incline(p,f);u=(P[1]-P[0])/norm(P[1]-P[0])
 if s:
  K=r['flight'];allsteps.append(k);a=p3(H[0],0)*(1-.15/norm(H[0]))
  for l,h,zz in K['spans']:sample_path(k,p3(P[0]+l*u,zz),p3(P[0]+h*u,zz),a,a)
  ascent=degrees(atan(K['riser']/K['tread']))
 else:
  graph[r['i']].add(r['j']);graph[r['j']].add(r['i'])
  for j in range(len(P)-1):
   a,b=P[j:j+2];l,t=H[j:j+2]*(1-.15/norm(H[0]))
   sample_path(k,p3(a,z[j]),p3(b,z[j+1]),p3(l,0),p3(t,0),.05)
  ascent=g.max()
  if ascent>5.001:print('STEEP',k,ascent)
 # Paired crossing coordinates checked against the saved collision mesh.
 err=max(float(norm(p-V(*(P[j]+t*H[j]),z[j]),axis=1).min()) for j in (0,-1) for t in (-1,1))
 if s:err=max(float(norm(p-V(*(P[j]+t*H[j]),z[j]+(K['spans'][0][2] if j==0 else 0)),axis=1).min()) for j in (0,-1) for t in (-1,1))
 if err>.0001:problem(k+' seam',P[0])
 data.append(dict(edge=k,system='Loop' if num<9 else 'Spoke' if num<18 else 'Spur',mode='Stairs' if s else 'Ramp',width_m=r['w'],rise_m=round(z[-1]-z[0],3),plan_m=round(r['run'],3),spatial_m=round(float(r['run']-K['count']*K['tread']+K['count']*math.hypot(K['tread'],K['riser']) if s else np.sum(norm(np.diff(np.c_[P,z],axis=0),axis=1))),3),max_degrees=round(float(ascent),3),risers=K['count'] if s else '',riser_mm=round(K['riser']*1000,1) if s else '',going_mm=round(K['tread']*1000,1) if s else '',rest_bays=K['flights']-1 if s else '',bay_m=round(K['landing'],3) if s else '',probes=samples[k],headroom_min_m=round(headroom.get(k,7.036),3),seam_error_mm=round(err*1000,4)))
for portal in meta['portals']:
 code=portal['code'];o=rooms[code];u=p3(o['u'],0);v=p3(o['v'],0)
 a,b=np.array(portal['A']),np.array(portal['B'])
 tire(o['id'],a,0)
 sample_path('Sill '+code,a,b+u*.82,v*.55,v*.55)
for t in np.linspace(0,2*pi,240):
 for d in [5.94,6.54,7.14]:probe('Hub ring',V(d*cos(t),d*sin(t),0))
reached={1}
for j in range(14):reached|=set().union(*[graph[i] for i in reached])
assert len(reached)==14 and [r['i'] for r in routes[:9]]==[r['j'] for r in [routes[8]]+routes[:8]]
print('issues',sum(issues.values()),dict(issues),locs)
print('samples',sum(samples.values()),'headroom',min(headroom.values()))
table('Routes',data)
# Sweep moving geometry through the proposed angles against the static set.
static,ids2=bvh([o.name for o in visual if not o.name.startswith('INT_Swing')])
swingResults=[]
for r in meta['swings']:
 name=r['object'];o=scene.objects[name];p,f=geom[name];O=np.array(o.location);rot=np.array(o.rotation_euler.to_matrix())
 hits=set();low=1e4
 for t in range(-15,16):
  pts=(p-O)@rot@np.array(Matrix.Rotation(radians(t),3,'X')).T@rot.T+O
  low=min(low,pts[:,2].min()-r['pos'][2])
  # Last 18 cm is the intentional hinge contact.
  pts[:,2]=np.minimum(pts[:,2],O[2]-.18)
  tri=f[np.min(pts[f,2],axis=1)<O[2]-.18]
  b=BVHTree.FromPolygons(pts.tolist(),tri.tolist(),all_triangles=True)
  hits.update(ids2[j] for i,j in b.overlap(static))
 swingResults.append(dict(swing=name,minimum_above_deck=round(float(low),3),contacts=sorted(hits),angles=31))
print('swings',swingResults)
for r in meta['reservations']:
 if 'Board' in r['label'] or 'Exit' in r['label']:
  p=np.array(r['center']);sz=np.array(r['size']);t=r['yaw'];u=V(cos(t),sin(t),0);v=V(-sin(t),cos(t),0)
  for x in np.linspace(-.48,.48,8):
   for y in np.linspace(-.48,.48,8):probe(r['label'],p-Z*sz[2]/2+u*sz[0]*x+v*sz[1]*y)
# A second, triangle-level test catches inter-route floor intersections.
clashes=[]
decks=['ARC_Walk_'+r['key'] for r in routes]
trees=[bvh([o])[0] for o in decks]
for i,b in enumerate(trees):
 for j in range(i):
  if b.overlap(trees[j]):clashes.append([decks[i],decks[j]])
print('crossings',clashes,'swing zones',[x for x in issues if 'Board' in x or 'Exit' in x])
views=[]
def sight(label,eye,target):
 ob,d=ray(eye,target)
 views.append(dict(label=label,eye_m=' '.join('%.2f'%v for v in eye),target_m=' '.join('%.2f'%v for v in target),result='Blocked' if ob else 'Clear',first_hit=ob,range_m=round(d,2) if d else ''))
for i in [4,3,2,5,6,11,9,7,8]:
 p=A[str(i)]
 for h in (1.2,1.65):sight('SS-%02d landing to fire'%i,p3(p['p'],p['z']+h),V(0,0,1.48))
for i,eye in [('Bed',V(-2.7,46.5,13.75)),('Balcony',V(-2.7,52,13.65)),('Lookout',V(6.05,-48.9,10.55))]:
 sight(i+' to volcano',eye,V(-1,180,71))
for t in [-15,0,15]:sight('Pool east %s'%t,V(45,3,5.65),V(112,3+t,6))
sight('Grotto approach to falls',V(28,-47,-10.35),V(31,-51,-8.46))
table('Sightlines',views)
print('blocked',[(r['label'],r['first_hit']) for r in views if r['first_hit']])
result=dict(issues=issues,first_issue_locations=locs,samples=samples,total_probes=sum(samples.values()),headroom=headroom,bridge_clashes=clashes,swings=swingResults,step_free=sorted(reached),stairs=allsteps,sha256=report['source_sha256'])
other=[]
for i,o in enumerate(trees):
 for v in [k for k in geom if k.startswith(('ARC_Platform','ARC_Form','ARC_Parapet','ARC_Landing','ARC_Pier','ARC_Banyan','FUR_Setting','ARC_Bents'))]:
  if v.startswith('ARC_Bents') and v.endswith(routes[i]['key']):continue
  if v.startswith('ARC_Landing') and int(v[-2:]) in (routes[i]['i'],routes[i]['j']):continue
  h=bvh([v])[0].overlap(o)
  if h:other.append([decks[i],v,len(h)])
print('Deck vs room and structure',other)

result['room_and_structure_contacts']=other
result['ring_length_between_landing_centers_m']=sum(d['spatial_m']+norm(np.array(r['P'][0])-A[str(r['i'])]['p'])+norm(np.array(r['P'][-1])-A[str(r['j'])]['p']) for r,d in zip(routes[:9],data[:9]))
result['flat_sections_m']={r['key']:r['stops'] for r in routes if r['stops']}
result['clear_view_targets']=sum(i['result']=='Clear' for i in views)
result['tested_view_targets']=len(views)
result['max_ramp_degrees']=max(row['max_degrees'] for row in data if row['mode']=='Ramp')
result['gate']='Review only'
dump('Verification',result)
assert not any((report['errors'],report['warnings'],issues,clashes,other,bad)) and all(not x['contacts'] for x in swingResults) and result['max_ramp_degrees']<=5
