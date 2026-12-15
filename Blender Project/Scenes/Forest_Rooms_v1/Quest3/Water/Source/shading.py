"""Authoring approximations and explicit stock-material settings. Colours are linear."""
import bpy,json
from pathlib import Path
D=Path(__file__).resolve().parent
def unlit(texture,speed,day,night,vc=True):
 return dict(shader='BS/Mobile/Unlit',mode='Opaque',_VertexColor=vc,_BaseMap=texture,_ScrollSpeed=speed,Day=day,Night=night)
specs={
 'Surface':dict(shader='BS/Mobile/PBR',mode='Transparent',_BumpMap='RippleN',_BumpScale=.88,_Metallic=0.,_Smoothness=.86,_EnvironmentReflections=1,_SpecularHighlights=1,Day=[.031,.235,.245,.38],Night=[.011,.095,.135,.31]),
 'Interior':unlit('Caustic',[.018,-.012],[.90,1.,.94,1],[.19,.57,.76,1]),
 'Runoff':unlit('Flow',[.004,.34],[.84,1.,.98,1],[.09,.54,.78,1]),
 'Falls':unlit('Flow',[.002,.49],[.91,.95,.96,1],[.071,.33,.49,1]),
 'Ports':dict(shader='BS/Mobile/Standard Lit',mode='Opaque',_VertexColor=True,_Smoothness=.56,Day=[.27,.48,.53,1],Night=[.16,.56,.74,1],emission_Day=[.012,.068,.072,1],emission_Night=[.16,2.3,3.1,1]),
 'Glimmer':dict(**unlit('Glints',[-.021,.017],[.87,.98,1.,.44],[.21,.61,.93,.29],False))}
specs['Glimmer']['mode']='Transparent'
def setup():
 result={}
 imgs={}
 for p in (D/'Maps').glob('*.png'):
    stem=p.stem[7:];im=bpy.data.images.load(str(p));im.colorspace_settings.name='Non-Color' if stem=='RippleN' else 'sRGB'
    im.pack();im.filepath='//Water/Maps/'+p.name;imgs[stem]=im
 for key,d in specs.items():
    mat=bpy.data.materials.new('MAT_Q3_'+key);mat.use_nodes=True;tree=mat.node_tree;N=tree.nodes;N.clear()
    def node(t,x,y,name=''):
        n=N.new('ShaderNode'+t);n.location=(x,y)
        if name:n.name=n.label=name
        return n
    def wire(a,b):tree.links.new(a,b)
    def times(a,b,x,y):
        n=node('MixRGB',x,y);n.blend_type='MULTIPLY';n.inputs[0].default_value=1;wire(a,n.inputs[1]);wire(b,n.inputs[2]);return n.outputs[0]
    base=node('RGB',-502,486,'Tint');color=base.outputs[0];color.default_value=d['Day']
    if d.get('_VertexColor'):
        v=node('VertexColor',-523,212);v.layer_name='WaterBake';color=times(color,v.outputs[0],-269,287)
    tex=d.get('_BumpMap',d.get('_BaseMap'))
    if tex:
        im=node('TexImage',-518,-62);im.image=imgs[tex];im.extension='REPEAT'
        uv=node('TexCoord',-1140,-165)
        add=node('VectorMath',-878,-171,'Offset');add.operation='ADD'
        wire(uv.outputs['UV'],add.inputs[0]);wire(add.outputs[0],im.inputs[0])
        if '_ScrollSpeed' in d:
            for frame in [1,721]:
                add.inputs[1].default_value=(*[v*(frame-1)/30 for v in d['_ScrollSpeed']],0)
                add.inputs[1].keyframe_insert('default_value',frame=frame)
            for layer in tree.animation_data.action.layers:
                for strip in layer.strips:
                    for ch in strip.channelbags:
                        for fc in ch.fcurves:
                            for pt in fc.keyframe_points:pt.interpolation='LINEAR'
        if key!='Surface':color=times(color,im.outputs[0],-60,200)
    if key in ('Surface','Ports'):
        sh=node('BsdfPrincipled',178,120);wire(color,sh.inputs['Base Color'])
        sh.inputs['Roughness'].default_value=1-d['_Smoothness']
        if key=='Surface':
            nm=node('NormalMap',-100,-93);nm.inputs['Strength'].default_value=d['_BumpScale'];wire(im.outputs[0],nm.inputs['Color']);wire(nm.outputs[0],sh.inputs['Normal'])
            sh.inputs['IOR'].default_value=1.45
        else:
            sh.inputs['Emission Strength'].default_value=1
            sh.inputs['Emission Color'].default_value=d['emission_Day']
    else:
        sh=node('Emission',190,69);wire(color,sh.inputs[0])
    if d['mode']=='Transparent':
        clear=node('BsdfTransparent',200,355);mix=node('MixShader',531,190)
        wire(clear.outputs[0],mix.inputs[1]);wire(sh.outputs[0],mix.inputs[2]);sh=mix
        alpha=node('Value',-84,512,'Opacity');alpha.outputs[0].default_value=d['Day'][3];fac=alpha.outputs[0]
        if key=='Glimmer':
            m=node('Math',101,540);m.operation='MULTIPLY';wire(fac,m.inputs[0]);wire(im.outputs[1],m.inputs[1]);fac=m.outputs[0]
        wire(fac,mix.inputs[0]);mat.surface_render_method='BLENDED'
    out=node('OutputMaterial',820,163);wire(sh.outputs[0],out.inputs[0])
    mat['SDK slot']=d['shader'];mat.diffuse_color=d['Day'];result[key]=mat
 (D/'Exchange/Materials.json').write_text(json.dumps({'units':'Linear RGBA, scroll in tiles/s. Day and Night are _BaseColor. emission values are _EmissionColor. Texture key expands to TEX_Q3_<key>.png.','slots':{'MAT_Q3_'+k:v for k,v in specs.items()}},indent=2))
 return result
def settime(mode):
 for key,d in specs.items():
    m=bpy.data.materials['MAT_Q3_'+key];nodes=m.node_tree.nodes
    if 'presets' in m:d=json.loads(m['presets'])
    nodes['Tint'].outputs[0].default_value=d[mode];m.diffuse_color=d[mode]
    if 'Opacity' in nodes:nodes['Opacity'].outputs[0].default_value=d[mode][3]
    if key=='Ports':nodes['Principled BSDF'].inputs['Emission Color'].default_value=d['emission_'+mode]
