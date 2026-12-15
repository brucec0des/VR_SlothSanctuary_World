"""Rebuild the three destinations with Blender 5.3. Pass the project root after --."""
import bpy,sys,os,json,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here));sys.dont_write_bytecode=True
import grove as g, pool,lounge,garden,finishes
from grove import V,X,Y,Z,Vec
root=here.parent
repo=Path(sys.argv[sys.argv.index('--')+1])
kit=repo/'Blender Project/Models/Bamboo_Construction_Kit_v1'
for folder,idx in [(kit,'checksums.json'),(repo,'Documentation/Optimization/policy_checksums.json')]:
    checks=json.loads((folder/idx).read_text())
    for name,item in checks.get('files',checks).items():assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==item['sha256']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
S=bpy.context.scene;S.name='Canopy Crown  |  Three forest rooms'
S.unit_settings.system='METRIC';S.unit_settings.length_unit='METERS'
S['Status']='Visual benchmark only. Pending owner and independent review.';S['Vertical datum']='Future pit rim at 0 m. Valley floor at -30 m.';S['Orientation']='+Y north, +X east'
g.loadkit(kit);finishes.paint(kit)
U=V(0,11,3.50);L=V(-17,-11,3.05);G=V(15,-10,2.90)
walks={}
for key,mod,shift in [('06',pool,U),('07',lounge,L),('11',garden,G)]:
    before=set(bpy.data.objects);mod.build()
    for ob in set(bpy.data.objects)-before:
        if ob.parent is None:ob.location+=shift
        ob['room']=key
    print(key,len(bpy.data.objects),flush=True)
def shifted(line,d):return [list(d+V(*v)) for v in line]
walks['06']=shifted(pool.WALK,U)
walks['11']=shifted(garden.pathline(),G)
for j,line in enumerate(lounge.ROUTES):walks['07.'+str(j)]=shifted(line,L)
from math import sin,cos,pi
# End the curve on a flat 1.25 m straight at the east portal.
arc=[(4,5)]+[(7-3*cos(pi*i/36),3-3*sin(pi*i/36)) for i in range(8)]
x0,y0=arc[-1]
for j in range(1,11):
    t=j/10
    arc.append(((1-t)**3*x0+3*t*(1-t)**2*(x0+.47)+3*t*t*(1-t)*5.13+t**3*5.75,(1-t)**3*y0+3*t*(1-t)**2*(y0-.671)))
walks['07.0']=shifted(arc+[(7,0)],L)
walks['07.1'][0]=walks['07.0'][6][:3]
g.random.seed(73);g.init();g.nursery()
walks['A']=g.bridge('A',U+V(-6,-6),L+V(4,5),.094,-.83)
walks['B']=g.bridge('B',U+V(6,-6),G+V(-4,6),.015,.21)
walks['C']=g.bridge('C',L+V(7,0),G+V(-7,0),.168,-1.34)
print('bridges',len(bpy.data.objects),flush=True)
g.forest(U,L,G);g.watershed();g.wildflowers(U,L,G);g.foothills();g.escarpment()
# Photographic fill through forest openings, never exported
for pos,target,size,power,nite in [
    ((-4,10,12),(0,11,3.5),9,1440,88),((10,14,12),(6,13,3.5),8,1170,98),
    ((-4,7,7),(-8,12,5),5,340,18),((-17,-6.7,8),(-18,-12.3,4.2),6,820,93),
    ((-20,-18,8),(-18,-10,4.4),6,620,35),((-11,-11,9),(-12,-13,3.5),5,620,30),
    ((13,-10,11),(15,-10,4),7,1530,42),((19,-7,8),(15,-11,4),5,480,42),
    ((-9,-2,11),(-10,-2,4),7,1230,48),((7,1,11),(8,0,4),8,1280,48),
    ((-1,-8,10),(0,-10,4),9,1850,92),((2,-3,8),(0,3,4),7,800,54)]:
    d=bpy.data.lights.new('FX_Skylight','AREA');d.shape='DISK';d.size=size;d.energy=power;d['night']=nite;d.color=(1,.87,.7)
    o=bpy.data.objects.new(d.name,d);g.lamps.objects.link(o);o.location=pos;o.rotation_euler=(Vec(target)-Vec(pos)).to_track_quat('-Z','Y').to_euler()
for i,o in enumerate(bpy.data.objects):
    if o.name.startswith('VEG_Crown_') and i%6:o.visible_shadow=False
