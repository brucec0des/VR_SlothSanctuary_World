"""SS-06 | Rill terrace. Local portal datum z=0. Northward overflow."""
from math import sin, cos, pi, atan2
from mathutils import Vector
import bpy


WALK=[(-6,-6),(-6,-4.8),(-5.7,-4),(-5,-3.7),(-3,-3.7),(0,-4),(3,-3.9),(5,-3.8),(5.7,-4.2),(6,-5),(6,-6)]
WIDTH=2.4
PORTS=[(-6,-6,0),(6,-6,0)]
MATERIALS='Teak Darkwood Bamboo Fiber Linen Rust Stone Brass Moss Amber Water Turquoise Bark Rope Ivory'.split()
X=Vector((1,0,0));Y=Vector((0,1,0));Z=Vector((0,0,1))
def V(x,y,z=0):return Vector((x,y,z))
def vec(p):return p if isinstance(p,Vector) else Vector(p)
def xy(p):return V(p[0],p[1])
def unit(t):return V(cos(t),sin(t))
def steps(n):return (i/n for i in range(n))
def mix(a,b,t):return a*(1-t)+b*t
def curve(P,n=5): # centripetal silhouettes with explicit end tangents
    P=[vec(p) for p in P]
    P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]
    pts=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
        for t in steps(n):
            pts.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    return pts+[P[-2]]
def group(name,parent=None):
    col=bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(col)
    return col
def lamp(name,pos,warm=35,day=.8,size=.2,c=None):
    lamp=bpy.data.lights.new('FX_06_'+name,'POINT')
    lamp.color=(1,.42,.12);lamp.energy=day;lamp.shadow_soft_size=size;lamp['night']=float(warm)
    o=bpy.data.objects.new(lamp.name,lamp);c.objects.link(o);o.location=pos
    return o
def echo(src,pos,angle=0):
    ob=src.copy();src.users_collection[0].objects.link(ob);ob.location=pos;ob.rotation_euler.z=angle
    return ob

class Shape:
    def __init__(self):self.p=[];self.f=[];self.k=[];self.s=[]
    def points(self,ps):
        i=len(self.p);self.p.extend(ps);return list(range(i,len(self.p)))
    def face(self,idx,k,s=False):
        self.f.append(idx);self.k.append(k);self.s.append(s)
    def poly(self,P,k,s=False):self.face(self.points(P),k,s)
    def connect(self,A,B,k,closed=False,smooth=False):
        for j in range(len(A) if closed else len(A)-1):
            n=(j+1)%len(A)
            self.face([A[j],A[n],B[n],B[j]],k,smooth)
    def sheet(self,A,B,k,closed=False,smooth=False):self.connect(self.points(A),self.points(B),k,closed,smooth)
    def slab(self,P,h,k,side=None):
        a=self.points([p-Z*h for p in P]);b=self.points(P)
        self.face(b,k);self.connect(a,b,side or k,True);self.face(a[::-1],side or k)
    def tube(self,P,r,k='Bamboo',n=6,caps=True,close=False):
        P=[vec(p) for p in P];last=None;axis=None
        for i,p in enumerate(P):
            u=P[(i+1)%len(P)] if close or i<len(P)-1 else p
            v=P[i-1] if i or close else p
            d=((u-p).normalized()+(p-v).normalized()).normalized()
            if axis is None:axis=Z if abs(d.z)<.91 else X
            e=d.cross(axis).normalized();axis=e.cross(d).normalized()
            R=r if isinstance(r,(int,float)) else r[i]
            ring=self.points([p+R*(axis*cos(t*2*pi)+e*sin(t*2*pi)) for t in steps(n)])
            if last is None:first=ring
            else:self.connect(last,ring,k,True,True)
            last=ring
        if close:self.connect(last,first,k,True,True)
        elif caps:self.face(first[::-1],k);self.face(last,k)
    def rod(self,a,b,r,k='Bamboo',n=6,caps=True):self.tube([a,b],r,k,n,caps)
    def cyl(self,a,z0,z1,r,k,n=12):
        self.rod(xy(a)+Z*z0,xy(a)+Z*z1,r,k,n)
    def low(self,c,w,d,h,k,angle=0,bevel=0,tilt=0):
        c=vec(c);u=unit(angle);v=unit(angle+pi/2)*cos(tilt)+Z*sin(tilt);up=u.cross(v)
        points=lambda x,y,z,b:[c+u*a+v*q+up*z for a,q in ([(-x+b,-y),(x-b,-y),(x,-y+b),(x,y-b),(x-b,y),(-x+b,y),(-x,y-b),(-x,-y+b)] if b else [(-x,-y),(x,-y),(x,y),(-x,y)])]
        b=min(bevel,w/5,d/5,h/3);last=None
        prof=[(-h/2,0),(h/2,0)] if not b else [(-h/2,b),(-h/2+b,0),(h/2-b,0),(h/2,b)]
        for z,a in prof:
            ids=self.points(points(w/2-a,d/2-a,z,b*1.25))
            if last is None:self.face(ids[::-1],k)
            else:self.connect(last,ids,k,True,bevel>0)
            last=ids
        self.face(last,k)
    def spindle(self,P,profile,k,n=10):
        last=None
        for z,r in profile:
            ring=self.points([vec(P)+unit(t*2*pi)*r+Z*z for t in steps(n)])
            if last is None:self.face(ring[::-1],k)
            else:self.connect(last,ring,k,True,True)
            last=ring
        self.face(last,k)
    def done(self,name,col,pivot=None,place=None,cat='architecture',hidden=False):
        if not self.p:return None
        if pivot is None:pivot=sum(self.p,V(0,0,0))/len(self.p)
        pivot=vec(pivot)
        me=bpy.data.meshes.new(name)
        me.from_pydata([tuple(v-pivot) for v in self.p],[],self.f)
        me.update()
        palette=list(dict.fromkeys(self.k))
        for k in palette:me.materials.append(bpy.data.materials['MAT_'+k])
        for face,key,sm in zip(me.polygons,self.k,self.s):face.material_index=palette.index(key);face.use_smooth=sm
        obj=bpy.data.objects.new(name,me);col.objects.link(obj)
        obj.location=pivot if place is None else vec(place)
        obj['budget']=cat;obj['zone']='SS-06'
        if hidden:obj.hide_render=True;obj.display_type='WIRE'
        return obj

