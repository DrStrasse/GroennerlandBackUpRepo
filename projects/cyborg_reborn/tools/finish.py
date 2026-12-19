from pathlib import Path
import numpy as np
from helmet import edge_height, edge_radii
from PIL import Image,ImageDraw

root=Path(__file__).resolve().parents[1]
out=root/'build/kit'; out.mkdir(exist_ok=True,parents=True)
colors=['727d4b','4a4641','212324','9b9387','795131','0c1014','ff9a27']
materials=['shell','gunmetal','bellows','alloy','copper','optics','signal']
metal=[.43,.77,.04,.93,.82,.89,.08]
rough=[.48,.36,.81,.33,.38,.24,.22]
textured_metals=(1,3,4)
patterns={'woodland':'282723 393934 50513e 816f59','urban':'282d30 404548 626669 878782','winter':'495152 8a9397 b6bcb9 e0dfd6','steppe':'564832 95744f ba9e78 d4c399','industrial':'171a1b 2b3032 353c3f 45494a','ceremony':'9fa4a0 bcbeb7 c9cbc3 d7d9d0'}

def rgb(h):return [int(h[i:i+2],16) for i in (0,2,4)]

from scipy import ndimage as nd
from collections import defaultdict


def atlas(size):
    """Rasterize actual surface positions and fold angles, including both UV seams."""
    from frame import parts,paint
    edges=defaultdict(list);xyz=np.zeros((size,size,3),'f');occupied=np.zeros((size,size),bool)
    for bone,group in parts.items():
        for mat,fs in group:
            if mat!=paint:continue
            for pos,n,t in fs:
                uv=t*size-.5
                for i in range(3):
                    line=[i-1,i];key=tuple(sorted(tuple(x) for x in pos[line]))
                    edges[key].append((uv[line],n[0]))
                x,y=uv.min(0).astype(int);x1,y1=uv.max(0).astype(int)+1
                dy,dx=np.mgrid[y:y1,x:x1];dv,du=dy-uv[0,1],dx-uv[0,0]
                (a,b),(c,d)=uv[1:]-uv[0];det=a*d-b*c
                assert abs(det)>1e-6
                w1=(du*d-dv*c)/det;w2=(dv*a-du*b)/det
                ok=(w1>=0)&(w2>=0)&(w1+w2<=1)
                idx=dy[ok],dx[ok];occupied[idx]=True
                xyz[idx]=pos[0]+w1[ok,None]*(pos[1]-pos[0])+w2[ok,None]*(pos[2]-pos[0])
    lines=Image.new('L',(size,size));brush=ImageDraw.Draw(lines)
    for pair in edges.values():
        if len(pair)!=2:continue
        sharpness=np.clip((1-np.dot(pair[0][1],pair[1][1]))*1.95-.038,0,1)
        if sharpness>0:
            for segment,norm in pair:brush.line(tuple(segment.ravel()),int(sharpness*255),width=2)
    edge=np.asarray(lines,dtype='f')/255
    edge=nd.maximum_filter(edge,2)*.58+nd.gaussian_filter(edge,1.8)*.83+nd.gaussian_filter(edge,6)*.62
    # Pull edge colours into the margins to prevent dark seams at lower mips.
    dist,near=nd.distance_transform_edt(~occupied,return_indices=True)
    pad=(dist>0)&(dist<9);xyz[pad]=xyz[near[0][pad],near[1][pad]]
    return xyz,edge,dist<9


def markings(x,y,z):
    # Stencil applied only to the front of the breastplate, no floating geometry.
    mask=np.zeros(x.shape,'f');plate=(y<-14)&(z>183)&(z<198)
    u=(x+11.6)/1.9;v=(z-191)/2.7
    mask[plate&(abs(u)+abs(v)<1)&(abs(u)>.09)&(abs(v)>.09)]=1
    digits=['1111/1000/1000/1011/1001/1001/1111','1110/1001/1001/1110/1010/1001/1001',
            '1111/1001/1001/1001/1001/1001/1111','1111/0001/0001/0010/0010/0100/0100']
    for j,letter in enumerate(digits):
        xx=((x-7.65-j*2.12-(.82 if j>1 else 0))/.425);zz=(193.75-z)/.55
        grid=np.array([list(row) for row in letter.split('/')],dtype='f')
        ok=plate&(xx>=0)&(xx<4)&(zz>=0)&(zz<7)
        mask[ok]=grid[zz[ok].astype(int),xx[ok].astype(int)]
    return mask


