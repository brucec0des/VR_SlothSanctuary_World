"""Static SDK lighting approximations for comparing the same camera. Fog uses the original mist pass."""
import bpy
from mathutils import Vector
def setlook(S,night):
 d=bpy.data.objects['Trade winds']
 d.data.energy=.38 if night else 1.94;d.data.color=(.29,.48,1) if night else (1,.84,.63)
 d.rotation_euler=Vector((.39,-.58,-1)).to_track_quat('-Z','Y').to_euler()
 S.world.node_tree.nodes['Background'].inputs[1].default_value=.145 if night else .69
 S.view_settings.exposure=.45 if night else .31
 for m in bpy.data.materials:
    if 'day' not in m:continue
    role=m.name.split('_')[-1];tree=m.node_tree;link=tree.links.new;node=tree.nodes.new
    bs=tree.nodes.get('Principled BSDF')
    if not tree.nodes.get('Ambient probe'):
        base=bs.inputs['Base Color'].links[0].from_socket
        em=bs.inputs['Emission Color'].links[0].from_socket
        shade=node('ShaderNodeMixRGB');shade.name='Ambient probe';shade.location=(96,-528);shade.blend_type='MULTIPLY';shade.inputs[0].default_value=1
        link(base,shade.inputs[1])
        plus=node('ShaderNodeMixRGB');plus.name='Mapped emission';plus.location=(365,-438);plus.blend_type='ADD'
        plus.inputs[0].default_value=1;link(em,plus.inputs[1]);link(shade.outputs[0],plus.inputs[2])
        link(plus.outputs[0],bs.inputs['Emission Color'])
    # Cycles ambient fill approximates an SDK ambient/probe term. No extra scene lights.
    base={'Lodge':(.284,.145,.059),'Seat':(.397,.195,.098),'Bridge':(.184,.102,.061),'Cliff':(.031,.071,.148),'Water':(.026,.041,.066),'Flowers':(.021,.046,.079),'Forest':(.059,.097,.198)} if night else {'Lodge':(1.03,.89,.72),'Seat':(1.12,.99,.85),'Bridge':(.86,.78,.65),'Cliff':(.27,.39,.46),'Water':(.47,.64,.76),'Flowers':(.58,.81,.94),'Forest':(.55,.69,.62)}
    k=m['night' if night else 'day']
    lift=(.53 if night else .50)
    if role=='Forest':lift=.40 if night else .27
    if role=='Water':lift=.32
    if role=='Cliff':lift=.39 if night else .25
    if role=='Flowers':lift=.38
    if role=='Seat' and night:lift=.79
    tree.nodes['Ambient probe'].inputs[2].default_value=tuple(q*lift/k for q in base[role])+(1,)
    bs.inputs['Emission Strength'].default_value=k
 if night:
    for nd in S.compositing_node_group.nodes:
        if nd.bl_idname=='ShaderNodeMix':nd.inputs[7].default_value=(.026,.059,.15,1)
    sky=S.world.node_tree.nodes.get('Background')
    for w in list(sky.inputs[0].links):S.world.node_tree.links.remove(w)
    sky.inputs[0].default_value=(.16,.33,.9,1)