def outline():
    # Outer clockwise run, east to west, including exact horizontal bridge joints.
    east=curve([V(3.35,6.2),V(4.95,6.7),V(6.65,7.17),V(8.45,6.7),V(10.1,5.38),V(10.4,3.92),V(10.12,1.6),V(10.55,-.7),V(10.12,-2.67),V(8.0,-4.44),V(7.55,-6)],4)
    middle=curve([V(4.45,-6),V(2.55,-6.17),V(.6,-5.82),V(-2.35,-6.34),V(-4.45,-6)],4)
    west=curve([V(-7.55,-6),V(-8.1,-4.55),V(-9.85,-3.74),V(-10.38,-2.1),V(-10.78,.62),V(-10.18,3.71),V(-9.64,5.08),V(-7.98,6.12),V(-5.65,6.66),V(-3.35,6.2)],4)
    # Pool boundary runs west to east, water to the left. Last span overflows north.
    bank=curve([V(-3.35,6.2),V(-4.21,5.18),V(-4.6,3.57),V(-4.35,1.52),V(-3.85,.62),V(-3.52,-.33),V(-2.74,-1.2),V(-1.85,-1.57),V(-.57,-1.48),V(1.1,-1.97),V(2.41,-1.8),V(3.26,-1.05),V(3.54,.25),V(4.28,1.64),V(4.77,3.58),V(4.38,5.18),V(3.35,6.2)],4)
    return east,middle,west,bank
def edge_offset(P,d):
    return [p+(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).cross(Z).normalized()*d for i,p in enumerate(P)]
def decking(P):
    # Horizontal scanline decomposition clips board rows around the basin. 
    g=Shape()
    ys=sorted(set([round(p.y,5) for p in P]+[round(-6.4+i*.184,5) for i in range(76)]))
    for a,b in zip(ys,ys[1:]):
        if b-a<.00004:continue
        j=int(((a+b)/2+6.4)/.184)
        lo=max(a,-6.4+j*.184+.0045);hi=min(b,-6.4+(j+1)*.184-.0045)
        if hi-lo<.0001:continue
        xx=[]
        for p,q in zip(P,P[1:]+P[:1]):
            if min(p.y,q.y)<(lo+hi)*.5<max(p.y,q.y):
                xx.append([p.x+(y-p.y)*(q.x-p.x)/(q.y-p.y) for y in (lo,hi)])
        xx.sort(key=lambda x:sum(x))
        for l,r in zip(xx[::2],xx[1::2]):
            left0,left1=l;right0,right1=r
            if min(right0-left0,right1-left1)<.0001:continue
            g.poly([V(left0,lo),V(right0,lo),V(right1,hi),V(left1,hi)],'Teak')
    return g

