"""Preview-only right-arm department bands, exact user-supplied emblems.
Reuse accepted FG band geometry/UV/weights without touching approved source.
"""
from pathlib import Path
import sys,json,hashlib,struct,collections
import numpy as np
from PIL import Image,ImageDraw
R=Path('/home/user');B=Path('/var/tmp/gr36/final/v35');W=Path('/var/tmp/gr38/band_overlay');O=Path('/var/tmp/gr38/bands');O.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,write_smd,weights
FG=B/'modelsrc/h/m04/fg/svc/body_of.smd';d=read_smd(FG);band=[(m,vs) for m,vs in d['triangles'] if m=='m04_fg_s_tex05'];assert len(band)==1152;assert sum(w for m,vs in band for v in vs for bone,w in weights(v) if d['nodes'][bone][0]=='ValveBiped.Bip01_R_UpperArm')>3000
raw=(B/'addon/materials/models/gr/v35/h/m04/fg/of/tex05.vtf').read_bytes();width,height=struct.unpack_from('<HH',raw,16);assert(width,height)==(1024,1024);assert struct.unpack_from('<I',raw,52)[0]==0
cloth=np.array(Image.frombytes('RGBA',(width,height),raw[-width*height*4:]));# foreground-free weave from left half, repeated
cloth[:,512:]=cloth[:,:512];sources={};result=[]
def write_vtf(dest,image):
 a=np.asarray(image.convert('RGBA'));h,w=a.shape[:2];hdr=bytearray(80);hdr[:4]=b'VTF\0';struct.pack_into('<III',hdr,4,7,2,80);struct.pack_into('<HHIHH',hdr,16,w,h,0x2300,1,0);struct.pack_into('<f',hdr,48,1);struct.pack_into('<I',hdr,52,0);hdr[56]=1;struct.pack_into('<I',hdr,57,0xffffffff);struct.pack_into('<H',hdr,63,1);dest.write_bytes(hdr+a.tobytes())
for key,file,dept in [('orpo','ORPO_LOGO.png','orpo'),('komitet','KOMITET_LOGO.png','sec'),('gestapo','GESTAPO_LOGO.png','sec')]:
 src=R/'uploads'/file;im=Image.open(src).convert('RGBA');a=np.array(im);dark=np.max(a[:,:,:3],axis=2)<35
 # Remove only exterior black connected to canvas edges, never black inside shield.
 mask=Image.fromarray((dark*255).astype('uint8'));ImageDraw.floodfill(mask,(0,0),128,thresh=0);exterior=np.array(mask)==128;a[exterior,3]=0;art=Image.fromarray(a);bbox=art.getbbox();assert bbox is not None;art=art.crop(bbox);art.thumbnail((276,338),Image.Resampling.LANCZOS)
 arr=cloth.copy()
 if key=='orpo':
  f=arr[:,:,0].astype(float)/190
  for ch,value in enumerate([18,136,60]):arr[:,:,ch]=np.clip(f*value,0,255).astype('uint8')
 tex=Image.fromarray(arr);xy=(805-art.width//2,411-art.height//2);tex.alpha_composite(art,xy);tex.save(O/(key+'_texture.png'))
 mat='officer_band_'+key;folder=W/'addon/materials/models/gr/v35/accessories';folder.mkdir(parents=True,exist_ok=True);write_vtf(folder/(mat+'.vtf'),tex);(folder/(mat+'.vmt')).write_text('"VertexLitGeneric"\n{\n    "$basetexture" "models/gr/v35/accessories/'+mat+'"\n    "$model" "1"\n    "$phong" "0"\n}\n')
 out=W/'modelsrc/h/m04'/dept/'svc'/('armband_'+key+'.smd');out.parent.mkdir(parents=True,exist_ok=True);mesh={**d,'triangles':[(mat,vs) for m,vs in band]};write_smd(out,mesh)
 result.append({'id':key,'logo_file':file,'logo_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'black_exterior_only_removed':True,'art_crop':bbox,'triangles':len(band),'arm':'ValveBiped.Bip01_R_UpperArm dominant, accepted FG weights unchanged','preview_smd':str(out.relative_to(W)),'material':mat,'base_texture':str((folder/(mat+'.vtf')).relative_to(W)),'installed_in_accepted_package':False})
# Archive the exact provided artwork separately in the preview folder, not user credentials/data.
for file in ['FG_LOGO.png','GESTAPO_LOGO.png','KOMITET_LOGO.png','ORPO_LOGO.png']:
 src=R/'uploads'/file;sources[file]=hashlib.sha256(src.read_bytes()).hexdigest()
(O/'ARMBANDS_REPORT.json').write_text(json.dumps({'preview_only':True,'new_bands':result,'received_logo_hashes':sources,'accepted_source_sha256':hashlib.sha256(FG.read_bytes()).hexdigest(),'QC_changed':False,'compiled':False,'game_executed':False},indent=2)+'\n');print('PREVIEW_BANDS_READY',flush=True)
