"""SS-11. The rain garden. Local south-east shelf, metre units, true north +Y.
A family of ridged luminous epiphytes, dew cups and pendulous rain bells.
Mesh-linked clusters use shared albedo and emission colours on the vertices.
"""
from math import pi, sin, cos, ceil, sqrt, exp, atan2
from mathutils import Vector
from random import Random
from mathutils.bvhtree import BVHTree
import bpy
tau=pi*2
v=lambda x=0,y=0,z=0: Vector((x,y,z))
pol=lambda t,r=1,h=0:v(cos(t)*r,sin(t)*r,h)
Z=v(0,0,1); Y=v(0,1,0); X=v(1,0,0)
u=lambda point:point.normalized()
cross=lambda a,b:a.cross(b)
mix=lambda a,b,t:a+(b-a)*t
seq=lambda n:[j/n for j in range(n+1)]
ang=lambda n:[tau*j/n for j in range(n)]
rgb=lambda s:tuple(((int(s[k:k+2],16)/255+.055)/1.055)**2.4 for k in (0,2,4))
mul=lambda a,f:tuple(t*f for t in a)
blend=lambda a,b,t:tuple(mix(i,j,t) for i,j in zip(a,b))
cold=rgb('15faff');mint=rgb('37ffb4');blue=rgb('3382ff');ice=rgb('acf7ff')
iris=rgb('9242ff');pink=rgb('fc36b5');peach=rgb('ffb443');lilac=rgb('E1AEFF')
pine=rgb('0b534b');bud=rgb('e0e666');jade=rgb('51A543');deep=rgb('114539')
indigo=rgb('342966');celadon=rgb('57DBC3');tangerine=rgb('FF6523');plum=rgb('792156')
black=(0,0,0)
def pathline():
    bends=[
        [(-7,0),(-4.68,0),(-4.08,-1.99),(-1.74,-2.72)],
        [(-1.74,-2.72),(-.86,-2.995),(1.19,-3.19),(2.13,-2.98)],
        [(2.13,-2.98),(3.71,-2.63),(4.69,-1.73),(4.69,-.26)],
        [(4.69,-.26),(4.69,1.27),(3.57,2.55),(2.03,2.6)],
        [(2.03,2.6),(1.12,2.63),(-.39,2.43),(-1.57,2.6)],
        [(-1.57,2.6),(-3.28,2.846),(-4,4.14),(-4,6)]]
    pts=[]
    for bend in bends:
        a,b,c,d=[v(*p) for p in bend]
        for t in seq(18)[:-1]:
            w=1-t
            pts.append(tuple(a*w**3+3*b*w*w*t+3*c*w*t*t+d*t**3))
    return pts+[(-4,6,0)]
