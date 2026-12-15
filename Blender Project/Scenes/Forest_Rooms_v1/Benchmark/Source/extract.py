"""Extract world XY geometry from the open benchmark for the review plan.

blender -b Benchmark/Forest_Rooms.blend -P Benchmark/Source/extract.py
"""
from pathlib import Path
import json
import bpy

DEST = Path(__file__).resolve().parents[1] / 'Checks' / 'Contours.json'
scene = bpy.context.scene
objects = scene.objects
bpy.context.view_layer.update()


def xy(p):
    return [round(p[0],5),round(p[1],5)]


def coords(o):
    return [xy(o.matrix_world@v.co) for v in o.data.vertices]


def face(o,k=0):
    p=coords(o)
    return [p[i] for i in o.data.polygons[k].vertices]


def highest(o,min_sides):
    faces=[f for f in o.data.polygons if len(f.vertices)>=min_sides]
    highest=max(faces,key=lambda f:(o.matrix_world@f.center).z)
    return face(o,highest.index)


def convex(points):
    # Tight convex furniture silhouettes. Deck, garden and water retain concave contours.
    points=sorted(set(map(tuple,points)))
    def left(p,a,b):
        return (a[0]-p[0])*(b[1]-p[1])-(b[0]-p[0])*(a[1]-p[1])
    def side(pts):
        t=[]
        for p in pts:
            while len(t)>1 and left(t[-2],t[-1],p)<=1e-7:t.pop()
            t.append(p)
        return t[:-1]
    return side(points)+side(reversed(points))


def ends(o):
    p=coords(o)
    rows=[tuple(f.vertices) for f in o.data.polygons]
    return [[p[f[0]],p[f[1]]] for f in rows]+[[p[rows[-1][3]],p[rows[-1][2]]]]


data={'axes':'World XY metres. North is positive Y. Floor surfaces use walk proxies. Furniture uses projected outlines.',
      'decks':{'06':face(objects['COL_06_walk']),
               '07':highest(objects['COL_Seedwing_Walk'],20),
               '11':coords(objects['ENV_11 | volcanic spur'])[44*3:44*4]},
      'strips':{k:ends(objects['COL_'+k+'_Walk']) for k in 'ABC'},
      'water':{'pool':face(objects['ENV_06_rainwater_skin']),
               'bath':face(objects['ENV_06_spa_water']),
               'rim':coords(objects['COL_06_spa_breast'])[:44]},
      'bar':highest(objects['ARC_06_swept_bar'],48),
      'furniture':{},'trees':[],'plants':[],'steps':[]}
data['strips']['11']=ends(objects['COL_11 | continuous garden walking ribbon'])
for obj in sorted(objects,key=lambda v:v.name):
    n=obj.name
    if n.startswith(('FUR_06_shell_stool','FUR_06_sunlounger','FUR_06_sun_table',
                     'INT_Seedwing_Swing','INT_Seedwing_Board_','INT_Seedwing_Dismount_',
                     'INT_Seedwing_Sweep_','FUR_Seedwing_Hammock','FUR_Seedwing_TeaService',
                     'INT_06_Wet_reserve','FUR_06_tea_wall','ARC_06_curling_leaf_shell','ARC_Seedwing_PalmWeave')):
        data['furniture'][n]=convex(coords(obj))
    elif n.startswith('VEG_Ceiba_'):
        # Level zero in each tree's own frame is the trunk ring near the local walking plane.
        data['trees'].append(coords(obj)[6*17:7*17])
    elif n.startswith('VEG_11 |') and any(k in n for k in ('sword fern','medusa','star orchid','firefly lanterns','torch lily')):
        data['plants'].append([*xy(obj.matrix_world.translation),n.split('| ')[-1].split('.')[0]])
    elif n.startswith('COL_06_bath_tread'):
        data['steps'].append(highest(obj,10))
for k,strip in data['strips'].items():
    assert len(strip)>30 and all(len(a)==2 for a in strip)
assert [len(data['decks'][k]) for k in ('06','07','11')]==[158,29,44]
DEST.write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
