"""Isolated skin-tone-informed matte hosiery trial; leaves all baseline assets untouched."""
from pathlib import Path
import sys,json,re,subprocess,struct,hashlib
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';O=R/'leg_trial';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
reg={p.relative_to(B/'addon/materials').as_posix().lower():p for p in (B/'addon/materials').rglob('*') if p.is_file()};audit=json.loads((P/'LEG_MATERIAL_AUDIT.json').read_text());rows=[]
def resolve_tex(rec):
 for t in rec['basetextures']:
  f=reg.get((t.replace('\\','/')+'.vtf').lower())
  if not f:continue
  dest=R/'texture_research'/(hashlib.sha256(str(f).encode()).hexdigest()[:20]+'.png')
  if not dest.exists():subprocess.run([sys.executable,str(P.parent/'uniform_v04_modular/decode_texture.py'),str(f),str(dest)],check=True)
  return np.array(Image.open(dest).convert('RGB')),f
 return None,None

def vtf(im):
 levels=[im.convert('RGBA')]
 while levels[-1].width>1 or levels[-1].height>1:levels.append(levels[-1].resize((max(1,levels[-1].width//2),max(1,levels[-1].height//2)),Image.Resampling.BOX))
 w,h=im.size;hd=bytearray(80);hd[:4]=b'VTF\0';struct.pack_into('<III',hd,4,7,2,80);struct.pack_into('<HHIHH',hd,16,w,h,0,1,0);struct.pack_into('<fI',hd,48,1.,0);hd[56]=len(levels);struct.pack_into('<I',hd,57,0xffffffff);struct.pack_into('<H',hd,63,1);return bytes(hd)+b''.join(i.tobytes() for i in reversed(levels))
for row in audit:
 if row['department']!='fg':continue
 ident=row['model'];head=row['roles']['head'];d=read_smd(B/head['file']);samples=[];sources=[]
 for rec in head['material_chains']:
  if any(t in rec['material'] for t in ['eye','hair','mouth']):continue
  im,f=resolve_tex(rec)
  if im is None:continue
  c=[]
  for mat,tr in d['triangles']:
   if mat!=rec['material']:continue
   xyz=np.array([list(map(float,v[1:4])) for v in tr]);center=xyz.mean(0)
   if not (61<center[2]<65 and .8<abs(center[0])<2.9 and center[1]<-2.4):continue
   uv=np.array([list(map(float,v[7:9])) for v in tr]).mean(0);rgb=im[int((1-uv[1])%1*im.shape[0])%im.shape[0],int(uv[0]%1*im.shape[1])%im.shape[1]]
   if rgb.max()-rgb.min()>5 and rgb[0]>rgb[2]*1.06 and rgb.mean()>38:c.append(rgb.tolist())
  samples+=c;sources.append({'material':rec['material'],'texture':f.relative_to(B).as_posix(),'cheek_jaw_samples':len(c)})
 assert len(samples)>=8,(ident,len(samples))
 tone=np.median(samples,axis=0);target=np.clip(tone*.86+np.array([9,7,6]),0,255);target=np.minimum(target,tone*.97);texture=np.zeros((128,128,3),dtype=np.uint8)
 # Subtle matte nylon weave, no gloss, garment/face/shoe resources never recoloured.
 for y in range(128):
  for x in range(128):texture[y,x]=np.clip(target+(0.6 if (x+y)%2 else -.6),0,255)
 runtime='models/gr/female_fix05/legs/'+ident+'_matte';folder=O/'addon/materials'/Path(runtime).parent;folder.mkdir(parents=True,exist_ok=True);base=folder/Path(runtime).name;(base.with_suffix('.vtf')).write_bytes(vtf(Image.fromarray(texture)));(base.with_suffix('.vmt')).write_text('"VertexLitGeneric"\n{\n "$model" "1"\n "$basetexture" "'+runtime+'"\n "$phong" "0"\n}\n')
 n=0
 for rr in [a for a in audit if a['model']==ident]:
  for role in ['skirt_0','skirt_1']:
   src=B/rr['roles'][role]['file'];d=read_smd(src);out=O/src.relative_to(B);out.parent.mkdir(parents=True,exist_ok=True);tris=[];changed=0
   for mat,tr in d['triangles']:
    if mat in ['u_9888d9e716ad91b7','skirt','skirt_black']:mat=ident+'_matte';changed+=1
    tris.append((mat,tr))
   assert changed>0
   text=src.read_text()
   for oldmat in ['u_9888d9e716ad91b7','skirt','skirt_black']:text=text.replace('\n'+oldmat+'\n','\n'+ident+'_matte\n')
   out.write_text(text);n+=1
 rows.append({'model':ident,'sampled_sources':sources,'face_diffuse_median_RGB':tone.tolist(),'leg_diffuse_RGB':target.astype(int).tolist(),'sample_count':len(samples),'changed_sample_department_meshes':n,'method':'Subtle matte sheer hosiery informed by median cheek/jaw albedo; same tone both shoes. No face/skirt/shoe texture changes.','status':'TRIAL_PENDING_SAME_LIGHT_REVIEW'})
(P/'LEG_TONE_TRIAL.json').write_text(json.dumps(rows,indent=2));print('LEG_TRIALS',len(rows));print([(r['model'],r['face_diffuse_median_RGB'],r['leg_diffuse_RGB']) for r in rows])