def make_shader():
    k='MAT_Garden'
    if k in bpy.data.materials:return
    mat=bpy.data.materials.new(k);mat.use_nodes=True
    mat['night']=18.;mat.diffuse_color=(.023,.19,.16,1.)
    nt=mat.node_tree;n=nt.nodes;add=n.new;link=nt.links.new
    bs=n.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.39
    bs.inputs['Specular IOR Level'].default_value=.28
    bs.inputs['Emission Strength'].default_value=.05
    def vertex(layer,x,y):
        node=add('ShaderNodeVertexColor');node.layer_name=layer;node.location=(x,y)
        return node.outputs[0]
    al=vertex('Petal',-870,680);glow=vertex('Luciferin',-870,315)
    tc=add('ShaderNodeTexCoord');tc.location=(-1210,-70)
    f=add('ShaderNodeTexNoise');f.location=(-890,20);f.inputs['Scale'].default_value=31.;f.inputs['Detail'].default_value=3.2;f.inputs['Roughness'].default_value=.7
    link(tc.outputs['Object'],f.inputs['Vector'])
    ramp=add('ShaderNodeValToRGB');ramp.location=(-620,-25)
    ramp.color_ramp.elements[0].position=.22;ramp.color_ramp.elements[0].color=(.23,.28,.38,1.)
    ramp.color_ramp.elements[1].position=.76;ramp.color_ramp.elements[1].color=(1,1,1,1)
    link(f.outputs['Fac'],ramp.inputs[0])
    for y,cc,fac,name in [(660,al,.78,'Base Color'),(390,glow,.54,'Emission Color')]:
        tint=add('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=fac;tint.location=(-298,y)
        link(cc,tint.inputs[1]);link(ramp.outputs[0],tint.inputs[2]);link(tint.outputs[0],bs.inputs[name])
    bump=add('ShaderNodeBump');bump.location=(-292,-30);bump.inputs['Strength'].default_value=.19;bump.inputs['Distance'].default_value=.015
    link(f.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
class Piece:
    def __init__(self):
        self.pts=[];self.faces=[];self.tags=[];self.base=[];self.lum=[]
    def pt(self,p,c=deep,e=black):
        self.pts.append(tuple(p));self.base.append(c);self.lum.append(e);return len(self.pts)-1
    def face(self,ids,key='Garden'):
        self.faces.append(tuple(ids));self.tags.append(key)
    def fan(self,P,key):
        self.face([self.pt(p) for p in P],key)
    def connect(self,A,B,key='Garden',close=False,flip=False):
        for i in range(0 if close else 1,len(A)):
            f=(A[i-1],A[i],B[i],B[i-1])
            self.face(f[::-1] if flip else f,key)
    def tube(self,pts,R,key='Garden',sides=5,C=deep,E=black,cap=False):
        prev=None
        for i,p in enumerate(pts):
            t=i/(len(pts)-1)
            T=u(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)])
            A=u(cross(T,Y if abs(T.y)<.89 else X)) if i==0 else u(A-T*A.dot(T))
            B=cross(T,A)
            r=R(t) if callable(R) else R;c=C(t) if callable(C) else C;e=E(t) if callable(E) else E
            row=[self.pt(p+(A*cos(q)+B*sin(q))*r,c,e) for q in ang(sides)]
            if prev:self.connect(prev,row,key,True)
            elif cap:self.face(row[::-1],key)
            prev=row
        if cap:self.face(prev,key)
    def bead(self,p,r,c,e,L=1.,sides=5,tilt=Z):
        T=u(tilt);A=u(cross(T,Y if abs(T.y)<.93 else X));B=cross(T,A)
        a=self.pt(p-T*r*L,c,e);b=self.pt(p+T*r*L,c,e)
        row=[self.pt(p+(A*cos(q)+B*sin(q))*r,c,e) for q in ang(sides)]
        for i,j in zip(row[-1:]+row,row):
            self.face([a,j,i]);self.face([i,j,b])
    def publish(self,title,col,location=None,smooth=True):
        mesh=bpy.data.meshes.new(title);mesh.from_pydata(self.pts,[],self.faces);mesh.update()
        colours=list(dict.fromkeys(self.tags))
        for s in colours:mesh.materials.append(bpy.data.materials['MAT_'+s])
        for f,m in zip(mesh.polygons,self.tags):f.material_index=colours.index(m);f.use_smooth=smooth
        if 'Garden' in colours:
            for layer,vals in [('Petal',self.base),('Luciferin',self.lum)]:
                attr=mesh.color_attributes.new(name=layer,type='FLOAT_COLOR',domain='POINT')
                attr.data.foreach_set('color',[x for c in vals for x in (*c,1.0)])
        ob=bpy.data.objects.new(title,mesh);col.objects.link(ob)
        if location!=None:ob.location=location
        if title.startswith('COL_'):ob.hide_render=True;ob.display_type='WIRE'
        return ob
def subgroup(title,parent=None):
    g=bpy.data.collections.new(title);(parent if parent else bpy.context.scene.collection).children.link(g);return g
def rockform(g,p,rng,r,h,key='Stone',n=8,angle=0,l=1.0):
    dirs=ang(n);shape=[rng.uniform(.83,1.12) for a in dirs];prev=None
    for j,(z,k) in enumerate([(-.74,.72),(-.12,1),(.31,.92),(.5,.47)]):
        row=[]
        for q,m in zip(dirs,shape):
            u=pol(q+.18*j,r*m*k);u.y*=l;u.z=h*(z+rng.uniform(-.045,.045))
            row.append(g.pt(p+v(u.x*cos(angle)-u.y*sin(angle),u.y*cos(angle)+u.x*sin(angle),u.z)))
        if prev:g.connect(prev,row,key,True)
        else:g.face(row[::-1],key)
        prev=row
    g.face(prev,key)
