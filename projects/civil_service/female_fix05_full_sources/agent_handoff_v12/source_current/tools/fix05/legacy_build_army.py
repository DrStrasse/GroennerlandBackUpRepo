"""Add a separate female army service source module, preserving clean V04 tailoring.
Actual army donor palette/rank materials; approved V04 headwear geometry retained.
"""
# FIX05 opt-in: complete per-owner 00..16 fits; legacy behavior below is unchanged.
import sys as _fix05_sys, os as _fix05_os
if "--female-fix05" in _fix05_sys.argv:
 from pathlib import Path as _Fix05Path
 import runpy as _fix05_runpy
 _fix05_os.environ["FAMILIES"] = "army"
 _fix05_runpy.run_path(str(_Fix05Path(__file__).resolve().parent.parent / "female_fix05" / "build_ranks_full.py"), run_name="__main__")
 raise SystemExit(0)

from pathlib import Path
import json,sys,os,shutil,re,math,collections,struct,copy,subprocess
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix02');K=R/'kit';V=R/'v35_source/v35';sys.path.insert(0,str(K/'tools'));from smd_io_v26 import read_smd,header

def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(b.encode() if isinstance(b,str) else b)
def save(p,d):
 ls=header(d)+['triangles']
 for m,vs in d['triangles']:ls+=[m]+[' '.join(v) for v in vs]
 put(p,'\n'.join(ls+['end'])+'\n')
