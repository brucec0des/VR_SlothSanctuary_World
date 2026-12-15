"""The folded forest. World space in metres. All meshes original except two bamboo profiles from the local kit."""
import bpy,sys,random,numpy as np
from math import *
from mathutils import Vector as Vec
from pathlib import Path
rand=random.uniform;pick=random.choice
def V(x=0,y=0,z=0):return Vec((x,y,z))
X,Y,Z=V(1),V(0,1),V(0,0,1)
def polar(a,r=1,h=0):return V(r*cos(a),r*sin(a),h)
def steps(n):return [i/n for i in range(n+1)]
def around(n):return [tau*i/n for i in range(n)]
def flow(p,n=3):
    p=list(map(Vec,p));a=[p[0]*2-p[1]]+p+[2*p[-1]-p[-2]]
    return [.5*(2*v+(w-u)*t+(2*u-5*v+4*w-x)*t*t+(3*v-u-3*w+x)*t**3) for u,v,w,x in zip(a,a[1:],a[2:],a[3:]) for t in steps(n)[:-1]]+[p[-1]]
def group(name):
    c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c);return c
def light(p,night,col,name='Reed',color=(1,.39,.1),size=.25):
    d=bpy.data.lights.new('FX_'+name,'POINT');d.color=color;d.energy=.25;d['night']=float(night);d.shadow_soft_size=size
    o=bpy.data.objects.new(d.name,d);col.objects.link(o);o.location=p;return o
def uvmap(m,blade=None):
    if m.uv_layers:return
    uv=m.uv_layers.new(name='Texture atlas' if blade else 'Surface metres')
    n=len(m.loops);idx=np.empty(n,'i');m.loops.foreach_get('vertex_index',idx)
    v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    N=np.empty(len(m.polygons)*3,'f');m.polygons.foreach_get('normal',N)
    t=np.empty(len(m.polygons),'i');m.polygons.foreach_get('loop_total',t);axes=np.repeat(np.argmax(abs(N.reshape(-1,3)),axis=1),t)
    uv0=np.stack((v[idx,(axes+1)%3],v[idx,(axes+2)%3]),axis=1)
    if blade:
        b=np.array(blade,dtype='f')[idx];m0=b[:,0]>=0;uv0[m0]=b[m0]
    uv.data.foreach_set('uv',uv0.astype('f').ravel())
def loadkit(kit):
    global kitdata
    kitdata={}
    with bpy.data.libraries.load(str(kit/'Bamboo_Construction_Kit.blend'),link=False) as (src,dst):
        dst.objects=['ARC_Bamboo_Column_LOD2','ARC_Bamboo_Straight_LOD2']
    for ob in dst.objects:
        kitdata[ob.name.split('_')[2]]=([v.co.copy() for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons])
        bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)
