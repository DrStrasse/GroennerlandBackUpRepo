"""Rebuild female band upper rim as a continuous smooth textile strip.
External rim has a broad level plateau instead of a narrow shoulder spike; inward
rim transitions smoothly down to clear the armpit. Clothing/head sources untouched.
Run with Blender. Output is a separate FIX04 candidate, never writes FIX03.
"""
from pathlib import Path
import sys,os,json,math,shutil,collections,struct
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix04');B=Path('/var/tmp/gr_uniform_fix03/kit');K=R/'kit';R.mkdir(exist_ok=True)
if not K.exists():shutil.copytree(B,K,copy_function=os.link,ignore=shutil.ignore_patterns('__pycache__'))
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,header,weights
sys.path.insert(0,str(P.parent/'uniform_fix02'));from skinning import world
D=K/'addon/materials/models/gr/uniform_fix04/female_bands';D.mkdir(parents=True,exist_ok=True);(P/'artwork').mkdir(exist_ok=True)
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data.encode() if isinstance(data,str) else data)
def vtf(im):
 levels=[im.convert('RGBA')]
 while levels[-1].width>1 or levels[-1].height>1:levels.append(levels[-1].resize((max(1,levels[-1].width//2),max(1,levels[-1].height//2)),Image.Resampling.BOX))
 hd=bytearray(80);hd[:4]=b'VTF\0';struct.pack_into('<III',hd,4,7,2,80);struct.pack_into('<HHIHH',hd,16,im.width,im.height,0,1,0);struct.pack_into('<fI',hd,48,1.,0);hd[56]=len(levels);struct.pack_into('<I',hd,57,0xffffffff);struct.pack_into('<H',hd,63,1);return bytes(hd)+b''.join(i.tobytes() for i in reversed(levels))
def frame(d):
 w=world(d);a=w['ValveBiped.Bip01_R_UpperArm'][:3,3];ax=w['ValveBiped.Bip01_R_Forearm'][:3,3]-a;ax/=np.linalg.norm(ax);lat=np.array([-1.,0,0]);lat-=ax*(lat@ax);lat/=np.linalg.norm(lat);front=np.cross(ax,lat)
 if front[1]>0:front=-front
 return a,ax,lat,front
def bary(tr,hit):
 a,b,c=tr;ab=b-a;ac=c-a;den=(ab@ab)*(ac@ac)-(ab@ac)**2;h=hit-a;v=((ac@ac)*(h@ab)-(ab@ac)*(h@ac))/den if abs(den)>1e-12 else 0;w=((ab@ab)*(h@ac)-(ab@ac)*(h@ab))/den if abs(den)>1e-12 else 0;co=np.maximum([1-v-w,v,w],0);return co/co.sum()
def blur(a):return (np.roll(a,1,1)+np.roll(a,-1,1)+np.pad(a,((1,1),(0,0)),mode='edge')[:-2]+np.pad(a,((1,1),(0,0)),mode='edge')[2:])/4
artmetrics={a['department']:a for a in json.loads((P.parent/'uniform_fix03/FEMALE_UPRIGHT_TRIAL.json').read_text())['artwork']}
layout=[]
for dep in os.environ.get('DEPTS','fg,party').split(','):
 # Keep the previous physical print footprint; replace the surface/UV chart rather
 # than hiding the rim fault by shrinking the emblem. Artwork design remains exact.
 tlo,thi=(5.,9.677) if dep=='party' else (2.,8.70);tc=(tlo+thi)/2;pw,ph=artmetrics[dep]['physical_emblem_width_height_su'];pw=2.08 if dep=='party' else pw
 alpha=Image.open(P.parent/'uniform_fix03/artwork'/(dep+'_print_only.png')).convert('RGBA');alpha=alpha.crop(alpha.getbbox());circ=2*math.pi*1.25;size=(round(pw/circ*1024),round(ph/(thi-tlo)*1024));alpha=alpha.resize(size,Image.Resampling.LANCZOS)
 if dep=='party':src=Image.open(P.parent/'uniform_fix03/research/party_a.png').convert('RGB');image=Image.new('RGB',(1024,1024),src.getpixel((4,4)))
 else:
  src=Image.open(P.parent/'uniform_fix03/research'/(dep+'.png')).convert('RGB');image=Image.new('RGB',(1024,1024));tile=src.crop((0,0,512,1024));image.paste(tile,(0,0));image.paste(tile,(512,0))
 cy=round((tc-tlo)/(thi-tlo)*1024);image.paste(alpha,((1024-alpha.width)//2,cy-alpha.height//2),alpha);image.save(P/'artwork'/('band_f_'+dep+'.png'));name='band_f_'+dep;runtime='models/gr/uniform_fix04/female_bands/'+name;put(D/(name+'.vtf'),vtf(image));put(D/(name+'.vmt'),'"VertexLitGeneric"\n{\n "$basetexture" "'+runtime+'"\n "$model" "1"\n "$phong" "0"\n}\n')
 layout.append({'department':dep,'nominal_previous_print_width_height_su':[pw,ph],'strip_axial_range_su':[tlo,thi],'new_print_axial_center_su':tc,'emblem_pixel_size':list(size),'emblem_paste_pixel_box':[(1024-alpha.width)//2,cy-alpha.height//2,(1024-alpha.width)//2+alpha.width,cy-alpha.height//2+alpha.height],'inner_hem_unprinted_sample_V':.015,'status':'ART_CENTERED_WITHOUT_SHRINKING_PRIOR_NOMINAL_PHYSICAL_FOOTPRINT'})
(P/'TEXTURE_LAYOUT.json').write_text(json.dumps(layout,indent=2))
print('FEMALE_RIM_TEXTURES_BUILT',flush=True)