def paving(shelf,walk,col,rng):
    P=list(map(Vector,pathline()))
    length=[0]
    for p,q in zip(P,P[1:]):length.append(length[-1]+(q-p).length)
    def ev(D):
        for k,(a,b) in enumerate(zip(length,length[1:])):
            if D<=b+.00001:
                r=(D-a)/(b-a)
                p=P[k].lerp(P[k+1],r)
                d1=P[k+1]-P[max(0,k-1)];d2=P[min(k+2,len(P)-1)]-P[k]
                return p,X if D==0 else (Y if D>=length[-1]-.00001 else u(d1.normalized().lerp(d2.normalized(),r)))
        return P[-1],v(0,1)
    width=1.425;deck=Piece();slab=Piece();beds=Piece();kerb=Piece();hull=Piece()
    n=ceil(length[-1]/.34);dist=length[-1]/n;stops=[ev(j*dist) for j in range(n+1)]
    def rim(p,d,sign):return p+cross(Z,d)*width*sign
    old=None
    for j,(p,d) in enumerate(stops):
        a,b=rim(p,d,1),rim(p,d,-1)
        row=[slab.pt(a),slab.pt(b)]
        if j:
            c,d0=stops[j-1];left=rim(c,d0,1);right=rim(c,d0,-1)
            slab.connect(old,row,'Stone')
            # Timber slats follow each fan-shaped turn. Narrow chamfers catch the sunlight.
            pts=[left.lerp(a,.012),right.lerp(b,.012),b.lerp(right,.012),a.lerp(left,.012)]
            mid=sum(pts,v())*.25
            top=[deck.pt(mix(p,mid,.018)) for p in pts]
            lo=[deck.pt(p-Z*.016) for p in pts];lo2=[deck.pt(p-Z*.126) for p in pts]
            key='Teak' if j%11 else 'Darkwood'
            deck.face(top,key);deck.connect(lo,top,key,True);deck.connect(lo2,lo,'Darkwood',True)
            beds.fan([left-Z*.022,right-Z*.022,b-Z*.022,a-Z*.022],'Darkwood')
        old=row
    for sgn in [-1,1]:
        P0=[p+cross(Z,d)*sgn*1.485-Z*.051 for p,d in stops]
        kerb.tube(P0,.087,'Darkwood',7)
        kerb.tube([p+Z*.08 for p in P0],.015,'Brass',4)
        for k,(p,d) in enumerate(stops):
            if k%4==2:
                l=cross(Z,d)*sgn
                kerb.tube([p+l*1.388-Z*.009,p+l*1.388+Z*.004],.024,'Brass',6,cap=True)
        under=[rim(p,d,sgn)-.109*Z for p,d in stops]
        beds.tube(under,.11,'Bamboo',6)
    wood=deck.publish('ARC_11 | merbau fan boards',walk,smooth=False).data
    # Align timber grain across the walk on every board, including each wedge in a bend.
    layer=wood.uv_layers.new(name='Heartwood metres')
    for i,l in enumerate(wood.loops):
        j=l.vertex_index//12
        p,d=stops[j]
        q=wood.vertices[l.vertex_index].co-p
        layer.data[i].uv=(q.dot(cross(Z,d))+.17*j,q.dot(d)+q.z+.731*j)
    slab.publish('COL_11 | continuous garden walking ribbon',col,smooth=False)
    kerb.publish('ARC_11 | live edge and brass pins',walk);beds.publish('ARC_11 | recessed dark joists',walk)
    # Weathered volcanic plinth, deepest below the path and raised at its edges.
    rng2=Random(217)
    N=44;steps=ang(N)
    prev=None
    for r,z in [(.53,-7.0),(.78,-3.2),(.96,-1.34),(1,-.48),(.98,-.19),(.82,-.15),(.50,-.15),(.22,-.19)]:
        row=[]
        for k,t in enumerate(steps):
            radial=r*(1+.045*sin(4*t+.4)+.02*sin(9*t)+.013*cos(6*t))
            p=v(8.7*radial*cos(t),7.15*radial*sin(t),z+rng2.uniform(-.07,.012))
            p.x=max(-7.05,p.x);p.y=min(6.06,p.y)
            row.append(hull.pt(p))
        if prev:hull.connect(prev,row,'Moss' if z>-.21 else 'Stone',True)
        prev=row
    hull.face(row,'Moss')
    hull.publish('ENV_11 | volcanic spur',shelf)
    return P

# A folded, curving lamina. Position, turn, lip and veins can be set independently.
def leaf(g,origin,q,run,lift,hump,width,c,glow,steps=6,twist=.45,vein=False,fold=.28,droop=0):
    previous=None
    side=pol(q+pi/2);normal=pol(q);mid=[]
    for i,t in enumerate(seq(steps)):
        k=sin(t*pi);w=width*(.014+k**.69*(.7+.53*t))
        d=q+twist*(.9*t-.2)
        p=origin+pol(d,run*t,lift*t+k*hump-droop*t**4)
        mid.append(p);row=[]
        for j in ([-1,-.22,0,.22,1] if vein else [-1,0,1]):
            C=c(t,j);E=glow(t,j)
            row.append(g.pt(p+(side*j+Z*(fold*abs(j)+.19*j*sin(t*5+q)))*w,C,E))
        if previous:g.connect(previous,row,flip=True)
        previous=row
    if vein:
        g.tube([p+.004*Z for p in mid],lambda t:.002+width*.046*(1-t),sides=3,C=lambda t:c(t,0),E=lambda t:mul(glow(t,0),4.2))
    return mid