def bake():
    rng=np.random.default_rng(7036);size=2048;shape=(size,size)
    xyz,edge,inside=atlas(size);x,y,z=np.moveaxis(xyz,2,0)
    def field(n):
        return np.asarray(Image.fromarray(rng.normal(size=(n,n)).astype('f')).resize(shape,Image.Resampling.BICUBIC))
    def volume(period):
        return nd.map_coordinates(rng.normal(size=(64,64,64)).astype('f'),np.moveaxis(xyz,2,0)/period+20,order=1,mode='grid-wrap')
    grain=field(size);fleck=field(880);streak=field(290);oil=field(45)
    mask=volume(9)*1.2+volume(5.8)*.53+volume(2)*.19+volume(.8)*.09+grain*.023
    # Finer mottling on the helmet. Independent RNG so body wear stays stable.
    # Undo the rigid head pitch for shell-local paint wear and stamped crease.
    head=(z>205)&(abs(x)<18.8)
    hy=(y+2.45)*np.cos(.115)+(z-213.75)*np.sin(.115)-1.5
    hz=(z-213.75)*np.cos(.115)-(y+2.45)*np.sin(.115)+210
    cloud=np.random.default_rng(840).normal(size=(64,64,64)).astype('f')
    mask[head]=mask[head]*.57+.06+nd.map_coordinates(cloud,xyz[head].T/3.8,order=1,mode='grid-wrap')*.92
    labels=np.digitize(mask,[-.58,.05,.66]);chips=fleck*.48+grain*.44+streak*.52+oil*.21
    scratch=Image.new('L',shape);draw=ImageDraw.Draw(scratch)
    for i in range(1900):
        sx,sy=rng.uniform(0,size,2);a=rng.normal(.9,.84);k=rng.exponential(9)
        draw.line((sx,sy,sx+np.cos(a)*k,sy+np.sin(a)*k),int(rng.uniform(48,214)))
    scrape=np.array(scratch,dtype='f')/255
    impacts=chips+edge*1.62+np.clip((32-z)/41,0,.39)
    # Exposed bead; the shoulder is shaded by its geometry.
    c=np.clip(-(hy+4.1)/19.6,-1,1)
    # Recover the same elliptical rim parameter used by helmet.build.
    for _ in range(5):
        rx,ry=edge_radii(c)
        c=np.clip(-(hy+4.1)/ry,-1,1)
    lip=edge_height(c)
    radius=(x/rx)**2+((hy+4.1)/ry)**2
    rim=(radius>.95)&head&(abs(hz-lip)<.31)
    impacts[rim]+=1.65
    # The exposed rolled edge and shoulder pick up fine longitudinal wear.
    # Keep the scuffs in model space, including across UV chart boundaries.
    shoulder=head & (abs(hz-222.1-.06*(hy+4.1))<.18)
    impacts[shoulder]+=.63
    exposed=(z<100)|((abs(x)>46)&(z<165))
    impacts+=exposed*edge*.48
    scrape=np.maximum(scrape,.88*((edge>.57)&(streak>.67)&(fleck>-.2)))
    bare=np.maximum(np.clip((impacts-1.96)*2,0,1),scrape)
    primer=np.clip((impacts-1.64)*2,0,1);logo=markings(x,y,z)
    dirt=oil*4+streak*3+fleck*4+grain*4+edge*17
    # Local, unlit material samples from the supplied artwork. Only paint chips,
    # not an image plane or a front projection; the same finish wraps the back.
    ref=Image.open(root/'art/GR_210_Woodland.jpg').convert('RGB')
    samples=[]
    for bounds in [(470,208,590,289),(260,178,332,223),(367,705,435,797),(300,1018,371,1081)]:
        patch=np.asarray(ref.crop(bounds),dtype='f');patch-=nd.gaussian_filter(patch,(16,16,0))
        samples.append(patch)
    patina=np.zeros_like(xyz)
    for j,src in enumerate(samples):
        area=labels==j
        for c in range(3):patina[:,:,c][area]=nd.map_coordinates(src[:,:,c],[(z[area]+y[area]*.63)*6.7,(x[area]+y[area]*.73)*6.7],order=1,mode='reflect')
    # Steel wear is a separate tiling finish, not camouflage on metal.
    for i in textured_metals:
        tile=np.array(rgb(colors[i]),dtype='f')+((grain[:512,:512]*6+fleck[:512,:512]*8+oil[:512,:512]*7-60*scrape[:512,:512])[:,:,None])
        tile*=np.linspace(1.06,.8,512,dtype='f')[:,None,None]
        Image.fromarray(np.uint8(np.clip(tile,0,255))).save(out/(materials[i]+'.png'))
    for key,values in patterns.items():
        base=np.array([rgb(v) for v in values.split()],dtype='f')[labels]
        if key=='ceremony':base=base*.16+179
        if key=='industrial':base=base*.46+24
        wear=.12 if key=='ceremony' else 1
        paint=base+wear*(dirt[:,:,None]+patina*.58)
        # Dark return under the front shield; leave adjacent arm plates alone.
        bevel=(abs(x)<23)&(y<-13)&(z>171)&(z<180+abs(x)/23)
        paint[bevel]*=.69
        paint+=logo[:,:,None]*(220-paint)
        paint+=wear*primer[:,:,None]*(np.array([95,78,61],dtype='f')-paint)
        paint+=wear*bare[:,:,None]*((153+15*grain)[:,:,None]-paint)
        paint[~inside]=[62,60,54]
        im=Image.fromarray(np.uint8(np.clip(paint,0,255)))
        if key!='woodland':im=im.resize((1024,1024),Image.Resampling.LANCZOS)
        im.save(out/(key+'.png'))
    rm=np.dstack([np.ones(shape,dtype='f')*255,137+grain*6+oil*10-57*bare,69+bare*174]);rm[~inside]=[255,135,72]
    Image.fromarray(np.uint8(np.clip(rm,0,255))).resize((1024,1024)).save(out/'surface.png')
    dy,dx=np.gradient((.028*grain+.045*fleck-.23*bare-.12*primer)*inside);normal=np.dstack([-dx,dy,np.ones(shape,dtype='f')]);normal/=np.linalg.norm(normal,axis=2)[:,:,None]
    Image.fromarray(np.uint8(127.5*(normal+1))).resize((1024,1024)).save(out/'normal_gl.png')
if __name__=='__main__':bake()
