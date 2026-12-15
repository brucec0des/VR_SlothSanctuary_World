"""Periodic gravity ripples, concentrated light and flow. Run inside Blender once."""
import bpy,numpy as np,math,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent/'Maps';results={}
def save(key,a):
 n=len(a);p=D/('TEX_Q3_'+key+'.png')
 assert not p.exists()
 img=bpy.data.images.new(key,width=n,height=n,float_buffer=False,alpha=True)
 img.colorspace_settings.name='Non-Color'
 a=np.clip(a,0,1); data=np.ones((n,n,4),'f');data[:,:,:a.shape[-1]]=a
 img.pixels.foreach_set(data.ravel());img.filepath_raw=str(p);img.file_format='PNG';img.save()
 results[p.name]={'size':n,'range':[float(a.min()),float(a.max())],'mean':a.mean((0,1)).round(4).tolist(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def grid(n):return np.meshgrid(np.arange(n)*math.tau/n,np.arange(n)*math.tau/n)
def waves(u,v,k,octaves,seed=37,flow=1):
 rng=np.random.default_rng(seed);a=np.zeros_like(u)
 for i in range(octaves):
    theta=rng.uniform(0,math.tau);l=rng.uniform(.65,1.5)*k
    x=round(l*np.cos(theta));y=round(l*np.sin(theta)*flow)
    a+=np.sin(x*u+y*v+rng.random()*math.tau)
 return a/np.sqrt(octaves*.5)
def norm(h):return (h-h.mean())/h.std()
def delta(h,a):return (np.roll(h,-1,a)-np.roll(h,1,a))*.5
n=512;u,v=grid(n)
h=waves(u,v,4,12)+.45*waves(u,v,9,10,70,.64)+.131*waves(u,v,18,12,89)+.032*waves(u,v,35,12,4)
a=np.stack([-delta(h,1)*1.22,-delta(h,0)*1.22,np.ones_like(u)],-1)
save('RippleN',.5+.5*a/np.linalg.norm(a,axis=-1,keepdims=True))
# Fold a dense grid of projected rays and filter the irradiance periodically.
def focus():
 size=1024;x,y=grid(size)
 h=waves(x,y,5,12,46)+.26*waves(x,y,8,8,35)+.053*waves(x,y,14,6,1)
 out=np.zeros((n,n))
 for s in (1.,1.14):
    p=(x-delta(h,1)*s*4.25)*n/math.tau;q=(y-delta(h,0)*s*4.25)*n/math.tau
    i=np.floor(p).astype(int);j=np.floor(q).astype(int);r=p-i;t=q-j
    for l in range(2):
        for m in range(2):
            np.add.at(out,((j+l)%n,(i+m)%n),(r if m else 1-r)*(t if l else 1-t))
 for axis in (0,1,0,1):
    out=(np.roll(out,1,axis)+out*2+np.roll(out,-1,axis))*.25
 return out/out.mean()
r=focus()
light=np.clip(.611+.29*np.tanh((r-.44)*.72)+.026*waves(u,v,2,7,67),.41,1)
save('Caustic',np.stack([light*.96,light,light],-1))
gl=np.clip((h+.39*waves(u,v,14,7,83)-1.69)**2*.27,0,1)*(h>1.46)
gl*=np.clip(.52+.34*waves(u,v,2,6),0,1)
save('Glints',np.stack([np.ones_like(gl)*.74,np.ones_like(gl)*.968,np.ones_like(gl),gl],-1))
t=u+.048*waves(u,v,2,6,6,.53)+.011*waves(u,v,7,4,71,.43)
flow=norm(.83*waves(t,v,12,10,12,.27)+.58*waves(t,v,38,14,53,.11)+.45*waves(t,v,75,9,7,.05))
f=.64+.185*np.tanh(flow*.84)+.093*waves(u,v,4,8,27,.46)
save('Flow',np.stack([f*.85,f*.971,f],-1))
(Path(__file__).parent/'Checks/Maps.json').write_text(json.dumps(results,indent=1))
print('maps written',list(results))
