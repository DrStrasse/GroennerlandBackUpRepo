"""Persist exact two-base inputs and sparse native-hat point patches within snapshot cap.
Reconstruct from the immutable published V8c ZIP, then remake_normals and write_smd.
"""
from pathlib import Path
import zipfile,json,sys,hashlib,tarfile
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';O=R/'short_base_v9';S=R/'short_base_v9_persistent';S.mkdir(exist_ok=True);sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd
patch=[]
with zipfile.ZipFile(R/'archives/women_FIX05_dual_v8c.zip') as z:
 for row in json.loads((P/'SHORT_BASE_V9_LOCAL_OWNER_HAT_FIT.json').read_text()):
  rel=f"modelsrc/{row['model']}/{row['department']}/hat_{row['hat']}.smd";raw=z.read(rel);assert hashlib.sha256(raw).hexdigest()==row['source_sha256'];tmp=S/'source_hat_temp.smd';tmp.write_bytes(raw);d=read_smd(tmp);new=read_smd(O/rel);changes={}
  assert len(d['triangles'])==len(new['triangles'])
  for (ma,tr),(mb,tt) in zip(d['triangles'],new['triangles']):
   assert ma==mb
   for a,b in zip(tr,tt):
    assert a[7:9]==b[7:9] and a[9:]==b[9:]
    if any(abs(float(x)-float(y))>1e-7 for x,y in zip(a[1:4],b[1:4])):changes[' '.join(a[1:4])]=b[1:4]
  patch.append({'file':rel,'source_sha256':row['source_sha256'],'output_sha256':row['output_sha256'],'positions':changes})
(S/'native_hat_sparse_point_patches.json').write_text(json.dumps(patch,separators=(',',':')))
out=P/'SHORT_BASE_V9_PERSISTENT_INPUTS.tar.xz'
with tarfile.open(out,'w:xz',preset=6) as tf:
 for ident in ['female_hawke','female_wraith']:
  p=O/'modelsrc'/ident/'common/fix05_short_hair_base.smd';tf.add(p,arcname=p.relative_to(O))
 tf.add(O/'addon',arcname='addon');tf.add(S/'native_hat_sparse_point_patches.json',arcname='native_hat_sparse_point_patches.json')
report={'file':out.name,'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'contains':'two full new additive hair-base SMDs, eight VMT/VTFs, exact sparse local point patches for 36 native-role owner hats','base_publication':'9db453fe8fd081ba97299338f5aee3564ca919cd','status':'INTERNAL_RESUME_INPUTS_NOT_FINAL_USER_DELIVERY'}
(P/'SHORT_BASE_V9_PERSISTENT_INPUTS.json').write_text(json.dumps(report,indent=2));print('SHORT_BASE_PERSISTED',report,flush=True)
