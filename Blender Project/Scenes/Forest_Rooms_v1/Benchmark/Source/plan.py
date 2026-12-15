"""A3 vector plan, plotted from the extracted model outlines and tested routes."""
from pathlib import Path
import math,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3,landscape
from reportlab.lib.utils import simpleSplit
from reportlab.lib.units import mm
root=Path(__file__).resolve().parents[1]
load=lambda x:json.loads((root/'Checks'/(x+'.json')).read_text())
D=load('Contours');R=load('Routes')['paths'];P=load('Paths')
W,H=landscape(A3)
c=Canvas(str(root/'Sheets'/'Cluster_Plan.pdf'),pagesize=(W,H))
c.setTitle('Forest rooms  /  A01  /  Levels and circulation');c.setAuthor('Sloth Sanctuary')
ink='#112F32';jade='#137969';paper='#F6F4EB';clay='#AC4A21';muted='#496864';fade='#BCCDC6'
sans='Helvetica';bold='Helvetica-Bold';serif='Times-Roman'
def text(x,y,t,r=10,font=sans,col=ink,a='l'):
 c.setFont(font,r);c.setFillColor(HexColor(col));getattr(c,{'l':'drawString','m':'drawCentredString','r':'drawRightString'}[a])(x,y,str(t))
def line(a,b,k=ink,w=.7):
 c.setLineWidth(w);c.setStrokeColor(HexColor(k));c.line(*a,*b)
def rect(x,y,w,h,k):
 c.setFillColor(HexColor(k));c.rect(x,y,w,h,stroke=0,fill=1)
def circ(pt,r,k):
 c.setFillColor(HexColor(k));c.circle(*pt,r,stroke=0,fill=1)
def paragraph(x,y,t,w=313,s=11):
 for row in simpleSplit(t,sans,s,w):text(x,y,row,s,sans,muted);y-=15
def xy(q):return (420+5*mm*q[0],407+5*mm*q[1])
def polygon(a,fill=None,k=ink,w=.65,closed=True):
 p=c.beginPath();p.moveTo(*xy(a[0]))
 for q in a[1:]:p.lineTo(*xy(q))
 if closed:p.close()
 if fill:c.setFillColor(HexColor(fill))
 c.setStrokeColor(HexColor(k));c.setLineWidth(w);c.drawPath(p,stroke=1,fill=int(bool(fill)))
rect(0,0,W,H,paper)
text(39,H-39,'S L O T H   S A N C T U A R Y      /      T H E   C A N O P Y   C R O W N',10,bold,jade)
text(39,H-83,'Three rooms in the forest',36,serif)
text(W-39,H-42,'A01     /     SPATIAL STUDY',12,bold,ink,'r');text(W-39,H-73,'1 : 200    /    A3    /    metres    /    north up',12,sans,muted,'r')
line((39,736),(W-39,736))
for i in range(-25,26,5):
 x,y=xy((i,0));line((x,139),(x,685),'#DAE1D9',.45);text(x,723,str(i),8,sans,muted,'m')
for j in range(-15,16,5):
 x,y=xy((0,j));line((62,y),(783,y),'#DAE1D9',.45);text(30,y-3,str(j),8,sans,muted,'r')
for k,F in D['decks'].items():polygon(F,'#D7E4CB' if k=='11' else '#EFDBB9')
for x,y,name in D['plants']:
 if 'medusa' in name: circ(xy((x,y)),14,'#A0C69E')
 circ(xy((x,y)),3 if 'fern' in name else 4,'#73A989')
for k,rails in D['strips'].items():
 a,b=zip(*rails);polygon(list(a)+list(reversed(b)),'#EAC99C',ink,.85)
 for u,v in rails:line(xy(u),xy(v),'#A88258',.32)
for t in D['trees']:polygon(t,'#8CA581','#4E7055')
for k,v in D['furniture'].items():
 if 'curling' in k or 'PalmWeave' in k:continue
 reserve='Board' in k or 'Dismount' in k or 'Wet_' in k or 'Sweep' in k
 if reserve:c.setDash(2,1)
 polygon(v,None if reserve else '#FBF5DF',clay if reserve else ink,.55);c.setDash()
for p in D['steps']:polygon(p,'#D9BE99')
polygon(D['bar'],'#CA8956')
for k in ['rim','bath','pool']:polygon(D['water'][k],'#8ECECB' if k!='rim' else '#779591')
for k in ('06','07.0','A','B','C','11','07.1','07.2','07.3'):
 if k.startswith('07.') and k!='07.0':c.setDash(2,2)
 polygon(P[k],None,jade,1.95 if len(k)<3 or k=='07.0' else 1.3,False);c.setDash()
