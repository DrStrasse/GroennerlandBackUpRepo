"""Native strand-detail restoration, alpha-edge bleed removal, packed skin/hair material.
Only NEW Hawke/Wraith base textures. No shared face/shoe/skin materials edited.
"""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
import struct,subprocess,json
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');I=R/'short_base_v9';O=R/'short_base_v10';D=R/'v10_texture_audit';D.mkdir(exist_ok=True);O.mkdir(exist_ok=True);M=O/'addon/materials/models/gr/female_fix05/short_base_v10';M.mkdir(parents=True,exist_ok=True)
def decode(src,dst):
 if not dst.exists():subprocess.run(['/usr/local/bin/python',str(P.parent/'uniform_v04_modular/decode_texture.py'),str(src),str(dst)],check=True)
 return Image.open(dst).convert('RGBA')
def vtf(im,normal=False):
 levels=[im.convert('RGBA')];coverage=np.mean(np.array(levels[0])[:,:,3]>107)
 while levels[-1].width>1 or levels[-1].height>1:
  down=levels[-1].resize((max(1,levels[-1].width//2),max(1,levels[-1].height//2)),Image.Resampling.BOX)
  if not normal and down.width>=8:
   a=np.array(down);al=a[:,:,3].astype(float);lo,hi=.5,2.
   for _ in range(10):
    mid=(lo+hi)/2
    if np.mean(al*mid>107)<coverage:lo=mid
    else:hi=mid
   a[:,:,3]=np.uint8(np.clip(al*(lo+hi)/2,0,255));down=Image.fromarray(a)
  levels.append(down)
 w,h=im.size;hd=bytearray(80);hd[:4]=b'VTF\0';struct.pack_into('<III',hd,4,7,2,80);struct.pack_into('<HHIHH',hd,16,w,h,0x80 if normal else 0x2000,1,0);struct.pack_into('<fI',hd,48,1.,0);hd[56]=len(levels);struct.pack_into('<I',hd,57,0xffffffff);struct.pack_into('<H',hd,63,1)
 return bytes(hd)+b''.join(level.tobytes() for level in reversed(levels))
from short_base_v10_texture_seams import equalize_hair_seams
rows=[]
for ident,ref in [('female_hawke','joey_facemap'),('female_wraith','kanisha_cylmap')]:
 src=Image.open(D/(ref+'.png')).convert('RGB');native=np.array(src,float);hh,ww=native.shape[:2];lum=native@np.array([.2126,.7152,.0722]);detail=lum-ndi.gaussian_filter(lum,.9)
 old=decode(I/'addon/materials/models/gr/female_fix05/short_base_v9'/(ident+'_v9_short_hair.vtf'),D/(ident+'_v9_hair.png'));old_alpha=np.array(old.getchannel('A').resize(src.size,Image.Resampling.BICUBIC))/255.
 # Keep the established hairline, break its hard cutout only at subpixel strand scale.
 mask=old_alpha>.42;sd=ndi.distance_transform_edt(mask)-ndi.distance_transform_edt(~mask);edge=.5+sd/2.5+np.clip(detail/35,-.18,.18);alpha=np.clip(edge,0,1);alpha[np.abs(sd)>3]=mask[np.abs(sd)>3]
 if ident=='female_hawke':color=lum[:,:,None]*np.array([.78,.79,.82])+np.array([3,3,4])+detail[:,:,None]*.45
 else:
  t=np.clip((lum+3)/145,0,1)**.62;color=np.array([66,55,38])+t[:,:,None]*np.array([169,157,127])+detail[:,:,None]*.6
 color,seam_report=equalize_hair_seams(color,alpha,I/'modelsrc'/ident/'common/fix05_short_hair_base.smd')
 # Extend ONLY real hair colours beneath all transparent pixels: removes light/dark mip fringes.
 nearest=ndi.distance_transform_edt(~mask,return_distances=False,return_indices=True);color[~mask]=color[nearest[0][~mask],nearest[1][~mask]]
 rgba=np.dstack([np.uint8(np.clip(color,0,255)),np.uint8(alpha*255)]);hair=Image.fromarray(rgba).resize((2048,896),Image.Resampling.LANCZOS)
 atlas=Image.new('RGBA',(2048,1024),(40,35,28,0));atlas.paste(hair,(0,0))
 # 48px separating gutter. Skin UV rectangle has a separate 32px internal gutter.
 skin=decode(I/'addon/materials/models/gr/female_fix05/short_base_v9'/(ident+'_v9_skull_skin.vtf'),D/(ident+'_v9_skin.png')).convert('RGB').resize((192,64),Image.Resampling.BILINEAR);skin_arr=np.pad(np.array(skin),((32,16),(32,32),(0,0)),mode='edge');atlas.paste(Image.fromarray(skin_arr),(0,912));arr=np.array(atlas);arr[912:1024,:256,3]=255;atlas=Image.fromarray(arr)
 # Real native strand normals + subtle high-frequency relief from actual native strand detail.
 nm=np.array(Image.open(D/(ref+'_n.png')).convert('RGB').resize((2048,896),Image.Resampling.BILINEAR),float)/127.5-1
 lp=np.array(hair.convert('RGB'),float)@np.array([.2126,.7152,.0722]);height=(lp-ndi.gaussian_filter(lp,2.2))/255.;gy,gx=np.gradient(height)
 nm[:,:,0]=nm[:,:,0]*.45-gx*1.2;nm[:,:,1]=nm[:,:,1]*.45+gy*1.2;nm[:,:,2]=np.sqrt(np.maximum(.08,1-nm[:,:,0]**2-nm[:,:,1]**2));nm/=np.maximum(np.linalg.norm(nm,axis=2)[:,:,None],1e-8)
 normal=Image.new('RGB',(2048,1024),(128,128,255));normal.paste(Image.fromarray(np.uint8(np.clip((nm+1)*127.5,0,255))),(0,0));normal=normal.resize((1024,512),Image.Resampling.BILINEAR)
 name=ident+'_v10_short_base';atlas.save(O/(name+'_diffuse.png'));normal.save(O/(name+'_normal.png'));(M/(name+'.vtf')).write_bytes(vtf(atlas));(M/(name+'_n.vtf')).write_bytes(vtf(normal,True));runtime='models/gr/female_fix05/short_base_v10/'
 (M/(name+'.vmt')).write_text('"VertexLitGeneric"\n{\n "$model" "1"\n "$basetexture" "'+runtime+name+'"\n "$bumpmap" "'+runtime+name+'_n"\n "$alphatest" "1"\n "$alphatestreference" "0.42"\n "$phong" "1"\n "$phongboost" "0.08"\n "$phongexponent" "18"\n}\n')
 rows.append({'model':ident,'native_strand_source_resolution':list(src.size),'v9_diffuse_resolution':list(old.size),'v10_packed_diffuse_resolution':[2048,1024],'v10_normal_resolution':[1024,512],'native_hair_strand_detail_retained_not_flat_repaint':True,'transparent_pixel_RGB_bleed':'nearest actual opaque hair colour','alpha_mip_coverage_preserved':True,'separate_padded_skin_UV_rectangle':[32,944,224,1008],'combined_material_slots':1,'shared_original_materials_changed':False,'skin_and_hair_graphics_status':'REQUIRES_RENDERED_REVIEW','UV_seam_colour_equalization':seam_report})
(P/'SHORT_BASE_V10_TEXTURE_BUILD.json').write_text(json.dumps(rows,indent=2));print('V10_NEW_TEXTURES_READY',flush=True)
