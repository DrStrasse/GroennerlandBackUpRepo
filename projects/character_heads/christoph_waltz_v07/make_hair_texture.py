from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
P=Path(__file__).resolve().parent;N=2048;rng=np.random.default_rng(701)
y,x=np.mgrid[0:N,0:N];u=x/(N-1)*2-1;v=1-y/(N-1)*2;r=np.sqrt(u*u+v*v);noise=rng.normal(0,1.1,(N,N))
base=np.stack([54+noise,42+noise*.8,31+noise*.6],-1).clip(0,255).astype('uint8');im=Image.fromarray(base,'RGB');d=ImageDraw.Draw(im)
def pix(xy):return [tuple(a) for a in np.c_[(xy[:,0]+1)*(N-1)/2,(1-xy[:,1])*(N-1)/2]]
# A narrow interrupted part; strand roots overlap it rather than forming a painted stripe.
for k in range(180):
 vv=-.86+k/179*1.55;xx=.27-.13*(vv+.6);yy=(1-vv)*(N-1)/2;xx=(xx+1)*(N-1)/2
 if rng.random()>.28:d.ellipse((xx-2,yy-3,xx+2,yy+3),fill=(73,57,41))
t=np.linspace(0,1,44)[:,None]
for side,count in [(-1,12000),(1,8500)]:
 for k in range(count):
  vv=rng.uniform(-.96,.91);partx=.27-.13*(vv+.6);p0=np.array([partx+side*rng.uniform(.002,.025),vv]);ev=np.clip(vv+.24+.07*(1-vv*vv)+rng.normal(0,.022),-.98,.985);ex=side*np.sqrt(max(.005,1-ev*ev));p3=np.array([ex,ev]);p1=p0+np.array([side*rng.uniform(.23,.35),rng.uniform(-.13,.03) if vv<-.4 else rng.uniform(.04,.15)]);p2=p3+np.array([-side*rng.uniform(.18,.30),-.16+rng.normal(0,.025)])
  xy=(1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3
  xy[:,1]+=.003*np.sin(t[:,0]*10+rng.uniform(0,6))*np.sin(t[:,0]*np.pi)
  brightness=rng.normal(1,.17);color=tuple(int(np.clip(c*brightness,0,255)) for c in (66,51,37));d.line(pix(xy),fill=color,width=1 if rng.random()<.94 else 2)
# Sparse, fine cross-flow accents avoid perfectly parallel fine lines.
im=im.filter(ImageFilter.GaussianBlur(.16));a=np.arctan2(u,-v);edge=.994+.0022*np.sin(53*a)+.0014*np.sin(113*a+1.2);alpha=np.clip((edge-r)/.009,0,1)
rgba=np.dstack([np.array(im),np.uint8(alpha*255)]);Image.fromarray(rgba,'RGBA').save(P/'textures/Hair_v07_directional_RGBA.png');print('HAIR_TEXTURE_GENERATED',flush=True)
