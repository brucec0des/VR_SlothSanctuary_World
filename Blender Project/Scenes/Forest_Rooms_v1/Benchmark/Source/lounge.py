"""Canopy Crown | The Seedwing, twin swing and hammock pavilion.

Local origin at the walking surface. Forward +Y, bearing axes +X. Coordinates
and interaction markers in metres. Run build() after installing MAT_*.
"""
import bpy
from math import cos, sin, pi, radians, copysign, tanh
from mathutils import Matrix, Vector as V

TAU = 2*pi
CX, CY = -1.2, -1.65
PIVOT = 3.65
SEATS = (-3.1, 0.7)
PORTS = ((4,5,0),(7,0,0))
ROUTES = [[(4,5,0),(4,1.7,0),(4,0,0),(7,0,0)],
          [(4,1.7,0),(.70,1.6,0),(-3.10,1.6,0)]] + [
          [(x,1.6,0),(x,.90,0)] for x in SEATS]


def samples(n):
    return [i/n for i in range(n+1)]


def spline(points, n=3):
    """Centrally differenced Hermite tangents, including end extensions."""
    p = list(map(V, points))
    p = [2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]
    path = []
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        for t in samples(n)[:-1]:
            path.append(b+(c-a)*(.5*t)+(a*2-b*5+c*4-d)*(.5*t*t)
                        +(-a+b*3-c*3+d)*(.5*t*t*t))
    return path+[p[-2]]


def collection(name, parent):
    item = bpy.data.collections.new(name)
    parent.children.link(item)
    return item


def marker(name, parent, loc, size=.16, shape='PLAIN_AXES', owner=None):
    item=bpy.data.objects.new(name,None)
    parent.objects.link(item)
    item.parent=owner
    item.location=loc
    item.empty_display_type=shape
    item.empty_display_size=size
    return item


class Mesh:
    """Accumulate mesh islands by construction assembly, preserving material slots."""
    def __init__(self):
        self.v, self.f, self.tags = [], [], []

    def face(self, indices, material, smooth=False):
        self.f.append(tuple(indices))
        self.tags.append((material, smooth))

    def strip(self, rows, material, closed=False, caps=False, smooth=True):
        start=len(self.v)
        width=len(rows[0])
        for r, row in enumerate(rows):
            self.v.extend(row)
            if not r:
                continue
            for i in range(width if closed else width-1):
                a=start+(r-1)*width+i
                b=start+(r-1)*width+(i+1)%width
                self.face((a,b,b+width,a+width), material, smooth)
        if caps:
            self.face(reversed(range(start,start+width)),material)
            self.face(range(len(self.v)-width,len(self.v)),material)

    def tube(self, path, radius, material, sides=6, section=1., cap=True):
        p=list(map(V,path))
        rings=[]
        for i,a in enumerate(p):
            axis=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized()
            if not i:
                normal=axis.orthogonal().normalized()
            else:
                normal=(normal-axis*axis.dot(normal)).normalized()
            cross=axis.cross(normal)
            r=radius(i/(len(p)-1)) if callable(radius) else radius
            rings.append([a+(normal*cos(j*TAU/sides)+cross*(section*sin(j*TAU/sides)))*r
                          for j in range(sides)])
        self.strip(rings, material, True, cap)

    def ring(self,c,rx,ry,r,mat,n=18,k=5,tilt=0):
        x,y,z=c
        self.tube([(x+rx*cos(a),y+ry*sin(a)*cos(tilt),z+ry*sin(a)*sin(tilt))
                   for a in (v*TAU for v in samples(n))],r,mat,k,cap=False)

    def puff(self,c,scale,mat,ex=.67,tilt=0,yaw=0,m=20,n=10,seam=None):
        """Soft furniture with a pulled-in centre, rounded seams and optional piping."""
        rot=Matrix.Rotation(yaw,3,'Z') @ Matrix.Rotation(tilt,3,'X')
        def power(x):
            return copysign(abs(x)**ex,x)
        def point(a,b):
            x=power(cos(a))*power(cos(b))
            y=power(sin(a))*power(cos(b))
            z=power(sin(b))*(1-.22*(1-x*x)*(1-y*y))
            return V(c)+rot@V((scale[0]*x,scale[1]*y,scale[2]*z))
        self.strip([[point(TAU*i/m,(v-.5)*(pi-.012)) for i in range(m)]
                   for v in samples(n)], mat, True, True)
        if seam:
            self.tube([point(TAU*v,0) for v in samples(m)],.011,seam,4,cap=False)

    def slab(self, edge, z1, z2, material):
        self.strip([[(x,y,z) for x,y in edge] for z in (z1,z2)],
                   material, True, True, False)

    def emit(self,name,group,origin=(0,0,0),proxy=False):
        data=bpy.data.meshes.new(name)
        data.from_pydata([V(v)-V(origin) for v in self.v],[],self.f)
        slots={}
        for f,(mat,smooth) in zip(data.polygons,self.tags):
            if mat not in slots:
                slots[mat]=len(slots)
                data.materials.append(bpy.data.materials['MAT_'+mat])
            f.material_index=slots[mat]
            f.use_smooth=smooth
        data.update()
        obj=link(name,group,data,origin)
        if proxy:
            obj.hide_render=True
            obj.display_type='WIRE'
            obj.hide_set(True)
        return obj


