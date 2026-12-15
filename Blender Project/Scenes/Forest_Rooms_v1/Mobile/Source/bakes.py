"""Rasterise source colours, tangent normals and emission into shared, padded UV charts."""
import bpy, numpy as np, math, json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
tiles={'Teak':(0,0,512,'Heartwood'),'Bark':(512,0,512,'Ceiba'),'Leaf':(0,512,256,'Understory'),'Bamboo':(256,512,256,'Bamboo_Golden'),'Fiber':(512,512,256,'Basket'),'Stone':(768,512,256,'Lava'),'Water':(0,768,256,None),'Darkwood':(256,768,256,'Heartwood'),'Moss':(512,768,256,'Ceiba')}
aliases={'Fern':'Leaf','Jade':'Leaf','Basalt':'Stone','Rope':'Fiber','Rain':'Moss','Ridge':'Moss'}
def initialise():
 global charts,imgs,pal,lum,col
 imgs={};charts=[];lum={};col={}
 for m in bpy.data.materials:
    k=m.name[4:];col[k]=np.array(m.diffuse_color[:3])
    bs=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
    if bs:lum[k]=np.array(bs.inputs['Emission Color'].default_value[:3])*bs.inputs['Emission Strength'].default_value*m.get('night',1)
 pal={k:i for i,k in enumerate(sorted(set(col)-set(tiles)-set(aliases)))}
 assert len(pal)<=25
def get(k):
 if k not in imgs:
    im=bpy.data.images['TEX_'+k+'.png'];a=np.empty(len(im.pixels),'f');im.pixels.foreach_get(a)
    imgs[k]=a.reshape(im.size[1],im.size[0],4)[:,:,:3]
 return imgs[k]
def save(k,data,normal=False):
 data=np.clip(data,0,1);h,w=data.shape[:2];a=np.ones((h,w,4),'f');a[:,:,:3]=data
 im=bpy.data.images.new('TEX_'+k,width=w,height=h,alpha=False,float_buffer=True)
 im.colorspace_settings.name='Non-Color' if normal else 'Linear Rec.709'
 im.pixels.foreach_set(a.ravel());p=root/'Textures'/('TEX_'+k+'.png')
 im.filepath_raw=str(p);im.file_format='PNG';im.save();bpy.data.images.remove(im)
 im=bpy.data.images.load(str(p));im.colorspace_settings.name='Non-Color' if normal else 'sRGB'
 im.pack();im.filepath='//Textures/'+p.name
 return im
def surface():
 C=np.zeros((1024,1024,3),'f');N=C.copy();N[:]=[.5,.5,1];E=C.copy()
 for k,(x,y,d,name) in tiles.items():
    pad=8;u,v=np.meshgrid(*[np.clip(np.arange(d)-pad,0,d-2*pad-1)/(d-2*pad)]*2)
    if name:
        def sample(n):
            a=get(n);l=len(a)
            return a[(v*l).astype(int),(u*l).astype(int)]
        c=sample(name)
        c*=np.array({'Darkwood':[.33,.27,.24],'Bamboo':[1,.9,.74],'Moss':[.39,1.04,.47]}.get(k,[1]*3))
        if name!='Bamboo_Golden':N[y:y+d,x:x+d]=sample(name+'_N')
    else:
        # Periodic flow field in metres. Normal bake includes crossed wave fronts.
        a,b=2*math.pi*u,2*math.pi*v
        h=.52*np.sin(a*4+1.7*np.cos(b*3))+.21*np.sin(b*6+.72*np.sin(a*9))+.22*np.cos(11*b+3*a)+.12*np.sin(18*a+2*b)
        dy,dx=np.gradient(h);nn=np.stack([-dx*1.48,dy*1.48,np.ones_like(h)],2);nn/=np.linalg.norm(nn,axis=-1,keepdims=True)
        N[y:y+d,x:x+d]=.5*nn+.5
        c=(1+.29*h[:,:,None]+.35*(h[:,:,None]>.74))*np.array([.026,.32,.309])
        E[y:y+d,x:x+d]=c*.078
    C[y:y+d,x:x+d]=c
 for k,i in pal.items():
    x=768+i%5*51;y=768+i//5*51;C[y:y+51,x:x+51]=col[k]
    E[y:y+51,x:x+51]=lum.get(k,0)/max(1,13 if k=='Amber' else 3)
 return save('Surface',C),save('Normal',N,True),save('Light',E.reshape(512,2,512,2,3).mean((1,3)))