def footprint(c,coll,L):
    E,M,W,B=outline();ring=E+M+W+B[1:-1]
    # Slab, uninterrupted walk proxy and individual board seam lines.
    g=Shape();g.slab([p-Z*.009 for p in ring[::-1]],.305,'Darkwood','Teak')
    g.done('ARC_06_warped_sill',c)
    g=decking(ring);g.done('ARC_06_heartwood_boardwalk',c)
    g=Shape();g.poly(ring[::-1],'Teak');g.done('COL_06_walk',coll,cat='proxy',hidden=True)
    # Deep timber and root understructure
    r=Shape();guard=Shape();weave=Shape();brim=Shape()
    for idx,A in enumerate((E,M,W)):
        for z,rad,key in [(-.07,.069,'Bamboo'),(-.24,.073,'Darkwood'),(-.37,.11,'Bamboo')]:
            brim.tube([p+Z*z for p in A],rad,key,6)
        weave.tube([p+Z*1.058 for p in A],.042,'Darkwood',6)
        weave.tube([p+Z*.42 for p in A],.021,'Bamboo',5)
        guard.sheet(A,[p+Z*1.1 for p in A],'Bamboo')
        for j in range(0,len(A),3):
            if j==len(A)-2:continue
            p=A[j];weave.rod(p-Z*.07,p+Z*1.078,.056,'Bamboo',6,False)
            weave.rod(p+Z*.96,p+Z*1.023,.064,'Brass',6,False)
        weave.rod(A[-1]-Z*.05,A[-1]+Z*1.07,.05,'Bamboo',6)
    brim.done('ARC_06_overflow_skirt',c)
    weave.done('ARC_06_mist_rail',c)
    guard.done('COL_06_perimeter',coll,cat='proxy',hidden=True)
    for i,(base,ends) in enumerate([
        ((-11.4,2.5,-7),[(-7,.5),(-4,2),(-8,5),(-8,-3)]),
        ((11.4,1,-7.5),[(4,2),(6,-2),(8,5)]),
        ((1,-7.5,-8),[(-5,-4),(4,-4.7),(-2,-1),(3,-.8)]),
        ((-6.6,7.6,-6),[(-2,5),(2,5.5)])]):
        a=V(*base)
        for k,(x,y) in enumerate(ends):
            b=V(x,y,-.36 if abs(x)>4 or y<-2 else -1.82)
            q=V(sin(i*4+k),cos(k*1.6+i),0)
            path=curve([a,mix(a,b,.3)+q*.62-Z*.1,mix(a,b,.74)-q*.4+Z*.63,b],3)
            r.tube(path,[.75*(1-t)**1.35+.125 for t in steps(len(path))],'Bark',7)
            if k%2==0:r.tube([p+X*.12+Z*.22 for p in path],[.18*(1-t)+.044 for t in steps(len(path))],'Moss',5)
    r.done('ARC_06_braided_roots',c)
    # Rounded, tapered basalt coping and inset band.
    d=Shape()
    rim=edge_offset(B,.388);bevel1=edge_offset(B,.034);bevel2=edge_offset(B,.351)
    for j in range(len(B)-1):
        k='Stone'
        A=[B[j],rim[j],rim[j+1],B[j+1]]
        Q=[bevel1[j],bevel2[j],bevel2[j+1],bevel1[j+1]]
        A0=[p-Z*.095 for p in A];A1=[p+Z*.036 for p in A]
        A2=[p+Z*(.055+.004*sin(j)) for p in Q]
        d.poly(A2,k);d.sheet(A0,A1,k,True);d.sheet(A1,A2,k,True)
        if j%2==0:d.rod(A2[0],A2[1],.0045,'Darkwood',4,False)
    d.tube([p-Z*.033 for p in B],.012,'Brass',5)
    d.done('ARC_06_stepped_basalt_coping',c)
    # Bowl, water sheet and separate static body proxy
    bank=B+[V(3.35-6.7*t,6.20+.34*sin(t*pi)) for t in list(steps(16))[1:]]
    bottom=[p-Z*1.55 for p in bank]
    walls=Shape();walls.poly(bottom,'Turquoise')
    walls.sheet([p-Z*.048 for p in bank],bottom,'Turquoise',True)
    outer=[p+(p-V(0,2)).normalized()*.028 for p in bank]
    walls.sheet([p-Z*1.78 for p in outer],[p-Z*.082 for p in outer],'Stone',True)
    walls.poly([p-Z*1.78 for p in outer[::-1]],'Stone')
    # Crescent treads follow the south recess to the basin floor.
    back=B[32:42]
    previous=back
    for i in range(7):
        z=-.232-.199*i
        front=[p+V((t-.5)*.084*(i+1),(.30+.098*sin(t*pi))*(i+1),0) for p,t in zip(back,[j/(len(back)-1) for j in range(len(back))])]
        rise=.199 if i!=6 else 1.55+z
        Q=[p+Z*z for p in front]
        R=[p+Z*z for p in previous]
        walls.sheet(R,Q,'Turquoise')
        walls.sheet(Q,[p-Z*rise for p in Q],'Turquoise')
        for n in (0,-1):walls.poly([R[n],Q[n],Q[n]-Z*(1.55+z),R[n]-Z*(1.55+z)],'Turquoise')
        walls.tube(Q,.012,'Ivory',4)
        previous=front
    walls.done('ENV_06_carved_pool_bowl',c,cat='terrain')
    w=Shape();w.poly([p-Z*.057 for p in bank],'Water')
    w.done('ENV_06_rainwater_skin',c,cat='terrain')
    slip=[p-Z*.057 for p in [B[-1]]+bank[len(B):]+[B[0]]]
    w=Shape();w.sheet(slip,[p+.065*Y-.117*Z for p in slip],'Water');w.sheet([p+.065*Y-.117*Z for p in slip],[p+.090*Y-1.02*Z for p in slip],'Water')
    w.tube([p+.055*Y-1.02*Z for p in slip],.105,'Stone',8)
    w.done('ENV_06_negative_edge',c,cat='terrain')
    v=Shape();v.slab([p-Z*.05 for p in bank],1.5,'Turquoise')
    v.done('COL_06_pool_volume',coll,cat='proxy',hidden=True)
    v=Shape();v.sheet(slip,[p+Z*1.25 for p in slip],'Stone')
    v.done('COL_06_overflow_barrier',coll,cat='proxy',hidden=True)
    # Submerged pearl lenses at the curved waterline
    dots=Shape()
    for p in edge_offset(B,-.023)[4:-3:6]:dots.spindle(p,[(-.38,.018),(-.34,.061),(-.29,.029)],'Amber',6)
    dots.done('FX_06_submerged_lights',c,cat='furnishings')