def link(name,group,data,loc):
    o=bpy.data.objects.new(name,data)
    group.objects.link(o)
    o.location=loc
    return o


def platform(group, collision):
    # Contour CCW, with exact bridge thresholds left unrailed.
    rim1=[(7,1.5),(6.91,2.23),(6.74,3.12),(6.46,3.98),(6.07,4.63),(5.5,5)]
    rim2=[(2.5,5),(1.02,4.92),(-.6,4.75),(-2.45,4.47),(-4.15,4.03),
          (-5.35,3.55),(-6.21,2.84),(-6.83,1.96),(-7.13,.83),(-7.17,-.55),
          (-6.89,-2.02),(-6.27,-3.34),(-5.13,-4.58),(-3.71,-5.26),
          (-2.23,-5.61),(-.46,-5.72),(1.26,-5.66),(2.86,-5.43),
          (4.69,-5.03),(5.81,-4.32),(6.62,-3.26),(6.91,-2.33),(7,-1.50)]
    edge=rim1+rim2
    pad=Mesh()
    pad.slab(edge,-.20,0,'Darkwood')
    pad.emit('COL_Seedwing_Walk',collision,proxy=True)
    wood=Mesh()
    wood.slab(edge,-.27,-.028,'Darkwood')
    # Scribe each plank to the contour. Border hides the small end-grain overhang.
    def ends(y):
        ints=[x1+(x2-x1)*(y-y1)/(y2-y1)
              for (x1,y1),(x2,y2) in zip(edge,edge[1:]+edge[:1])
              if y1!=y2 and min(y1,y2)<=y<=max(y1,y2)]
        return min(ints),max(ints)
    for i in range(56):
        y0=-5.72+10.72*i/56+.0038
        y1=-5.72+10.72*(i+1)/56-.0038
        a,b=ends(y0)
        c,d=ends(y1)
        p, q=max(a,c),min(b,d)
        joints=[p+1.45+(i*1.27)%2.3+4.2*j for j in range(4)]
        for j in [x for x in joints if x<q-.5]:
            wood.slab([(a,y0),(j-.003,y0),(j-.003,y1),(c,y1)],-.045,0,'Teak')
            a=c=j+.003
        wood.slab([(a,y0),(b,y0),(d,y1),(c,y1)],-.045,0,'Teak')
    for rim in (rim1,rim2):
        for depth,r,mat in ((-.06,.104,'Bamboo'),(-.24,.158,'Darkwood'),
                            (-.21,.083,'Brass'),(-.41,.056,'Bamboo')):
            wood.tube([(x,y,depth) for x,y in rim],r,mat,7)
    wood.emit('ARC_Seedwing_ScribedTeak',group)
    rail=Mesh()
    for rim in (rim1,rim2):
        for level,r,mat in [(1.015,.066,'Bamboo'),(.925,.031,'Darkwood'),
                            (.17,.044,'Bamboo'),(.973,.014,'Amber')]:
            rail.tube([(x,y,level+.058*sin(x*1.8+y*.27)) for x,y in rim],r,mat,6)
        for i,(x,y) in enumerate(rim):
            height=1.02+.058*sin(x*1.8+y*.27)
            rail.tube([(x,y,-.32),(x,y,height)],.071,'Darkwood',6)
            rail.tube([(x,y,height-.17),(x,y,height-.09)],.082,'Brass',6)
        for (x,y),(u,v) in zip(rim,rim[1:]):
            for sign in [-1,1]:
                rail.tube([(x+(u-x)*t,y+(v-y)*t,.53+.349*sign*cos(pi*t*2))
                           for t in samples(6)],.018,'Rope',3,cap=False)
    rail.emit('ARC_Seedwing_KnottedRail',group)
    return edge


