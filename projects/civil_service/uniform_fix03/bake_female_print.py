"""Bake the corrected female print into each model's ORIGINAL UV atlas.
Keeps geometry, weights, UV and background-fabric mapping unchanged. Only the old
printed glyph is removed/replaced. No male material is modified.
Run after build_upright_trial.py (which creates temporary projection UVs).
"""
from pathlib import Path
import sys,os,json,struct,hashlib
import numpy as np
from PIL import Image
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import map_coordinates,binary_dilation
P=Path(__file__).resolve().parent;B=Path('/var/tmp/gr_uniform_fix02/kit');K=Path('/var/tmp/gr_uniform_fix03/kit');D=K/'addon/materials/models/gr/uniform_fix03/female_bands';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,header

def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data.encode() if isinstance(data,str) else data)
def vtf(im):
 levels=[im.convert('RGBA')]
 while levels[-1].width>1 or levels[-1].height>1:levels.append(levels[-1].resize((max(1,levels[-1].width//2),max(1,levels[-1].height//2)),Image.Resampling.BOX))
 hd=bytearray(80);hd[:4]=b'VTF\0';struct.pack_into('<III',hd,4,7,2,80);struct.pack_into('<HHIHH',hd,16,im.width,im.height,0,1,0);struct.pack_into('<fI',hd,48,1.,0);hd[56]=len(levels);struct.pack_into('<I',hd,57,0xffffffff);struct.pack_into('<H',hd,63,1);return bytes(hd)+b''.join(i.tobytes() for i in reversed(levels))
reports=[];artreport=json.loads((P/'FEMALE_UPRIGHT_TRIAL.json').read_text());old_report=P/'FEMALE_PRINT_BAKE.json'
for ident in os.environ.get('MODELS','female_01').split(','):
 for dep in os.environ.get('DEPTS','fg,party').split(','):
  name='band2.smd' if dep=='party' else 'armband.smd';orig=read_smd(B/'modelsrc'/ident/dep/name);trial=read_smd(K/'modelsrc'/ident/dep/name);xy=[];values=[]
  for (mat,tr),(newmat,ntr) in zip(orig['triangles'],trial['triangles']):
   if dep=='party' and mat!='u_26a0d5b390e83407':continue
   for v,nv in zip(tr,ntr):xy.append(list(map(float,v[7:9])));values.append(list(map(float,nv[7:9])))
  xy=np.array(xy);values=np.array(values);uniq,inverse=np.unique(np.round(xy,7),axis=0,return_inverse=True);sums=np.zeros((len(uniq),2));counts=np.bincount(inverse);np.add.at(sums,inverse,values);sums/=counts[:,None]
  source=Image.open(P/'research'/('party_a.png' if dep=='party' else dep+'.png')).convert('RGB');a=np.asarray(source).copy();h,w=a.shape[:2];yy,xx=np.mgrid[0:h,0:w];uv=np.stack([(xx+.5)/w,1-(yy+.5)/h],axis=-1);field=LinearNDInterpolator(uniq,sums,fill_value=.01)(uv)
  print_layer=np.asarray(Image.open(P/'artwork'/(dep+'_print_only.png')).convert('RGBA')).astype(float);sample=map_coordinates(print_layer,[1023-field[:,:,1]*1023,field[:,:,0]*1023,np.zeros((h,w))],order=1,mode='nearest') if False else np.stack([map_coordinates(print_layer[:,:,ch],[1023-field[:,:,1]*1023,field[:,:,0]*1023],order=1,mode='nearest') for ch in range(4)],axis=-1)
  # Original cloth is byte-identical outside the old/new print footprints. Remove
  # only the old logo pixels, using unprinted fabric from the SAME source texture.
  if dep=='orpo':mask=((a[:,:,0]>a[:,:,1]*.25)|(a[:,:,2]>a[:,:,1]*.65)|(a[:,:,1]<70))
  else:mask=((a[:,:,1]>a[:,:,0]*.45)|(a[:,:,2]>a[:,:,0]*.45)|((a[:,:,0]<80)&(abs(a[:,:,0].astype(float)-a[:,:,1])<15)&(abs(a[:,:,0].astype(float)-a[:,:,2])<15)))
  if dep!='party':mask[:210]=False;mask[620:]=False;mask[:,:640]=False;mask[:,970:]=False
  mask=binary_dilation(mask,iterations=2);base=a.copy()
  if dep=='party':base[mask]=a[4,4]
  else:
   donor=a[yy,np.maximum(xx-512,0)];base[mask]=donor[mask]
  alpha=np.clip(sample[:,:,3:4]/255,0,1);out=np.clip(np.round(base*(1-alpha)+sample[:,:,:3]*alpha),0,255).astype('uint8');assert np.array_equal(out[(~mask)&(alpha[:,:,0]==0)],a[(~mask)&(alpha[:,:,0]==0)])
  material=ident+'_'+dep+'_upright';runtime='models/gr/uniform_fix03/female_bands/'+material;put(D/(material+'.vtf'),vtf(Image.fromarray(out)));put(D/(material+'.vmt'),'"VertexLitGeneric"\n{\n "$basetexture" "'+runtime+'"\n "$model" "1"\n "$phong" "0"\n}\n')
  if ident in ['female_01','female_rochelle']:Image.fromarray(out).save(P/'artwork'/(material+'_BAKED.png'))
  ls=header(orig)+['triangles']
  for mat,tr in orig['triangles']:ls+=[material if dep!='party' or mat=='u_26a0d5b390e83407' else mat]+[' '.join(v) for v in tr]
  put(K/'modelsrc'/ident/dep/name,'\n'.join(ls+['end'])+'\n');reports.append({'model':ident,'department':dep,'material':material,'mesh_geometry_weights_UV_all_exact':True,'background_RGB_exact_outside_print_replacement_masks':True,'old_print_removed_pixels':int(mask.sum()),'new_print_pixels':int((alpha[:,:,0]>0).sum()),'changed_RGB_pixels':int(np.any(out!=a,axis=-1).sum()),'status':'BAKED_FEMALE_ONLY_PRINT_PENDING_FULL_POSE_QA'})
  print('FEMALE_ONLY_PRINT_BAKED',ident,dep,flush=True)
(P/'FEMALE_PRINT_BAKE.json').write_text(json.dumps({'reports':reports,'native_tested':False},indent=2))
