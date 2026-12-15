"""Standalone geometric audit of the Rill terrace.

Run in a new background instance with --factory-startup --python-exit-code 1
-P Benchmark/Source/pool_check.py. Produces Checks/Pool.json from local geometry.
"""
from pathlib import Path
import json
import sys
from math import ceil

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import pool


def rounded(v):
    return np.round(np.array(v,dtype=float),5).tolist()


def dot(a,b):
    return (a*b).sum(axis=-1)


def cross(a,b):
    return a[...,0]*b[...,1]-a[...,1]*b[...,0]


def distance(p,a,b):
    # Squared distance from point p to finite segment ab. Handles collapsed projections.
    d=b-a
    f=np.clip(dot(p-a,d)/np.maximum(dot(d,d),1.e-20),0,1)
    v=p-a-d*f[...,None]
    return dot(v,v)


def least(a,b,start,end):
    """Exact planar edge distances, including proper crossings."""
    da=cross(b-a,start-a)
    db=cross(b-a,end-a)
    dq=cross(end-start,a-start)
    dr=cross(end-start,b-start)
    d=np.minimum.reduce([distance(a,start,end),distance(b,start,end),distance(start,a,b),distance(end,a,b)])
    d[(da*db<0)&(dq*dr<0)]=0
    i=int(d.argmin())
    return float(np.sqrt(d[i])),i


def bvh(points,triangles):
    return BVHTree.FromPolygons(points.tolist(),triangles.tolist(),all_triangles=True)


