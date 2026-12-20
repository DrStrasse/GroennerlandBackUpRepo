"""Wraith-only short crop: no inherited long comb/parting or bald crown patch.
Uses a newly generated neutral fibre-material swatch plus procedural short-fibre breakup.
Own texture atlas/material only; original face and eye textures remain byte-identical.
"""
from pathlib import Path
import struct,json
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'published_V10';O=R/'wraith_short_crop_v11';MATERIAL=O/'addon/materials/models/gr/female_fix05/wraith_short_crop_v11';MATERIAL.mkdir(parents=True,exist_ok=True);W,H,HH=2048,1024,896
s=(P/'refine_short_base_v10_textures.py').read_text();exec(s[s.index('def vtf('):s.index('from short_base_v10_texture_seams')])
surface=np.load(O/'crop_surface_v11.npz');pos=surface['positions'];N=int(surface['N']);M=int(surface['M']);center=surface['center'];xyz=np.concatenate([pos[:-1].reshape(M,N,3),np.repeat(pos[-1][None,None,:],N,axis=1)],axis=0);xyz=np.pad(xyz,((2,2),(2,2),(0,0)),mode='wrap');xyz[:2]=xyz[2];xyz[-2:]=xyz[-3];yy,xx=np.indices((HH,W),dtype=float);u=(xx+.5)/W;v=1-(yy+.5)/HH;coords=[v*M+2,u*N+2];world=np.stack([ndi.map_coordinates(xyz[:,:,k],coords,order=1,mode='nearest',prefilter=False) for k in range(3)],axis=2);theta=(u-.5)*2*np.pi;aa=np.abs(theta);zline=np.interp(aa,[0,.65,1.15,1.57,2.1,2.7,np.pi],[62.5,62.65,63.45,64.7,65.35,66.4,66.55]);zline+=.035*np.sin(theta*3+.2)+.018*np.sin(theta*13)
art=R/'wraith_v11_art/short_blond_fibre_albedo.webp'
if not art.exists():art=R/'wraith_v11_art/short_blond_fibre_albedo.png'
tile=np.array(Image.open(art).convert('RGB'),float);tilelum=tile@np.array([.2126,.7152,.0722]);tilelum-=ndi.gaussian_filter(tilelum,18);tilelum/=max(np.std(tilelum),1e-8)
# Periodic sampled detail, no long inherited locks or centre part.
flowu=u+.014*np.sin(theta*4)*v**2+.007*v;ty=(1-v)*tile.shape[0]*5;tx=flowu*tile.shape[1]*7;detail=ndi.map_coordinates(tilelum,[ty,tx],order=1,mode='grid-wrap',prefilter=False);rng=np.random.default_rng(8817);phase_seed=rng.uniform(0,1,1024);phase_seed=ndi.gaussian_filter1d(phase_seed,.7,mode='wrap');phase=ndi.map_coordinates(phase_seed,[(u*1024)%1024],order=1,mode='grid-wrap',prefilter=False);segments=((yy/19)+phase*9)%1;short_break=np.sin(np.pi*segments)**.30;detail*=.50+.50*short_break
coarse=rng.normal(size=(HH,W));coarse=ndi.gaussian_filter(coarse,(8,12),mode='wrap');coarse/=max(np.std(coarse),1e-9);lum=detail*18.0+coarse*3.5;rgb=np.array([111.,99.,77.])+lum[:,:,None]*np.array([1.,.96,.85]);alpha=np.clip(.5+(world[:,:,2]-zline+detail*.010)/.075,0,1)
# Owner's actual ear region is excluded, not painted over with donor skin/hair.
ear=((world[:,:,1]-.68)/.68)**2+((world[:,:,2]-64.05)/.73)**2;ear_cover=(np.abs(world[:,:,0]-center[0])>2.80);alpha*=np.where(ear_cover,np.clip((ear-1)/.14,0,1),1)
# Stable periodic join at the front meridian; no centre-part alpha gap.
for d in range(5):
 mix=(rgb[:,d]+rgb[:,-1-d])/2;rgb[:,d]=mix;rgb[:,-1-d]=mix