def parasol(rad,H,tone,heart,tip,n,seed):
    rng=Random(seed);g=Piece();Q=ang(n);a=rng.uniform(-pi,pi)
    # Funnel top and deeply fluted calyx below, uninterrupted along the scallop.
    center=v(.11*rad,-.13*rad,H)
    def shell(q,r,h):
        rad0=rad*r*(1+.044*sin(3*q)+.024*cos(7*q)+.03*sin(n*q/4))
        z=h+.145*r*sin(q+.4)+r*r*(.074*cos(4*q-.91)+.046*sin(7*q-.5)+.038*sin(q*n/4))
        return center+pol(q,rad0,z*rad)
    last=None
    for j,(r,h,gl,c) in enumerate([
        (.03,.12,1.7,heart),(.15,.139,1.5,heart),(.32,.238,.83,tone),
        (.6,.33,.32,tone),(.9,.367,.14,indigo),(1,.346,.33,tip),
        (.965,.302,.66,tone),(.72,.205,.22,indigo),(.43,.039,.53,tone),
        (.245,-.119,1.25,tone),(.18,-.207,2.2,heart),(.13,-.239,3.8,heart),(.05,-.196,1.7,heart)
    ]):
        row=[]
        for i,q in enumerate(Q):
            fluted=1 if i%4==1 else .54 if i%2==0 else .16
            C=blend(c,tip,.17*fluted);E=mul(blend(c,tone,.11),gl*(.18+1.17*fluted))
            row.append(g.pt(shell(q,r,h),C,E))
        if last:g.connect(last,row,close=True,flip=True)
        else:g.face(row)
        last=row
    g.face(last[::-1])
    # Illuminated lines on the folded underside, like the capillaries of a ray.
    for i,q in enumerate(Q):
        if i%2==0:continue
        pp=[shell(q,r,h) for r,h in [(.09,-.228),(.188,-.213),(.25,-.121),(.43,.034),(.72,.2),(.962,.297)]]
        g.tube(pp,lambda t:rad*(.014-.011*t),sides=3,C=tone,E=lambda t:mul(blend(heart,tip,t),(.72 if i%4==3 else 2.25)*(1-.4*t)))
        if i%4==1:
            for k in range(3):
                t=.56+k*.094
                p=mix(pp[3],pp[4],t)-Z*.018*rad+pol(q+1.57,rad*.034)
                g.bead(p,.006*rad,ice,mul(heart,3.4),1.22,4)
    # Recurved trunk, dark next to the descending filament skirts.
    def axis(t):return v(.04,-.05,-.24)+pol(t*5.4+a,.14*rad*sin(pi*t))+t*(center-Z*(.185*rad))
    d=seq(14)
    g.tube([axis(t) for t in d],lambda t:rad*(.044+.094*(1-t)**6+.016*t**4),sides=9,C=lambda t:blend(deep,indigo,t),E=lambda t:mul(blue,.035*t**2))
    for j in range(5):
        P=[axis(t)+pol(j*2.41+2.5*t,rad*(.054+.24*(1-t)**6)) for t in d]
        g.tube(P,lambda t:rad*(.007+(1-t)**4*.053),sides=4,C=pine,E=lambda t:mul(cold,.032+.23*t**5))
    # Trails of light curve outward, then fall under gravity.
    for i,q in enumerate(ang(n-7)):
        count=9
        length=(.71+.58*abs(sin(q*2.5)))*rng.uniform(.38,1.32)
        length=min((H-2.24)/rad-.21,length) if rad>1.3 else length
        initial=shell(q,.166,-.198)
        hue=blend(tip,tone,rng.uniform(.15,.8));base=rng.uniform(.10,.35)
        pts=[]
        for t in seq(count):
            sway=.084*sin(pi*t*1.4)+.052*sin(5*t+q*3)*t
            p=initial+pol(q+sway,rad*(base*sin(pi*t*.94)+.14*t),rad*(.052*sin(2*pi*t)-t*length))
            pts.append(p)
        g.tube(pts,lambda t:rad*.0047*(1.18-.81*t),sides=3,C=hue,E=lambda t:mul(blend(heart,hue,t**.52),.57+2.6*(1-t)**5))
        if i%3:
            g.bead(p,.0105*rad,ice,mul(hue,4.9),2,4,pts[-2]-p)
        if i%5==0:
            for p in pts[2:6]:g.bead(p,.0064*rad,lilac,mul(heart,4.5),1.4,4)
    return g