# Keep low growth along the outside of the arrival rails.
for ob in list(g.herbs.objects)+list(g.wild.objects):
    x,y,z=ob.location
    if ob in g.wild.objects[:] and 0<z<8 and abs(x)<23 and -18<y<19:ob.location.z+=3
    if ob.name.startswith('VEG_Rainchain_') and z>6.45 and z<12 and abs(x)<23 and -20<y<18:
        if ob.data.name.startswith('VEG_Rainchain_3'):ob.data=g.templates['VEG_Rainchain_0'].data
    if ob.name.startswith('VEG_TreeFern_3') and x>8 and y>18 and z<13:ob.location.z+=8
    if ob.name.startswith('VEG_Crown_') and 0<z<13 and abs(x)<30 and -22<y<27:ob.location.z+=11
    if ob.name.startswith('VEG_TreeFern_2') and -3<z<1 and -14<y<-7:ob.location.z-=2.1
for o in list(g.templates.values()):
    if not o.users_collection:bpy.data.objects.remove(o)
for o in bpy.data.objects:
    if o.type=='MESH':g.uvmap(o.data)
print('forest',len(bpy.data.objects),flush=True)
def linedata(k,t):
    l=walks[k];return V(*l[int((len(l)-1)*t)][:3])
C=g.group('70   |   Matched views')
def cam(k,p,target,lens):
    data=bpy.data.cameras.new(k);o=bpy.data.objects.new(k,data);C.objects.link(o);o.location=p;o.rotation_euler=(target-p).to_track_quat('-Z','Y').to_euler();data.lens=lens;data.clip_end=560;data.clip_start=.036
cam('01',V(0,-37,52),V(-.55,-2,3),34)
cam('02',linedata('C',.23)+Z*1.6,G+V(-4,0,1.82),24)
cam('03',U+V(-3.77,-2.79,2.30),U+V(3.35,2.48,.78),19)
cam('04',G+V(-5.86,-.2,1.61),G+V(.15,.54,3.05),19)
cam('05',L+V(-.37,4.15,1.61),L+V(-1.25,-1.65,2.01),23)
cam('06',linedata('A',.60)+Z*1.6,U+V(-7.2,.82,2.28),23)
cam('07',V(-22.8,1.4,9.4),L+V(-1,0,3.04),24)
cam('08',U+V(-7.3,1.25,1.57),U+V(0,2.9,1.55),22)
cam('09',U+V(-4.2,-2.8,1.58),U+V(-8.1,1.5,2.0),22)
cam('10',L+V(-1.45,.9,1.31),L+V(-3.1,-1.68,1.30),35)
cam('11',linedata('B',.33)+Z*.91+X*.61,linedata('B',.63)+Z*.63+X*1.29,34)
cam('12',U+V(2,-2.2,.81),U+V(.75,4.3,1.7),26)
cam('13',G+V(.25,-3.04,1.6),G+V(.7,.2,1.16),37)
cam('14',V(-2,-2.7,2.2),U+V(1.8,-6.3,.94),24)
cam('15',U+V(6.1,-4.6,2.70),U+V(-1,2,1.19),19)
cam('19',U+V(-.52,2.5,1.54),V(11.9,31,8.4),32)
cam('18',U+V(5.74,.95,1.63),U+V(7.4,4.1,.97),22)
cam('16',G+V(-1.94,2.72,1.61),G+V(.84,-.57,2.12),16)
cam('17',L+V(4.71,.76,2.11),L+V(5.04,-2.95,1.08),25)
S.camera=bpy.data.objects['04'];S.render.engine='CYCLES';S.cycles.samples=10;S.cycles.max_bounces=5;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.transmission_bounces=4;S.cycles.use_denoising=True;S.cycles.sample_clamp_indirect=4;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.08
S.render.resolution_x=1600;S.render.resolution_y=1000;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath='//Views/'
S.render.compositor_device='CPU'
S.world=bpy.data.worlds.new('Wet season');S.world.use_nodes=True
sun=bpy.data.lights.new('Trade winds','SUN');ob=bpy.data.objects.new(sun.name,sun);g.lamps.objects.link(ob)
import climate
climate.look(S,False)
for sc in bpy.data.screens:
    for area in sc.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO';sp.region_3d.view_distance=48;sp.region_3d.view_location=V(0,-2,4);sp.region_3d.view_rotation=(V(0,46,-33)).to_track_quat('-Z','Y')
(root/'Checks/Paths.json').write_text(json.dumps(walks,indent=1))
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Forest_Rooms.blend'),compress=True,relative_remap=False)
