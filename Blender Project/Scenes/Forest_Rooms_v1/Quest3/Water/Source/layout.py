import bpy,sys,json,collections,math
from pathlib import Path
from mathutils import Vector as V
from mathutils.kdtree import KDTree
root=Path(__file__).resolve().parents[1];S=bpy.context.scene
def hq():
 with bpy.data.libraries.load(str(root.parent/'Benchmark/Forest_Rooms.blend'),link=False) as (src,dst):
    dst.objects=['ARC_06_geothermal_spa','ENV_06_carved_pool_bowl','ENV_06_negative_edge']
 for o in dst.objects:S.collection.objects.link(o)
 bpy.context.view_layer.update()
 return dst.objects
def classify(a,spa):
 mod=spa.modifiers.new('Check original reduction','DECIMATE');mod.ratio=.47;mod.use_collapse_triangulate=True
 bpy.context.view_layer.update()
 m=spa.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 kd=KDTree(len(m.vertices))
 for v in m.vertices:kd.insert(spa.matrix_world@v.co,v.index)
 kd.balance()
 ids={v.index for v in a.data.vertices if kd.find(a.matrix_world@v.co)[2]<.00005}
 valid=[f.index for f in a.data.polygons if set(f.vertices)<=ids]
 actual=sum(t.polygon_index in set(valid) for t in a.data.loop_triangles)
 print('spa',len(ids),len(m.vertices),len(valid),len(m.polygons),actual,len(m.loop_triangles))
 spa.modifiers.remove(mod)
 return valid
if __name__=='__main__':
 spa,bowl,edge=hq()
 a=S.objects['ARC_06_Lodge']
 ids=classify(a,spa)
 print(ids[:6],ids[-8:])
 for o in (a,spa,bowl,edge,S.objects['ENV_Land_Cliff']):
    m=o.data;print(o.name,len(m.polygons),o.location[:])
    if o==a:
        print([(k,round((o.matrix_world@m.polygons[k].center).z,2)) for k in range(len(m.polygons)-1,0,-280)][:24])
    if o.name=='ENV_Land_Cliff':
        for x,y in [(793,895),(895,844),(946,793)]:
            ps=[o.matrix_world@p.center for p in m.polygons if abs(m.uv_layers.active.data[p.loop_start].uv.x*1024-x)<.1 and abs(m.uv_layers.active.data[p.loop_start].uv.y*1024-y)<.1]
            print(x,y,len(ps),[tuple(round(op(c),2) for c in zip(*ps)) for op in (min,max)])
