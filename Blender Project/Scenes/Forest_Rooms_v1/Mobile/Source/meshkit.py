from math import *
import bpy,random
from mathutils import Vector as V
def vec(x=0,y=0,z=0):return V((x,y,z))
X,Y,Z=vec(1),vec(0,1),vec(0,0,1)
def radial(a,r=1,z=0):return vec(r*cos(a),r*sin(a),z)
class Part:
 def __init__(s):s.v=[];s.f=[];s.k=[]
 def ring(s,p):
    start=len(s.v);s.v.extend(list(p));return list(range(start,len(s.v)))
 def face(s,v,k):s.f.append(v);s.k.append(k)
 def poly(s,p,k):s.face(s.ring(p),k)
 def join(s,a,b,k):
    for j in range(len(a)):s.face([a[j-1],a[j],b[j],b[j-1]],k)
 def pipe(s,pts,r,k,n=4,closed=False):
    axis=X
    for i,p in enumerate(pts):
        d=(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized()
        if abs(d.dot(axis))>.97:axis=Z if abs(d.z)<.76 else Y
        across=d.cross(axis).normalized();axis=across.cross(d)
        size=r[i] if isinstance(r,list) else r
        a=s.ring(p+(axis*cos(j*tau/n)+across*sin(j*tau/n))*size for j in range(n))
        if i:s.join(prev,a,k)
        elif closed:s.face(a[::-1],k)
        prev=a
    if closed:s.face(prev,k)
 def gem(s,p,r,h,k,n=4):
    lo,hi=s.ring([p-Z*h,p+Z*h]);a=s.ring(p+radial(j*tau/n,r) for j in range(n))
    for i in range(n):
        s.face([lo,a[i],a[i-1]],k);s.face([hi,a[i-1],a[i]],k)
 def make(s,name,center=vec()):
    m=bpy.data.meshes.new(name)
    m.from_pydata([tuple(p-center) for p in s.v],[],s.f)
    keys=list(dict.fromkeys(s.k))
    for k in keys:m.materials.append(bpy.data.materials['MAT_'+k])
    for p,k in zip(m.polygons,s.k):p.material_index=keys.index(k);p.use_smooth=k not in ['Teak','Darkwood','Fiber','Rope']
    m.update();return m
def bridge(k,route,origin):
    p=[V(a[:3]) for a in route];n=[V(a[3:]) for a in route];count=len(p)-1
    g=Part()
    def at(i,l,h):return p[i]+l*n[i]+h*Z
    for i in range(count):
        a,b,c,d=at(i,-1.38,0),at(i,1.38,0),at(i+1,1.38,0),at(i+1,-1.38,0)
        g.poly([a,b,c,d],'Teak' if i%7 else 'Darkwood')
        g.poly([a+.003*Z,b+.003*Z,b.lerp(c,.044)+.003*Z,a.lerp(d,.044)+.003*Z],'Darkwood')
    sel=list(range(0,count,3))+[count]
    for side in [-1,1]:
        def rail(i,h,off=0):return at(i,side*(1.36+off),h)
        def height(i):return 1.33+1.77*(2*i/count-1)**4
        g.pipe([rail(i,-.123) for i in sel],.139,'Darkwood',4)
        g.pipe([rail(i,1.09) for i in sel],.051,'Bamboo',5)
        g.pipe([rail(i,height(i),.045) for i in sel],.045,'Rope',3)
        g.pipe([rail(i,.133) for i in sel],.037,'Bamboo',3)
        nc=round(sum((a-b).length for a,b in zip(p,p[1:]))/1.57)
        for j in range(nc+1):
            i=round(count*j/nc);end=j in (0,nc)
            g.pipe([rail(i,-.16),rail(i,height(i)+.065)],[.084 if end else .053,.08 if end else .031],'Bamboo',5,end)
            if end or j%3==1:
                z=2.25 if end else 1.31;off=.275 if end else .025
                if end:g.pipe([rail(i,z+.265),rail(i,z+.265,off)],.032,'Darkwood',4)
                g.pipe([rail(i,z-.25,off),rail(i,z+.265,off)],[.066,.045],'Darkwood',4)
                g.gem(rail(i,z,off),.152 if end else .107,.24 if end else .15,'Amber',6)
            if j==nc:continue
            for jj in range(3):
                ia=round(count*(j+jj/3)/nc);ib=round(count*(j+(jj+1)/3)/nc)
                for z1,z2 in [(.13,1.08),(1.08,.13)]:
                    a=rail(ia,z1);b=rail(ib,z2)
                    g.poly([a-Z*.039,a+Z*.039,b+Z*.039,b-Z*.039],'Fiber')
    return g.make('ARC_'+k+'_Woven',origin)
def sprig(kind,index,lod):
    rng=random.Random(index+sum(map(ord,kind))*143);U=rng.uniform
    g=Part();m=[1,.57,.31][lod]
    if kind=='Crown':
        r=[1.9,3.6,5.5,8.3][index]
        for j in range([30,15,8][lod]):
            a=j*2.4;p=radial(a,U(.03,1)*r,U(-.22,.22)*r)
            d=radial(a,U(.31,.79)*r,U(-.24,.25)*r);w=radial(a+pi/2,U(.13,.26)*r/m**.28)
            g.poly([p-d*.45,p+w+Z*.22,d+p,p-w],rng.choice(['Rain','Moss','Leaf','Jade','Fern']))
    if kind=='TreeFern':
        r=[.82,1.31,2.65,4.5][index]
        for i in range([7,6,5][lod]):
            a=i*2.4;u=radial(a,U(.72,1)*r,U(-.51,.61)*r);v=radial(a+pi/2,r*.148);p=u*.47+Z*r*.34
            if lod==0:
                g.pipe([vec(),p,u],r*.018,'Moss',3)
                for j in range(1,7):
                    t=j/7;q=u*t+Z*(.34*r*(1-abs(2*t-1)))
                    for si in [-1,1]:
                        g.poly([q-u*.075,q+v*si*1.45+u*.11-Z*r*.038,q+u*.074],'Fern' if i%2 else 'Jade')
            else:g.poly([vec(),p-v,u,p+v],'Fern' if i%2 else 'Leaf')
    if kind=='Calathea':
        r=[.49,.8,1.14,1.65,2.38,3.24][index]
        for i in range([12,8,5][lod]):
            a=i*2.4;d=radial(a,r*U(.43,.91),r*U(-.28,1.06));w=radial(a+pi/2,r*.165);q=d*.51+Z*r*.31
            k=['Fern','Jade','Leaf'][i%3]
            if lod==0:
                a,b,c,e,f=g.ring([vec(),q-w,q-Z*r*.075,q+w,d])
                for h in [[a,b,c],[c,b,f],[a,c,e],[c,f,e]]:g.face(h,k)
            else:g.poly([vec(),q-w,d,q+w],k)
    if kind in ['Dew','Rainchain']:
        r=1.71 if kind=='Dew' else [1.24,2.4,3.9,6,8.4][index]
        for i in range([5,3,2][lod]):
            a=i*2.4;d=radial(a,.134);w=radial(a+.91,.021);b=d-Z*r*U(.45,.96)+radial(a+.4,.17)
            k=rng.choice(['Cyan','Violet','Mint','Orchid']) if kind=='Dew' else rng.choice(['Moss','Moss','Blue','Mint'])
            g.poly([d-w,d+w,b+w,b-w],'Moss')
            for j in range([4,2,1][lod]):
                p=b.lerp(d,j/[4,2,1][lod])
                if k!='Moss':g.poly([p-w*1.7,p+Z*.066,p+w*1.7,p-Z*.066],k)
                g.poly([p+Z*.088,p+radial(a+j,.225,-.09),p-Z*.069],'Leaf')
    if kind in ['Bromeliad','Star']:
        for i in range([3,2,1][lod]):
            a=i*2.4;d=radial(a,.29,U(.39,.73));w=radial(a+1.57,.016)
            g.poly([-w,w,d],'Moss')
            k=['Petal','Orchid','Violet','Cyan','Mint','Blue'][index] if kind=='Bromeliad' else ['Cyan','Orchid','Violet','Mint'][index]
            for j in range([6,5,4][lod]):
                b=j*tau/[6,5,4][lod];q=d+radial(b,.175,U(-.04,.125));f=radial(b+1.57,.045)
                g.poly([d,q-f,q+f],k)
            g.gem(d+Z*.05,.049,.06,'Seed',3)
    return g.make('VEG_%s_%d_LOD%d'%(kind,index,lod))
