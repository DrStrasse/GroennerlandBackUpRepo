"""Mesh-only sync: preserve the existing published->rework body migration provenance.
Never rerun metadata installer over an already-mutated catalog. Every original hat
header/department material mapping is recovered from immutable FIX04.
"""
from pathlib import Path
import json,hashlib,shutil
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';K=R/'candidate';H=R/'head_dual_v8';rows=[]
mods=json.loads((K/'MODELS.json').read_text());locks=json.loads((P/'USER_ACCEPTED_BELTS_LOCK.json').read_text())['files']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for r in locks:assert sha(K/r['file'])==r['sha256']
for m in mods:
 ident=m['model'];dep=m['department'];family='party' if dep=='party' else 'fg';root=H/'modelsrc'/ident/family;folder=(K/m['qc']).parent;bf=(B/m['qc']).parent
 for hat in ['hat_peaked','hat_cap','hat_beret']:
  for suffix in ['','_hair']:
   name=hat+suffix+'.smd';src=(root/name).read_text().split('triangles\n',1);native=(bf/(hat+'.smd')).read_text().split('triangles\n',1);sl=src[1].splitlines();nl=native[1].splitlines();assert len(sl)==len(nl);mapping={}
   for sm,nm in zip(sl[:-1:4],nl[:-1:4]):assert sm not in mapping or mapping[sm]==nm;mapping[sm]=nm
   for i in range(0,len(sl)-1,4):sl[i]=mapping[sl[i]]
   dst=folder/name;dst.unlink();dst.write_text(native[0]+'triangles\n'+'\n'.join(sl)+'\n');rows.append({'file':dst.relative_to(K).as_posix(),'sha256':sha(dst),'kind':'actual_hat_copy' if suffix else 'actual_original_hat_fitted'})
 hg=next((g for g in m['bodygroups'] if g['name']=='Hair'),None)
 if hg and hg['states'][0]['file']:
  for hi in [1,2,3]:
   name=f'fix05_hair_hat{hi}.smd';dst=folder/name
   if dst.exists():dst.unlink()
   shutil.copy2(root/name,dst);rows.append({'file':dst.relative_to(K).as_posix(),'sha256':sha(dst),'kind':'adaptively_subdivided_fitted_hair_copy'})
for r in locks:assert sha(K/r['file'])==r['sha256']
(P/'HEADWEAR_DUAL_V8_GEOMETRY_SYNC.json').write_text(json.dumps({'status':'WORKING_GEOMETRY_SYNCED_NOT_FINAL','files':rows,'accepted_belts_66_sha_pass':True,'body_metadata_not_rewritten':True},indent=2));print('GEOMETRY_SYNC_COMPLETE',len(rows),'ACCEPTED_BELTS_66_UNCHANGED',flush=True)