def blossom(hue,core,size,seed):
    g=Piece();rng=Random(seed)
    shift=pol(1.3*seed,size*.27);base=v(0,0,-.3)
    p=shift+Z*size
    g.tube([base,base+Z*.22,shift*1.36+Z*size*.51,shift*.84+Z*size*.75,p],lambda t:.016+size*.028*(1-t),sides=5,C=pine,E=mul(blue,.038))
    for j in range(10):
        q=2.39996*j;f=(1-j/16)*size
        lift=(.14+j*.046+rng.uniform(-.13,.1))*size
        leaf(g,base+Z*.165,q,f*rng.uniform(.5,.84),lift,.19*f,.135*f,
            lambda t,k:blend(pine,jade if k else celadon,t*.82),lambda t,k:mul(cold,t**2*(.02 if k else .23)),steps=5,twist=rng.uniform(-.62,.62),fold=.4)
    for j in range(11):
        outside=j<6;q=(tau*j/(6 if outside else 5))+(.0 if outside else .37)
        scale=size*rng.uniform(.72,1.15)
        f=scale*(.54 if outside else .365)
        def al(t,k):return blend(blend(core,hue,min(1,t*2.8)),lilac,t**4*.26 if k else .33)
        def em(t,k):return mul(al(t,k),(.046+.36*abs(t-.52)**.5+.96*(1-t)**4) if k else .51)
        leaf(g,p,q,f,(.1 if outside else .39)*scale,.14*size,.123*scale,al,em,steps=9,twist=.29,vein=True,fold=.53,droop=scale*(.165 if outside else .12))
    for q in ang(8):
        p2=p+pol(q,.112*size,rng.uniform(.155,.278)*size)
        g.tube([p,mix(p,p2,.43)+Z*.03,p2],lambda t:size*(.014-.009*t),sides=3,C=core,E=mul(core,1.6))
        g.bead(p2,.018*size,ice,mul(core,4.0),1.44,5)
    return g

def seed_pods():
    g=Piece()
    for q,h in [(1.0,1.26),(4.15,.91),(3.28,.66)]:
        o=pol(q,.37,h)
        g.tube([v(0,0,-.36),v(0,0,.35),pol(q,.27,h*.59),o],lambda t:.034-.016*t,sides=6,C=deep,E=mul(blue,.034))
        prev=None
        for r,z,gl in [(.02,-.036,.14),(.115,.049,.45),(.174,.267,1.3),(.149,.42,1.48),(.094,.496,.89),(.021,.543,.37)]:
            row=[]
            for i,a in enumerate(ang(15)):
                hue=blend(tangerine,peach,gl*.67)
                row.append(g.pt(o+pol(a+z,r*(.9 if i%3==0 else 1),z),hue,mul(hue,gl*(.34 if i%3==0 else 1.54))))
            if prev:g.connect(prev,row,close=True)
            else:g.face(row[::-1])
            prev=row
        g.face(row)
        for a in ang(5):
            pts=[o+pol(a+z,r,z) for r,z in [(.008,-.032),(.117,.049),(.172,.267),(.15,.42),(.093,.496),(.012,.543),(.0,.607)]]
            g.tube(pts,lambda t:.014-.012*t,sides=3,C=pine)
            leaf(g,o,a,.24,.24,.017,.055,lambda t,j:blend(pine,jade,t),lambda t,j:mul(mint,t*.08),steps=4,twist=.41,fold=.77)
    g.pts=[tuple(Vector(x)*.83) for x in g.pts]
    return g

def mycelia(color,rng):
    g=Piece()
    for j in range(6):
        q=j*2.399;h=rng.uniform(.24,.64)*(1-j*.064)
        foot=pol(q,.063*j,-.27)
        cap=foot+pol(q,.22*h,h+.27)
        g.tube([foot,mix(foot,cap,.65)+pol(q,h*-.14),cap],lambda t:h*(.053+.09*(1-t)**3),sides=5,C=celadon,E=lambda t:mul(color,.12+t**4*.76))
        last=None
        for z,r,gl in [(-.04,.037,.55),(.016,.278,2.55),(.08,.265,.86),(.209,.15,.31),(.24,.05,.16)]:
            row=[g.pt(cap+pol(a,r*h,h*(z+.027*sin(a*3+q))),blend(color,indigo,.22),mul(color,gl*(1+.38*cos(a*4)))) for a in ang(10)]
            if last:g.connect(last,row,close=True)
            else:g.face(row[::-1])
            last=row
        g.face(row)
        for a in ang(5):
            g.bead(cap+pol(a,.193*h,.171*h+.027*h*sin(a*3+q)),.017*h,ice,mul(ice,2.5),1,4)
    return g

