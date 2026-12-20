"""Add user-approved scalp as Hair7 in12 QC. Original Hair0..6 and native head unchanged."""
from pathlib import Path
import json,re,hashlib,shutil
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';K=R/'candidate';O=R/'scalp_sources';mods=json.loads((K/'MODELS.json').read_text());rows=[]
def put(p,s):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_text(s)
for ident in ['female_hawke','female_wraith']:
 dst=K/'modelsrc'/ident/'common/fix05_bare_scalp.smd';dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():dst.unlink()
 shutil.copy2(O/'modelsrc'/ident/'common/fix05_bare_scalp.smd',dst)
for src in (O/'addon').rglob('*'):
 if src.is_file():
  dst=K/src.relative_to(O);dst.parent.mkdir(parents=True,exist_ok=True)
  if dst.exists():dst.unlink()
  shutil.copy2(src,dst)
for m in mods:
 if m['model'] not in ['female_hawke','female_wraith']:continue
 q=K/m['qc'];head=(q.parent/'../common/head.smd').resolve();assert head.read_bytes()==(B/head.relative_to(K.resolve())).read_bytes();hg=next(g for g in m['bodygroups'] if g['name']=='Hair');assert len(hg['states'])==7;hg['states'].append({'index':7,'file':'../common/fix05_bare_scalp.smd','label':'Complete bare head: additive removable scalp, original head and hairstyles unchanged'})
 replacement='\n'.join(['$bodygroup "Hair"','{']+[' studio "'+s['file']+'"' if s['file'] else ' blank' for s in hg['states']]+['}']);text=q.read_text();text=re.sub(r'\$bodygroup\s+"Hair"\s*\{[^{}]*\}',replacement,text,flags=re.S)
 if 'models/gr/female_fix05/scalps/' not in text:text='$cdmaterials "models/gr/female_fix05/scalps/"\n'+text
 put(q,text);rows.append({'model':m['model'],'department':m['department'],'Hair_state':7,'file':'../common/fix05_bare_scalp.smd','original_head_sha256':hashlib.sha256(head.read_bytes()).hexdigest(),'original_Hair_0_6_unchanged':True})
put(K/'MODELS.json',json.dumps(mods,ensure_ascii=False,indent=2));(P/'REMOVABLE_SCALPS_INSTALL.json').write_text(json.dumps(rows,indent=2));print('ADDITIVE_SCALPS_INSTALLED_12_QC_HAIR7',len(rows),flush=True)
