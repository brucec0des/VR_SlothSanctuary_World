import bpy
from mathutils import Vector
def look(S,night):
    sun=bpy.data.objects['Trade winds'];sun.data.energy=1.07 if night else 6.8;sun.data.color=(.32,.55,1) if night else (1,.835,.58);sun.data.angle=.105
    sun.rotation_euler=Vector((.43,.49,-1)).to_track_quat('-Z','Y').to_euler()
    bg=S.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.095,.22,.57,1) if night else (.66,.84,1,1);bg.inputs[1].default_value=.29 if night else 1.05
    # Broad atmospheric gradient and mottled cloud deck, evaluated in world space.
    wld=S.world.node_tree;node=wld.nodes.new;wire=wld.links.new
    axis=node('ShaderNodeTexCoord');axis.location=(-1100,100)
    split=node('ShaderNodeSeparateXYZ');split.location=(-895,80);wire(axis.outputs['Normal'],split.inputs[0])
    gain=node('ShaderNodeMath');gain.operation='MULTIPLY';gain.location=(-709,46);gain.inputs[1].default_value=-1.65;wire(split.outputs['Z'],gain.inputs[0])
    ramp=node('ShaderNodeValToRGB');ramp.location=(-476,119);wire(gain.outputs[0],ramp.inputs[0])
    lo,hi=ramp.color_ramp.elements;lo.color=(.22,.42,.94,1) if night else (1.23,1.32,1.42,1);hi.color=(.028,.071,.34,1) if night else (.12,.42,.96,1)
    cloud=node('ShaderNodeTexNoise');cloud.location=(-720,-220);cloud.inputs['Scale'].default_value=7;cloud.inputs['Detail'].default_value=5;wire(axis.outputs['Normal'],cloud.inputs[0])
    noise=node('ShaderNodeValToRGB');noise.location=(-440,-210);wire(cloud.outputs[0],noise.inputs[0])
    noise.color_ramp.elements[0].position=.47;noise.color_ramp.elements[1].position=.68
    m=node('ShaderNodeMixRGB');m.location=(-100,90);wire(noise.outputs[0],m.inputs[0]);wire(ramp.outputs[0],m.inputs[1]);m.inputs[2].default_value=(.12,.23,.53,1) if night else (1.57,1.32,1.14,1)
    if night:
        disc=node('ShaderNodeVectorMath');disc.operation='DOT_PRODUCT';disc.inputs[1].default_value=Vector((-.086,-1,-.396)).normalized()
        disc.location=(-384,-520);wire(axis.outputs['Normal'],disc.inputs[0])
        grad=node('ShaderNodeValToRGB');grad.location=(-142,-320);wire(disc.outputs['Value'],grad.inputs[0])
        a,b=grad.color_ramp.elements;a.position=.99894;b.position=.99917
        moon=node('ShaderNodeMixRGB');moon.location=(135,-90);moon.inputs[2].default_value=(4.1,7.1,10.,1)
        wire(grad.outputs[0],moon.inputs[0]);wire(m.outputs[0],moon.inputs[1]);wire(moon.outputs[0],bg.inputs[0])
    else:wire(m.outputs[0],bg.inputs[0])
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.66 if night else .28
    if night:
        for m in bpy.data.materials:
            if 'night' in m:
                bs=m.node_tree.nodes.get('Principled BSDF')
                bs.inputs['Emission Strength'].default_value*=m['night']
        for d in bpy.data.lights:
            if 'night' in d:d.energy=d['night']
            if d.type=='AREA':d.color=(.47,.66,1)
    S.view_layers[0].use_pass_mist=True;w=S.world.mist_settings;w.start=4;w.depth=392;w.falloff='LINEAR'
    tree=bpy.data.node_groups.new('Valley air','CompositorNodeTree');S.compositing_node_group=tree
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    comp=tree.nodes.new('NodeGroupOutput');rl=tree.nodes.new('CompositorNodeRLayers');link=tree.links.new
    mix=tree.nodes.new('ShaderNodeMix');mix.data_type='RGBA';mix.blend_type='MIX';link(rl.outputs['Mist'],mix.inputs[0]);link(rl.outputs[0],mix.inputs[6]);mix.inputs[7].default_value=(.026,.059,.15,1) if night else (.48,.7,.86,1)
    # Keep the sky itself outside of the finite valley mist pass.
    mask=tree.nodes.new('ShaderNodeMath');mask.operation='LESS_THAN';mask.inputs[1].default_value=.999
    prod=tree.nodes.new('ShaderNodeMath');prod.operation='MULTIPLY'
    mask.location=(-635,-390);prod.location=(-396,-360)
    link(rl.outputs['Mist'],mask.inputs[0]);link(rl.outputs['Mist'],prod.inputs[0]);link(mask.outputs[0],prod.inputs[1]);link(prod.outputs[0],mix.inputs[0])
    output=mix.outputs[2];rl.location=(-600,0);mix.location=(-340,0)
    if night:
        gl=tree.nodes.new('CompositorNodeGlare');gl.inputs['Type'].default_value='Fog Glow';gl.inputs['Quality'].default_value='High';gl.inputs['Threshold'].default_value=.57;gl.inputs['Size'].default_value=.46
        link(output,gl.inputs[0]);output=gl.outputs[0]
    comp.location=(380,0);link(output,comp.inputs[0])
