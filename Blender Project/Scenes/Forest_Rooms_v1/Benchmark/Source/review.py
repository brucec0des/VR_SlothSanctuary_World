"""Assemble the owner review and independent technical report with ReportLab."""
from pathlib import Path
import json,math,io,sys
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit,ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from pypdf import PdfReader,PdfWriter
root=Path(__file__).resolve().parents[1]
sheets=root/'Sheets'
def load(k):return json.loads((root/'Checks'/(k+'.json')).read_text())
B=load('Budget');R=load('Routes');O=load('Occupancy')
ink='#112F32';jade='#137969';cream='#F6F4EB';copper='#AF502A';mute='#496864';line='#BDCDC5';night='#092429';sea='#89DECE'
font='Helvetica';bold='Helvetica-Bold';serif='Times-Roman'
W,H=1200,740
def start(output):
 global c
 c=Canvas(output,pagesize=(W,H),pageCompression=1);c.setTitle('Forest rooms  /  The Canopy Crown');c.setAuthor('Sloth Sanctuary')
def tx(x,y,s,z=13,f=font,k=ink,right=False):
 assert stringWidth(s,f,z)<=(x if right else W-x)+.1,s
 c.setFont(f,z);c.setFillColor(HexColor(k));(c.drawRightString if right else c.drawString)(x,y,s)
def box(x,y,w,h,k):
 c.setFillColor(HexColor(k));c.rect(x,y,w,h,fill=1,stroke=0)
def para(x,y,s,w=501,z=15,lh=21,k=mute):
 for u in simpleSplit(s,font,z,w):
  tx(x,y,u,z,font,k);y-=lh
 return y
def head(n,h,t,dark=False):
 box(0,0,W,H,night if dark else cream);color=cream if dark else ink
 tx(45,691,'S L O T H   S A N C T U A R Y      /      T H E   C A N O P Y   C R O W N',11,bold,sea if dark else jade)
 tx(1155,691,n+'     /     '+h,12,bold,color,True)
 tx(44,620,t,43,serif,color)
def foot(n,dark=False):
 box(45,53,1110,.6,mute if dark else line)
 tx(45,28,'THREE-AREA VISUAL BENCHMARK     /     OWNER AND INDEPENDENT REVIEW PENDING',10,bold,sea if dark else jade)
 tx(1155,28,n,11,bold,cream if dark else ink,True)
 c.showPage()
def pic(k,mode,x,y,w):
 im=Image.open(root/'Views'/(k+'_'+mode+'.png'));b=io.BytesIO();im.convert('RGB').save(b,'JPEG',quality=94,subsampling=0);b.seek(0);c.drawImage(ImageReader(b),x,y,w,w*.625)
def block(x,y,title,copy,width=503):
 tx(x,y,title,22,serif);return para(x,y-28,copy,width,14,20)
def table(y,cols,rows,step=31):
 for i,row in enumerate(rows):
  box(45,y+19,1110,.6,line)
  for j,t in enumerate(row):
   assert stringWidth(t,bold if i==0 or j==0 else font,12)<(cols[j+1] if j+1<len(cols) else 1170)-cols[j],t
   tx(cols[j],y,t,12,bold if i==0 or j==0 else font,jade if i==0 else ink)
  y-=step
 return y
start(str(sheets/'Technical_Review.pdf'))
head('T01','CLEARANCE','A continuous walk through three rooms')
block(45,556,'Why the levels changed','The terrace drops from +4.00 to +3.50 m and the lounge from +4.00 to +3.05 m. Raising the garden from +2.00 to +2.90 m limits the largest net change to 0.60 m. Centre separations are 27.8 m, 25.8 m and 32.0 m for A, B and C. The longest crossing bends around trunks.')
block(620,556,'What the loop proves','The 91.22 m circuit connects three destinations at a common walking scale. Bridge C is a local shortcut. The future volcano lookout still belongs between garden and lounge on the world loop. No hub or full-world routes were built or certified in this study.')
rows=[['ROUTE','DISTANCE','WIDTH','MAX GRADE','FLOOR PROBES','RESULT']]
for key,t in zip(['A','B','C','06','11','07.0'],['A   Pool to lounge','B   Pool to garden','C   Lounge to garden','06   Pool walk','11   Garden walk','07   Lounge turn']):
 d=R['paths'][key];r=O['routes'][key]['full_width'];rows.append([t,'%.2f m'%d['metres'],'2.40 m','%.2f°'%d['worst_edge_degrees'],format(r['floor_probes'],','),'Clear' if r['clear'] else 'Review'])