def vtf(im):
 levels=[im.convert('RGBA')]
 while levels[-1].width>1 or levels[-1].height>1:levels.append(levels[-1].resize((max(1,levels[-1].width//2),max(1,levels[-1].height//2)),Image.Resampling.BOX))
 w,h=im.size;hd=bytearray(80);hd[:4]=b'VTF\0';struct.pack_into('<III',hd,4,7,2,80);struct.pack_into('<HHIHH',hd,16,w,h,0,1,0);struct.pack_into('<fI',hd,48,1.,0);hd[56]=len(levels);struct.pack_into('<I',hd,57,0xffffffff);struct.pack_into('<H',hd,63,1);return bytes(hd)+b''.join(i.tobytes() for i in reversed(levels))
# Import only the army rank VMT and its actual palette texture, not unrelated male bodies/faces.
matdir=V/'addon/materials/models/gr/v35/h/m04/army/svc';shared=V/'addon/materials/models/gr/v35/h/shared/army/cloth_of.vtf'
for src in [matdir/'m04_army_s_pal.vmt',shared]:put(K/'addon/materials'/src.relative_to(V/'addon/materials'),src.read_bytes())
palette=Image.open(P/'research/army_palette.png').convert('RGB');colors={'upper':palette.getpixel((56,248)),'lower':palette.getpixel((8,248))}
# Preserve the existing fabric's fine luminance variation, using the actual military palette colour.
source=K/'addon/materials/models/gr/uniform_v04_compile/t_2360baf81923da3e.vtf';decoded=R/'cloth_source.png'
subprocess.run([sys.executable,str(P.parent/'uniform_v04_modular/decode_texture.py'),str(source),str(decoded)],check=True);a=np.asarray(Image.open(decoded).convert('RGB')).astype(float);lum=a.mean(2);detail=np.clip(lum/max(float(lum.mean()),1),.8,1.2)
for role,c in colors.items():
 rgb=np.clip(detail[:,:,None]*np.array(c)[None,None,:],0,255).astype('uint8');im=Image.fromarray(rgb).convert('RGBA');runtime='models/gr/uniform_fix02/army/army_f_cloth_'+role;put(K/'addon/materials'/(runtime+'.vtf'),vtf(im));put(K/'addon/materials'/(runtime+'.vmt'),'"VertexLitGeneric"\n{\n "$model" "1"\n "$basetexture" "'+runtime+'"\n "$phong" "0"\n}\n')
models=json.loads((K/'MODELS.json').read_text());models=[m for m in models if m['department']!='army'];newmodels=[];reports=[]
for original in [m for m in models if m['model'].startswith('female') and m['department']=='fg']:
 ident=original['model'];src=K/'modelsrc'/ident/'fg';dest=src.parent/'army'
 if dest.exists():shutil.rmtree(dest)
 shutil.copytree(src,dest,copy_function=os.link);oldqc=dest/Path(original['qc']).name;newqc=dest/f'civil_service_{ident}_army.qc';m=copy.deepcopy(original);m.update(department='army',qc=newqc.relative_to(K).as_posix(),mdl=f'gr/uniform_fix02/army/{ident}.mdl',native_compiled=False);text=oldqc.read_text();text=text.replace(original['mdl'],m['mdl']);text=text.replace('$cdmaterials "models/gr/uniform_v04_compile/"','$cdmaterials "models/gr/uniform_fix02/army/"\n$cdmaterials "models/gr/v35/h/m04/army/svc/"\n$cdmaterials "models/gr/uniform_v04_compile/"')
 # Remove inherited FG band entirely from the new army model. No FG/party badge substitution.
 text=re.sub(r'(\$bodygroup\s+"armband"\s*\{)[^{}]*(\})',r'\1\n blank\n\2',text)
 for g in m['bodygroups']:
  if g['name']=='armband':g['states']=[{'index':0,'file':None,'label':'none_army_no_government_band'}];m['default_recommended']['armband']=0
 # Existing native optional female collar/ribbon states are preserved but blank by default.
 for name in ['Collar','Ribbons']:
  g=next((g for g in m['bodygroups'] if g['name']==name),None)
  if g:m['default_recommended'][name]=next(s['index'] for s in g['states'] if s['file'] is None)
 for p in list(dest.glob('*.smd')):
  if p.name.startswith('project_f_rank_'):
   grade=int(re.search(r'(\d+)\.smd',p.name)[1]);d=read_smd(p);donor=read_smd(V/f'modelsrc/h/m04/army/svc/rank_{grade:02d}.smd');assert len(d['triangles'])==len(donor['triangles'])
   for i,((mat,vs),(dm,dvs)) in enumerate(zip(d['triangles'],donor['triangles'])):
    for v,dv in zip(vs,dvs):v[7:9]=dv[7:9]
    d['triangles'][i]=(dm,vs)
   save(p,d)
  elif p.name in ['upper_long.smd','native_f_pants.smd'] or p.name.startswith(('native_f_skirt','native_f_pants_','hat_')):
   d=read_smd(p);role='upper' if p.name=='upper_long.smd' or p.name.startswith('hat_') else 'lower';changed=False
   for i,(mat,vs) in enumerate(d['triangles']):
    if mat in ['u_2360baf81923da3e','hat_fg_cloth']:d['triangles'][i]=('army_f_cloth_'+role,vs);changed=True
   if changed:save(p,d)
 oldqc.unlink();put(newqc,text);m['notes']=['Separate female army service module, not an FG modelname alias.','Clean V04 female tailoring and all four original lowerbody options retained; no pockets/slits redesign.','Actual army donor palette and project army rank materials; approved V04 shared governmental headwear geometry retained, cloth military-coloured.','No FG or PARTY armband is compiled in this army module.','Original female grade state matrix and native optional ribbon/collar states retained; optional native collar/ribbons blank by recommended default. Not new bespoke army collar/ribbon geometry.','Native StudioMDL/GMod test pending.'];m['raw_independent_combinations']=math.prod(len(g['states']) for g in m['bodygroups']);put(dest/'BODYGROUPS.json',json.dumps(m,ensure_ascii=False,indent=2));newmodels.append(m);reports.append({'model':ident,'qc':m['qc'],'mdl':m['mdl'],'lowerbody_states':next(len(g['states']) for g in m['bodygroups'] if g['name']=='Pants'),'rank_slots':next(len(g['states']) for g in m['bodygroups'] if g['name']=='Epaulettes'),'headwear_geometry_unchanged_from_approved_V04':True});print('FEMALE_ARMY_SERVICE',ident,flush=True)
put(K/'MODELS.json',json.dumps(models+newmodels,ensure_ascii=False,indent=2));(P/'ARMY_BUILD.json').write_text(json.dumps({'status':'11_SEPARATE_FEMALE_ARMY_SERVICE_SOURCE_MODULES_PENDING_RENDER_AND_NATIVE_TEST','actual_donor_archive_sha256':'ed86a5eadfefc271bdfd436de30c91162fc17b5159f71245cc0f29f9b368489d','palette_RGB':colors,'uniform_style':'army_service_clean_V04_female_tailoring','no_FG_party_armband_compiled':True,'native_optional_female_collar_ribbon_states_retained_not_bespoke_army_assets':True,'reports':reports,'native_compiled':False},ensure_ascii=False,indent=2))