def spa(c,coll,L):
    P=V(7.54,4.15);g=Shape();n=44
    ring=lambda w,d,z:[P+V(w*cos(t*2*pi),d*sin(t*2*pi),z) for t in steps(n)]
    # Rolled oval rim and slatted tub breast 
    for a,b,key in [((2.18,1.86,0),(2.24,1.91,.53),'Darkwood'),((2.24,1.91,.53),(2.28,1.95,.57),'Stone'),((2.28,1.95,.57),(2.28,1.95,.73),'Stone'),((2.28,1.95,.73),(2.22,1.89,.79),'Stone'),((2.22,1.89,.79),(1.95,1.62,.79),'Stone'),((1.95,1.62,.79),(1.90,1.57,.74),'Stone'),((1.90,1.57,.74),(1.88,1.55,.02),'Turquoise')]:
        g.sheet(ring(*a),ring(*b),key,True,True)
    g.poly(ring(1.88,1.55,.021),'Turquoise')
    for t in steps(82):
        v=unit(t*2*pi)
        a=P+V(2.19*v.x,1.87*v.y,.03);b=P+V(2.25*v.x,1.92*v.y,.54)
        g.rod(a,b,.075,'Teak',5,False)
    for z in (.11,.45):g.tube(ring(2.27+z*.08,1.95+z*.08,z),.031,'Brass',5,False,True)
    g.tube(ring(1.88,1.555,.61),.016,'Amber',4,False,True)
    for x in (-.8,0,.8):
        g.low(P+V(x,1.55-.208*abs(x),.78),.58,.32,.18,'Linen',-.23*x,.055)
    # Two-depth underwater bench bounded by the north rim.
    bench=[P+V(1.878*cos(t*pi),1.546*sin(t*pi),.336) for t in [j/22 for j in range(23)]]
    bench+= [P+V(1.345*cos(t*pi),1.001*sin(t*pi),.336) for t in [j/22 for j in range(22,-1,-1)]]
    g.slab(bench,.314,'Turquoise')
    g.done('ARC_06_geothermal_spa',c,P)
    w=Shape();w.poly(ring(1.897,1.565,.69),'Water')
    w.done('ENV_06_spa_water',c,P+Z*.69,cat='terrain')
    # Curved bathing treads, inset light
    a=Shape()
    for i in range(3):
        t=-2.01
        h=(i+1)*.176
        pts=[P+V((3.25-.334*i)*cos(t+f*.62-.31),(2.87-.334*i)*sin(t+f*.62-.31),h) for f in [j/12 for j in range(13)]]
        inner=[P+V(2.18*cos(t+f*.62-.31),1.86*sin(t+f*.62-.31),h) for f in [j/12 for j in range(12,-1,-1)]]
        a.slab(pts+inner,.176,'Teak','Darkwood')
        a.tube([p-.046*Z for p in pts],.013,'Amber',4)
        u=Shape();u.slab(pts[::3]+inner[::3],.176,'Teak')
        u.done('COL_06_bath_tread',coll,cat='proxy',hidden=True)
    a.done('ARC_06_spa_stairs',c,P)
    v=Shape();v.slab(ring(1.897,1.565,.69),.669,'Turquoise')
    v.done('COL_06_spa_volume',coll,cat='proxy',hidden=True)
    v=Shape();v.sheet(ring(2.26,1.93,0),ring(2.26,1.93,.79),'Stone',True)
    v.done('COL_06_spa_breast',coll,cat='proxy',hidden=True)