atlas=np.zeros((H,W,4),np.uint8);atlas[:HH,:,:3]=np.uint8(np.clip(rgb,0,255));atlas[:HH,:,3]=np.uint8(alpha*255)
old=np.array(Image.open(B/'texture_sources/female_wraith/short_base_v10_diffuse.png').convert('RGBA'));atlas[912:1024,:256]=old[912:1024,:256]
# Opaque fibre-colour strip for actual tapered 3D strand geometry, no cutout chips.
sy,sx=np.indices((112,1792),dtype=float);t=1-sy/111.;shade=ndi.gaussian_filter1d(np.random.default_rng(7729).normal(size=1792),8,mode='wrap');shade/=max(shade.std(),1e-9);fine_strip=ndi.map_coordinates(tilelum,[sy*3.5,sx*.7],order=1,mode='grid-wrap',prefilter=False);base=np.array([145.,132.,105.])+shade[None,:,None]*np.array([7.,6.5,5.])+fine_strip[:,:,None]*np.array([7.,6.5,5.5]);strip=base*(.84+.25*t[:,:,None]);atlas[912:1024,256:2048,:3]=np.uint8(np.clip(strip,0,255));atlas[912:1024,256:2048,3]=255
# RGB dilation beneath transparency avoids pale/black fringes in mipmaps.
opaque=atlas[:,:,3]>107;near=ndi.distance_transform_edt(~opaque,return_distances=False,return_indices=True);atlas[:,:,:3][~opaque]=atlas[near[0][~opaque],near[1][~opaque],:3]
normal=np.zeros((H,W,3),float);normal[:,:,2]=1.;hfield=detail*.018;gy,gx=np.gradient(hfield);normal[:HH,:,0]=-gx*.75;normal[:HH,:,1]=gy*.75;normal[:HH,:,2]=np.sqrt(np.maximum(.5,1-normal[:HH,:,0]**2-normal[:HH,:,1]**2));gy_strip,gx_strip=np.gradient(fine_strip*.012);normal[912:1024,256:2048,0]=-gx_strip;normal[912:1024,256:2048,1]=gy_strip;normal/=np.maximum(np.linalg.norm(normal,axis=2)[:,:,None],1e-9);nim=Image.fromarray(np.uint8(np.clip((normal+1)*127.5,0,255))).resize((1024,512),Image.Resampling.BILINEAR);im=Image.fromarray(atlas);name='female_wraith_v11_short_crop';im.save(O/(name+'_diffuse.png'));nim.save(O/(name+'_normal.png'));(MATERIAL/(name+'.vtf')).write_bytes(vtf(im));(MATERIAL/(name+'_n.vtf')).write_bytes(vtf(nim,True));(MATERIAL/(name+'.vmt')).write_text('"VertexLitGeneric"\n{\n "$model" "1"\n "$basetexture" "models/gr/female_fix05/wraith_short_crop_v11/'+name+'"\n "$bumpmap" "models/gr/female_fix05/wraith_short_crop_v11/'+name+'_n"\n "$alphatest" "1"\n "$alphatestreference" "0.42"\n "$nocull" "1"\n "$phong" "1"\n "$phongboost" "0.06"\n "$phongexponent" "16"\n}\n');np.savez_compressed(O/'crop_alpha_support_v11.npz',alpha=atlas[:HH,:,3]);report={'model':'female_wraith','style':'short textured sandy/ash blonde pixie crop, no part, no long sweep; real tapered groom strands','old_V10_colour_UV_islands_not_reused':True,'new_fibre_material_source':'AI-generated neutral material swatch, sampled as fine short fibres, plus explicit procedural short-fibre breakup','hairline_z_front':66.55,'hairline_z_back':62.5,'nape_shape':'soft shallow rounded line, not a pointed wedge','native_owner_skin_patch_preserved':True,'diffuse':[W,H],'normal':[1024,512],'original_shared_face_or_eye_textures_changed':False};(P/'WRAITH_V11_TEXTURE_BUILD.json').write_text(json.dumps(report,indent=2));print('WRAITH_V11_SHORT_CROP_TEXTURES_READY',flush=True)