table(389,[45,344,518,666,830,1040],rows,27)
para(45,192,'The three 1.20 m chair approaches add 8.78 m off the circuit. Across all nine segments, 133,195 floor probes found support. Six joins coincide at centre and edges. Closed volumes were checked from 12 mm above the walking surface to 2.50 m. The final 1.25 m in the lounge runs straight to the east threshold.',512,13,18)
para(620,192,'Selected rays reach the volcano and waterfall scenery. The overflow and chair targets are open from the recorded points. Local branches and rails can mask views elsewhere. The full forest remains in the eye-level images. Camera 01 hides selected crowns, trunks and vines to show the layout.',513,13,18)
foot('T01')
head('T02','INTERACTION','Two moving chairs and two water bodies')
block(45,554,'Motion at the bearing','Fixed shell and axles remain separate from the moving rattan frames. Select INT_Seedwing_Swing_A or B and rotate on world X. The seat anchor follows its parent. Travel is clamped to ±15°. Both controls rejected deliberate ±30° tests. The two adjacent nets are fixed furnishings.')
block(620,554,'Boarding and exit','Each unoccupied chair was tested at 31 positions in one-degree steps. No sampled intersection with the pavilion or forest was found. The minimum floor gap was 234 mm. The two swept X ranges stay 2.03 m apart. The boarding gap along Y is 540 mm.')
table(372,[45,302,512,738,974],[['ELEMENT','SIZE OR AREA','LEVEL','TEST','RESULT'],['Pool','65.13 m²','+3.443 m','15,411 probes','Basin covered'],['Spa','9.30 m²','+4.190 m','2,201 probes','Basin covered'],['Boarding, each','1.45 × 1.26 m','+3.050 m','2.10 m high','Clear at rest'],['Dismount, each','1.48 × 1.20 m','+3.050 m','2.10 m high','Clear at rest']])
block(45,179,'Water and furniture','Maximum sampled depths are 1.493 m and 0.669 m. The spa has three exterior treads. Basin walls, surfaces, hidden collision proxies and dry approaches are separate. The wet entry remains a reservation.',507)
block(620,179,'Still to test','Occupied motion, hands, accessible transfer, wet steps, water boundaries, falling, multiplayer ownership, synchronized motion and dismount comfort require runtime work. These are geometric checks only.',519)
foot('T02')
head('T03','RENDERING COST','The forest dominates the geometry budget')
rows=[['GROUP','OBJECTS','SOURCES','UNIQUE TRIS','PLACED TRIS','MATERIALS','SLOTS']]
for k,title in zip(['06','07','11','Bridges','Trees','Foliage','Distant forest','Watershed','All visible','Proxies','All mesh'],['Pool','Lounge','Garden','Bridges','Trees and lianas','Understory','Distant forest','Watershed','Visible total','Hidden guides','Validated total']):
 rows.append([title]+[format(B[k][v],',') for v in ['objects','sources','unique','evaluated','materials','slots']])