BAR=V(-8.12,1.62)
F=V(.806,-.592).normalized()
D=Z.cross(F)
def bp(u,v,z=0):return BAR+F*u+D*v+Z*z
def shell(t,u):
    # Flared west wing. The high edge opens to the southerly approach.
    a=pi*t
    h=sin(a)**.93
    l=sin(a*.5)**2
    s=-1.84+u*(3.08+1.62*h+.32*cos(a))
    v=-(2.7+.36*u+.27*sin(pi*u))*cos(a)-.25*h*h
    z=.23+(.27*(u-.5))+(2.06+.4*u)*(1-l)+(3.38+.91*u)*h
    return bp(s,v,z)
def canopy(c):
    shellwork=Shape(); ribs=Shape();trim=Shape();anchors=Shape()
    for j in range(8):
        p=[shell(t/36,j/8) for t in range(37)]
        q=[shell(t/36,(j+1)/8) for t in range(37)]
        shellwork.sheet([v-.09*Z for v in p],[v-.09*Z for v in q],'Bamboo' if j%3 else 'Teak',False,True)
        shellwork.sheet(q,p,'Teak' if j%3 else 'Darkwood',False,True)
        for i in (0,-1):shellwork.poly([p[i],q[i],q[i]-.09*Z,p[i]-.09*Z],'Darkwood')
    for s in (0,1):
        p=[shell(t/36,s) for t in range(37)]
        shellwork.sheet(p,[v-.09*Z for v in p],'Teak')
        trim.tube([v-Z*.038 for v in p],.118,'Darkwood',8)
        trim.tube([v-Z*.035+F*.104 for v in p],.042,'Brass',6)
        trim.tube([v-Z*.146 for v in p],.051,'Bamboo',7)
    for i in (2,5,7):
        p=[shell(t/32,i/8) for t in range(33)]
        ribs.tube([v-Z*.145 for v in p],.097,'Darkwood',7)
        ribs.tube([v-Z*.219 for v in p],.047,'Bamboo',6)
    for i in range(1,27):
        p=[shell(i/27,s/8) for s in range(9)]
        ribs.tube([v-Z*.105 for v in p],.044 if i%3==0 else .026,'Bamboo' if i%3==0 else 'Teak',5)
    # Interlaced culms sprung from offset shoes. Four asymmetric fans carry the cantilever.
    for side in (-1,1):
        for j,u in enumerate((-.89,1.07)):
            p=bp(u,side*(2.23+.14*j))
            anchors.cyl(p,0,.18,.226,'Stone',10)
            anchors.cyl(p,.18,.24,.20,'Brass',10)
            for lane in (-1,0,1):
                tip=shell((.17 if side<0 else .808)+.092*lane,(.19 if not j else .76)+.075*lane)
                root=p+F*lane*.085+Z*.16
                path=curve([root,p+D*side*.12+Z*.75+F*lane*.093,mix(p,tip,.56)+D*side*.27,tip-Z*.115],3)
                anchors.tube(path,[.092-.038*k for k in steps(len(path))],'Bamboo',7)
            for h in (.64,.72):anchors.cyl(p+D*side*.11,h,h+.047,.199,'Rope',8)
    shellwork.done('ARC_06_curling_leaf_shell',c)
    trim.done('ARC_06_sunburst_fascia',c)
    ribs.done('ARC_06_laminated_vault',c)
    anchors.done('ARC_06_fanning_culms',c)

def drink(a,p,k='Turquoise'):
    a.spindle(p,[(0,.052),(.042,.057),(.149,.065),(.162,.062)],k,9)
    a.cyl(p,p.z+.163,p.z+.169,.053,'Ivory',8)
    a.rod(p+Z*.125,p+Z*.291+X*.045,.005,'Rust',5)
    a.rod(p+Z*.168+Y*.046,p+Z*.168+Y*.059,.044,'Moss',9)