def rootwork(group):
    roots=Mesh()
    def branch(p,start,end):
        roots.tube(spline(p,3),lambda t:start*(1-t)**1.35+end,'Bark',7)
    # Wrap the two host trees below floor and feather into perimeter shoulders.
    for tree,side,base in [((-3.35,-6.35),-1,-5.55),((5.7,-5.3),1,3.14)]:
        x,y=tree
        branch([(x,y,-6.3),(x+.4*side,y+.95,-3.8),(base,y+1.8,-1.7),
                (base,-2,-.81),(base+.62*side,-.13,-.4),
                (base-.14*side,2.3,-.37),(base-.85*side,3.53,-.39)],.79,.13)
        branch([(x,y,-5.2),(x-side,y+1.35,-3.7),(x-2*side,-2,-1.9),
                (.33,.3,-.98),(-1.2,2.6,-.58),(-1.4,4.22,-.32)],.66,.12)
        branch([(x,y,-3.13),(x-side*.91,-4.4,-1.28),(base,-3.76,.38),
                (base-.09*side,-3.42,1.94),(base-.57*side,-3.22,3.07),
                (base-1.73*side,-3.12,4.38)],.43,.17)
        branch([(base,-3.74,.33),(base+.3*side,-2.79,.56),
                (base+.47*side,-2.02,1.13),(base+.18*side,-1.77,1.92),
                (base-.39*side,-1.65,3.02)],.23,.125)
    branch([(5.7,-5.3,-3.8),(5.42,-3.7,-1.82),(6.1,-1,-.9),
            (6.65,1.64,-.54),(5.9,3.9,-.2)],.53,.156)
    roots.emit('ENV_Seedwing_ButtressFans',group)


