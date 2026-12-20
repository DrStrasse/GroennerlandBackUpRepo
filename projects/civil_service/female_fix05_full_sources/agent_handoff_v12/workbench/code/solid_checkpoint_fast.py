from pathlib import Path
import json,tarfile,lzma,zipfile,hashlib,io
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';out=P/'FIX05_HEAD_LEGS_CANDIDATE_CHECKPOINT.tar.xz'
with zipfile.ZipFile(R/'FIX05_HEAD_LEGS_CANDIDATE_CHECKPOINT.zip') as z:
 manifest=json.loads(z.read('PATCH_MANIFEST.json'))
 with lzma.open(out,'wb',filters=[{'id':lzma.FILTER_LZMA2,'preset':3,'dict_size':33554432,'mode':lzma.MODE_FAST,'mf':lzma.MF_HC3,'nice_len':64,'depth':16}]) as enc:
  with tarfile.open(fileobj=enc,mode='w|') as t:
   for row in sorted(manifest['files'],key=lambda r:(Path(r['file']).name,Path(r['file']).parent.as_posix())):
    row['payload']='payload/'+row['file'];t.add(K/row['file'],arcname=row['payload'],recursive=False)
   data=json.dumps(manifest,indent=2).encode();info=tarfile.TarInfo('PATCH_MANIFEST.json');info.size=len(data);t.addfile(info,io.BytesIO(data))
   for n in z.namelist():
    if not n.startswith('reports/'):continue
    data=z.read(n);info=tarfile.TarInfo(n);info.size=len(data);t.addfile(info,io.BytesIO(data))
r={'file':out.name,'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'status':'INTERMEDIATE_CANDIDATE_PATCH_NOT_FINISHED_FULL_FIX05','files':len(manifest['files'])};(P/'FITTINGS_CHECKPOINT_RECEIPT.json').write_text(json.dumps(r,indent=2));print(r,flush=True)