def bromelia(size,tint,seed):
    g=Piece();rng=Random(seed)
    for i in range(25):
        t=i/25;q=2.399*i;r=size*(1-.83*t)*rng.uniform(.71,1)
        glow=rng.uniform(.22,.8)
        al=blend(pine,tint,.41)
        def col(x,k):return blend(deep,(al if k else tint),x**.62)
        def em(x,k):return mul(tint,glow*x**1.42*(.093 if k else .63))
        leaf(g,-.27*Z,q,r,size*(.26+t)+.13,.29*r,.084*size*(1-.48*t),col,em,steps=6,twist=rng.uniform(-.52,.35),vein=i%7==0,fold=.67,droop=.09*r)
    return g

def coral(tint,seed):
    # A mass of fine statoliths reads as a luminous turf from a distance.
    rng=Random(seed);g=Piece()
    for j in range(31):
        q=j*2.399;f=sin(j*2.74)*.11+.31
        t=sqrt(j/31)
        p=pol(q,t*.55,-.29)
        a=q+rng.uniform(-1,1);H=f*(1-.53*t)
        C=blend(tint,blue,rng.random()*.46);br=rng.uniform(.48,1.21)
        P=leaf(g,p,a,.16+f*.18,.28+H,.057,rng.uniform(.034,.075),lambda x,k:blend(pine,C,x),lambda x,k:mul(C,x**4*br*(.27 if k else 1.22)),steps=3,twist=.1,fold=.42)
        if j%3==0:g.bead(P[-1],.012,ice,mul(C,2.18),1.32,4)
    return g

def colony(g,title,col,centres,rng):
    original=None
    for p in centres:
        if original is None:original=ob=g.publish(title,col,p)
        else:
            ob=bpy.data.objects.new(title,original.data);col.objects.link(ob);ob.location=p
        ob.rotation_euler.z=rng.uniform(0,tau)
    return original

def lichen(rng,rad,h):
    g=Piece();n=11
    directions=ang(n);shape=[rng.uniform(.84,1.08) for q in directions];prev=None
    for z,r in [(-.91,.65),(-.34,1),(.24,.94),(.61,.82),(.78,.48),(.8,.19)]:
        row=[]
        for a,f in zip(directions,shape):
            p=pol(a+.48*z,f*rad*r,h*(z+rng.uniform(-.062,.056)));p.y*=.76
            b=rng.random()
            row.append(g.pt(p,blend(deep,jade,b**2*.76),mul(blend(mint,blue,b),b**3*.39*max(z,0))))
        if prev:g.connect(prev,row,'Garden' if z>.6 else 'Stone',True)
        else:g.face(row[::-1],'Stone')
        prev=row
    g.face(row)
    for i in range(28):
        p=pol(i*2.399,sqrt(rng.random())*.48*rad,h*.77);p.y*=.76
        g.bead(p,rad*rng.uniform(.018,.058),mint,mul(mint,rng.random()*.73),1.26,4)
    return g

def curtain(rng):
    g=Piece()
    for j in range(7):
        p=pol(2.399*j,.09*j);L=rng.uniform(1.65,3.55)
        def xy(t):return p+pol(t*7+j,.1*t+.036,-L*t)
        g.tube([xy(t) for t in seq(8)],.012,sides=4,C=pine,E=lambda t:mul(blue,.24*t))
        for i in range(14):
            t=(i+.9)/15.2;q=j+i*2.96
            pt=xy(t);a=pol(q,.091,-.196);b=pol(q+pi/2,.037)
            k=blend(celadon,iris,t);gl=mul(k,.024+t**6*.63)
            mid=pt+a*.47
            zero=g.pt(pt,pine);tip=g.pt(pt+a,k,gl)
            row=[g.pt(mid-b,jade,mul(gl,.35)),g.pt(mid+pol(q,.048),pine,mul(gl,.79)),g.pt(mid+b,jade,mul(gl,.35))]
            for i in [1,2]:g.face((zero,row[i-1],row[i]));g.face((tip,row[i],row[i-1]))
        for t in [.85,.938,1.]:g.bead(xy(t),.021,lilac,mul(iris,1.95),1.9,4)
    return g