def bar(c,coll,L):
    canopy(c)
    wood=Shape();brass=Shape();shelf=Shape();hang=Shape()
    theta=atan2(F.y,F.x)
    def edge(v,u=0,z=0):return bp(1.15-.145*v*v+u,v,z)
    def apron(w,h,z,k,trim,offset=0):
        pts=[edge(t/24*4.16-2.08,w*.5+offset,z) for t in range(25)]+[edge(t/24*4.16-2.08,-w*.5+offset,z) for t in range(24,-1,-1)]
        wood.slab(pts,h,k,trim)
    apron(.425,.967,.978,'Teak','Darkwood')
    apron(.64,.071,1.008,'Bamboo','Bamboo')
    apron(.735,.095,1.09,'Teak','Darkwood')
    for i in range(47):
        v=i/46*4.09-2.045
        a=edge(v,.21,.054);b=edge(v,.22,.973)
        wood.rod(a,b,.046,'Bamboo' if i%5 else 'Teak',6,False)
    for z,u,r,k in [(1.057,.37,.012,'Brass'),(.957,.304,.011,'Amber'),(.181,.47,.031,'Brass'),(.067,.24,.041,'Darkwood')]:
        brass.tube([edge(t/24*4.16-2.08,u,z) for t in range(25)],r,k,6)
    for t in (-1.97,-.92,0,.92,1.97):brass.rod(edge(t,.18,.06),edge(t,.47,.178),.022,'Brass')
    wood.done('ARC_06_swept_bar',c);brass.done('ARC_06_footrail_inlay',c)
    # Curved open bottle rack with a narrow service aisle and inset lighting.
    def back(v,u=0,z=0):return bp(-1.24+.075*v*v+u,v,z)
    for j in range(26):
        v=j/25*3.62-1.81
        h=max(2.49,3.57-.33*v*v-.19*v)
        p=back(v,-.14,0)
        shelf.low(p+Z*h*.5,.105,.128,h,'Darkwood' if j%3==1 else 'Teak',theta-.15*v)
    for j,(h,w) in enumerate(((.873,.55),(1.39,.39),(1.92,.39),(2.43,.42))):
        P=[back(t/16*3.67-1.835,w-.125,h) for t in range(17)]
        Q=[back(t/16*3.67-1.835,-.125,h) for t in range(17)]
        shelf.slab(P+Q[::-1],.059,'Teak','Darkwood')
        shelf.tube([x-.029*Z for x in P],.018,'Brass',5)
        if j:shelf.tube([x-.069*Z-F*.076 for x in P],.011,'Amber',5)
    shelf.done('FUR_06_tea_wall',c,cat='furnishings')
    # Linked stoppered carafes on three shelves. 
    for q,key in enumerate(('Moss','Rust','Turquoise','Ivory')):
        dec=Shape();tall=[.293,.22,.32,.164][q]
        dec.spindle(V(0,0),[(0,.06),(.025,.069),(.61*tall,.063),(.79*tall,.029),(tall,.028)],key,7)
        dec.cyl(V(0,0),tall,tall+.026,.023,'Fiber',7)
        dec.cyl(V(0,0),.21*tall,.44*tall,.067,'Brass' if q==3 else 'Linen',7)
        original=None
        for row,z in enumerate((.873,1.39,1.92)):
            for k in range(q,18,4):
                if (row*6+k*5)%13 in (1,2,6,9):continue
                loc=back((k-8.5)*.193,.06+.035*sin(row+2*k),z)
                if not original:original=dec.done('FUR_06_carafe_'+key,c,V(0,0),loc,'furnishings')
                else:echo(original,loc)
    # Brass pedestal salon stools with scooped backs and circular footrest.
    stool=Shape();o=V(0,0)
    stool.spindle(o,[(0,.258),(.042,.247),(.088,.107),(.13,.064),(.59,.059),(.672,.224)],'Darkwood',10)
    stool.cyl(o,.32,.43,.064,'Brass',10)
    for i in range(3):
        t=i*2*pi/3
        stool.rod(o+Z*.36,unit(t)*.223+Z*.292,.015,'Brass',5)
    stool.tube([unit(t*2*pi)*.223+Z*.292 for t in steps(14)],.018,'Brass',6,False,True)
    stool.spindle(o,[(.65,.269),(.675,.305),(.72,.312),(.743,.289)],'Bamboo',14)
    stool.spindle(o,[(.726,.274),(.757,.292),(.824,.279),(.844,.214)],'Rust',14)
    P=[unit((v/10-.5)*2.38)*.298+Z*.705 for v in range(11)]
    Q=[unit((v/10-.5)*2.38)*.365+Z*(.91+.152*sin(pi*v/10)) for v in range(11)]
    stool.sheet(P,Q,'Fiber',False,True)
    for p,q in zip(P,Q):stool.rod(p,q,.016,'Bamboo',5)
    stool.tube(Q,.031,'Darkwood',6)
    goods=Shape()
    for j,t in enumerate((-1.42,-.5,.5,1.42)):
        p=edge(t,.893);rz=theta+.30*t
        if j==0:seat=stool.done('FUR_06_shell_stool',c,o,p,'furnishings');seat.rotation_euler.z=rz
        else:echo(seat,p,rz)
        if j!=2:drink(goods,edge(t,.084,1.09),('Rust','Turquoise','Moss','Ivory')[j])
    goods.spindle(edge(.55,.03,1.09),[(0,.077),(.042,.127),(.109,.203),(.122,.207)],'Fiber',11)
    for k in range(6):goods.spindle(edge(.55,.03,1.209)+unit(k*pi/3)*.101,[(0,.039),(.041,.063),(.088,.044),(.099,.015)],('Rust','Moss','Bamboo')[k%3],7)
    goods.done('FUR_06_citrus_service',c,cat='furnishings')
    # Rattan lamps. Lantern cores are backed by separate review-only light sources.
    shade=Shape()
    shade.spindle(o,[(-.24,.056),(-.19,.129),(-.06,.185),(.084,.167),(.205,.073)],'Amber',10)
    for k in range(10):
        f=unit(k*2*pi/10)
        shade.tube([f*r+Z*z for r,z in ((.048,-.294),(.174,-.171),(.23,-.004),(.191,.148),(.071,.244),(.046,.32))],.013,'Darkwood',5)
    for z,r in ((-.281,.068),(.308,.065)):
        shade.cyl(o,z-.036,z+.038,r,'Brass',9)
    s=Shape()
    for j,t in enumerate((-1.44,-.57,.43,1.41)):
        top=shell(.34+j*.102,.586)
        p=V(top.x,top.y,(2.55,2.78,2.47,2.59)[j])
        s.rod(p+Z*.3,top,.01,'Darkwood',5)
        if j==0:orig=shade.done('FUR_06_rattan_orb',c,o,p,'furnishings')
        else:echo(orig,p)
        lamp('Honeycomb',p-.27*Z,52,3,.34,L)
    s.done('ARC_06_lantern_leads',c)
    a=Shape()
    p=[edge(t/6*4.2-2.1,.365,1.09) for t in range(7)]
    q=[edge(t/6*4.2-2.1,-.365,1.09) for t in range(7)]
    a.slab(p+q[::-1],1.09,'Teak');a.low(bp(-1.012,0,1.27),.52,3.75,2.54,'Teak',theta)
    a.done('COL_06_bar',coll,cat='proxy',hidden=True)

