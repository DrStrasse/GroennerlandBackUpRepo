"""Subtle fine-fibre finish on the NEW continuous hair atlas, never native face materials.
Base strand layout/colour remains baked from the read-only native references.
"""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
import struct,json,shutil
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');O=R/'short_base_v10c';D=R/'short_base_v10c_unfinished_texture';D.mkdir(exist_ok=True);M=O/'addon/materials/models/gr/female_fix05/short_base_v10'
s=(P/'refine_short_base_v10_textures.py').read_text();exec(s[s.index('def vtf('):s.index('from short_base_v10_texture_seams')]);rows=[]
for ident,seed in [('female_hawke',41),('female_wraith',73)]:
 name=ident+'_v10_short_base'
 for suffix in ['_diffuse.png','_normal.png']:
  if not (D/(name+suffix)).exists():shutil.copy2(O/(name+suffix),D/(name+suffix))
 a=np.array(Image.open(D/(name+'_diffuse.png')),float);rgb=a[:896,:,:3];mask=a[:896,:,3]>107;h,w=mask.shape;rng=np.random.default_rng(seed);noise=rng.normal(size=(h,w));fib=ndi.gaussian_filter(noise,(8.,.5),mode='wrap');fib/=max(np.std(fib),1e-9);yy,xx=np.indices((h,w));phase=xx+16*np.log1p(yy/35.)+24*np.sin(2*np.pi*xx/w)*np.clip(yy/400,0,1);fib=ndi.map_coordinates(fib,[yy,phase%w],order=1,mode='grid-wrap',prefilter=False);fib=np.clip(fib,-2.5,2.5);polefade=np.clip(yy/18,0,1);strength=.65 if ident=='female_hawke' else 1.55;rgb+=fib[:,:,None]*strength*polefade[:,:,None]*mask[:,:,None]
 if ident=='female_wraith':
  lum=rgb@np.array([.2126,.7152,.0722]);low=ndi.gaussian_filter(lum,(12,28),mode='wrap');targets=np.percentile(low,60,axis=1)[:,None];rise=np.maximum(0,targets-low)*.24*np.clip((360-yy)/160,0,1)*mask;rgb+=rise[:,:,None]
 else:rise=np.zeros((h,w))
 a[:896,:,:3]=rgb;im=Image.fromarray(np.uint8(np.clip(a,0,255)));normal=np.array(Image.open(D/(name+'_normal.png')).resize((w,1024),Image.Resampling.BILINEAR),float)/127.5-1;height=fib*strength/255.*polefade;gy,gx=np.gradient(height);normal[:896,:,0]-=gx*.65*mask;normal[:896,:,1]+=gy*.65*mask;normal/=np.maximum(np.linalg.norm(normal,axis=2)[:,:,None],1e-8);nimg=Image.fromarray(np.uint8(np.clip((normal+1)*127.5,0,255))).resize((1024,512),Image.Resampling.BILINEAR);im.save(O/(name+'_diffuse.png'));nimg.save(O/(name+'_normal.png'));(M/(name+'.vtf')).write_bytes(vtf(im));(M/(name+'_n.vtf')).write_bytes(vtf(nimg,True));rows.append({'model':ident,'native_baked_colour_and_strand_flow_preserved':True,'fine_fibre_overlay_RGB_standard_scale':strength,'seed':seed,'normal_microrelief_added':True,'broad_crown_albedo_max_adjustment_RGB':float(np.max(rise)),'original_shared_materials_modified':False});print('V10_FINE_FIBRE_FINISH',ident,flush=True)
(P/'SHORT_BASE_V10_FINE_FIBRE_FINISH.json').write_text(json.dumps(rows,indent=2))
