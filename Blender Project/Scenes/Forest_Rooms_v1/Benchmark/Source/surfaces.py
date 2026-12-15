"""Deterministic seamless grain, pore, fibre and skin maps. Run with Python, Pillow and numpy."""
from pathlib import Path
import numpy as np
from PIL import Image
dest=Path(__file__).resolve().parents[1]/'Textures'
r=np.random.default_rng(574)
s=1024
y,x=np.mgrid[:s,:s]/s
p=np.pi*2
def noise(a,b=None):
    b=b or a
    v=r.normal(0,1,(b,a))
    def part(Q):
        lo=np.floor(Q).astype(int)
        t=Q-lo
        return lo,t*t*(3-2*t)
    i,f=part(x*a);j,g=part(y*b)
    return sum(v[(j+dy)%b,(i+dx)%a]*(f if dx else 1-f)*(g if dy else 1-g) for dx in (0,1) for dy in (0,1))
def save(k,base,col,h,amp):
    Image.fromarray(np.clip(col,0,255).astype('uint8')).save(dest/('TEX_'+k+'.png'))
    dy,dx=np.gradient(h)
    nor=np.stack([-dx*amp,dy*amp,np.ones_like(h)],-1)
    nor/=np.linalg.norm(nor,axis=-1,keepdims=True)
    Image.fromarray((127.5+127.5*nor).astype('uint8')).save(dest/('TEX_'+k+'_N.png'))
def tint(a,b,f):
    return np.array(a)+(np.array(b)-a)*np.expand_dims(f,-1)
grain=noise(670);m=noise(12);a=noise(48);b=noise(220);n=noise(5)
u=y+.009*noise(4,12)+.006*noise(2,28)+.0009*a
h=.42+.115*noise(3,27)+.085*noise(10,144)+.065*noise(18,506)+.042*grain+.19*np.abs(np.sin(p*u*38))**.3-.105*np.maximum(0,np.sin(p*u*138))**5
save('Heartwood',0,tint([65,22,9],[224,150,84],h),h,1.5)
h=.48+.15*m+.096*a+.078*b+.052*grain-.205*np.exp(-np.abs(n+.32*a+.12*b)*36)
save('Lava',0,tint([14,16,24],[129,124,111],h)+np.minimum(0,m[...,None])*[6,4,-2],h,3.1)
h=.41+.14*noise(18,4)+.1*noise(60,10)+.076*a+.058*b+.04*grain-.225*np.abs(np.cos(p*(x+.02*noise(6)+.002*a)*22))**6
save('Ceiba',0,tint([25,17,18],[141,111,80],h)+np.maximum(0,n[...,None])*[1,18,0],h,4)
u=x*48+.024*a;v=y*48+.026*a
h=.31+.23*np.cos(np.pi*u)*np.cos(np.pi*v)+.23*np.abs(np.sin(np.pi*u)*np.sin(np.pi*v))+.047*grain+.05*a+.06*noise(20,210)
save('Basket',0,tint([119,62,26],[250,212,150],h),h,2.6)
# A four-quadrant texture atlas, blunt lance / ginger / speckled epiphyte / frond.
u=abs(2*(x*2%1)-1);v=y*2%1
ridge=np.maximum(0,np.cos(p*(14*v+2.1*u+.68*u*u+.031*a)))**9
stem=np.exp(-u*44);dew=np.maximum(0,b-1)**1.8
h=.28+.43*stem+.17*ridge+.24*v-.14*u+.06*a+.057*b+.065*m+.046*grain+.06*dew
raw=tint([3,28,24],[82,178,86],h)
raw[x>.5]=tint([8,39,33],[157,193,58],h)[x>.5]
raw[y>.5]*=np.array([.52,1,1.33]);raw+=np.expand_dims(stem+.25*ridge,-1)*np.array([120,52,4])
save('Understory',0,raw,h,1.5)
