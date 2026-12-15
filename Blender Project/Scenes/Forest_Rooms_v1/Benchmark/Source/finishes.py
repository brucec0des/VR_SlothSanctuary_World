import bpy,shutil
from pathlib import Path
def rgb(h):return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
def paint(kit):
    path=Path(__file__).resolve().parents[1]/'Textures'
    shutil.copyfile(kit/'TEX_Bamboo_Golden.png',path/'TEX_Bamboo_Golden.png')
    textures={}
    for f in sorted(path.glob('TEX_*.png')):
        img=bpy.data.images.load(str(f))
        if f.stem.endswith('_N'):img.colorspace_settings.name='Non-Color'
        img.pack();img.filepath='//Textures/'+f.name
        textures[f.stem[4:]]=img
    pal=dict(Teak='B06D3F',Darkwood='613017',Bamboo='E4AD5E',Fiber='DCAB72',Linen='EFE0C0',Rust='CA5425',Stone='41403D',Brass='DF9D44',Moss='53742A',Amber='FFB655',Water='198D97',Turquoise='298B86',Bark='503F2C',Rope='936135',Ivory='FFECC9',Cyan='20F8FF',Mint='30FFAC',Violet='8F54FF',Orchid='FF3195',Blue='3D7CFF',Seed='FFD046',Leaf='13523F',Fern='5D953C',Jade='297F50',Spray='B2EBF5',Mist='CBEAFC',Rain='2A5342',Basalt='434E51',Ridge='28544F',Cold='274456',Petal='FA4A2D',Lagoon='2AC8BA',Star='FCF4BB')
    emission={'Amber':(2.8,4.6),'Water':(.013,6),'Spray':(.09,4.3),'Mist':(.14,2.6),'Lagoon':(.065,4.2),'Star':(.64,8)}
    for k in ['Cyan','Mint','Violet','Orchid','Blue','Seed']:emission[k]=(.084,21 if k not in ('Blue','Violet') else 27)
    for k,col in pal.items():
        m=bpy.data.materials.new('MAT_'+k);m.diffuse_color=rgb(col);m.use_nodes=True
        tree=m.node_tree;node=tree.nodes.new;link=tree.links.new
        bs=tree.nodes.get('Principled BSDF');bs.location=(150,300);tree.nodes.get('Material Output').location=(510,300)
        bs.inputs['Base Color'].default_value=rgb(col);bs.inputs['Roughness'].default_value={'Teak':.38,'Darkwood':.4,'Bamboo':.37,'Brass':.25,'Water':.062,'Stone':.49,'Bark':.83,'Moss':.85,'Linen':.8,'Fiber':.5}.get(k,.46)
        bs.inputs['Emission Color'].default_value=rgb(col)
        if k in emission:bs.inputs['Emission Strength'].default_value=emission[k][0];m['night']=emission[k][1]
        if k=='Brass':bs.inputs['Metallic'].default_value=.82
        if k in ('Teak','Bamboo','Fiber','Darkwood'):bs.inputs['Coat Weight'].default_value=.18
        if k in ('Linen','Ivory','Rust'):bs.inputs['Sheen Weight'].default_value=.31
        if k=='Water':
            bs.inputs['Transmission Weight'].default_value=.89;bs.inputs['IOR'].default_value=1.333
            bs.inputs['Base Color'].default_value=(.19,.69,.70,1)
        if k in ('Cyan','Mint','Violet','Orchid','Blue','Seed','Amber','Star','Petal','Brass'):continue
        tc=node('ShaderNodeTexCoord');tc.location=(-1380,100)
        tile={'Teak':'Heartwood','Darkwood':'Heartwood','Fiber':'Basket','Rope':'Basket','Bamboo':'Bamboo_Golden','Bark':'Ceiba','Stone':'Lava','Leaf':'Understory','Fern':'Understory','Jade':'Understory','Basalt':'Lava'}.get(k)
        if tile:
            coord=tc.outputs['UV']
            if tile!='Understory':
                mp=node('ShaderNodeVectorMath');mp.operation='MULTIPLY';mp.location=(-1160,40);link(coord,mp.inputs[0])
                mul={'Basket':3.1,'Ceiba':.47,'Heartwood':.68,'Bamboo_Golden':.64,'Lava':.75}[tile]
                mp.inputs[1].default_value=(mul,mul,1);coord=mp.outputs[0]
            def tx(s,y):
                t=node('ShaderNodeTexImage');t.image=textures[s];t.location=(-925,y);link(coord,t.inputs[0]);return t.outputs[0]
            out=tx(tile,440)
            if k in ('Darkwood','Rope','Fern','Jade','Basalt','Bamboo','Bark'):
                d=node('ShaderNodeMixRGB');d.blend_type='MULTIPLY';d.location=(-410,405);d.inputs[0].default_value=1;link(out,d.inputs[1]);d.inputs[2].default_value={'Darkwood':(.35,.26,.23,1),'Rope':(.6,.47,.38,1),'Jade':(.69,.92,1,1),'Fern':(1.6,1.35,.6,1),'Basalt':(.68,.81,.86,1),'Bark':(1,1.04,.95,1),'Bamboo':(1,.91,.77,1)}[k];out=d.outputs[0]
            link(out,bs.inputs['Base Color'])
            if tile+'_N' in textures:
                nm=node('ShaderNodeNormalMap');nm.location=(-292,-130);nm.inputs[0].default_value=.69 if k!='Bark' else 1.1
                link(tx(tile+'_N',-50),nm.inputs['Color']);link(nm.outputs[0],bs.inputs['Normal'])
            if tile=='Understory':
                bs.inputs['Sheen Weight'].default_value=.105
                bs.inputs['Roughness'].default_value=.41
            if tile!='Bamboo_Golden':continue
        def noise(scale,y,detail=4):
            n=node('ShaderNodeTexNoise');n.location=(-870,y);link(tc.outputs['Object'],n.inputs[0]);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.58;return n.outputs[0]
        tex=noise({'Linen':230,'Ivory':160,'Rust':210,'Moss':12,'Rain':1.2,'Ridge':.18,'Cold':.18,'Water':2.8,'Spray':2.1,'Bamboo':57}.get(k,6),-120)
        if k=='Water':
            q=node('ShaderNodeMixRGB');q.location=(-560,-35);q.inputs[0].default_value=.18;link(tex,q.inputs[1]);link(noise(12,370,2),q.inputs[2]);tex=q.outputs[0]
        bp=node('ShaderNodeBump');bp.location=(-240,-120);bp.inputs['Strength'].default_value=.29;bp.inputs['Distance'].default_value={'Water':.105,'Bamboo':.003,'Linen':.002,'Ivory':.002,'Rust':.002,'Rain':.6,'Ridge':1.2}.get(k,.07)
        link(tex,bp.inputs['Height']);link(bp.outputs[0],bs.inputs['Normal'])
        if k in ('Moss','Ridge','Cold','Rain','Lagoon','Spray','Turquoise'):
            ramp=node('ShaderNodeValToRGB');ramp.location=(-440,400);link(tex,ramp.inputs[0]);link(ramp.outputs[0],bs.inputs['Base Color'])
            for e,t,mul in zip(ramp.color_ramp.elements,(.28,.72),(.22,1.9)):
                e.position=t;e.color=tuple(i*mul for i in rgb(col)[:3])+(1,)
