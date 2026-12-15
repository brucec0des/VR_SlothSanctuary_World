"""Assemble a comparison book from existing PNGs only. Run in a copy beside Benchmark."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image
from io import BytesIO
import json
root=Path(__file__).resolve().parents[1];bench=root.parent/'Benchmark'
for name,file in [('text','Arial'),('bold','Arial Bold'),('display','Georgia')]:
 fonts.registerFont(TTFont(name,'/System/Library/Fonts/Supplemental/'+file+'.ttf'))
c=Canvas(str(root/'Sheets/Forest_Comparison.pdf'),pagesize=(1200,900),pageCompression=1)
c.setTitle('Forest Rooms | Mobile comparison and test section');c.setAuthor('Sloth Sanctuary')
bg='#0A2425';light='#FFF2D3';ivory='#F2EFE1';mint='#8CE4CE';copper='#FBB57F';line='#345758'
def txt(x,y,s,size=14,font='text',color=ivory,right=False,cap=None):
 if cap:assert fonts.stringWidth(s,font,size)<cap,s
 c.setFont(font,size);c.setFillColor(HexColor(color));(c.drawRightString if right else c.drawString)(x,y,s)
def rect(x,y,w,h,k):
 c.setFillColor(HexColor(k));c.rect(x,y,w,h,fill=1,stroke=0)
def para(x,y,s,w=525,sz=15,step=21):
 row=''
 for t in s.split():
    piece=(row+' '+t).strip()
    if fonts.stringWidth(piece,'text',sz)>w:txt(x,y,row,sz);row=t;y-=step
    else:row=piece
 txt(x,y,row,sz)
 return y-step
def head(page,sub,title,right):
 rect(0,0,1200,900,bg)
 txt(44,863,'SLOTH SANCTUARY     /     FOREST ROOMS     /     '+sub,12,'bold',mint)
 txt(1156,863,'MOBILE STUDY      •      0%d   /   07'%page,12,'bold',mint,True)
 txt(43,814,title,34,'display',light)
 txt(1156,816,right,14,'bold',copper,True)
def photo(x,y,path,w):
 with Image.open(path) as i:
    assert abs(i.width/i.height-1.6)<.001
    buf=BytesIO();i.convert('RGB').save(buf,'JPEG',quality=95,subsampling=0);buf.seek(0)
    c.drawImage(ImageReader(buf),x,y,w,w*.625)
def footer(s):
 rect(44,45,1112,1,line);txt(44,22,s,12,'text',mint,cap=1110);c.showPage()
views=[
 ('05','Seedwing swing lounge','Woven chairs and fixed ribs','Look for the two curved seat rims, open bay and amber lights. The bamboo reads flatter in daylight and the night shadows are warmer.'),
 ('06','Crossing the western bridge','Bridge A  /  13.43 m','The handrail follows the same curve. Fewer lacing strands, smaller lamps and thinner canopy cover expose more sky on the approach.'),
 ('10','At the chair rim','Moving seat  /  ±15°','The opening, paired cushions and overhead suspension remain legible. Coarser cane edges and flatter upholstery are most visible at arm’s length.'),
 ('03','Water and basalt','Pool terrace  /  +3.50 m','The curved pool lip and stepped spa retain their profiles. Opaque ripple shading loses the moving reflection and the waterfall has fewer fine strands.'),
 ('04','Beneath the luminous flowers','Garden  /  +2.90 m','The flower rims and violet stems retain their glow. Thinner planting reveals gaps, and fine petal gradients need a compressed-texture check.')]
for j,(k,title,r,caption) in enumerate(views,1):
 head(j,'CAMERA '+k,title,r)
 for x,folder,tag in [(44,bench,'PRESERVED ORIGINAL'),(608,root,'MOBILE BLENDER PREVIEW')]:
    txt(x,783,tag,12,'bold',mint)
    for state,y in [('Day',431),('Night',80)]:
        photo(x,y,folder/'Views'/(k+'_'+state+'.png'),548)
        rect(x,y+318,63,24,bg);txt(x+9,y+325,state.upper(),11,'bold',light)
 txt(44,58,caption,14,'text',ivory,cap=1111)
 footer('Same camera and lens    /    Original '+('1280 × 800, 6 samples' if k=='10' else '1536 × 960, 7 samples')+'    /    Mobile 1152 × 720, 5 samples    /    Lighting approximations differ. Both columns are offline renders.')
head(6,'TRIANGLES AND SURFACES','Where the savings came from','Three rooms, three bridges and their forest')
def table(y,rows,pos):
 for j,row in enumerate(rows):
    rect(44,y-12,1112,36,('#1B4140' if j==0 else '#112F2F' if j%2 else bg))
    for i,t in enumerate(row):txt(pos[i],y,t,13 if not j else 15,'bold' if not j or not i else 'text',mint if not j else ivory,i>0)
    y-=36
table(753,[('VISIBLE GEOMETRY','ORIGINAL','MOBILE','REDUCTION'),('Unique triangles','339,326','71,849','78.8%'),('Placed triangles','3,526,914','179,056','94.9%'),('Material slots across objects','10,581','2,337','77.9%'),('Shared materials','34','7','79.4%'),('RGBA8 textures with mipmaps','54.67 MiB','22.67 MiB','58.5%')],[60,611,865,1135])
def block(x,y,title,s):
 txt(x,y,title,21,'display',copper);return para(x,y-30,s)
block(44,509,'Spending more on nearby shapes','The pool uses 15,250 unique triangles, the lounge 15,000 and the garden 11,456. All three exceed their initial shares. Simpler bridges use 5,872 together. Shared plants and terrain keep the total 3,151 below the proposed 75,000 limit.')
block(610,509,'Sharing the forest','Thirty plant variants each have three source levels. There are 1,995 linked placements selected for distance from the route and rooms. The figures exclude 596 triangles in unused detail levels and 2,434 hidden guide triangles.')
block(44,339,'Colour, relief and emission','Five packed maps share wood, bamboo, fibre, bark, leaves, stone and ripples. The garden uses 8,117 small baked charts for colour and emission. Check low mip levels for colour bleed. Vertex colours add local occlusion and lamp warmth.')
block(610,339,'Room for lighting','The five maps would occupy about 2.54 MiB with ASTC 6 × 6 and mips. The proposed 32 MiB cluster envelope includes future baked lighting. Measure actual formats, lightmaps and probe data after import. No Unity lightmap is included.')
rect(44,79,1112,105,'#143736')
txt(62,151,'CIRCULATION    /    STATIC TESTS',12,'bold',mint)
para(62,124,'The 91.2 m local loop keeps 2.4 m clear width and 2.5 m headroom. All six joins and both chair approaches passed. The 1.2 m seat spurs serve separate boarding and exit spaces. Both chairs cleared 31 sampled angles each, with at least 0.226 m beneath the moving mesh.',1066)
footer('Counts include repeated geometry before culling. Material slots do not measure draw calls. The complete sanctuary still needs its own visibility, traffic and performance review.')
head(7,'INTEGRATION','Seedwing and Bridge A','Quest 2 minimum    /    Quest 3 required')
photo(44,436,root/'Views/06_Day.png',548)
block(612,757,'Separate test section','A 13.43 m bridge rises 0.45 m from the lounge to a temporary guarded landing. A removable barrier closes the east portal. Walk from the spawn to the landing, return and approach each chair. Test seated and standing play.')
block(612,591,'What survived exchange','Both FBX files passed Blender reimport. The test compared node names, parents, triangle counts, visual material slots, UV and colour channels. The largest difference in pivots and bounds was under 0.05 mm. Unity import remains untested.')
table(381,[('ACTIVE FOREST LEVEL','NEAR','MID','FAR'),('Placed triangles in section','65,593','50,065','41,412'),('Active visual meshes','50','50','50')],[60,623,875,1135])
block(44,243,'What the geometry checks cover','All replacement levels and static obstacles were tested together. All 65,180 floor probes found support. The section has six separate collision meshes. The 21 foliage cells require exclusive level selection in Unity.')
block(610,243,'Decision still open','Verify mobile shading, avatar fit, seat ownership, dismounts, synchronization and frame pacing on both headsets. Target 72 FPS, or 13.89 ms per frame. Hold the remaining eleven areas for independent review and owner approval.')
footer('The scene is prepared for integration. No runtime scripts, SDK prefabs, Unity project changes, headset captures or measured device timings are included.')
c.save()