def canopy(group):
    framing=Mesh()
    skin=Mesh()
    lace=Mesh()
    # t runs from root to spine, u from open prow to rear eave.
    def petal(side,t,u):
        neck=(tanh(6.1*(t-.726))+1)/(1+tanh(6.1*(1-.726)))
        span=4.24+.65*sin(pi*t*1.5)-3.59*neck
        x=CX+side*span*(1-.128*u**3)+.43*t**4*(1-2*u)
        y=-.36-.41*(1-t)**2+1.22*t**4-(4.11+.68*t)*u-.33*sin(pi*u)
        z=-.09+(8.33-.47*sin(pi*u)-1.78*u*u)*t+.32*sin(TAU*t)+.12*side*sin(pi*t)
        return V((x,y,z))
    for s in (-1,1):
        # Alternating courses of plaited palm fibre and hardwood veneer.
        for j in range(6):
            a,b=j/6,(j+1)/6
            rows=[[petal(s,.394+.606*t,a+(b-a)*u) for t in samples(13)]
                  for u in samples(3)]
            skin.strip(rows if s<0 else rows[::-1],
                       ('Fiber','Teak','Fiber','Fiber','Teak','Fiber')[j])
        for j in range(7):
            u=j/6
            path=[petal(s,t,u) for t in samples(20 if j in (0,6) else 14)]
            r=.167 if j in (0,6) else .094
            framing.tube(path,lambda t:r*(1.28-.47*t),'Bamboo',7 if j in (0,6) else 5)
            if j in (0,6):
                framing.tube([p+V((0,.062 if j==0 else -.062,-.055))
                              for p in path],lambda t:r*(1.28-.53*t),'Darkwood',6)
        for t in (.115,.385,.725,.89):
            framing.tube([petal(s,t,u) for u in samples(8)],.082,'Darkwood',5)
        # Bias-laid, openwork fan at the sill. Heavier perimeter canopy edging
        # returns downward in a smaller ogee and hides the exposed end grain.
        for slope in (-1,1):
            for k in range(-3,9):
                a=max(0.,-k/3)
                b=min(1.,(9-k)/3)
                if b-a<.01:
                    continue
                path=[]
                for q in samples(4):
                    v=a+q*(b-a)
                    u=(k+3*v)/9
                    if slope==-1:
                        u=1-u
                    path.append(petal(s,.117+.267*v,u)+V((.013*s*slope,0,0)))
                lace.tube(path,.026,'Bamboo',3,cap=False)
        def inset(t,w):
            a=petal(s,t,0)
            return a + V((-s*.56*w*sin(pi*t),.22*w*sin(pi*t)-.18*t*t*w,-1.35*t**1.45*w))
        for i,w in enumerate((.27,.82,1.)):
            path=[inset(t,w) for t in samples(19)]
            framing.tube(path, (.045,.059,.103)[i],('Bamboo','Bamboo','Teak')[i],6)
        framing.tube([inset(t,.97)+V((0,.095,-.04)) for t in samples(20)],.017,'Amber',4)
        for i in range(16):
            a=.32+i*.042
            b=a+.042
            for sign in (-1,1):
                lace.tube([inset(a+t*(b-a),.535+sign*(2*t-1)*.29) for t in samples(2)],
                          .023,'Rope',3,cap=False)
        for k in range(5):
            # Raised mouldings, gently curved between the transverse ribs.
            t=.475+.104*k
            framing.tube([petal(s,t+.034*sin(pi*u),u)+V((-.043*s,0,-.03))
                          for u in samples(8)],.045,'Bamboo',5)
    framing.tube([petal(1,1,u) for u in samples(10)],.134,'Darkwood',7)
    # Suspended jewel in the split apex, carried by the outer brow.
    for side in (-1,1):
        framing.tube(spline([(-.79,.72,8.32),(-.82+.39*side,.84,7.77),
                             (-.85+.49*side,.84,7.23),(-.9+.25*side,.72,6.85),
                             (-.91,.67,6.72)],4),lambda t:.12-.075*t,'Darkwood',7)
        framing.tube(spline([(-.79,.72,8.32),(-.84+.52*side,.63,7.47),
                             (-.95+.91*side,.48,6.67),(-1.02+1.98*side,.13,6.00),
                             (-1.07+2.96*side,.015,5.36)],4),
                     lambda t:.107-.032*t,'Bamboo',7)
    framing.puff((-.865,.79,7.388),(.296,.248,.53),'Lagoon',1.23,m=12,n=8)
    framing.ring((-.865,.79,7.381),.302,.279,.019,'Brass',14,5)
    framing.emit('ARC_Seedwing_DoubleOgee',group)
    skin.emit('ARC_Seedwing_PalmWeave',group)
    lace.emit('ARC_Seedwing_BiasLattice',group)
    # Compression arch over both axles, with tendons flowing up into ribs.
    cr=Mesh()
    for s in (-1,1):
        def pt(x,z,y=CY):
            return (CX+s*x,y,z)
        beam=[pt(4.43,-.12),pt(4.26,1.56),pt(3.87,2.84),pt(3.18,3.57),
              pt(2.61,3.882),pt(1.90,3.964),pt(1.10,4.09),pt(.43,4.53),pt(0,5.53)]
        cr.tube(spline(beam,3),lambda t:.225-.103*t,'Teak',9)
        cr.tube(spline([(x,y+.126,z+.063) for x,y,z in beam],3),
                lambda t:.086-.039*t,'Bamboo',7)
        cr.tube(spline([pt(3.99,2.42),pt(3.82,3.38),pt(3.32,4.29),
                        pt(2.23,5.19),pt(.82,6.19),pt(.036,7.26)],3),
                lambda t:.138-.068*t,'Bamboo',7)
        cr.tube(spline([pt(2.76,3.76),pt(2.11,4.23),pt(1.63,5.22),
                        pt(1.76,5.65)],3),.077,'Bamboo',6)
        cr.tube(spline([pt(.02,5.38),pt(.29,5.15),pt(.68,5.13),pt(.88,5.58),
                        pt(.42,6.19),pt(0,6.65)],3),.048,'Brass',6)
        x=CX+s*1.9
        for dx in (-.216,.216):
            cr.tube([(x+dx,CY,3.947),(x+dx,CY,PIVOT)],.061,'Brass',8)
            cr.tube([(x+dx,CY+.191*sin(a*TAU),3.964-dx*s*.142+.191*cos(a*TAU))
                     for a in samples(14)],.024,'Rope',5,cap=False)
        cr.tube([(x-.316,CY,PIVOT),(x+.316,CY,PIVOT)],.044,'Brass',9)
    cr.emit('ARC_Seedwing_FixedBearings',group)