def build():
    rng=Random(612);make_shader()
    main=subgroup('11 • Rain garden')
    shelf=subgroup('11.1 | Lava and living moss',main)
    walk=subgroup('11.2 | Contour path',main)
    flowers=subgroup('11.3 | Rain cups and lanterns',main)
    caps=subgroup('11.4 | Parasol grove',main)
    ground=subgroup('11.5 | Understorey',main)
    vines=subgroup('11.6 | Vine canopy',main)
    col=subgroup('11.C | Walkable surface',main)
    P=paving(shelf,walk,col,rng)
    def dist(p):return sqrt(min((p.x-x.x)**2+(p.y-x.y)**2 for x in P))
    def grow(total,safe,spacing,edge=.19):
        pts=[]
        for i in range(total*79):
            p=v(rng.uniform(-6.73,8.1),rng.uniform(-6.3,5.76))
            if (p.x/(8.21-edge))**2+(p.y/(6.79-edge))**2>1 or dist(p)<safe:continue
            if any((p-q).length<spacing for q in pts):continue
            pts.append(p)
            if len(pts)==total:break
        return pts
    # Principal parasol and satellite colonies. Dark support stems are deliberately off-axis.
    colony(parasol(2.28,4.67,iris,lilac,pink,48,2),'VEG_11 | amethyst medusa',caps,
           [v(0,.02),v(4.24,4.27,-.14),v(2.68,-5.42,-.1)],rng)
    colony(parasol(1.29,3.69,blue,ice,iris,36,7),'VEG_11 | lapis medusa',caps,
           [v(1.52,.24),v(-4.82,-3.76),v(-1.58,4.87),v(6.86,1.19),v(-1.66,-5.35)],rng)
    colony(seed_pods(),'VEG_11 | firefly lanterns',flowers,
           [v(-4.97,2.06),v(2.51,-.06),v(1.18,5.08),v(-1,-5.53)],rng)
    for i,(hue,core,size,f) in enumerate([(pink,peach,.93,8),(blue,ice,.71,10),(iris,pink,1.23,7)]):
        centres=grow(f,1.62+.78*size,.98)
        centres.insert(0,[v(-.86,-.22),v(.71,-.5),v(-5.74,2.69)][i])
        colony(blossom(hue,core,size,i*3+5),'VEG_11 | star orchid • '+['fuchsia','cobalt','violet'][i],flowers,centres,rng)
    for i,(r,h,f) in enumerate([(.58,.51,23),(1.07,.79,11),(1.64,1.39,5)]):
        centres=grow(f,1.5+r,1.31*r)
        colony(lichen(rng,r,h),'ENV_11 | glow moss on basalt '+str(i+1),shelf,centres,rng)
    for i,(s,c,f) in enumerate([(.56,cold,24),(1.12,mint,13),(1.73,iris,7)]):
        colony(bromelia(s,c,52+i),'VEG_11 | sword fern '+str(i+1),ground,grow(f,1.58+s,1.22*s),rng)
    for i,hue in enumerate([cold,iris]):
        colony(mycelia(hue,rng),'VEG_11 | waxcaps '+str(i+1),ground,grow(11,2.14,1.28),rng)
    # Densest cover occurs near the path. It gradually softens into the surrounding forest.
    pts=grow(78,2.2,.66)
    for i,hue in enumerate([cold,mint,blue]):
        colony(coral(hue,i+31),'VEG_11 | sea glass turf '+str(i+1),ground,pts[i::3],rng)
    colony(torch_lily(),'VEG_11 | torch lily',flowers,[v(-1.83,.12),v(7.31,-.59),v(-3.16,-4.91),v(2.59,5.36),v(.25,4.98)],rng)
    colony(swirl(),'VEG_11 | azure fiddleheads',ground,grow(18,2.65,1.22),rng)
    # Root the mixed colonies just into the surface of the lava outcrops.
    vertices=[];faces=[]
    for ob in shelf.objects:
        if 'basalt' not in ob.name:continue
        off=len(vertices)
        vertices.extend(ob.rotation_euler.to_matrix()@q.co+ob.location for q in ob.data.vertices)
        faces.extend(tuple(i+off for i in p.vertices) for p in ob.data.polygons)
    bvh=BVHTree.FromPolygons(vertices,faces)
    for ob in [*ground.objects,*flowers.objects]:
        point,_,_,_=bvh.ray_cast(ob.location+Z*3,-Z,4)
        if point and point.z>-.17:ob.location.z=point.z+.135
    # A border of low, firefly-blue fringes, turned to follow the edge grain.
    for side in [-1,1]:
        blade=None
        for i in range(2,len(P)-2,3):
            d=u(P[i+1]-P[i-1]);p=P[i]+cross(Z,d)*side*1.92
            if dist(p)<1.82:continue
            if not blade:blade=ob=trail_tuft(303+side).publish('VEG_11 | sea lavender',ground,p)
            else:
                ob=bpy.data.objects.new('VEG_11 | sea lavender',blade.data);ground.objects.link(ob);ob.location=p
            ob.rotation_euler.z=atan2(d.y,d.x)+rng.uniform(-.17,.17)
    # Climbing festoons spanning pairs of mature trees.
    ropes=Piece();drops=[]
    for start,end,h in [((-6.95,3.75),(0,6.05),9.4),((0,6.05),(6.5,4.65),9.8),((6.5,4.65),(6.8,-4.75),10.5),((6.8,-4.75),(-5.4,-4.75),10.8),((-5.4,-4.75),(-6.95,3.75),9.7)]:
        for j in range(3):
            pts=[]
            for t in seq(15):
                p=mix(v(*start,h+.45*j),v(*end,h-.29*j),t)+pol(j*2.49,.49*sin(2*pi*t),-sin(pi*t)*(2.37+.4*j))
                pts.append(p)
            ropes.tube(pts,.068/(j+1),'Bark',5)
            if j==2:drops.extend(pts[4:13:5])
    ropes.publish('VEG_11 | liana swags',vines)
    colony(curtain(rng),'VEG_11 | climbing indigo bells',vines,drops,rng)
    return main

