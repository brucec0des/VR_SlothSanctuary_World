"""Metric centre lines and cross sections. X east, Y north, Z up."""
import math as m, numpy as np, json
from math import sin,cos,pi,atan2,radians as rad,degrees as deg,acos,atan,sqrt
V=lambda *v:np.array(v,float)
unit=lambda p:p/np.linalg.norm(p)
turn=lambda p:V(-p[1],p[0])
norm=lambda p:float(np.linalg.norm(p))
angle=lambda p:atan2(p[1],p[0])
pol=lambda t:V(cos(t),sin(t))
# Number, title, through-landing east/north, level, envelope, outward bearing (CCW from E), landing radius
schedule=[
(1,'Conversation pit',0,0,0,16,16,90,8),
(2,'Bedroom suite',0,36,12,20,13,90,3.18),
(3,'Library',-31,35,6,12,12,138,4),
(4,'Cinema',-37,5,3,18,12,180,4),
(5,'Kitchen & dining',31,35,7,16,12,45,4),
(6,'Pool & hot tub',35,6,4,20,14,0,4),
(7,'Hammock lounge',-16,-38,4,12,10,-90,4),
(8,'Meditation retreat',-35,-21,2,12,12,185,4),
(9,'Volcano lookout',8,-40,9,12,8,-90,4),
(10,'Hidden sloth nest',-6,14,2,5,5,90,2.5),
(11,'Bioluminescent garden',35,-20,2,14,12,0,4.6),
(12,'Waterfall grotto',29,-49,-12,14,10,90,5),
(13,'Stargazing deck',47,-49,10,10,10,0,5),
(14,'Guest retreats',-37,-40,3,8,8,225,3.6)]
D={i:dict(id=i,title=t,p=V(x,y),z=z,w=w,d=d,yaw=yaw,r=r) for i,t,x,y,z,w,d,yaw,r in schedule}
# Pod placement is independent of through traffic.
rooms={}
for i,o in D.items():
 if i==1:continue
 for j,t in enumerate([180,270] if i==14 else [o['yaw']]):
  u=pol(rad(t)); v=-turn(u)
  center=o['p']+(o['r']+o['d']/2+.65)*u if i not in (10,12,13) else o['p']
  rooms[str(i)+('ab'[j] if i==14 else '')]=dict(**o,C=center,u=u,v=v)
routes=[]
def rounded(points):
 out=[points[0]]
 for a,b,c in zip(points,points[1:],points[2:]):
  u=unit(b-a);v=unit(c-b);t=atan2(np.cross(np.r_[u,0],np.r_[v,0])[2],u@v)
  if abs(t)<.001: continue
  l=min(norm(a-b)*.48,norm(c-b)*.48,2.55*abs(m.tan(t/2)))
  r=l/m.tan(t/2)
  ctr=b-l*u+turn(u)*r
  for f in np.linspace(0,1,max(3,m.ceil(abs(deg(t))/16)+1)):
   out.append(ctr-r*turn(pol(angle(u)+t*f)))
 out.append(points[-1]);return out
def route(i,j,*pts,w=2.4,steps=False,spiral=None):
 a=D[i];b=D[j];p=a['p'];q=b['p'];h=w/2+.10
 if spiral:
  x,y,r,sg,n=spiral;center=V(x,y)
  t0=angle(p-center)+sg*acos(r/norm(p-center))
  finish=V(*pts[0]) if pts else q
  t1=angle(finish-center)-sg*acos(r/norm(finish-center))
  sweep=sg*((sg*(t1-t0))%(2*pi)+n*2*pi)
  path=[p]+[center+r*pol(t) for t in np.linspace(t0,t0+sweep,m.ceil(abs(deg(sweep))/13)+1)]
  path+=rounded([path[-1],*[V(*t) for t in pts],q])[1:]
 else:path=rounded([p,*[V(*t) for t in pts],q])
 dirs=[unit(y-x) for x,y in zip(path,path[1:])]
 for k,u,o in [(0,dirs[0],a),(-1,-dirs[-1],b)]:
  path[k]=o['p']+u*sqrt(o['r']**2-h**2)
 offsets=[turn(dirs[0])]+[turn((u+v)/(1+u@v)) for u,v in zip(dirs,dirs[1:])]+[turn(dirs[-1])]
 P=np.array(path);H=h*np.array(offsets)
 def length(x):return np.sqrt((np.diff(x,axis=0)**2).sum(axis=1))
 run=length(P);inner=np.minimum(length(P+H),length(P-H))
 bad=[k for k in range(len(run)) if min((P[k+1]-P[k]+f*(H[k+1]-H[k]))@dirs[k] for f in (1,-1))<0]
 usable=inner.copy();stops=[]
 if j in (12,13):
  # Place two full adjacent chords level at each rest, one rest per revolution.
  usable[0]*=.52;usable[-1]*=.52
  for k in range(1,5 if j==12 else 3):
   loc=int(round(len(run)*.5+(k-(2.5 if j==12 else 1.5))*(len(run)-2)*2*pi/abs(sweep)))-1
   usable[loc:loc+2]=0
   stops.append([float(sum(run[:loc])),float(sum(run[loc:loc+2]))])
 s=np.r_[0,np.cumsum(usable)]/np.sum(usable)
 z=a['z']+s*(b['z']-a['z'])
 routes.append(dict(stops=stops,i=i,j=j,key=f'{i:02}-{j:02}',P=P,H=H,z=z,w=w,run=sum(run),short=sum(inner),grade=deg(atan(abs(a['z']-b['z'])/sum(usable))),bad=bad,steps=steps,spiral=spiral))