class Mesh:
    def __init__(s):s.v=[];s.f=[];s.k=[];s.uv=[];s.soft=[]
    def add(s,p,uv=None):
        i=len(s.v);s.v.extend(p);s.uv.extend(uv or [(-1,-1)]*len(p));return list(range(i,len(s.v)))
    def face(s,i,k,soft=True):s.f.append(i);s.k.append(k);s.soft.append(soft)
    def strip(s,a,b,k,loop=True,soft=True):
        for i in range(len(a) if loop else len(a)-1):
            j=(i+1)%len(a);s.face((a[i],a[j],b[j],b[i]),k,soft)
    def done(s,name,c,loc=V(),hidden=False):
        if not s.v:return
        m=bpy.data.meshes.new(name);m.from_pydata([tuple(p-loc) for p in s.v],[],s.f);m.update()
        ks=list(dict.fromkeys(s.k))
        for k in ks:m.materials.append(bpy.data.materials['MAT_'+k])
        m.polygons.foreach_set('material_index',np.array([ks.index(k) for k in s.k],'i'))
        m.polygons.foreach_set('use_smooth',np.array(s.soft,'?'))
        uvmap(m,s.uv if any(u[0]>=0 for u in s.uv) else None)
        o=bpy.data.objects.new(name,m);c.objects.link(o);o.location=loc
        if hidden:o.hide_render=True;o.display_type='WIRE';o.hide_set(True)
        return o
    def sweep(s,path,r,k='Bark',n=6,wave=0,cap=False):
        rot=None
        for i,p in enumerate(path):
            u=(path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
            if rot is None:rot=Z if abs(u.z)<.93 else X
            v=u.cross(rot).normalized();rot=v.cross(u).normalized()
            R=r[i] if isinstance(r,(list,tuple)) else r
            ring=s.add([p+(rot*cos(t)+v*sin(t))*R*(1+wave*(sin(4*t+i*.45)+.6*sin(7*t-i*.21))) for t in around(n)])
            if i:s.strip(last,ring,k)
            elif cap:s.face(ring[::-1],k,False)
            last=ring
        if cap:s.face(last,k,False)
    def oval(s,p,x,y,z,k,n=8,m=4):
        bot,top=s.add([p-z,p+z])
        for j in range(1,m):
            a=pi*j/m;ring=s.add([p-z*cos(a)+sin(a)*(x*cos(t)+y*sin(t)) for t in around(n)])
            if j==1:
                for i in range(n):s.face([bot,ring[i],ring[i-1]],k)
            else:s.strip(last,ring,k)
            last=ring
        for i in range(n):s.face([ring[i-1],ring[i],top],k)
    def dot(s,p,r,k):s.oval(p,X*r,Y*r,Z*r,k,4,2)
    def kit(s,p,q,style,f):
        vs,fs=kitdata[style];d=q-p;rot=d.to_track_quat('Z','Y')
        idx=s.add([p+rot@V(a*f,b*f,c*d.length/3) for a,b,c in vs])
        for face in fs:s.face([idx[i] for i in face],'Bamboo')
    def blade(s,p,d,w,h,k,tiles=0,n=5):
        q=d.cross(Z).normalized();last=None
        for i,t in enumerate(steps(n)):
            pt=p+t*d+Z*(h*sin(pi*t))
            W=w*(.022+sin(pi*t**.87)**.68)*(.93+.075*sin(42*t))
            v=s.add([pt+j*q*W+Z*abs(j)*W*(.28+.22*sin(8*t)) for j in [-1,0,1]],[(.5*(tiles%2)+.008+.242*j,.5*(tiles//2)+.01+.48*t) for j in range(3)])
            if i:s.strip(last,v,k,False)
            last=v
def init():
    global spans,tree,herbs,wild,land,lamps,col,templates
    spans=group('20   |   Silk bridges');tree=group('30   |   Ceibas and aerial roots');herbs=group('31   |   Understory and epiphytes');wild=group('32   |   Far forest');land=group('40   |   Watershed');lamps=group('50   |   Light sources');col=group('60   |   Bridge collision');templates={}
def put(key,p,angle=0,c=None):
    c=c or herbs;src=templates[key]
    if not src.users_collection:ob=src
    else:ob=bpy.data.objects.new(src.name,src.data)
    c.objects.link(ob);ob.location=p;ob.rotation_euler.z=angle
    return ob
def prototype(s,key):
    o=s.done(key,herbs);herbs.objects.unlink(o);templates[key]=o
def nursery():
    for j,size in enumerate([.49,.8,1.14,1.65,2.38,3.24]):
        s=Mesh()
        for i in range(13 if j<4 else 10):
            a=i*2.4+rand(-.5,.5);r=size*rand(.49,1.08);d=polar(a,r,rand(-.28,.97)*r if i>3 else 1.1*r)
            k=pick(['Jade','Fern','Leaf']);s.blade(V(),d,r*rand(.13,.29),.31*r,k,random.randrange(4),5 if j<4 else 3)
        prototype(s,'VEG_Calathea_'+str(j))
    for z,size in enumerate([.82,1.31,2.65,4.5]):
        s=Mesh()
        for j in range(7 if z<3 else 9):
            r=size*rand(.7,1.13);a=j*2.4;d=polar(a);v=d.cross(Z);h=rand(-.43,.7)
            def pt(t):return r*(t*d+Z*(h*t+.34*sin(pi*t)))
            s.sweep([pt(t) for t in steps(6)],[(.013-.011*t)*r for t in steps(6)],'Moss',3)
            for i in range(1,13):
                t=i/14.;b=pt(t);w=r*sin(pi*t)**.5
                for side in (-1,1):
                    q=b+w*(d*.14+side*v*rand(.11,.215)-Z*(.036+rand(0,.07)))
                    idx=s.add([b-.018*r*d,q-d*.04*r+Z*.037*w,q+.016*r*d,b+.052*r*d],[(.03,.04),(.47,.01),(.47,.47),(.03,.47)])
                    s.face(idx,'Fern' if z<2 else 'Jade')
        prototype(s,'VEG_TreeFern_'+str(z))
    for j,k in enumerate(['Petal','Orchid','Violet','Cyan','Mint','Blue']):
        s=Mesh()
        for i in range(4):
            a=2.4*i;l=rand(.28,.77);p=polar(a,.24,l)
            s.sweep([V(),p*.48+Z*.07,p],.009,'Moss',3)
            for b in around(7):
                d=polar(b+a,rand(.078,.15),rand(.015,.1));s.blade(p,d,.039,.043,k,1,3)
            s.dot(p+Z*.047,.034,'Seed' if j<3 else 'Mint')
        prototype(s,'VEG_Bromeliad_'+str(j))
    for j,r in enumerate([1.24,2.4,3.9,6.0,8.4]):
        s=Mesh()
        for a in around(5 if j<3 else 7):
            p=polar(a,.14);b=rand(.1,6);k=pick(['Cyan','Mint','Blue','Violet','Moss','Moss','Moss','Moss'])
            L=r*rand(.4,1.2);n=ceil(3*L)+3
            for i,t in enumerate(steps(n)):
                q=polar(a,.13+.13*t,-L*t)+polar(b+t*8,.092*t)
                if i and i%2:
                    d=polar(a+sin(i*5),.18,-.14);s.blade(q,d,.073,.046,'Jade',0,2)
                if i and k!='Moss':s.dot(q,.015+.032*t**5,k)
                if i:s.sweep([p,q],.012,'Moss',3)
                p=q
        prototype(s,'VEG_Rainchain_'+str(j))
    for j,r in enumerate([1.9,3.6,5.5,8.3]):
        s=Mesh()
        for i in range(68):
            a=rand(0,tau);p=polar(a,r*sqrt(rand(0,1)),r*rand(-.27,.27));k=pick(['Rain','Moss','Jade','Fern'])
            for b in [a,a+2.4,a+4.8]:
                d=polar(b,r*rand(.13,.34),r*rand(-.16,.16));s.blade(p,d,r*.074,r*.075,k,i%4,2)
        prototype(s,'VEG_Crown_'+str(j))
def bed(p,scale=1,bloom=1):
    put('VEG_Calathea_'+str(scale),p,rand(0,tau))
    put('VEG_TreeFern_'+str(min(3,max(0,scale-1))),p+Z*.06,rand(0,tau))
    for a in (rand(0,3),rand(3,6)):
        put('VEG_Calathea_0',p+polar(a,.39),a)
        put('VEG_Bromeliad_'+str(pick([0,bloom,3,4,5])),p+polar(a,.36,.07),a)
def lantern(s,p,w=.18):
    s.oval(p,X*w*.69,Y*w*.69,Z*w*1.21,'Amber',9,6)
    for a in around(8):
        s.sweep([p+polar(a,w*(.41+.47*sin(pi*t)),w*2.65*(t-.5)) for t in steps(6)],.013,'Fiber',4)
    for side in (-1,1):
        s.sweep([p+Z*w*1.24*side,p+Z*w*1.44*side],w*.52,'Darkwood',9,cap=True)
def bridge(key,A,B,sag,sway):
    a,b=Vec(A),Vec(B);e=(b-a);e.z=0
    forward=X if key=='C' else -Y;side=forward.cross(Z)
    def pt(t):return a+forward*e.dot(forward)*t+side*(e.dot(side)*t*t*(3-2*t)+sway*sin(pi*t)**2)
    n=round(e.length/.262)
    ts=steps(n);P=[pt(t) for t in ts];N=[(pt(t+.0001)-pt(t-.0001)).normalized().cross(Z) for t in ts]
    l=[0.]
    for i in range(1,len(P)):
        l.append(l[-1]+min((P[i]-P[i-1]+(N[i]-N[i-1])*q).length for q in (-1.36,1.36)))
    for i,p in enumerate(P):
        t=l[i]/l[-1];p.z=a.z+(b.z-a.z)*t-sag*4*t*(1-t)
    s=Mesh();rail=Mesh();g=Mesh();railcol=Mesh();deco=Mesh()
    def at(i,x,h):return P[i]+x*N[i]+Z*h
    def pos(t,x,h):
        q=min(n,max(0,t*n));i=min(n-1,int(q));return at(i,x,h).lerp(at(i+1,x,h),q-i)
    for i in range(n):
        A=[at(i,j,0) for j in (-1.36,1.36)];B=[at(i+1,j,0) for j in (-1.36,1.36)]
        g.face(g.add([A[0],A[1],B[1],B[0]]),'Stone',False)
        w=rand(1.375,1.42)
        def row(h,d):
            return s.add([at(k,j*(w-d),h).lerp(at(i+1-(k-i),j*(w-d),h),(.004+d)/(at(i,j*w,0)-at(i+1,j*w,0)).length) for k,j in [(i,-1),(i,1),(i+1,1),(i+1,-1)]])
        aa=row(-.127,0);bb=row(-.012,0);cc=row(0,.012)
        s.face(aa[::-1],'Darkwood',False);s.strip(aa,bb,'Teak',True,False);s.strip(bb,cc,'Fiber',True,False);s.face(cc,'Teak' if i%7 else 'Darkwood',False)
        for side in (-1,1):
            p=pos((i+.5)/n,side*1.135,.0015);s.sweep([p-Z*.008,p],.024,'Brass',6,cap=True)
    cnt=round(e.length/1.55)
    for sign in (-1,1):
        def r(t,h,dx=0):return pos(t,sign*(1.365+dx),h)
        def cable(t):return 1.26+1.85*(2*t-1)**4+.1*sin(pi*t)**2
        for h,rad,k in [(-.2,.114,'Bamboo'),(.118,.039,'Darkwood'),(1.07,.045,'Bamboo'),(1.118,.025,'Fiber')]:
            rail.sweep([r(t,h) for t in ts],rad,k,7)
        rail.sweep([r(t,cable(t),.059) for t in ts],.047,'Rope',8)
        for i,t in enumerate(steps(cnt)):
            h=3.23 if i in (0,cnt) else 1.17
            rail.kit(r(t,-.394),r(t,h),'Column' if h>2 else 'Straight',.675 if h>2 else 1)
            for y in (.16,1.051,h-.075):
                rail.sweep([r(t,y-.042),r(t,y+.04)],.096 if h<2 else .107,'Rope',8,cap=True)
            if i in (0,cnt):
                lantern(deco,r(t,2.21,.27))
                rail.sweep([r(t,2.57),r(t,2.57,.27),r(t,2.42,.27)],.031,'Bamboo',6)
                if sign==(-1 if i else 1):light(r(t,2.12,.52),34,lamps)
            else:
                rail.sweep([r(t,1.06),r(t,cable(t),.059)],.02,'Rope',5)
                if i%3==1:lantern(deco,r(t,1.29),.109)
                if (i+sign)%3==0:
                    put('VEG_Calathea_0',r(t,.019,.43),t*8)
                    put('VEG_Bromeliad_'+str(pick([1,2,3])),r(t,.19,.37),t*8)
                put('VEG_Rainchain_'+str(pick([0,1,2])),r(t,-.12,.045),i)
        for i in range(cnt*4):
            t=i/(cnt*4);rail.sweep([r(t,cable(t),.06),r(t,1.078,.01)],.011,'Rope',4)
            for sign2 in (-1,1):
                rail.sweep([r((i+f)/(cnt*4),.59+sign2*(.427-.854*f if i%2 else -.427+.854*f),sign2*.011) for f in (0,.5,1)],.0145,'Fiber',4)
        rail.sweep([r(t,.574) for t in ts],.018,'Fiber',5)
        for i in range(n):
            railcol.face(railcol.add([r(ts[i],0),r(ts[i+1],0),r(ts[i+1],1.1),r(ts[i],1.1)]),'Rope',False)
    for m,label in [(s,'Teak slats'),(rail,'Braided balustrade'),(deco,'Wick shades')]:m.done('ARC_'+key+'_'+label,spans,a)
    g.done('COL_'+key+'_Walk',col,a,True);railcol.done('COL_'+key+'_Edge',col,a,True)
    return [[*p,*u] for p,u in zip(P,N)]
def giant(center,r,seed,reach=None):
    p=Vec(center);a=rand(0,tau);s=Mesh();v=Mesh()
    def pos(h):return p+Z*h+polar(a+.05*h,.063*h+.24*sin(h))
    h0=rand(16,23)
    ht=[-34,-23,-14,-8,-5,-2.5,0,3,5,7,9,12,15,h0]
    s.sweep([pos(h) for h in ht],[r*t for t in [2.8,2,1.44,1.16,1.1,1.04,1,.95,.91,.86,.73,.59,.38,.09]],'Bark',17,.124,True)
    for j in range(7):
        b=a+tau*j/7;L=rand(8,12)
        def tw(t):return pos(-12+t*L*2)+polar(b+.57*sin(t*6+b),r*(1.47-.93*t+.09*sin(19*t)))
        path=[tw(t) for t in steps(14)]
        s.sweep(path,[r*(.28-.17*t+.062*sin(t*12)) for t in steps(14)],'Bark' if j%4 else 'Moss',7,.04)
        k=rand(1,2.2);q=pos(0)+polar(b,r*1.11,k)
        put('VEG_Rainchain_'+str(random.randrange(1,4)),q,a)
        for l in (-5,rand(-1.7,4.25),rand(4.4,7.3)):
            q=pos(l)+polar(b,r*.97)
            put('VEG_Calathea_'+str(pick([0,1,2])),q,a+l)
            if j%2:put('VEG_Bromeliad_'+str(pick([1,2,3,4])),q+polar(b,.15),b)
    for j in range(7):
        b=a+j*2.4;L=rand(4.7,8.4);start=pos(6.6+1.25*j)
        path=flow([start,start+polar(b+.24,.24*L,1.6),start+polar(b-.017,.66*L,2.1),start+polar(b-.12,L,rand(3,5))],3)
        s.sweep(path,[r*(.48*(1-t)**1.2+.048) for t in steps(len(path)-1)],'Bark',8,.08)
        for f in (-1,1):
            mid=path[5];tip=mid+polar(b+f*.89,.51*L,rand(.3,3))
            s.sweep([mid,mid.lerp(tip,.6)+Z*.46,tip],[.26,.16,.04],'Bark',6)
            put('VEG_Crown_'+str(pick([0,1,1])),tip,b)
        put('VEG_Crown_'+str(pick([1,2])),path[-1],b)
        put('VEG_TreeFern_2',path[5],b)
        if j<=3:
            put('VEG_Rainchain_'+str(pick([2,3])),path[5],b)
            q=path[7];d=pos(5+j)
            v.sweep([q.lerp(d,t)-Z*1.9*sin(pi*t)+polar(14*t,.075) for t in steps(11)],.037,'Moss',4)
    if reach:
        q=Vec(reach);root=pos(-10);d=(q-root).cross(Z).normalized()
        for j in [-1,0,1]:
            path=flow([root,root.lerp(q,.48)+d*j*.83-Z*.5,q-1.16*Z+j*d*1.35,q-.78*Z+j*d*1.65],4)
            s.sweep(path,[r*(.83-.65*t) for t in steps(len(path)-1)],'Bark',9,.082)
            put('VEG_TreeFern_2',path[7]+d*j*.42,a)
            put('VEG_Rainchain_3',path[9],a)
    s.done('VEG_Ceiba_%02d'%seed,tree,p);v.done('VEG_Liana_%02d'%seed,tree,p)
def forest(U,L,G):
    # walk datum each area. Branch supports converge below floor.
    sites=[(U,(-11.65,2.5),1.39,(-6,2)),(U,(11.6,.9),1.25,(6,1)),(U,(1,-7.85),1.28,(0,-3)),(U,(-6.6,8.02),1.24,(-5,5)),(L,(-3.35,-6.35),1.22,None),(L,(5.7,-5.3),1.08,None),(G,(-6.95,3.75),.90,(-3,2)),(G,(-5.4,-4.75),1.11,(-2,-3)),(G,(6.8,-4.75),1.23,(3,-2)),(G,(6.5,4.65),1.22,(4,2)),(G,(0,6.05),.93,(0,2)),(L,(-8.53,2.1),1.24,(-4,2)),(V(0,0,3),(-5.35,-2),1.26,(-8,0)),(V(0,0,3),(1.9,-6.4),1.09,(2,-10)),(V(0,0,3),(-5.18,-15),1.15,(-5,-12)),(V(0,0,3),(14.5,1.7),1.25,(10,0)),(V(0,0,3),(-15.8,2.7),1.65,(-11,1))]
    for i,(ctr,local,r,reach) in enumerate(sites):giant(ctr+V(*local),r,i,ctr+V(*reach) if reach else None)
    for base,arr in [(U,[(-9.7,-2.1),(-7.5,5.8),(9.8,-1.75),(10.04,2.82),(5.4,6.55),(-2.8,-6.11),(2.7,-6.18),(-9.8,4.4),(-4.45,6.33),(9.5,-3.2),(8.14,-5.07),(-8.42,-4.5)]),(L,[(-6.25,1.8),(-5.9,-2.8),(-4.95,3.3),(1.42,4.28),(6.45,3.23),(5.5,-3.6),(.2,-4.9),(-4.5,-4.5)])]:
        for i,pos in enumerate(arr):
            p=base+V(*pos)-Z*.033;bed(p,(0 if i in (3,4) else 1) if base==L else (0 if i in (3,5,6) else 1+int(i<5)),1+i%3)
            put('VEG_Rainchain_2',p,rand(0,6))
    for pos in [(-5.28,-2.8,4.1),(3.2,-2,3.9),(-2.2,-3.7,6.1)]:
        p=L+V(*pos);put('VEG_Rainchain_1',p);put('VEG_Calathea_1',p)
    for pos,watts in [((-1.2,-1.65,2.74),54),((-4.67,-1.45,1.86),28),((2.27,-1.45,1.86),28),((5.23,-3.98,1.91),27),((-1.4,1.36,3.71),46)]:light(L+V(*pos),watts,lamps,'Hearth',size=.42)
    for p,c in [(G+V(-.37,-.48,3.1),(.26,.13,1)),(G+V(2.5,-2.85,.69),(.06,.74,1)),(G+V(-3.7,2.4,2.5),(.72,.14,1)),(G+V(4.4,.3,3.4),(.05,.61,1)),(U+V(3.62,4.4,-2.12),(.04,.85,1))]:light(p,44,lamps,'Reflected light',c,.14 if p.z<3 else 1.32)
    # deep ravine canopy with wooded overlooks and multi-storey epiphytes
    trunks=Mesh()
    for i in range(146):
        a=rand(0,tau);r=rand(24,61)
        x,y=r*cos(a),r*sin(a)
        if (y>0 and -10-.16*y<x<6+.39*y) or (y<0 and abs(x)<14 and y>-28) or (x<-18 and -18<y<-5 and r<29) or (x>24 and abs(y)<10):continue
        p=V(x,y,rand(-4,6));h=rand(8,33);w=rand(.38,1.38);d=polar(a+1,rand(-2,2))
        trunks.sweep([p-32*Z,p-Z*6,p+d,p+d*1.7+Z*h*.61,p+Z*h],[w*1.7,w,w*.91,w*.68,.08],'Bark',8,.084)
        for j in range(3):
            start=p+d*1.35+Z*(h*(j*.29+.16));q=start+polar(rand(0,tau),rand(3,7),rand(1,6))
            trunks.sweep([start,q.lerp(start,.42)-Z,q],[w*.59,w*.3,.12],'Bark',5)
            put('VEG_Crown_'+str(pick([1,2,3])),q+Z*max(0,12-q.z),a,wild)
            if r<36:
                put('VEG_Rainchain_3',q,a,wild)
                put('VEG_TreeFern_3',start,a,wild)
                put('VEG_Calathea_4',p+d,a,wild)
    trunks.done('VEG_Secondary forest',wild)
    for i in range(232):
        p=V(rand(-44,44),rand(-32,54),rand(-12,-5.3))
        if p.y>19:p.z-=.16*(p.y-19)
        put('VEG_Crown_'+str(pick([1,2,3])),p,rand(0,tau),wild)
        if i%4==0:put('VEG_TreeFern_3',p+Z*1.67,rand(0,6),wild)
    for i in range(38):
        a=rand(0,tau);p=polar(a,rand(2,24),rand(-4,0))
        put('VEG_TreeFern_2',p,a);put('VEG_Calathea_4',p,a)
        put('VEG_Bromeliad_'+str(pick([1,2,3])),p+Z*.7,a)
    dust=Mesh()
    for i in range(644):
        p=V(rand(-26,27),rand(-21,19),rand(-4,12));dust.dot(p,rand(.006,.026),pick(['Star','Seed','Mint']))
    dust.done('FX_Fireflies',herbs)
def watershed():
    s=Mesh()
    for j in range(3):
        for i,t in enumerate(steps(208)):
            a=t*tau
            h=6+j*9+6*sin(a*9+j)+2*cos(a*23)+4*rand(-.48,.48)
            if j==0:h+=6*sin(a*3)-12*exp(-((a-1.66)/.52)**2)
            r=56+42*j+sin(3*a+j)*9
            idx=s.add([polar(a,r+q,h*f+rand(-2,2)+z) for q,f,z in [( -16,0,-32),(-9,.35,-7),(0,1,0),(14,.55,-6),(23,0,-33)]])
            if i:s.strip(last,idx,['Rain','Ridge','Cold'][j],False)
            last=idx
    for j in range(20):
        t=j/19;h=-16+74*t
        row=s.add([V(-14,156,h+rand(-.9,.9)+sin(a*5+t*.5)*1.16)+polar(a,(4+101*(1-t)**1.18)*(1+.044*sin(19*a+t*2)+.088*sin(6*a-t)+rand(-.043,.043))) for a in around(118)])
        if j:s.strip(last,row,'Basalt' if j>15 else 'Ridge')
        last=row
    s.face(last,'Basalt')
    for i in range(1+36):
        a=i*1.93;p=V(15+rand(-5,6),43+rand(-5,8),-18)
        h=rand(28,38);r=rand(3.9,7.4)
        s.oval(p,X*r,Y*r,Z*h,'Basalt' if i%3 else 'Rain',9,8)
    # Cascades at the near side of the north-east escarpment
    for i in range(47):
        p=V(12+rand(-2.8,2.9),31.3+rand(-.48,.48),15.77+rand(-.21,.23))
        w=rand(.03,.21)
        path=[p+V(.14*sin(t*12+i),-6*t,-39*t*t) for t in steps(13)]
        s.sweep(path,[w*(.88+1.26*t+rand(-.33,.33)) for t in steps(13)],'Spray' if i%4 else 'Mist',4)
    s.face(s.add([V(-95,-95,-30),V(95,-95,-30),V(95,95,-30),V(-95,95,-30)]),'Rain')
    for i,t in enumerate(steps(69)):
        q=V(22+sin(t*9)*14,42-t*125,-29.9);row=s.add([q-X*4,q+X*4])
        if i:s.strip(row,last,'Lagoon',False)
        last=row
    s.done('ENV_Arenal watershed',land)
def wildflowers(U,L,G):
    # Calyx clusters, natural light filaments and ornamental strands at the inner eaves.
    random.seed(8183)
    for j,k in enumerate(['Cyan','Orchid','Violet','Mint']):
        g=Mesh()
        for i in range(5):
            a=i*2.4;d=polar(a);h=rand(.43,1.02);p=polar(a,.23,h);g.sweep([V(),p*.51+.07*d,p],[.018,.011,.006],'Moss',4)
            for b in around(8):
                tip=polar(b+a,rand(.115,.225),rand(-.045,.14))
                g.blade(p,tip,.047,.047,'Petal' if j==1 else 'Jade',0,3)
                g.sweep([p+tip*t+Z*(.047*sin(pi*t)+.004) for t in steps(4)],[.011,.012,.008,.005,.002],k,3)
            g.dot(p+Z*.035,.035,'Seed')
        prototype(g,'VEG_Star orchid '+str(j))
    for j in range(3):
        g=Mesh()
        for a in around(8):
            k=pick(['Blue','Violet','Cyan','Mint','Orchid'])
            l=rand(.65,2.5);P=[polar(a,.14+.079*cos(7*t+a),-l*t) for t in steps(13)]
            g.sweep(P,.008,'Moss',3)
            for i,p in enumerate(P):
                if i%3==0:g.blade(p,polar(a,.137,-.1),.054,.045,'Jade',1,3)
                elif i%2:g.oval(p,X*.024,Y*.024,Z*.062,k,4,3)
            g.dot(P[-1],.034,k)
        prototype(g,'VEG_Dew '+str(j))
    for base,pts in [(L,[(-5.4,-.11),(-4.72,-3.72),(-1.74,-4.46),(-.12,-4.56),(1.74,-3.74),(-5.81,1.69),(-3.88,3.79),(.53,4.36),(6.53,-2.33)]),
                     (U,[(-9,-3.29),(-9.84,.49),(-6.94,5.51),(-5.9,5.9),(-4.72,5.81),(4.28,6.05),(5.1,6.31),(9.42,5.46),(9.7,3.18),(-8.42,-4.41),(8.62,-4.4)])]:
        for i,xy in enumerate(pts):
            p=base+V(*xy)
            put('VEG_Calathea_'+str(1 if i%3 else 2),p-Z*.12,i)
            put('VEG_Star orchid '+str(i%4),p,i)
            put('VEG_Bromeliad_'+str(1+i%5),p+polar(i,.27),i)
    for base,chain in [(L,[(-5.07,-1.12,3.55),(-4.42,-2.51,3.7),(-1.87,-3.32,4.78),(1.63,-3.11,3.93),(2.83,-.83,3.51),(3.8,-3.16,3.5)]),(U,[(-9.51,-.38,3.76),(-9,-.85,4.1),(-7.36,4.16,3.71),(-6.56,4.47,3.17),(-6.15,5.61,3.38),(9.94,1.96,3.6)])]:
        for i,pt in enumerate(chain):
            p=base+V(*pt)
            put('VEG_Dew '+str(i%3),p,i)
            put('VEG_Calathea_0',p,i)
    # Living suspension lines travel outside the guard posts.
    for key in 'ABC':
        obj=bpy.data.objects['COL_'+key+'_Walk']
        points=[obj.location+v.co for v in obj.data.vertices]
        for j in range(2):
            a=points[j::4];b=points[3-j::4]
            for i in range(4,len(a)-2,9):
                p=a[i]+(a[i]-a[len(a)-1]).normalized()*.025
                d=(points[4*i+j]-points[4*i+1-j]).normalized()
                put('VEG_Dew '+str(i%3),p+d*.18+Z*.05,i)
                put('VEG_Star orchid '+str((i+j)%4),p+d*.32-Z*.26,i)
    # Long rooted skirts below the infinity lip. Keep the sill itself unobstructed.
    for x in (-8,-6.3,-4.72,5.2,6.67,8.33):
        p=U+V(x,5.91,-.27);put('VEG_Rainchain_2',p);put('VEG_TreeFern_1',p)
def foothills():
    random.seed(182)
    s=Mesh()
    for j in range(3):
        for i in range(126):
            x=-84+i*1.22
            y=41+j*26+3*sin(.11*x+j)
            h=1+j*4+sin(.14*x+1.45*j)*2.4+sin(.26*x)*1.08+rand(-.57,.57)
            h+=.006*x*x-6.8*exp(-((x-4)/17)**2)
            row=s.add([V(x,y+dy,f) for dy,f in [(-12,-28),(-7,h-5),(-2,h-1),(0,h),(6,-15)]])
            if i:s.strip(last,row,['Rain','Ridge','Cold'][j],False)
            last=row
            if i%2==0 and abs(x)<32 and j==0:
                put('VEG_Crown_0',V(x,y-2,h-.41),rand(0,6),wild)
    for i in range(29):
        p=V(rand(8.4,17),rand(32.4,35.3),rand(12.4,15.2))
        s.oval(p,X*rand(.9,3.1),Y*1.42,Z*rand(1.1,3.8),'Basalt',8,5)
        put('VEG_Crown_0',p+Z*2,i,wild)
    for i in range(32):
        p=V(rand(7.5,17),rand(32,35),-11)
        s.sweep([p,p+Z*15,p+Z*rand(21,26)],[2.7,rand(.81,2.3),rand(1,2.8)],'Basalt',7,.17)
        if abs(p.x-12)>2.8:
            put('VEG_Rainchain_4',p+Z*26-Y,i,wild)
            put('VEG_Crown_0',p+Z*rand(18,25),i,wild)
    s.done('ENV_Folded hills',land)
def escarpment():
    # Cleft basalt and rooted curtains at both returns of the spillway.
    random.seed(497)
    cliff=Mesh()
    for side in [-1,1]:
        for j in range(17):
            x=12+side*rand(3,6.2);y=rand(29.4,33);h=rand(6,17)
            p=V(x,y,h);w=rand(.55,1.67)
            cliff.sweep([p-Z*(h+15)+X*side*1.5,p+V(side,-.25,-6.4),p+V(-side*.14,.04,-2.6),p],[1.42*w,1.1*w,1.41*w,w*.38],'Basalt',8,.14,True)
            put('VEG_Crown_0',p,rand(0,tau),wild)
            q=p-Y*.69;i=rand(0,tau);put('VEG_Rainchain_4',q,i,wild)
            put('VEG_TreeFern_1',q,i,wild)
            if j%2:put('VEG_Bromeliad_3',q+Z*.23,i,wild)
    for i in range(70):
        d=rand(-3,3);p=V(12+d,31+rand(-.74,.28),15.54+rand(-.12,.38))
        L=rand(14,32)
        path=[p+V(.06*sin(t*7+i)+t*rand(-.41,.41),-5.4*t,-L*t*t) for t in steps(11)]
        cliff.sweep(path,[rand(.014,.066) for t in path],'Mist' if i%3 else 'Lagoon',3)
    cliff.done('ENV_Falling ribbons',land)
