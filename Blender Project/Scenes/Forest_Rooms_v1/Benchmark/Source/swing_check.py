"""Standalone geometric audit of the Seedwing pavilion.

Run Blender in background with --factory-startup --python-exit-code 1
-P Benchmark/Source/swing_check.py. No files are opened or saved by Blender.
"""
import json
import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.dont_write_bytecode=True
import lounge


def topology(obj):
    obj.data.calc_loop_triangles()
    return [tuple(t.vertices) for t in obj.data.loop_triangles]


def coords(obj):
    mx=obj.matrix_world
    return [mx @ v.co for v in obj.data.vertices]


def tree(v,f):
    return BVHTree.FromPolygons(v,f,all_triangles=True)


def rounded(v):
    return [round(x,5) for x in v]


def extents(points,lower):
    return Vector([(min if lower else max)(p[i] for p in points) for i in range(3)])


def check():
    if not bpy.app.background:
        raise RuntimeError('The isolated swing check requires Blender background mode.')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for key in ('Teak Darkwood Bamboo Fiber Linen Rust Stone Brass Moss Amber Water '
                'Turquoise Bark Rope Ivory Cyan Mint Lagoon').split():
        bpy.data.materials.new('MAT_'+key)
    lounge.build()
    bpy.context.view_layer.update()
    obj=bpy.data.objects
    fixed={}
    tests={}
    for item in obj:
        if item.type!='MESH' or item.hide_render or item.name.startswith('INT_'):
            continue
        verts=coords(item)
        faces=topology(item)
        fixed[item.name]=(tree(verts,faces),verts)
    report={
        'scope':'Seedwing only, local metres. Independent of surrounding foliage and neighbouring approaches.',
        'tests':[
            'Triangle intersections against all visible fixed surfaces at 1 degree increments.',
            'All bearing and suspension triangles included. No contact exemptions.',
            'X rotation and child seat anchor evaluated with the Blender world-space limit active.',
            'Boarding and dismount prism boundaries and interior checked above the floor at each pose.',
            'Separate swept X ranges prove separation for any combination of left/right angles.'
        ],
        'limitations':'Finite samples, unoccupied mesh, no physics, body tracking or runtime certification.',
        'fixed_mesh_count':len(fixed), 'swings':tests
    }
    for letter in ('A','B'):
        item=obj['INT_Seedwing_Swing_'+letter]
        anchor=obj['INT_Seedwing_Seat_'+letter]
        centre=item.matrix_world.translation
        f=topology(item)
        lo=Vector((100,100,100))
        hi=-lo
        hits=[]
        max_pose_error=0.
        max_anchor_error=0.
        clamp_error=0.
        reserved={}
        boxes={}
        for key in ('Board','Dismount'):
            box=obj['INT_Seedwing_'+key+'_'+letter]
            v=coords(box)
            a=extents(v,True)
            b=extents(v,False)
            reserved[key]={'min':rounded(a),'max':rounded(b),'fixed_conflicts':[]}
            a.z=.001
            for p in v:
                p.z=max(.001,p.z)
            bvh=tree(v,topology(box))
            boxes[key]=(a,b,bvh)
            for name,(shape,points) in fixed.items():
                if shape.overlap(bvh) or any(a.x<p.x<b.x and a.y<p.y<b.y and a.z<p.z<b.z for p in points):
                    reserved[key]['fixed_conflicts'].append(name)
        for angle in range(-15,16):
            mat=Matrix.Translation(centre) @ Matrix.Rotation(radians(angle),4,'X')
            item.rotation_euler.x=radians(angle)
            bpy.context.view_layer.update()
            max_pose_error=max(max_pose_error,(mat.to_quaternion().rotation_difference(
                item.matrix_world.to_quaternion())).angle)
            max_anchor_error=max(max_anchor_error,
                                 (anchor.matrix_world.translation-mat@anchor.location).length)
            points=coords(item)
            moving=tree(points,f)
            low=extents(points,True)
            high=extents(points,False)
            lo=extents([lo,low],True)
            hi=extents([hi,high],False)
            for name,(surface,_) in fixed.items():
                pairs=moving.overlap(surface)
                if not pairs:
                    continue
                hits.append({'degrees':angle,'object':name,'face_pairs':len(pairs)})
            for key,(a,b,bvh) in boxes.items():
                if moving.overlap(bvh) or any(a.x<p.x<b.x and a.y<p.y<b.y and a.z<p.z<b.z for p in points):
                    hits.append({'degrees':angle,'object':key})
        for request,expected in [(-30,-15),(30,15)]:
            item.rotation_euler.x=radians(request)
            bpy.context.view_layer.update()
            clamp_error=max(clamp_error,abs(item.matrix_world.to_euler().x-radians(expected)))
        item.rotation_euler.x=0.
        bpy.context.view_layer.update()
        tests[letter]={
            'pivot':rounded(centre),'axis':'+X','degrees':[-15,15],
            'seat_at_rest':rounded(anchor.matrix_world.translation),
            'sampled_min':rounded(lo),'sampled_max':rounded(hi),
            'floor_gap':round(lo.z,5),'boarding_gap_y':round(boxes['Board'][0].y-hi.y,5),
            'reservations':reserved,'conflicts':hits,
            'max_pose_error_radians':round(max_pose_error,7),
            'max_seat_anchor_error_m':round(max_anchor_error,7),
            'clamp_error_radians_at_30_degrees':round(clamp_error,7)
        }
    report['independent_swing_gap_x']=round(tests['B']['sampled_min'][0]-tests['A']['sampled_max'][0],5)
    report['pass']=all(not s['conflicts'] and s['floor_gap']>0 and s['boarding_gap_y']>0 and
                       s['max_pose_error_radians']<.001 and
                       s['max_seat_anchor_error_m']<.0001 and
                       s['clamp_error_radians_at_30_degrees']<.0001 and
                       all(not b['fixed_conflicts'] for b in s['reservations'].values())
                       for s in tests.values()) and report['independent_swing_gap_x']>0
    return report


if __name__=='__main__':
    result=check()
    dest=HERE.parent/'Checks'/'Swing.json'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
    if not result['pass']:
        raise ValueError('Review swing conflicts in Swing.json')
