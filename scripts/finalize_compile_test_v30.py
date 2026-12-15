from pathlib import Path
import hashlib,json,zipfile,os,time,re
R=Path('/home/user');D=R/'compile/v30_rc1';Q=R/'reports';excluded={'manifest.json','SHA256SUMS.txt','compile_test_v30_rc1.zip'}
files=[p for p in sorted(D.rglob('*')) if p.is_file() and p.name not in excluded and '__pycache__' not in p.parts and 'compile_logs' not in p.parts and not p.name.endswith('.partial')]
_sha_cache={}
def sha(p):
 st=p.stat();key=(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
 if key in _sha_cache:return _sha_cache[key]
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 _sha_cache[key]=h.hexdigest();return _sha_cache[key]
secret=re.compile(rb'(?:github_pat_[A-Za-z0-9_]{40,}|gh[pousr]_[A-Za-z0-9]{30,}|-----BEGIN (?:OPENSSH |RSA |EC )?PRIVATE KEY-----)')
rows=[]
for p in files:
 if p.suffix.lower() in ['.py','.md','.json','.qc','.vmt','.csv'] and p.stat().st_size<32*1024*1024:assert not secret.search(p.read_bytes()),('Secret pattern',p)
 rows.append({'path':p.relative_to(D).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
manifest={'version':'v30_rc1','status':'SELF_CONTAINED_SOURCE_TEST_NOT_FINAL_RELEASE','compiler_executed_here':False,'runtime_accepted':False,'qc_sets':16,'recommended_default_sets':12,'known_blocked_optional_sets':4,'files':rows,'file_count':len(rows),'total_unpacked_bytes':sum(r['bytes'] for r in rows),'self_excluded':'manifest.json and outer SHA256SUMS.txt/archive are not listed inside their own inventory'};(D/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2));files.append(D/'manifest.json')
archive=D/'compile_test_v30_rc1.zip';temp=archive.with_suffix('.zip.partial');print('V30_ARCHIVE_START',len(files),manifest['total_unpacked_bytes'],flush=True)
with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for i,p in enumerate(files,1):
  z.write(p,'v30_rc1/'+p.relative_to(D).as_posix())
  if i%100==0:print('V30_ZIPPED',i,'/',len(files),flush=True)
# Verify payload CRC and exact manifest hashes by reading the ARCHIVE, no second tree.
index={r['path']:r for r in rows};checked=0
with zipfile.ZipFile(temp) as z:
 names=z.namelist();assert len(names)==len(set(names))==len(files)
 for n in names:
  rel=Path(n).relative_to('v30_rc1').as_posix();assert '..' not in Path(rel).parts and not Path(rel).is_absolute();h=hashlib.sha256();size=0
  with z.open(n) as f:
   for b in iter(lambda:f.read(1024*1024),b''):h.update(b);size+=len(b)
  if rel in index:assert size==index[rel]['bytes'] and h.hexdigest()==index[rel]['sha256'];checked+=1
os.replace(temp,archive);checksum=sha(archive);(D/'SHA256SUMS.txt').write_text(checksum+'  '+archive.name+'\n');receipt={'version':'v30_rc1','archive':str(archive.relative_to(R)),'bytes':archive.stat().st_size,'sha256':checksum,'payload_files_verified':checked,'archive_members':len(files),'manifest_bytes':manifest['total_unpacked_bytes'],'local_validation_passed':True,'compiled':False,'runtime_accepted':False};(Q/'V30_ARCHIVE_VERIFICATION.json').write_text(json.dumps(receipt,indent=2));print('V30_ARCHIVE_MANIFEST_VERIFIED',json.dumps(receipt),flush=True)
