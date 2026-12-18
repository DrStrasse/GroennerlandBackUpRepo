from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw

root=Path(__file__).resolve().parents[1]
out=root/'build/kit'; out.mkdir(exist_ok=True,parents=True)
colors=['727d4b','414445','212324','94908a','8f683f','131c21','ff9a27','e9dfbd']
materials=['shell','gunmetal','bellows','alloy','copper','optics','signal','ceramic']
metal=[.36,.81,.04,.93,.82,.57,.08,.16]
rough=[.54,.38,.81,.33,.38,.15,.22,.51]
patterns={'woodland':'252b24 4b5538 69704b 877359','urban':'282d30 404548 626669 878782','winter':'495152 8a9397 b6bcb9 e0dfd6','steppe':'564832 95744f ba9e78 d4c399','industrial':'171a1b 2b3032 353c3f 45494a','ceremony':'9fa4a0 bcbeb7 c9cbc3 d7d9d0'}

def rgb(h):return [int(h[i:i+2],16) for i in (0,2,4)]

def bake():
    rng=np.random.default_rng(7036);size=1024;shape=(size,size)
    def field(n):
        noise=Image.fromarray(rng.normal(size=(n,n)).astype('f')).resize(shape,Image.Resampling.BICUBIC)
        return np.array(noise)
    grain=field(size); fleck=field(250); streak=field(70);oil=field(13)
    mask=field(8)+field(19)*.51+field(51)*.23+streak*.12+fleck*.056
    labels=np.digitize(mask,[-.84,.08,.93]);chips=fleck*.52+grain*.55+streak*.58+oil*.31
    scratch=Image.new('L',shape);draw=ImageDraw.Draw(scratch)
    for i in range(760):
        x,y=rng.uniform(0,size,2);a=rng.normal(.9,.6);k=rng.exponential(10)
        draw.line((x,y,x+np.cos(a)*k,y+np.sin(a)*k),int(rng.uniform(50,210)))
    scrape=np.array(scratch)/255
    bare=np.maximum(np.clip((chips-1.83)*2,0,1),scrape)
    for key,values in patterns.items():
        base=np.array([rgb(v) for v in values.split()])[labels].astype(float)
        dirt=oil*4+streak*4+fleck*3+grain*4
        if key=='ceremony':base=base*.16+185;dirt*=.32
        if key=='industrial':base=base*.46+24
        paint=base+dirt[:,:,None];b=bare if key!='ceremony' else bare*.06
        paint+=b[:,:,None]*((147+14*grain)[:,:,None]-paint)
        Image.fromarray(np.uint8(np.clip(paint,0,255))).save(out/(key+'.png'))
    rm=np.dstack([np.ones(shape)*255,142+grain*7+oil*11-50*bare,71+bare*166]);Image.fromarray(np.uint8(np.clip(rm,0,255))).save(out/'surface.png')
    y,x=np.gradient(.045*grain+.08*fleck-.2*bare);normal=np.dstack([-x,y,np.ones(shape)]); normal/=np.linalg.norm(normal,axis=2)[:,:,None]
    Image.fromarray(np.uint8(127.5*(normal+1))).save(out/'normal_gl.png')
if __name__=='__main__':bake()
