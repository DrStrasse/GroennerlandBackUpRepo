from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';B=R/'baseline_FIX04';H=R/'head_dual_v7';count=0
for m in json.loads((K/'MODELS.json').read_text()):
 ident=m['model'];dep=m['department']
 if ident not in ['female_01','female_03']:continue
 hat='hat_cap' if ident=='female_01' else 'hat_beret';family='party' if dep=='party' else 'fg';folder=(K/m['qc']).parent;bf=(B/m['qc']).parent
 for suffix in ['', '_hair']:
  name=hat+suffix+'.smd';source=(H/'modelsrc'/ident/family/name).read_text().split('triangles\n',1);native=(bf/(hat+'.smd')).read_text().split('triangles\n',1);sl=source[1].splitlines();nl=native[1].splitlines();assert len(sl)==len(nl);mapping={}
  for sm,nm in zip(sl[:-1:4],nl[:-1:4]):assert sm not in mapping or mapping[sm]==nm;mapping[sm]=nm
  for i in range(0,len(sl)-1,4):sl[i]=mapping[sl[i]]
  dst=folder/name;dst.unlink();dst.write_text(native[0]+'triangles\n'+'\n'.join(sl)+'\n');count+=1
for row in json.loads((P/'USER_ACCEPTED_BELTS_LOCK.json').read_text())['files']:assert hashlib.sha256((K/row['file']).read_bytes()).hexdigest()==row['sha256']
print('DUAL_CONTACT_PATCHES_SYNCED',count,'ACCEPTED_BELTS_UNCHANGED',flush=True)
