"""A3 review drawings, projected from the model set-out. Run with ReportLab and Pillow."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3,landscape
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
from pathlib import Path
import json,csv,math,sys

root=Path(__file__).resolve().parents[1];graph=root/'Checks';views=root/'Views';sheets=root/'Sheets'
load=lambda n:json.loads((graph/(n+'.json')).read_text())
M=load('Setout');B=load('Budget');V=load('Verification');T=M['areas'];R=M['rooms']
routes=list(csv.DictReader((graph/'Routes.csv').open()))
W,H=landscape(A3)
ink='#103438';jade='#087B69';gray='#506864';faint='#C9D5CB';paper='#F6F5ED';gold='#AD592D';bronze='#DFA457';navy='#1A4B63';lav='#745F8C';white='#FFFFFF';light='#DCEAE0'
bold='Helvetica-Bold';plain='Helvetica';serif='Times-Roman';ital='Times-Italic'
C=HexColor
def txt(x,y,t,size=11,f=plain,color=ink,a='l'):
 c.setFont(f,size);c.setFillColor(C(color));getattr(c,{'l':'drawString','r':'drawRightString','m':'drawCentredString'}[a])(x,y,str(t))
def rule(x,y,u,v,stroke=faint,w=.7):
 c.setLineWidth(w);c.setStrokeColor(C(stroke));c.line(x,y,u,v)
def rect(x,y,w,h,col):c.setFillColor(C(col));c.rect(x,y,w,h,fill=1,stroke=0)
def dot(x,y,r,col):c.setFillColor(C(col));c.circle(x,y,r,fill=1,stroke=0)
def path(pts,color,fill=None,th=1,closed=False):
 c.setLineWidth(th);c.setStrokeColor(C(color));p=c.beginPath();p.moveTo(*pts[0])
 for q in pts[1:]:p.lineTo(*q)
 if closed:p.close()
 if fill:c.setFillColor(C(fill))
 c.drawPath(p,stroke=1,fill=int(bool(fill)))
def para(x,y,s,width,size=12,leading=17,color=gray,font=plain):
 for row in simpleSplit(s,font,size,width):
  txt(x,y,row,size,font,color);y-=leading
 return y
def photo(name,x,y,w,h):
 f=views/(name+'.png')
 assert f.is_file(), f
 c.drawImage(str(f),x,y,w,h,mask='auto',preserveAspectRatio=True,anchor='c')
def header(num,section,title,meta):
 rect(0,0,W,H,paper);txt(44,802,'SLOTH  SANCTUARY     /     THE  CANOPY  CROWN',10,bold,jade)
 txt(W-44,802,'PHASE  III      /      '+section.upper(),10,bold,jade,'r')
 rule(44,791,W-44,791,ink,1.05);txt(43,751,title,33,serif)
 txt(W-44,755,meta,11,plain,gray,'r')
 rule(44,46,W-44,46,ink,.8);txt(44,26,'BLOCKOUT     /     OWNER REVIEW     +     INDEPENDENT QA',9,bold,gray)
 txt(W-44,26,'14 DEC 2026      /      '+num,9,bold,gray,'r')
def tag(x,y,t,col=jade):
 txt(x,y,t,10,bold,col)
def frame(x,y,w,h,co=faint):
 c.setLineWidth(.7);c.setStrokeColor(C(co));c.rect(x,y,w,h,stroke=1,fill=0)
def dim(x,y,l,t,rotate=False):
 c.saveState();c.translate(x,y)
 if rotate:c.rotate(90)
 rule(0,0,l,0,gray,.55)
 for j in [0,l]:rule(j-3,-4,j+3,4,gray,1);rule(j,-8,j,7,gray,.5)
 ww=stringWidth(t,bold,10)+12;rect((l-ww)/2,-6,ww,13,paper);txt(l/2,-3.5,t,10,bold,ink,'m');c.restoreState()
def pageplan():
 header('A01','Set-out','Master plan','A3 at 1:500    /    Metres    /    North up    /    10 m grid')
 x,y=375,403;s=72/25.4*2;d=55*s
 def P(p):return (x+p[0]*s,y+p[1]*s)
 def pts(ps):return [P(p) for p in ps]
 rect(x-d,y-d,2*d,2*d,'#ECF0E6')
 for i in range(-50,51,10):
  a=x+i*s;b=y+i*s;co='#B6CCC0' if i==0 else '#D7E1D6'
  rule(a,y-d,a,y+d,co);rule(x-d,b,x+d,b,co)
  txt(a,y-d-12,str(i),8,plain,gray,'m');txt(x-d-6,b-3,str(i),8,plain,gray,'r')
 frame(x-d,y-d,d*2,d*2,gray);dim(x-d,y+d+13,d*2,'110 m');dim(x+d+16,y-d,d*2,'110 m',True)
 for j,r in enumerate(M['routes']):
  col=jade if j<9 else lav if j>=18 else gold if r['steps'] else navy
  P1=r['P'];HH=r['H']
  for k in range(len(P1)-1):
   poly=[P([P1[i][a]+sign*HH[i][a] for a in (0,1)]) for i,sign in [(k,-1),(k+1,-1),(k+1,1),(k,1)]]
   path(poly,col,col,.38,True)
  if r['steps']:
   A,B=P1;L=math.dist(A,B)
   for l,h,z in r['flight']['spans'][::2]:
    if h-l>1:continue
    q=[A[a]+l*(B[a]-A[a])/L for a in (0,1)]
    rule(*P([q[a]+.78*HH[0][a] for a in (0,1)]),*P([q[a]-.78*HH[0][a] for a in (0,1)]),'#FADBC0',.58)
  else:
   c.setDash(2,3);path(pts(P1),'#E2F2EB',th=.57);c.setDash()
 for q in M['portals']:rule(*P(q['A']),*P(q['B']),bronze,2*q['h']*s)
 for k,z in M['perimeters'].items():path(pts(z),ink,'#C3DACC' if k not in ('1','10','12','13') else '#F1CA91',.9,True)
 for key,z in M['outlines'].items():path(pts(z),gold,'#F1CA91',.85,True)
 for i,o in T.items():
  if i in ('10','12','13','1'):continue
  X,Y=P(o['p']);dot(X,Y,2.4,ink)
 for code,room in [('1',T['1']),*R.items()]:
  xy=room['p'] if code=='1' else room['C']
  X,Y=P(xy)
  if code=='1':
   for r in (3.65,4.55,5.2):
    c.setStrokeColor(C(gold));c.circle(X,Y,r*s,fill=0)
  if code=='6':
   for ab,cd in [((-1,-1),(7.8,5.9)),((-7,.2),(-3,4.2))]:
    rect(X+ab[1]*s,Y-cd[0]*s,(cd[1]-ab[1])*s,(cd[0]-ab[0])*s,'#69B8AF')
  dot(X,Y,11 if code!='10' else 9.6,ink);txt(X,Y-3.2,code.zfill(2),9,bold,white,'m')
 for sw in M['swings']:
  X,Y=P(sw['pos']);dot(X,Y,4.4,paper);dot(X,Y,3.15,gold)
 for i in range(4):
  rect(x-d+i*5*s,57,5*s,4.5,ink if i%2==0 else '#92A6A1')
 txt(x-d+20*s+7,56,'20 m',9,bold)
 txt(685,56,'EAST    /    RIVER & FALLS',9,bold,jade,'r')
 tag(747,708,'AREA  /  DECK CENTRE')
 path([(1117,694),(1124,722),(1131,694),(1124,701)],ink,ink,.7,True);txt(1109,705,'N',10,bold,ink,'r')
 cols=[747,779,998,1080,1144]
 for j,k in enumerate(['ID','Destination','X, Y','W × D','Level']):txt(cols[j],678,k,10,bold,gray,'l' if j<2 else 'r')
 for j,(code,o) in enumerate([('1',T['1']),*R.items()]):
  h=653-j*23.6;pos=o.get('C',o['p']);rule(747,h+16,1145,h+16)
  for m,k in enumerate([code.zfill(2),o['title'] if not code.startswith('14') else ('Guest shell' if code=='14a' else 'Guest crown'),f'{pos[0]:.1f}, {pos[1]:.1f}',f"{o['w']} × {o['d']}",f"{o['z']:+.0f} m" if o['z'] else '0 m']):
   txt(cols[m],h,k,10.7,bold if m in (0,4) else plain,jade if m==0 else ink,'l' if m<2 else 'r')
 rule(747,310,1145,310)
 for j,(co,t) in enumerate([(jade,'Outer loop'),(navy,'Hub ramp'),(gold,'Hub stairs'),(lav,'Forest spur'),(bronze,'Occupied terrace'),('#A7C4B2','Through landing')]):
  u=747+(j%2)*189;v=284-(j//2)*21;rect(u,v,23,7,co);txt(u+31,v-1,t,10.5)
 tag(747,205,'ORIENTATION & KEY DIMENSIONS')
 para(747,184,'The volcano lies north. The hub rim sits 30 m above the valley floor. The 250 × 250 m rainforest continues beyond this drawing. Rust dots locate the three swing pivots.',388,11.5,15)
 para(747,123,'Widths are nominal clear paths. Main bridges are 2.4 m wide, secondary paths 1.8 m and private approaches 1.5 m. Deck sizes are planning envelopes in local axes. The two guest retreats share one landing.',390,11.5,15)
 c.showPage()
def new(name):
 global c
 c=Canvas(str(sheets/(name+'.pdf')),pagesize=(W,H),pageCompression=1);c.setTitle('The Canopy Crown   /   '+name.replace('_',' '));c.setAuthor('Sloth Sanctuary');c.setCreator('Sloth Sanctuary')
new('Master_Plan');pageplan();c.save()
if 'plan' in sys.argv:raise SystemExit
def note(x,y,t,s,w=304):
 tag(x,y,t)
 return para(x,y-21,s,w,12,16.5)
def elevations():
 header('A02','Elevations','Levels above the valley','Orthographic    /    Context hidden    /    Z in metres')
 for idx,(view,label,top) in enumerate([('Front','SOUTH   /   LOOKING NORTH',711),('Side','EAST   /   LOOKING WEST',375)]):
  tag(44,top,label);w=608;h=w/2;x=91;y=top-308;center=y+h/2
  for level in [12,0,-12,-30]:
   py=center+(level+6)*w/119;txt(80,py-3,f'{level:+d}' if level else '0',10,bold,jade,'r')
   c.setDash(3,4);rule(85,py,704,py,gray,.55);c.setDash()
  photo(view,x,y,w,h)
  if idx==0:dim(715,center-24*w/119,42*w/119,'42 m',True)
 rule(750,76,750,721)
 tag(779,705,'OCCUPIED LEVELS');txt(1144,705,'ABOVE VALLEY',9,bold,gray,'r')
 for i,(z,area) in enumerate([(12,'Bedroom suite'),(10,'Stargazing'),(9,'Volcano lookout'),(7,'Kitchen and dining'),(6,'Library'),(4,'Pool, hammocks'),(3,'Cinema, guest retreats'),(2,'Meditation, nest, garden'),(0,'Hub rim'),(-12,'Grotto'),(-30,'Valley floor')]):
  Y=674-26*i;rule(779,Y+17,1145,Y+17);txt(779,Y,f'{z:+d} m' if z else '0 m',11,bold,jade);txt(852,Y,area,11.7);txt(1145,Y,f'{z+30} m',11.7,plain,ink,'r')
 note(779,364,'01    /    OPEN SKY','Four arcs of sunken seating surround the fire. The deck descends 0.26 m across the inner bowl. Strings cross between bridge openings above the outer walking band.',355)
 note(779,244,'02    /    PRIVACY','The loop meets a landing outside the suite. A separate 1.5 m threshold leads to the wardrobe and bath behind the bed. The balcony looks north.',355)
 para(779,120,'Root and pier forms establish scale and location only. Structural detailing remains outside this review.',353,11,15,gray,ital)
 c.showPage()
def perspective():
 header('A03','Massing','Crown structure','Southwest perspective    /    Forest and distant relief hidden')
 photo('Perspective',35,72,866,650)
 note(906,680,'NORTH RIDGE','The suite has a sweeping canopy. A woven nest marks the library to its west. The folded dining roof opens to the northeast.',229)
 note(906,509,'WEST & SOUTH','The broad cinema wing and eight meditation petals distinguish the public rooms. Two smaller guest roofs share a west landing.',229)
 note(906,338,'EAST DESCENT','Three climbing paths wrap separate tree cores. The lower grotto lies beneath the lookout and stargazing levels.',229)
 para(906,154,'Bamboo kit v1 supplies the low-detail columns, straight poles and curved ribs. Surfaces use shared blockout colours.',225,11,15,gray,ital)
 c.showPage()
def circulation():
 header('A04','Circulation','Walking network','22 two-way links     /     All 14 areas reachable without stairs')
 cols=[46,119,187,331,406,470,540,633,711]
 for k,t in enumerate(['Link','System','Connection','Width','Run','Rise','Max angle','Clearance','Tests']):txt(cols[k],701,t,10,bold,gray,'l' if k<3 else 'r')
 for j,r in enumerate(routes):
  y=675-j*24.5;co=jade if j<9 else lav if j>17 else gold if r['mode']=='Stairs' else navy
  rule(44,y+16,711,y+16,ink if j in (0,9,18) else faint)
  txt(46,y,r['edge'],11,bold,co);txt(119,y,r['system'],11);txt(187,y,'Stairs' if r['risers'] else 'Winding ramp' if M['routes'][j]['spiral'] else 'Ramp',11,plain,co)
  for i,t in enumerate([r['width_m'],f"{float(r['plan_m']):.1f}",f"{float(r['rise_m']):+.0f}",f"{float(r['max_degrees']):.2f}°",'>7.0' if float(r['headroom_min_m'])>=7 else f"{float(r['headroom_min_m']):.2f}",f"{int(r['probes']):,}"]):txt(cols[i+3],y,t,11,plain,ink,'r')
 rule(44,144,711,144)
 para(44,121,'All lengths are in metres. Run follows the horizontal centreline from threshold to threshold. Rise follows the listed direction. Ramp angle uses the steepest triangulated proxy face. Stair angle uses riser divided by going. Clearance is the smallest sampled overhead gap, with the search capped at 7 m.',660,11.1,15.8)
 rule(741,75,741,719)
 txt(770,680,'560.4 m',31,serif,jade);tag(770,659,'OUTER LOOP VIA LANDING CENTRES')
 para(770,634,'Walk either direction through cinema, library, suite, kitchen, pool, garden, lookout, hammocks and meditation. Through traffic stays outside the private rooms.',367)
 tag(770,532,'STEP-FREE ALTERNATIVES')
 para(770,510,'Five spokes provide ramp access. Reach the library and suite via the cinema, the kitchen via the pool and the lookout via the hammocks or garden. Return from branch destinations along their spurs.',368)
 tag(770,408,'FOUR SHORTCUTS WITH REST LANDINGS')
 for k,t in enumerate(['Link','Risers','Rise / tread','Bays','Bay run']):txt([770,871,979,1054,1142][k],382,t,10,bold,gray,'r' if k else 'l')
 for k,r in enumerate([v for v in routes if v['risers']]):
  y=358-k*23;rule(770,y+16,1144,y+16)
  for m,v in enumerate([r['edge'],r['risers'],f"{float(r['riser_mm']):.0f} / {float(r['going_mm']):.0f}",r['rest_bays'],f"{float(r['bay_m']):.2f} m"]):txt([770,871,979,1054,1142][m],y,v,11,plain,ink,'r' if m else 'l')
 txt(770,265,'Individual rise and tread dimensions in mm.',10.5,ital,gray)
 note(770,220,'LONG DESCENTS','The grotto route has four 3.42 m level rests. The stargazing climb has two 3.52 m rests. Both are continuous in reverse. Test turning comfort, route length and visual motion on a headset before detailing.',365)
 c.showPage()
def tests():
 header('A05','Geometric screening','Clearances and views','Blender 5.3.1    /    Saved scene reopened for checks')
 photo('Lookout',44,395,542,339);photo('Firelight',604,395,542,339)
 txt(44,377,'From the south lookout toward the open conversation pit',11,ital,gray)
 txt(604,377,'The fire circle, bar and roofless upper walking band',11,ital,gray)
 for x,title,sub,body in [
 (44,'78,889','WALK & CLEARANCE SAMPLES','Seven lateral probes at intervals up to 135 mm along each bridge centreline checked floor support and overhead obstructions. Checks also covered landings, entrance sills, the hub ring and swing boarding and exit zones.\n\nNo sampled gap or obstruction below 2.5 m. The lowest overhead clearance was 2.74 m on the grotto descent. No bridge slab intersected another bridge slab or a tested room mass.'),
 (420,'25 / 25','CLEAR TARGET RAYS','At 1.20 m and 1.65 m eye heights, all nine outer landing centres could see the same point 1.48 m above the hub datum at the fire. The bed, balcony and scenic swing position cleared the northern summit target.\n\nThree pool rays reached the eastern horizon corridor. The grotto entry could see the cascade. Furniture, visitors and final planting can still change these views.'),
 (796,'3 × 31','SWING POSITIONS CHECKED','Two woven chairs and one lookout swing each have a fixed frame, moving seat assembly, pivot, seat marker, proxy and designated boarding and exit spaces. The proposed arc is ±15° around local X.\n\nAt one-degree increments, the moving forms below the hinge cleared the static scene. Minimum seat clearance was 0.35 m. Avatar size, motion comfort and dismount behaviour still need live tests.')]:
  rule(x,353,x+347,353,ink);txt(x,313,title,30,serif,jade);tag(x,292,sub)
  yy=270
  for para1 in body.split('\n\n'):yy=para(x,yy,para1,340,11.7,16.3)-11
 txt(44,68,'These are sampled geometry checks. They do not establish full collision coverage, avatar accessibility or runtime performance.',12,ital,gold)
 c.showPage()
def plate(title,name,num,caption):
 header(num,'Concept lighting',title,'Matched aerial camera    /    Offline Cycles study')
 photo(name,44,89,1102,646)
 txt(W/2,67,caption,12,ital,gray,'m');c.showPage()
def places():
 header('A08','Scale studies','Rooms and landscape','Conceptual material blocks    /    No live interactions')
 for name,title,x,y in [('Library','03     The woven library and its approach',44,412),('Hammocks','07     Paired hanging chairs and relaxation nets',605,412),('Garden','11     Luminous canopy and winding garden path',44,73),('Grotto','12     The lagoon at the foot of the spiral',605,73)]:
  photo(name,x,y+9,539,308);txt(x+23,y-4,title,11,ital,gray)
 c.showPage()
def budget():
 header('A09','Geometry & production','Quest planning budget','Provisional world allocation    /    72 FPS target    /    13.89 ms per frame')
 cols=[44,286,406,543,661,767,913,1030,1145]
 for k,t in enumerate(['Category','Allocation','Unique tris','Instanced tris','Meshes','Objects','Slots','Use','']):txt(cols[k],701,t,10,bold,gray,'l' if k==0 else 'r')
 cats=B['per_category'];sumv={j:sum(vals[j] for k,vals in cats.items() if k!='proxy') for j in ['unique','evaluated','meshes','instances','slots']}
 for j,(label,key,limit) in enumerate([('Architecture & paths','architecture',95000),('Trees & vegetation','vegetation',85000),('Terrain, rocks & water','terrain',45000),('Furnishings & decor','furnishings',30000),('Moving forms & screen','interactive',25000),('Unassigned reserve','-',20000),('Visible total','total',300000),('Separate collision proxies','proxy',0)]):
  y=668-j*30;d=cats.get(key,sumv if key=='total' else dict.fromkeys(sumv,0));font=bold if key=='total' else plain
  if key=='total':rect(40,y-8,1111,27,light)
  rule(44,y+19,1145,y+19);txt(44,y,label,12,font)
  for k,v in enumerate([limit,*[d[u] for u in sumv]]):txt(cols[k+1],y,f'{v:,}' if v else '-',12,font,ink,'r')
  if limit:
   rat=d['unique']/limit;txt(1030,y,'%.1f%%'%(100*rat),11,bold,jade,'r');rect(1042,y+2,102,6,faint);rect(1042,y+2,102*rat,6,jade)
 rule(44,445,1145,445,ink)
 para(44,423,'Unique triangles count each mesh once. Instanced triangles count all placements after evaluation. Material slots are counted per object. Actual draw calls depend on visibility, batching, passes and the renderer.',1097,11.4,15,gray,ital)
 body=[
 ('MATERIALS & MEMORY','24 shared opaque materials. No image textures or external libraries are required. Linked vegetation uses vertex colours and a separate emissive mask. The current image-texture payload is 0 MiB.\n\nPolicy targets are under 256 MiB for textures and below 300 MB for the combined bundle where practical. Lightmaps, audio, runtime memory and bundle size are unmeasured.'),
 ('GEOMETRY EXCHANGE','The repository asset validator passed. A temporary polygon FBX preserved all 698 visible objects, 217 mesh sources, triangle counts, bounds and UV coverage on Blender reimport.\n\nThe exporter issued 481 canopy material-index warnings. All 490 bindings and both colour layers survived. Forced triangulation expanded linked meshes. Validate materials and instancing before import.'),
 ('APPROVAL & TESTING','Owner approval and independent review are pending. Review the two guest retreats, long winding climbs and stair shortcuts before a playable slice. The Blender model contains no runtime logic.\n\nQuest 2 is the minimum device. Test both Quest 2 and Quest 3. Resolve the project URP 17.3.0 versus SDK 17.4.0 dependency before integration. Media, water, swings and owner-only lighting remain untested.')]
 for j,(title,s) in enumerate(body):
  x=44+j*374;tag(x,362,title);y=336
  for p in s.split('\n\n'):y=para(x,y,p,340,12,17)-10
 rule(44,112,1146,112)
 txt(44,90,'Basis     Visual Design Bible v1.0, Canopy Crown Master Plan v1.0, Architectural Production Specifications v1.0, VR Optimization Policy v1.0 and installed Creator SDK 4.0.46.',10.6,plain,gray)
 txt(44,70,'Source     Project checkpoint 96b5bbc. Bamboo Construction Kit v1 low-detail geometry. No reference photos or external production textures are embedded.',10.6,plain,gray)
 c.showPage()
def program():
 header('A10','Area checks','Interaction reservations','Space planning only    /    Moving assemblies in collection 06')
 tag(44,707,'AREA');tag(222,707,'FURNISHING AND ACTIVITY ZONES')
 for idx,desc in enumerate([
 'The fire circle sits below the rim, with four arcs of seating, a bar and three clear approach gaps plus a south bar edge.',
 'Two sliding panels, a walk-in wardrobe, a bath and a fireplace leave the bed and balcony facing north.',
 'A tall book wall, ladders, hearth, reading chairs and computer desk frame the opening.',
 'Three curved rows face the shared screen. Popcorn, soda and candy are separate movable props.',
 'The central island sits between two cabinet runs. Six chairs face the terrace table.',
 'Two recessed basins have individual surfaces and proxies. A small bar, loungers and torches occupy the dry edge.',
 'Two chair frames stand in front of the suspended nets. Side exit areas keep the centre approach free.',
 'Poufs face a sloth statue mass. Separate sand, water and fire zones sit beneath eight petals.',
 'The scenic seat faces north over the open platform. The west side remains clear for standing views.',
 'A ribbed trunk surrounds woven cushions beneath a small amber pendant. Entry is from the library.',
 'A winding inset path passes between glowing plant groups, hanging tendrils and two umbrella forms.',
 'The low landing opens onto the lagoon and cascade. Return via the garden ramp.',
 'Four recliners sit under open sky with subdued perimeter lighting. The north entry is clear.',
 'A curved shell and a peak roof share a through landing. Each retreat has its own bed and forest outlook.'
 ]):
  j=idx+1;y=678-41.6*idx;rule(44,y+16,718,y+16)
  txt(44,y,'%02d'%j,10.8,bold,jade);txt(68,y,T[str(j)]['title'],10.5,bold)
  para(222,y,desc,488,11.5,14,ink)
 rule(742,73,742,720)
 tag(770,706,'07    /    HANGING CHAIRS')
 x=956;y=545;s=28
 def transform(p):
  return (x+(p[0]+16)*s,y+(p[1]+47.65)*s)
 path([transform(t) for t in M['outlines']['7']],gold,'#F4DFC2',1,True)
 for n in (-2.5,2.5):
  rect(x+(n-1.95)*s,y-3.83*s,3.90*s,1.16*s,'#C99961');txt(x+n*s,y-3.25*s-3,'NET',9,bold,ink,'m')
 for q in M['reservations']:
  a=q['label'].split()
  if a[0]!='7' or a[1] not in ('Sweep','Board','Exit'):continue
  u,v=transform(q['center']);w,h=[s*t for t in q['size'][:2]];co={'Board':jade,'Exit':navy,'Sweep':gold}[a[1]]
  rect(u-w/2,v-h/2,w,h,co);txt(u,v-3,a[1].upper(),8,bold,white,'m')
  if a[1]=='Sweep':
   for k in [-1,1]:rule(u+k*1.1*s,v-.82*s,u+k*1.1*s,v+.82*s,ink,3.3)
 dim(x-6*s,y-5*s-13,12*s,'12 m')
 txt(x,362,'North up    /    Walking approach from above',10.5,ital,gray,'m')
 note(770,320,'MOVEMENT ENVELOPES','Each of the three pivots sits 3.25 m above its deck. The two chair seats are 0.57 m high and the lookout seat is 0.48 m high. Each has a 1.65 × 3.65 m sweep zone, a 1.55 × 1.36 m boarding zone and a 1.45 × 1.36 m exit zone.',363)
 note(770,184,'INSPECTION IN BLENDER','Enable collection 08 to view the clearance boxes and seat axes. Inspect each assembly around local X. The geometry check excludes the 18 cm hinge interface and does not model a rider.',355)
 c.showPage()

new('Crown_Review')
pageplan();elevations();perspective();circulation();tests()
plate('Daylight over the valley','Day','A06','The open ring links the private north ridge to the terraces and forest paths. The watercourse runs along the east side.')
plate('Night in the canopy','Night','A07','Amber light marks the occupied decks. Cool emission marks plants and water. Lighting and optical glow are offline concepts.')
places();budget();program();c.save()