table(552,[45,283,428,570,742,922,1080],rows,27)
para(45,199,'The project validator returned REVIEW with zero errors and one warning. Its count includes linked copies and proxies. The provisional 250k–350k unique triangle range covers the entire world. These three rooms and scenery consume 339,326 visible unique triangles. The source needs substantial reduction before integration.',515,13,18)
para(621,199,'Visible meshes use 151 distinct sources. Groups share sources and materials, so totals are deduplicated. Placed triangles assume every instance. Material slots indicate possible splits before batching. Neither value predicts submitted draws. All 39 light objects serve the offline study. The model has no automatic runtime LOD switching.',514,13,18)
foot('T03')
head('T04','TEXTURES AND LIGHT','Packed surfaces and the standalone target')
table(549,[45,303,493,708,947],[['TEXTURE FAMILY','MAPS','RESOLUTION','RGBA8 + MIPS','ROLE'],['Bamboo Golden','Colour','512 × 512','1.33 MiB','Verified project kit'],['Heartwood','Colour + normal','1024 × 1024','10.67 MiB','Oil-finished decking'],['Basket','Colour + normal','1024 × 1024','10.67 MiB','Fibre and rope'],['Ceiba','Colour + normal','1024 × 1024','10.67 MiB','Bark and roots'],['Lava','Colour + normal','1024 × 1024','10.67 MiB','Volcanic stone'],['Understory','Texture atlas + normal','1024 × 1024','10.67 MiB','Four leaf variants']])
block(45,319,'Memory estimate','Eleven packed images use 41.00 MiB as RGBA8 before mips and 54.67 MiB with a full chain. ASTC 6×6 at 16 bytes per block would take about 6.1 MiB. Check fine normals at 4×4. Actual import format, lightmaps, probes, mesh buffers and additional atlases need separate measurement.')
block(620,319,'Convert the light, preserve the colour','Bake indirect light and surface detail. Pack vertex-painted garden colour and emission into an opaque texture atlas. Preserve luminous edges with masks. Replace Cycles transmission, procedural ripples, mist and bloom with tested mobile materials, painted backdrops and baked highlights. Use simple water geometry.')
para(45,139,'A first mobile allocation would allow 32 MiB for the cluster including baked light and a maximum of 10 shared materials. The world targets remain below 256 MiB texture memory and 300 MB combined bundle where practical. These are provisional budgets.',1084,14,20)
foot('T04')
head('T05','PRODUCTION GATE','A smaller mesh for the same silhouettes')
block(45,556,'Proposed cluster allocation','Reserve 75,000 unique visible triangles for a future mobile version. Allow 12k for the pool, 12k for the lounge including chairs, 10k for the garden, 8k for bridges, 24k for the reusable forest kit and 9k for distant terrain and water. This requires a 78% reduction from the current source.')
block(620,556,'Where to spend the detail','Keep chair rims, pivots, handrails, waterlines and the first layer of giant leaves in geometry. Bake the close weave and planking into normal maps. Batch static sections by view and material. Keep moving parts separate. Thin the distant foliage in stages and use opaque ridges behind the last trunks.')
block(45,352,'Project limits','The saved project baseline uses Unity 6000.3.21f1 and Creator SDK 4.0.46. Resolve URP 17.3.0 versus the SDK declaration of 17.4.0 before integration. Check the supported shader list, builder restrictions and current upload limit. Owner-only lighting control remains unresolved.')
block(620,352,'After both reviews','Only after owner approval and independent review, select one representative pod, a connecting bridge and forest. Test the new export for mesh sharing, normals, UVs, emission, lightmaps and pivot scale. Profile both headsets on the busiest approach and in seated and standing play.')
box(45,86,1110,77,ink)
tx(67,130,'Quest 2 minimum     /     Quest 3 required     /     72 FPS     /     13.89 ms per frame',20,serif,cream)
tx(67,104,'No Unity changes, runtime implementation, device capture or measured headset frame rate are included.',12,font,sea)
foot('T05')
head('T06','NEXT AREAS','Eleven distinct destinations, after approval')
rows=[['ID','DESTINATION','ARCHITECTURAL DIRECTION AND FUNCTION']]
for k,n,d in [
 ('01','Conversation pit','Roofless, sunken hearth with integrated bar, string lights and open sight corridors to every approach.'),
 ('02','Bedroom suite','A lifted shell frames the bed, fire and private balcony. A walk-through closet leads to the panoramic bath.'),
 ('03','Library','Tall woven ribs contain laddered book walls, hearth chairs, a desk and a broad reading window.'),
 ('04','Cinema','An open-sided acoustic shell curves around shared media, with separate popcorn, soda and candy stations.'),
 ('05','Kitchen and dining','A leaf canopy shields the island and cabinetry, then opens above a long outdoor dining table.'),
 ('08','Meditation','Lotus ribs shade a sloth Buddha, poufs, raked sand and small pools of water and fire.'),
 ('09','Volcano lookout','A tapered leaf deck reserves a third scenic rope swing with its own independent boarding and exit zones.'),
 ('10','Hidden nest','A concealed trunk opening leads to woven cushions, an amber recess and a narrow valley view.'),
 ('12','Waterfall grotto','A lower cave encloses a luminous lagoon below the falls. Keep a continuous walking descent and return.'),
 ('13','Stargazing','Low reclining seats on an uncovered circular rim keep the sky dark and unobstructed.'),
 ('14','Guest retreats','Vary roof curvature and approach screens by host tree, preserving privacy and a view from every bed.')]:rows.append([k,n,d])