def loungers(c,coll,L):
    # Recessed timber bed, articulated linen cushions and woven runner.
    bed=Shape();o=V(0,0)
    for k in (-1,1):
        bed.low(V(.43*k,0,.204),.097,2.29,.132,'Darkwood',bevel=.019)
        for q in (-1,1):
            bed.low(V(.43*k,.94*q,.086),.09,.153,.17,'Teak',bevel=.014)
            bed.low(V(.43*k,.94*q,.031),.094,.161,.056,'Brass')
    for i in range(15):bed.low(V(0,-1.041+i*.149,.296),1.039,.136,.063,'Teak')
    bed.low(V(0,.394,.416),.926,1.424,.182,'Linen',bevel=.055)
    a=.539;b=V(0,-.325,.431);up=V(0,sin(a),cos(a));away=V(0,-cos(a),sin(a))
    bed.low(b+away*.468-up*.115,.97,.934,.061,'Teak',bevel=.019,tilt=-a)
    bed.low(b+away*.468,.933,.946,.186,'Linen',bevel=.061,tilt=-a)
    bed.low(b+away*.73+up*.159,.764,.335,.165,'Ivory',bevel=.051,tilt=-a)
    for k in (-1,1):
        bed.rod(V(k*.43,-1.03,.317),b+away*.738-up*.126+X*k*.426,.037,'Brass',6)
        bed.rod(V(k*.49,-.24,.37),V(k*.49,-.24,.531),.025,'Bamboo',6)
        bed.rod(V(k*.49,.39,.374),V(k*.49,.39,.53),.023,'Bamboo',6)
        bed.low(V(k*.49,.086,.55),.089,.749,.062,'Teak',bevel=.017)
    bed.low(V(0,.731,.536),.994,.46,.062,'Rust',bevel=.015)
    for k in (-1,1):bed.low(V(0,.731+k*.149,.568),.961,.022,.004,'Ivory')
    # Folded bolster at the foot of each chaise
    bed.rod(V(-.321,.755,.659),V(.321,.755,.659),.092,'Ivory',12)
    for k in (-1,1):bed.rod(V(.246*k,.755,.659),V(.278*k,.755,.659),.094,'Turquoise',12)
    # Piped seat and headrest seams.
    for center,w,d,tilt,k in [(V(0,.394,.414),.936,1.428,0,'Ivory'),(b+away*.468,.94,.957,-a,'Ivory'),(b+away*.73+up*.159,.772,.348,-a,'Rust')]:
        p=V(0,cos(tilt),sin(tilt));v=w*.5;q=d*.5;u=.047
        path=[center+x*X+y*p for x,y in [(-v+u,-q),(v-u,-q),(v,-q+u),(v,q-u),(v-u,q),(-v+u,q),(-v,q-u),(-v,-q+u)]]
        bed.tube(path,.0065,k,5,False,True)
    orig=bed.done('FUR_06_sunlounger',c,o,V(6.47,-.555),'furnishings');orig.rotation_euler.z=.269
    echo(orig,V(8.52,-.061),.434)
    table=Shape()
    table.spindle(o,[(0,.329),(.067,.352),(.233,.216),(.399,.32)],'Bamboo',12)
    for k in range(12):
        u=unit(k*pi/6)
        table.tube([u*.347+Z*.04,u*.23+Z*.235,u*.318+Z*.398],.016,'Darkwood',5)
    table.cyl(o,.393,.468,.383,'Teak',17);table.cyl(o,.415,.435,.388,'Brass',17)
    drink(table,V(.21,.068,.468),'Rust');drink(table,V(-.023,.14,.468))
    table.low(V(-.08,-.139,.488),.273,.195,.038,'Moss',-.244)
    table.low(V(-.08,-.139,.512),.255,.19,.019,'Linen',-.244)
    table.done('FUR_06_sun_table',c,o,V(7.49,-.341),'furnishings')
    v=Shape();v.low(V(7.49,-.341,.34),3.03,2.21,.68,'Teak',.316)
    v.done('COL_06_loungers',coll,cat='proxy',hidden=True)