# Clockwise rim
route(4,3,(-40.4,17),(-53,20),(-51,28))
route(3,2,(-29.5,53.5),(-11.7,53.5),(-11.7,43),(-25.5,43),(-25.5,34))
route(2,5,(24,33),(24,42),(13,42),(13,52),(26.5,52))
route(5,6,(52,26),(52,20),(37.55,19))
route(6,11,(27,-2),(32,-5),(43,-7),(36,-12))
route(11,9,(11.8,-33),spiral=(17.7,-22.45,8.35,1,1))
route(9,7,(-.4,-40),(-.4,-14),(-6,-14),(-6,-42),(-10,-42))
route(7,8,(-32,-39),(-22,-26))
route(8,4,(-38,-9))
# Direct spokes
route(1,4,(-14,6),(-24,18.5),(-30.6,14.3))
route(1,3,steps=True)
route(1,2,steps=True,w=1.5)
route(1,5,steps=True)
route(1,6,(16,2),(16,8),(28.2,8),(28.2,14),(21,14),(21,20),(31,22.8),(31,11))
route(1,11,(16,-5),(28,-8.8))
route(1,9,steps=True)
route(1,7,(-12,-10),(-23.1,-12.4),(-23.1,-20.5),(-8.9,-17.2),(-8.9,-32.6),(-13.35,-29))
route(1,8,(-23,-5))
# Branches
route(11,13,w=1.8,spiral=(45.3,-35,7.8,1,2))
route(8,14,(-39,-30),w=1.8)
route(3,10,(-19,32.5),(-4,30),(-4,25),(-16,25),(-16,21),(-6,21),w=1.5)
route(11,12,w=1.8,spiral=(27,-36.3,7.6,1,4))
if __name__=='__main__':
 from PIL import Image,ImageDraw,ImageFont
 im=Image.new('RGB',(1200,1200),'#f4f2e9');draw=ImageDraw.Draw(im)
 tr=lambda p:tuple((p*V(10,-10)+600).astype(int))
 for x in range(-55,56,5):
  for a,b in [(V(x,-55),V(x,55)),(V(-55,x),V(55,x))]:draw.line((tr(a),tr(b)),fill='#cfcfcf')
 for o in rooms.values():
  p=o['C'];v=o['v']*o['w']/2;u=o['u']*o['d']/2
  draw.polygon([tr(p+c) for c in (-u-v,-u+v,u+v,u-v)],'#dda857')
 for n,r in enumerate(routes):
  P,H=r['P'],r['H']
  print(r['key'],'%.2f / %.2f inner / %.2f deg'%(r['run'],r['short'],r['grade']),r['bad'][:4])
  c=('#436a6e','#289d94','#758d97')[n%3] if r['grade']<=5 else ('#956445' if r['steps'] else '#d74556')
  for a,b,h,k in zip(P,P[1:],H,H[1:]):draw.polygon([tr(x) for x in (a+h,b+k,b-k,a-h)],c)
  draw.line([tr(x) for x in P],'white',1)
 for i,o in D.items():
  x,y=tr(o['p']);r=o['r']*10;draw.ellipse((x-r,y-r,x+r,y+r),'#1a3239')
  draw.text((x,y),str(i),font=ImageFont.truetype('/Library/Fonts/Barlow-Bold.ttf',24),anchor='mm',fill='white')
 im.save('work/test.png')

def flight(r):
 # Four optional shortcuts. Flat rest bays split flights at 14 risers or less.
 dz=float(r['z'][-1]-r['z'][0]);n=m.ceil(dz/.175);bays=m.ceil(n/14)
 flat=1.2 if r['j']==2 else 1.65
 t=min(.43,(r['run']-(bays-1)*flat)/n)
 if r['j'] in (3,5):flat=(r['run']-n*t-1.6)/(bays-1)
 extra=(r['run']-n*t-(bays-1)*flat)/2
 spans=[];x=0;z=0
 def add(length,top):
  nonlocal x,z
  if length>.0001:spans.append([x,x+length,top])
  x+=length;z=top
 add(extra,0)
 for b in range(bays):
  if b:add(flat,z)
  for k in range(round(b*n/bays),round((b+1)*n/bays)):add(t,(k+1)*dz/n)
 add(extra,z)
 return dict(count=n,flights=bays,landing=flat,tread=t,riser=dz/n,spans=spans)
for r in routes:
 if r['steps']:r['flight']=flight(r)
 assert not r['bad'] and (r['steps'] or r['grade']<5)
def serial(v):
 if isinstance(v,np.ndarray):return v.tolist()
 if isinstance(v,np.generic):return v.item()
 raise TypeError(str(v))