table(557,[45,110,325],rows,33)
para(45,134,'Retain the original nine-stop rim and direct hub spokes as routing requirements. The library feeds the nest, meditation feeds the guest retreats and the garden feeds both stargazing and the grotto. Recheck grades and downward views to the fire before accepting any revised world layout.',1096,14,19)
foot('T06');c.save()
if 'tech' in sys.argv:sys.exit()
pairs=[
('The three-room circuit','CUTAWAY','The pool faces north. The lounge occupies the southwest fork, with the garden to the east. Selected trees are hidden only in this elevated view so the three crossings remain visible.'),
('Between the trunks','EYE LEVEL','Bridge C passes between mature trunks. At 1.60 m above the deck, the visitor sees the first luminous cups before reaching the west garden entrance.'),
('The infinity terrace','POOL AND SPA','The volcanic coping folds around the steps. A separate heated bath sits above the waterline beyond the two sunbeds, with the waterfall framed between tree trunks.'),
('Under the rain bells','GARDEN','A low fringe of turquoise growth leads into tall violet cups. Filaments hang below the translucent-looking rims, leaving a clear walking corridor beneath the garden canopy.'),
('A pair of woven seats','SWING LOUNGE','Two hanging chairs share a sheltered bay. Twin amber lanterns pick out the fixed ribs behind the moving wicker frames. Each seat has its own boarding and exit space.'),
('Coming up to the bar','BRIDGE APPROACH','The curved western bridge turns toward a tall, asymmetrical shell. Lanterns sit outside the balustrade, leaving the approach clear between the end posts.'),
('The pointed crown','FOREST CANOPY','Swept ribs rise from the deck edges and meet above the lounge. The pavilion faces the open approach, with the upper branches continuing past its roof.'),
('Looking out from the tea bar','INTERIOR','A seated view beneath the bamboo shell looks across water to the raised spa and sunbeds. The opposite edge stays open toward the forest.'),
('Inside the curved shell','BAMBOO AND HARDWOOD','A fan of ribs follows the curve of the roof. The counter, stools and display shelves fit inside the deepest part of the shell.'),
('Weave and upholstery','CHAIR DETAIL','Diagonal cane crosses within the structural rim. The back cushion, seat pad and side bolsters sit inside the moving frame.'),
('The handrail at a bend','BRIDGE DETAIL','Diamond lacing ties the upper and lower rails together above individual hardwood treads. Bamboo end members come from the verified construction kit.'),
('The waterline','INFINITY EDGE','From just above the water, the overflow opens onto the volcanic ridge. This composition tests the distant silhouette through a deliberate break in the overhead planting.'),
('Low light at the path edge','BOTANICAL DETAIL','The petal and emission colours vary across each plant. Low mushrooms and flowers give the path an edge at night without individual lights on every stem.'),
('Where the deck meets the tree','ROOTS AND VINES','A view from below the walking level shows bark, adventitious roots and drooping foliage against the deck edge and suspension rail.'),
('The terrace in reverse','POOL AND BAR','The bar shell draws the west side of the pool inward. The northeast extent stays open to the volcano and the long overflow.'),
('Around the garden bend','GARDEN INTERIOR','A second view looks across the planting from the north bend. Taller plants interrupt long views while low light continues along the edge of the path.'),
('Under a forked bough','RELAXATION NETS','Two suspended nets sit beside a living trunk. Their narrower shelter keeps the hammock bay separate from the active chair swings.'),
('The raised bath','SPA DETAIL','A thick stone rim sits on a timber surround. Three external treads reach the separate spa basin. Entry and exit still need evaluation with an avatar.'),
('The waterfall opening','VALLEY','A narrow opening on the northeast side frames the stepped escarpment. The glowing strands of water are static geometry for the lighting study.')]
buf=io.BytesIO();start(buf)
box(0,0,W,H,night);pic('04','Night',0,-5,1200)
box(0,0,W,144,night);tx(46,99,'S L O T H   S A N C T U A R Y     /     T H E   C A N O P Y   C R O W N',11,bold,sea)
tx(44,36,'Three forest rooms',52,serif,cream)
tx(1153,81,'VISUAL QUALITY BENCHMARK',13,bold,cream,True);tx(1153,47,'19 matched views     /     Design review pending',14,font,sea,True);c.showPage()
for i,(title,cat,desc) in enumerate(pairs,1):
 k='%02d'%i;head('V'+k,cat,title,True)
 for j,m in enumerate(('Day','Night')):
  x=45+j*561;pic(k,m,x,220,549);tx(x,578,'D A Y' if not j else 'N I G H T',11,bold,sea)
 para(45,173,desc,925,18,25,cream);tx(1154,174,'CAMERA   '+k,11,bold,sea,True)
 foot('BLENDER CYCLES     /     OFFLINE STUDY     /     V'+k,True)
c.save();buf.seek(0)
w=PdfWriter();w.append(buf,pages=(0,1));w.append(str(sheets/'Cluster_Plan.pdf'),outline_item='A01   Layout')
for i,(title,_,_) in enumerate(pairs,1):
 w.append(buf,pages=(i,i+1),outline_item='%02d   %s'%(i,title))
w.append(str(sheets/'Technical_Review.pdf'),outline_item='Technical review')
w.add_metadata({'/Author':'Sloth Sanctuary','/Title':'Three forest rooms  /  Visual quality benchmark'})
w.write(str(sheets/'Forest_Rooms_Review.pdf'))