def torch_lily():
    g=Piece();rng=Random(840)
    # The lowest bracts arch down past the leaf tips. The spiral tightens into a spike.
    axis=lambda t:v(.13*sin(5*t),.09*sin(6*t),-.28+3.33*t)
    g.tube([axis(t) for t in seq(15)],lambda t:.069*(1.04-t**1.65),sides=7,C=lambda t:blend(deep,pink,t),E=lambda t:mul(lilac,1.58*t**3))
    for j in range(37):
        q=j*2.399963;f=j/36;t=.463+.526*f
        reach=.84*(1-f*.85)**.78*rng.uniform(.87,1.12)
        def shade(t,i):return blend(plum if i else pink,iris,t)
        def gl(t,i):return mul(blend(pink,lilac,t*.53),(.12+f*.41 if i else .56+.97*f)*(1-.7*t**3))
        leaf(g,axis(t),q,reach,.16+.19*f,.18*reach,.087*(1-f*.61),shade,gl,steps=6,vein=j%2==1,twist=.28,fold=.58,droop=.7*reach**2)
    for j in range(14):
        q=j*2.399963;f=j/14
        leaf(g,axis(.58*f),q,.89-.26*f,.61-.56*f,.43-.16*f,.16,
             lambda x,i:blend(pine,jade if i else mint,x*.71),lambda x,i:mul(cold,(.037 if i else .19)*x),steps=6,twist=.38,fold=.23,droop=.23)
    return g

def swirl():
    # Leaves grow in opposing, drooping pairs. Azure midribs pick out their curling edges.
    g=Piece();rng=Random(84)
    for j in range(3):
        q=2.4*j;H=rng.uniform(.81,1.76);r=rng.uniform(.5,.86)
        pts=[pol(q+t*.61,r*t**1.5,-.28+H*sin(t*1.88)) for t in seq(10)]
        g.tube(pts,lambda t:.024*(1.05-t),sides=4,C=pine,E=lambda t:mul(cold,t**2*.42))
        for i in range(3,10):
            p=pts[i];a=i/10
            for sign in [-1,1]:
                l=.29*(.5+sin(a*pi))*rng.uniform(.71,1.12)
                def paint(t,k):return blend(deep,celadon if not k else jade,t*.73)
                def glow(t,k):return mul(mint if j else blue,(.02 if k else .22)*t**1.6)
                leaf(g,p,q+sign*1.13+.61*a,l,.09*(.61-a),l*.4,l*.19,paint,glow,steps=4,twist=sign*-.52,fold=.31,droop=l*.41)
    return g

def trail_tuft(seed):
    rng=Random(seed);g=Piece()
    for i in range(14):
        x=rng.uniform(-.35,.35);y=rng.uniform(-.145,.14);q=rng.random()*tau
        tint=blend(blue,mint,rng.uniform(.13,1))
        h=.18+.26*rng.random()
        leaf(g,v(x,y,-.21),q,.108,.19+h,.057,.044,lambda t,k:blend(pine,celadon,t**3),
             lambda t,k:mul(tint,(.21 if k else .79)*t**3),steps=3,twist=.23,fold=.38,droop=.092)
    return g