def lamps(group):
    lamp=Mesh()
    lamp.puff((0,0,0),(.174,.174,.309),'Amber',.96,m=12,n=8)
    for j in range(10):
        a=j*TAU/10
        lamp.tube([(.235*sin(pi*t+.0)*cos(a+.6*t),.235*sin(pi*t)*sin(a+.6*t),
                    -.343*cos(pi*t)) for t in samples(9)],.013,'Bamboo',4,cap=False)
    for z,r in ((-.29,.13),(.29,.13),(0,.232)):
        lamp.ring((0,0,z),r,r,.014,'Brass',14,4)
    pendants=[(-1.2,-1.65,3.20,5.43),(-1.2,-1.65,5.74,6.61),
              (-4.67,-1.60,2.18,3.41),(2.27,-1.60,2.22,3.41),
              (-4.68,-3.48,2.21,3.98),(2.29,-3.48,2.17,4.04),
              (5.23,-3.98,2.29,3.21)]
    cable=Mesh()
    for i,(x,y,z,top) in enumerate(pendants):
        if i==0:
            obj=lamp.emit('ARC_Seedwing_Firefruit01',group)
            obj.location=(x,y,z)
        else:
            link(f'ARC_Seedwing_Firefruit{i+1:02}',group,obj.data,(x,y,z))
        cable.tube([(x,y,z+.28),(x,y,top)],.013,'Rope',5)
    cable.emit('ARC_Seedwing_Pendants',group)


def cocoon():
    """Rattan shell on a continuous teardrop hoop. Aperture faces +Y."""
    egg=Mesh()
    # The centreline of the horizontal sections moves aft to provide shoulder
    # support. The warp and weft travel on alternate sides at each crossing.
    def cane(t,w,offset=0):
        wave=sin(pi*t)
        height=.284+2.16*t
        angle=pi*.737*(2*w-1)
        rx=.876*wave**.58*(1.24-.56*t)+offset
        ry=.676*wave**.51*(1.12-.44*t)+offset
        return V((rx*sin(angle),-.03-.115*wave**2-ry*cos(angle),height))
    for slope in (-1,1):
        for j in range(-6,17):
            a=max(0,-j/6)
            b=min(1,(16-j)/6)
            if b<=a:
                continue
            p=[]
            for q in samples(round((b-a)*14)):
                t=a+(b-a)*q
                w=(j+6*t)/16
                if slope==-1:
                    w=1-w
                p.append(cane(t,w,slope*.009*cos(12*pi*t)*sin(pi*t)))
            egg.tube(p,.015,'Bamboo' if slope==1 else 'Rope',4,cap=False)
    for t in (.064,.138,.278,.754,.888,.945):
        egg.tube([cane(t,w) for w in samples(16)],.021,'Teak',4,cap=False)
    for v in (.183,.50,.817):
        egg.tube([cane(t,v) for t in samples(17)],.021,'Bamboo',5,cap=False)
    for edge in (0,1):
        egg.tube([cane(t,edge) for t in samples(24)],.053,'Teak',8)
        egg.tube([cane(t,edge)+V((0,.043,0)) for t in samples(24)],.031,'Bamboo',6)
        egg.tube([cane(t,.041+.918*edge) for t in samples(22)],.035,'Bamboo',6)
        for u in (.22,.26,.77,.81):
            pos=cane(u,edge)
            end=(cane(u+.01,edge)-pos).normalized()
            egg.tube([pos-end*.017,pos+end*.017],.064,'Rope',7)
        # Side arm swoops into the front rim, with broad wooden palm rest.
        side=edge*2-1
        arm=[(.803*side,-.42,1.16),(.724*side,-.24,.98),(.732*side,.12,.806),
             (.63*side,.34,.75),(.47*side,.41,.61)]
        egg.tube(spline(arm,3),lambda t:.042+.038*sin(pi*t),'Bamboo',7)
    egg.ring((0,-.035,.345),.61,.505,.053,'Teak',21,7)
    egg.ring((0,-.035,.38),.663,.548,.025,'Brass',21,5)
    # Cushions sit within the aperture, patterned piping echoes brass fittings.
    egg.puff((0,.015,.472),(.654,.552,.139),'Linen',.69,m=24,n=12,seam='Rust')
    egg.puff((0,-.38,.991),(.588,.147,.55),'Linen',.67,.223,m=20,n=10,seam='Rope')
    egg.puff((-.266,-.143,.842),(.305,.129,.266),'Rust',.58,.236,.16,m=16,n=8,seam='Ivory')
    egg.puff((.297,-.192,.797),(.247,.129,.237),'Turquoise',.62,.25,-.21,m=16,n=8,seam='Rope')
    egg.puff((0,-.316,1.33),(.356,.158,.159),'Ivory',.65,.17,m=14,n=7)
    # Split suspension and brass swivel under the axle.
    egg.tube([(0,-.031,2.38),(0,-.031,2.501)],.087,'Brass',10)
    egg.ring((0,-.026,2.536),.104,.106,.024,'Brass',14,6,pi/2)
    for s in (-1,1):
        egg.tube([(.056*s,-.03,2.58),(.097*s,0,3.496)],.033,'Rope',7)
        egg.tube([(.097*s,0,3.464),(.097*s,0,3.582)],.042,'Brass',7)
    # Bearing wall, bore, and closed annular ends. 44 mm radius stationary
    # spindle through a 54 mm nominal bore for the manual motion study.
    egg.strip([[(x,r*cos(TAU*i/14),PIVOT+r*sin(TAU*i/14)) for i in range(14)]
               for x,r in [(-.14,.079),(.14,.079),(.14,.054),(-.14,.054),(-.14,.079)]],
              'Brass',True)
    return egg