def fixtures(c,coll,L):
    # Carved torch feet. Offset flame tips keep the flame silhouette asymmetric.
    a=Shape();o=V(0,0)
    a.spindle(o,[(0,.224),(.067,.234),(.156,.194),(.303,.118)],'Stone',8)
    a.spindle(o,[(.245,.123),(.368,.096),(.461,.074),(1.24,.061),(1.355,.121)],'Bamboo',8)
    for h in (.348,.413,1.183,1.235):a.cyl(o,h,h+.033,.109 if h<1 else .089,'Brass',8)
    a.spindle(o,[(1.29,.064),(1.39,.12),(1.536,.164),(1.58,.165)],'Darkwood',10)
    a.cyl(o,1.54,1.59,.189,'Brass',11)
    for t in steps(8):
        b=unit(t*2*pi)
        a.tube([b*.065+Z*1.212,b*.179+Z*1.418,b*.198+Z*1.559,b*.176+Z*1.67],.014,'Brass',5)
    a.tube([V(0,0,1.569),V(0,0,1.693),V(-.034,0,1.827),V(.039,.021,1.952),V(.027,.062,2.082)],[.081,.131,.079,.044,.002],'Amber',8)
    for t in steps(4):
        b=unit(t*2*pi)
        a.tube([b*.086+Z*1.589,b*.108+Z*1.678,b*.112+Z*1.761,b*.054+Z*(1.858+.062*cos(t*2*pi))],[.034,.047,.031,.002],'Seed',5)
    for j,(x,y) in enumerate([(-4.24,5.95),(4.17,6),(-8.22,-3.44),(8.37,-3.25),(9.57,1.63),(-7.86,-1.585)]):
        p=V(x,y)
        if not j:orig=a.done('FUR_06_brazier',c,o,p,'furnishings')
        else:echo(orig,p,j*2.372)
        lamp('Tiki',p+Z*1.891,55,1.4,.266,L)
    # Copper rubbed petrified wood troughs set back from the bridge fans.
    f=Shape()
    for x,y,d,h in [(-2.77,-5.789,.426,.29),(2.72,-5.589,.389,.34),(9.67,-1.74,.467,.4),(-9.683,-2.1,.436,.413),(-7.51,5.7,.452,.46),(9.96,3.09,.33,.37),(5.37,6.35,.304,.22)]:
        p=V(x,y)
        f.spindle(p,[(0,d*.78),(.047,d*.896),(h-.041,d),(h,d*.963)],'Stone',10)
        f.cyl(p,h-.093,h-.072,d*1.009,'Brass',10)
        f.cyl(p,h,h+.019,d*.939,'Moss',10)
    f.done('FUR_06_pebble_troughs',c,cat='furnishings')

def build():
    root=group('SS06 | Rill terrace')
    coll=group('06 • simplified collision',root)
    lights=group('06 • offline lighting',root)
    for name,fn in [('Overflow & structure',footprint),('Geothermal bath',spa),('Tea counter & vault',bar),('Sunbeds',loungers),('Fire & planting',fixtures)]:
        fn(group('06 • '+name,root),coll,lights)
    guides=group('06 • use zones',root)
    def marker(name,p,rotation=0):
        ob=bpy.data.objects.new('INT_06_'+name,None);guides.objects.link(ob)
        ob.location=p;ob.empty_display_type='ARROWS';ob.empty_display_size=.24
        ob.rotation_euler.z=rotation;ob.hide_render=True;ob['zone']='SS-06'
        return ob
    for j,(loc,angle) in enumerate(((V(6.47,-.555,.514),.269),(V(8.52,-.061,.514),.434))):
        marker('Sunbed_'+str(j+1),loc,angle)['orientation']='Feet toward +Y'
    for j,t in enumerate((-1.42,-.5,.5,1.42)):
        loc=bp(2.043-.145*t*t,t,.846);angle=atan2(F.y,F.x)+.30*t+pi*.5
        marker('Stool_'+str(j+1),loc,angle)['orientation']='Feet toward +Y'
    marker('Wet_entry',V(1.34,-3.16))
    marker('Bath_approach',V(5.39,1.077),-.45)
    v=Shape();v.low(V(1.34,-3.16,1.3),1.6,1.54,2.6,'Teak')
    v.done('INT_06_Wet_reserve',guides,cat='proxy',hidden=True)
    return root