def check():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for key in pool.MATERIALS+['Seed']:
        bpy.data.materials.new('MAT_'+key)
    root=pool.build()
    bpy.context.view_layer.update()
    obj=bpy.data.objects
    points={};surface={};trees={};faces={};visual={};proxies={}
    for o in root.all_objects:
        if o.type!='MESH':
            continue
        key=o.name
        o.data.calc_loop_triangles()
        p=points[key]=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
        f=faces[key]=np.array([tuple(t.vertices) for t in o.data.loop_triangles])
        surface[key]=p[f]
        trees[key]=bvh(p,f)
        (proxies if o.hide_render else visual)[key]=o
    walk='COL_06_walk'
    deck=points[walk][list(obj[walk].data.polygons[0].vertices)]
    side=np.roll(deck,-1,axis=0)
    ports=[]
    for x,y,z in pool.PORTS:
        wanted=np.array([x,y,z])
        edges=np.flatnonzero((np.linalg.norm(.5*(deck+side)-wanted,axis=1)<1.e-4)&(np.abs(deck[:,1]-side[:,1])<1.e-4))
        assert len(edges)==1, 'Missing horizontal bridge joint'
        i=edges[0]
        ports.append(dict(center_m=rounded(wanted),ends_m=rounded([deck[i],side[i]]),
                          deck_opening_m=round(float(np.linalg.norm(deck[i]-side[i])),5),edge=int(i)))
    keep=np.ones(len(deck),dtype=bool)
    for port in ports:keep[port.pop('edge')]=False

    # Full static projections give conservative limits for surfaces straddling the test height.
    # Include the open deck cutout, rim, rails, furniture, planters, stems, and control volumes.
    solid={k:p[(p[:,:,2].max(1)>.001)&(p[:,:,2].min(1)<2.6)]
           for k,p in surface.items() if not k.startswith('INT_')}
    solid={k:t[:,:,:2] for k,t in solid.items() if len(t)}
    names=list(solid)
    T=np.concatenate(list(solid.values()))
    labels=np.repeat(np.array(names,dtype=object),[len(solid[k]) for k in names])
    A=np.vstack([T.reshape(-1,2),deck[keep,:2]])
    B=np.vstack([np.roll(T,-1,axis=1).reshape(-1,2),side[keep,:2]])
    ids=np.concatenate([np.repeat(labels,3),np.full(int(keep.sum()),'deck boundary',dtype=object)])

    def route(path,width):
        path=np.array(path,dtype=float)
        dmin=float('inf');near='';tested=0;missing=[];length=0.
        # A continuous path can enter a triangle only across an edge or from its interior.
        u=np.roll(T,-1,axis=1)-T
        s=cross(u,path[0]-T)
        covers=np.flatnonzero((s.min(1)>0)|(s.max(1)<0))
        if covers.size:dmin=0;near=labels[covers[0]]
        for a,b in zip(path,path[1:]):
            v=b-a;n=float(np.linalg.norm(v));length+=n
            d,index=least(a,b,A,B)
            if d<dmin:dmin=d;near=ids[index]
            tangent=np.array([-v[1],v[0]])/n
            for t in np.linspace(0,1,ceil(n/.075)+1):
                for lateral in np.linspace(-.5,.5,ceil(width/.075)+1):
                    p=a+t*v+width*lateral*tangent
                    # Place the very first and last samples just inside the horizontal joints.
                    y=max(-5.99995,float(p[1]))
                    hit=trees[walk].ray_cast((p[0],y,.1),(0,0,-1),.2)[0]
                    tested+=1
                    if hit is None or abs(hit.z)>.0001:missing.append(rounded(p))
        return dict(points_m=rounded(path),length_m=round(length,5),width_tested_m=width,
                    floor_support_samples=tested,floor_misses=len(missing),minimum_half_clearance_m=round(dmin,5),
                    limiting_geometry=near,margin_each_side_m=round(dmin-width*.5,5),
                    clear=bool(not missing and dmin>=width*.5-1.e-5))

    routes={'through':route(pool.WALK,pool.WIDTH),
            'bar_arrival':route([(-5.7,-4),(-5.67,-2.7),(-5.86,-1.29),(-6.02,-.80)],1.2),
            'sunbed_arrival':route([(5,-3.8),(6.74,-2.56),(7.53,-2.22)],1.2),
            'pool_entry':route([(1.34,-3.95533),(1.34,-3.16)],1.2),
            'spa_arrival':route([(5,-3.8),(4.82,-2.42),(4.79,-1.39),(4.79,-.26),(4.91,.44),(5.39,1.077)],1.2)}

    # Wet access reserve, including the interior, independent of projected corridor checks.
    key='INT_06_Wet_reserve'
    p=points[key].copy();p[:,2]=np.maximum(p[:,2],.001)
    reserve=bvh(p,faces[key])
    conflicts=[]
    for k,q in points.items():
        if k==key:continue
        if trees[k].overlap(reserve) or ((q>p.min(0))&(q<p.max(0))).all(1).any():
            conflicts.append(k)
    wet=dict(dimensions_m=rounded(np.ptp(points[key],axis=0)),center_m=rounded(obj[key].location),
             floor_m=0,conflicts=conflicts)

    # Water-plane samples test floor coverage, vertical separation, and depth on the actual mesh.
    # Main deck must be completely absent in the inset basin. Raised spa retains a deck below its floor.
    def basin(kind,skin,bowl,proxy):
        p=points[skin];lo=p.min(0);hi=p.max(0);z=float(lo[2])
        area=float(sum(f.area for f in obj[skin].data.polygons))
        depths=[];misses=0;deck_hits=0;proxy_misses=0;tested=0
        for x in np.arange(lo[0]+.0317,hi[0],.065):
            for y in np.arange(lo[1]+.0259,hi[1],.065):
                if trees[skin].ray_cast((x,y,z+.04),(0,0,-1),.05)[0] is None:continue
                tested+=1
                h=trees[bowl].ray_cast((x,y,z-.001),(0,0,-1),2.5)[0]
                if h is None:misses+=1
                else:depths.append(z-h.z)
                if trees[walk].ray_cast((x,y,.1),(0,0,-1),.2)[0] is not None:
                    deck_hits+=1
                if trees[proxy].ray_cast((x,y,z+.08),(0,0,-1),.16)[0] is None:proxy_misses+=1
        return dict(area_m2=round(area,4),surface_m=round(z,4),bounds_m=rounded([lo[:2],hi[:2]]),
                    depth_range_m=rounded([min(depths),max(depths)]),samples=tested,missing_floor=misses,
                    hits_on_deck_at_z0=deck_hits,missing_proxy=proxy_misses,
                    continuous=bool(tested and hi[2]-lo[2]<.0001 and not misses and not proxy_misses
                                    and deck_hits==(tested if kind=='raised' else 0)))

    main=basin('inset','ENV_06_rainwater_skin','ENV_06_carved_pool_bowl','COL_06_pool_volume')
    spa=basin('raised','ENV_06_spa_water','ARC_06_geothermal_spa','COL_06_spa_volume')
    rim=trees['ARC_06_stepped_basalt_coping']
    bath=[k for k in visual if k in ('ARC_06_geothermal_spa','ARC_06_spa_stairs')]
    contact=[k for k in bath if rim.overlap(trees[k])]
    degen=[k for k,o in {**visual,**proxies}.items() if any(t.area<=1.e-9 for t in o.data.loop_triangles)]
    physical=dict(visible_mesh_objects=len(visual),linked_mesh_sources=len({o.data for o in visual.values()}),
                  unique_triangles=sum(len(m.loop_triangles) for m in {o.data for o in visual.values()}),
                  evaluated_triangles=sum(len(o.data.loop_triangles) for o in visual.values()),
                  proxy_meshes=len(proxies),degenerate_triangles_in=degen)
    report={'scope':'SS06 local Blender geometry in metres. Excludes surrounding forest, neighbouring structures and bridge spans.',
            'method':['Minimum planar distance per route segment to projected triangles and unbridged deck edges. Height band 0.001 to 2.6 m.',
                      'The walking proxy is sampled at intervals at most 0.075 m along and across each corridor.',
                      'Water and basin depth are sampled on a 0.065 m grid. Static water volumes include seats and treads.',
                      'Raised bath retains its supporting deck at z=0. Inset pool requires a clear deck cutout.'],
            'limitations':'Local arrival tests end at dry deck positions. No underwater locomotion, wet-step usability, tracked-user, collision-engine, or headset validation.',
            'geometry':physical,'deck_size_m':rounded(np.ptp(deck,axis=0)[:2]),
            'ports':ports,'routes':routes,'wet_entry':wet,'pool':main,'spa':spa,
            'coping_bath_intersections':contact}
    report['pass']=bool(all(p['deck_opening_m']>=2.8 for p in ports) and all(v['clear'] for v in routes.values())
                        and not conflicts and main['continuous'] and spa['continuous'] and not contact and not degen)
    return report


if __name__=='__main__':
    result=check()
    dest=HERE.parent/'Checks'/'Pool.json'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
    if not result['pass']:
        raise ValueError('Review terrace geometry in Pool.json')