def tricoords(m):
 a=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',a.ravel())
 vi=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',vi)
 return a,vi
def occ(m,enabled):
 v,ix=tricoords(m);shade=np.ones(len(v),'f')
 if enabled and len(v)>60:
    tree=BVHTree.FromPolygons(v,[f.vertices[:] for f in m.loop_triangles],all_triangles=True)
    rays=[Vector((math.cos(i*2.4),math.sin(i*2.4),.22+.34*(i%5))).normalized() for i in range(9)]
    for j,p in enumerate(m.vertices):
        start=p.co+.013*p.normal;block=0
        for n in rays:
            h=tree.ray_cast(start,n,1.6)[3]
            if h is not None:block+=1-h/1.6
        shade[j]=1-.5*block/len(rays)
 return shade[ix]
def mapmesh(m,role,ao):
 v,ix=tricoords(m);counter=len(m.loops)
 xy=np.zeros((counter,2),'f');color=np.ones((counter,4),'f')
 uv=m.uv_layers.active
 if uv:uv.data.foreach_get('uv',xy.ravel())
 color[:,:3]*=occ(m,ao)[:,None]
 keys=[mt.name[4:] for mt in m.materials]
 petal=m.color_attributes.get('Petal');light=m.color_attributes.get('Luciferin')
 if role=='Flowers':
    assert petal and light
    for t in m.loop_triangles:
        ids=t.vertices[:];corn=t.loops[:]
        c=np.array([petal.data[j].color[:3] for j in ids]);e=np.array([light.data[j].color[:3] for j in ids])
        if keys[t.material_index]!='Garden':c[:]=col[keys[t.material_index]];e[:]=0
        charts.append((xy,corn,c,e))
 else:
    for f in m.polygons:
        k=keys[f.material_index];tile=aliases.get(k,k)
        s=slice(f.loop_start,f.loop_start+f.loop_total)
        if k in aliases:color[s,:3]*=np.clip(col[k]/np.maximum(.003,col[tile]),.27,1.36)
        if tile not in tiles:
            i=pal[tile];xy[s]=((768+i%5*51+25)/1024,(768+i//5*51+25)/1024)
            continue
        x,y,d,_=tiles[tile]
        a=max(range(3),key=lambda i:abs(f.normal[i]))
        local=v[ix[s]][: ,[(a+1)%3,(a+2)%3]]
        if tile=='Leaf':
            idx=(f.index//2)%4
            if f.loop_total==3:z=np.array([[.5,.01],[.025,.94],[.975,.94]])
            elif f.loop_total==4:z=np.array([[.5,.02],[.02,.48],[.5,.98],[.98,.48]])
            else:z=np.clip(local*.5+.5,.02,.98)
            q=(z+[idx%2,idx//2])*.5
        else:
            if not uv or tile in ('Water','Bark','Moss','Stone') or np.ptp(xy[s],0).max()<.0001:q=local.copy()
            else:q=xy[s].copy()
            if k=='Bark':q=q[:,::-1] if a==1 else q
            q*=dict(Teak=.54,Darkwood=.51,Bamboo=.58,Water=.27,Bark=.32,Moss=.28,Fiber=1.55,Stone=.6)[tile]
            # Reflect at boundaries to keep every primitive within its padded tile.
            q=1-abs(q%2-1)
        xy[s]=(np.array([x,y])+8+q*(d-16))/1024
 for a in list(m.color_attributes):m.color_attributes.remove(a)
 vc=m.color_attributes.new(name='BakedAO',type='BYTE_COLOR',domain='CORNER')
 vc.data.foreach_set('color',np.clip(color,0,1).astype('f').ravel())
 for u in list(m.uv_layers):m.uv_layers.remove(u)
 u=m.uv_layers.new(name='SurfaceUV')
 if role!='Flowers':u.data.foreach_set('uv',xy.ravel())
 return (m,xy)
def botanical(flowers):
 # Evaluate every triangle's interpolated albedo and HDR bioluminescence into padded charts.
 step=min(18,int(1024/math.ceil(math.sqrt(len(charts)))))
 assert step>=7,(step,len(charts))
 per=1024//step;edge=1.65;span=step-edge*2
 C=np.zeros((1024,1024,3),'f');E=C.copy()
 y,x=np.mgrid[0:step,0:step];u=np.clip((x+.5-edge)/span,0,1);v=np.clip((y+.5-edge)/span,0,1)
 den=np.maximum(1,u+v);u/=den;v/=den
 w=np.stack([1-u-v,u,v],-1)
 for i,(xy,corners,c,e) in enumerate(charts):
    x=(i%per)*step;y=(i//per)*step
    xy[list(corners)]=(np.array([x,y])+edge+span*np.array([[0,0],[1,0],[0,1]]))/1024
    C[y:y+step,x:x+step]=w@c*.79;E[y:y+step,x:x+step]=w@e*.245
 for m,xy in flowers:m.uv_layers.active.data.foreach_set('uv',xy.ravel())
 (root/'Checks/Bake.json').write_text(json.dumps(dict(garden_charts=len(charts),cell_px=step,palette=pal,tiles=tiles,local_AO_rays=9),indent=2))
 return save('Petal',C),None,save('Luciferin',E)
def material(role,tex):
 m=bpy.data.materials.new('MAT_Mobile_'+role);m.use_nodes=True
 m.diffuse_color={'Forest':(.06,.17,.069,1),'Flowers':(.18,.16,.49,1),'Water':(.021,.34,.39,1),'Cliff':(.13,.15,.16,1)}.get(role,(.47,.24,.10,1))
 tree=m.node_tree;node=tree.nodes.new;link=tree.links.new
 bs=tree.nodes.get('Principled BSDF');bs.location=(120,170);tree.nodes.get('Material Output').location=(463,180)
 def read(im,y):
    t=node('ShaderNodeTexImage');t.image=im;t.location=(-782,y);return t.outputs[0]
 vc=node('ShaderNodeVertexColor');vc.layer_name='BakedAO';vc.location=(-729,480)
 al=node('ShaderNodeMixRGB');al.blend_type='MULTIPLY';al.inputs[0].default_value=1;al.location=(-235,360)
 link(vc.outputs[0],al.inputs[1]);link(read(tex[0],185),al.inputs[2]);link(al.outputs[0],bs.inputs['Base Color'])
 if tex[1] and role in ['Lodge','Water','Forest','Cliff','Seat']:
    nm=node('ShaderNodeNormalMap');nm.location=(-284,-89);link(read(tex[1],-159),nm.inputs['Color']);nm.inputs['Strength'].default_value=.62;link(nm.outputs[0],bs.inputs['Normal'])
 link(read(tex[2],-492),bs.inputs['Emission Color'])
 m['day']={'Lodge':1.26,'Bridge':1.45,'Seat':.16,'Water':.15,'Flowers':.18}.get(role,.085)
 m['night']={'Lodge':8.,'Bridge':6.,'Flowers':3.65,'Water':2.6,'Forest':3.3,'Cliff':3.3}.get(role,3.)
 bs.inputs['Emission Strength'].default_value=m['day']
 bs.inputs['Roughness'].default_value={'Water':.14,'Lodge':.45,'Seat':.48,'Forest':.55,'Cliff':.76}.get(role,.5)
 return m