def swings(group, guides):
    for i,(letter,x) in enumerate(zip(('A','B'),SEATS)):
        pivot=(x,CY,PIVOT)
        child=collection('Seedwing • Swing '+letter,group)
        name='INT_Seedwing_Swing_'+letter
        if i==0:
            swing=cocoon().emit(name,child,(0,0,PIVOT))
            shared=swing.data
            swing.location=pivot
        else:
            swing=link(name,child,shared,pivot)
        swing.rotation_mode='XYZ'
        swing.lock_location=(True,True,True)
        swing.lock_rotation=(False,True,True)
        swing.lock_scale=(True,True,True)
        c=swing.constraints.new('LIMIT_ROTATION')
        c.name='Manual study | X bearing ±15°'
        # Unparented objects use scene-space limits. A translation into the
        # cluster preserves the bearing axis and the Euler X editing control.
        c.owner_space='WORLD'
        c.use_limit_x=c.use_limit_y=c.use_limit_z=True
        c.min_x,c.max_x=radians(-15),radians(15)
        c.use_transform_limit=True
        swing['forward']='+Y'
        swing['operation']='Rotate local X within ±15°. Stop level before boarding.'
        anchor=marker('INT_Seedwing_Seat_'+letter,child,(0,.122,.589-PIVOT),
                      .146,'ARROWS',swing)
        anchor['orientation']='Feet toward +Y, up +Z'
        marker('INT_Seedwing_Axle_'+letter,child,pivot,.24)
        for key,loc,width,depth in [
                ('Board',(x,.90,1.05),1.45,1.26),
                ('Dismount',(x,1.79,1.05),1.48,1.20),
                ('Sweep',(x,CY,1.875),2.08,3.28)]:
            # Numeric half-extents baked into mesh to preserve unit scale.
            box=Mesh()
            box.slab([(-width/2,-depth/2),(width/2,-depth/2),
                      (width/2,depth/2),(-width/2,depth/2)],-loc[2],loc[2],'Brass')
            proxy=box.emit('INT_Seedwing_'+key+'_'+letter,guides,proxy=True)
            proxy.location=loc
            proxy['purpose']='Keep clear | inspection only'
        marker('INT_Seedwing_Exit_'+letter,guides,(x,1.79,0),.23,'ARROWS')
        marker('INT_Seedwing_BoardPoint_'+letter,guides,(x,.90,0),.22,'ARROWS')