for k in 'ABC':
 pts=P[k]
 for q in (pts[0],pts[-1]):circ(xy(q),4,ink);circ(xy(q),2.1,paper)
 x,y=xy(pts[len(pts)//2]);circ((x,y),10,jade);text(x,y-3.3,k,10,bold,paper,'m')
def tag(q,name):
 x,y=xy(q);w=c.stringWidth(name,bold,10)+18
 rect(x-w/2,y-9,w,19,ink);text(x,y-3,name,10,bold,paper,'m')
tag((-.6,13.6),'06    POOL    +3.50');tag((-18,-8.02),'07    LOUNGE    +3.05');tag((15,-10.05),'11    GARDEN    +2.90')
def dim(x1,x2,h,caption):
 a,b=xy((x1,h))[0],xy((x2,h))[0];y=xy((0,h))[1]
 line((a,y),(b,y),muted,.6)
 for x in [a,b]:line((x-3,y-4),(x+3,y+4),muted,1.1)
 wid=c.stringWidth(caption,bold,9)+12;rect((a+b-wid)/2,y-6,wid,12,paper)
 text((a+b)/2,y-3,caption,9,bold,muted,'m')
dim(-10.78,10.55,20.36,'21.33 m');dim(-24.17,-10,-19.05,'14.17 m');dim(7.95,24.17,-19.05,'16.22 m')
dim(-24.17,24.17,-21.15,'48.34 m    /    combined floor extents')
for p in [(-10.78,11), (10.55,11)]:
 line(xy(p),xy((p[0],20.36)),muted,.35)
for x,y in [(-24.17,-11),(-10,-11),(7.95,-10),(24.17,-10)]:line(xy((x,y)),xy((x,-19.05)),muted,.35)
for i in range(5):rect(72+10*mm*i,655,10*mm,4,ink if i%2==0 else fade)
for i in (0,2,5):text(72+10*mm*i,642,'10 m' if i==5 else 2*i,9,bold,muted,'m')
text(750,683,'N',11,bold,ink,'m');line((750,641),(750,676),ink,1.5);line((750,676),(744,658));line((750,676),(756,658))
line((806,75),(806,716),fade)
x=832
text(x,699,'The walking circuit',22,serif)
text(x,668,'91.22 m',29,serif,jade);text(x+109,669,'total including deck crossings',11,sans,muted)
paragraph(x,640,'The three bridges share a 2.40 m clear corridor. Dots mark the six flush joins. Dashed lines lead to the seats. The garden width follows its volcanic shelf.')
for dx,t in [(0,'BRIDGE'),(148,'RUN¹'),(219,'DROP'),(281,'GRADE²')]:text(x+dx,565,t,9,bold,jade)
for i,(k,t,r) in enumerate([('A','Pool to lounge',.45),('B','Pool to garden',.60),('C','Lounge to garden',.15)]):
 y=537-i*29;line((x,y+18),(W-39,y+18),fade)
 text(x,y,k+'   '+t,10,bold)
 for dx,v in [(148,'%.2f m'%R[k]['metres']),(219,'%.2f m'%r),(281,'%.2f°'%R[k]['worst_edge_degrees'])]:text(x+dx,y,v,10)
paragraph(x,451,'¹ Distance along the sloped centreline. ² Steepest of the sampled centre and edge lines. All bridges are bidirectional.',s=10)
text(x,385,'Set-out and levels',22,serif)
for i,(k,a,b,z,w,d) in enumerate([('06',0,11,3.5,21.33,13.51),('07',-17,-11,3.05,14.17,10.72),('11',15,-10,2.90,16.22,13.36)]):
 y=331-i*27
 for dx,t in [(0,k),(41,'(%+d, %+d)'%(a,b)),(142,'+%.2f'%z),(211,'%.2f × %.2f'%(w,d))]:text(x+dx,y,t,11,bold if dx==0 else sans)
for dx,t in [(0,'ID'),(41,'ORIGIN  X, Y'),(142,'DECK Z'),(211,'BOUNDS  W × D')]:text(x+dx,353,t,9,bold,jade)
paragraph(x,250,'Local coordinates in metres. The future conversation pit rim sets the vertical datum. The three-room study has its own horizontal origin.')
for i,(co,t) in enumerate([(jade,'Tested walking route'),('#8ECECB','Pool and raised spa'),('#8CA581','Trunk section or planting'),(clay,'Wet entry or chair reservation')]):
 y=170-21*i;rect(x,y,12,8,co);text(x+22,y,t,10,sans,muted)
line((39,59),(W-39,59));text(39,33,'A01    /    MODEL OUTLINES     •     Print at actual size. Upper crowns and roofs omitted for clarity.',10,sans,muted)
text(W-39,33,'OWNER AND INDEPENDENT REVIEW PENDING',10,bold,jade,'r')
c.save()