def slings(group):
    # Two neighbouring catenary nets with knotted ends, hung beneath a
    # flowering bough along the sheltered side of the observation deck.
    bough=Mesh()
    bough.tube(spline([(5.71,-5.68,.28),(5.64,-4.93,1.93),(5.28,-4.12,3.13),
                       (4.66,-3.47,3.48),(3.89,-2.73,3.81),(3.02,-2.23,4.05),
                       (2.12,-1.93,4.48)],3),lambda t:.24-.136*t,'Bark',9)
    bough.tube(spline([(6.18,-3.01,-.23),(6.30,-2.92,.72),(6.22,-3.12,1.73),
                       (5.91,-3.61,2.30),(5.24,-4.12,3.13)],4),lambda t:.16-.067*t,'Bark',8)
    bough.tube(spline([(3.13,-3.74,.22),(3.44,-3.64,1.22),(3.68,-3.34,1.68),
                       (3.77,-2.96,2.69),(3.89,-2.73,3.81)],4),lambda t:.13-.05*t,'Bark',8)
    bough.emit('ARC_Seedwing_CradleBough',group)
    sling=Mesh()
    def hammock(t,q):
        u=2*t-1
        v=2*q-1
        return V((.431*v*(1-u**4),1.56*u,.505+.889*u*u+.143*v*v*(1-u**4)))
    for i in range(13):
        sling.tube([hammock(t,i/12) for t in samples(11)],.011 if i%12 else .025,
                   'Rope' if i%12 else 'Bamboo',4,cap=False)
    for t in samples(20)[1:-1]:
        sling.tube([hammock(t,q) for q in samples(4)],.011,'Linen',4,cap=False)
    sling.puff((0,-.415,.726),(.381,.283,.134),'Linen',.68,-.32,m=14,n=8,seam='Rope')
    sling.puff((.054,-.687,.889),(.238,.171,.132),'Rust',.65,-.53,m=12,n=6)
    for side in (-1,1):
        sling.tube([(0,1.56*side,1.36),(0,1.56*side,1.50)],.052,'Rope',6)
    lines=Mesh()
    for i,x in enumerate((4.32,5.485)):
        y=-3.10
        if not i:
            net=sling.emit('FUR_Seedwing_Hammock_A',group)
            net.location=(x,y,0)
        else:
            link('FUR_Seedwing_Hammock_B',group,net.data,(x,y,0))
        lines.tube([(x,y-1.56,1.43),(5.56,-4.76,2.19)],.032,'Rope',6)
        lines.tube([(x,y+1.56,1.43),(3.91,-2.74,3.8) if not i else (4.73,-3.49,3.4)],
                   .032,'Rope',6)
    lines.emit('ARC_Seedwing_Belays',group)


def service(group):
    table=Mesh()
    table.tube([(CX,CY,-.002),(CX,CY,.093)],.317,'Darkwood',18)
    table.tube([(CX,CY,.46),(CX,CY,.531)],.415,'Teak',24)
    table.ring((CX,CY,.485),.414,.414,.014,'Brass',24,4)
    for i in range(8):
        a=i*TAU/8
        table.tube([(CX+(.255+.08*t-.124*sin(pi*t))*cos(a+t),
                     CY+(.255+.08*t-.124*sin(pi*t))*sin(a+t),.07+.39*t)
                    for t in samples(4)],.026,'Bamboo',4)
    for i in [-1,1]:
        x=CX+.172*i
        y=CY+.095
        table.tube([(x,y,.536),(x,y,.68)],.062,'Ivory',12)
        table.tube([(x,y,.677),(x,y,.681)],.054,'Darkwood',12)
        table.ring((x+.064*i,y,.617),.036,.043,.009,'Ivory',10,4,pi/2)
    table.tube([(CX,CY-.128,.531),(CX,CY-.128,.813)],.081,'Turquoise',12)
    table.tube([(CX,CY-.128,.81),(CX,CY-.128,.876)],.04,'Brass',10)
    table.emit('FUR_Seedwing_TeaService',group)


def build():
    root=collection('Seedwing | Hammock & swing lounge',bpy.context.scene.collection)
    shell=collection('Seedwing • Woven pavilion',root)
    furniture=collection('Seedwing • Interiors',root)
    guides=collection('Seedwing • Clearances',root)
    platform(shell,guides)
    rootwork(shell)
    canopy(shell)
    lamps(furniture)
    swings(furniture,guides)
    slings(furniture)
    service(furniture)
    return root
