"""Independent full-ZIP hashing, allowed-change guard, and shipped validator.
No StudioMDL/game execution. Original V35 fix1 is the immutable baseline.
"""
from pathlib import Path,PurePosixPath
from types import SimpleNamespace
import zipfile,json,hashlib,csv,io,contextlib,sys,collections
R=Path('/home/user');D=R/'compile/v35';Z=Path('/tmp/groennerland-v35-fittings/sources_v35.zip');A=Path('/tmp/groennerland-v35-fix1/sources_v35.zip');build=json.loads((D/'FITTING_BUILD.json').read_text());scope=json.loads((D/'REQUESTED_SCOPE_QA.json').read_text());rawrecs=json.loads(Path('/tmp/gr-fit/build_report.json').read_text())
with Z.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==build['sha256']
with zipfile.ZipFile(A) as old,zipfile.ZipFile(Z) as z:
 meta=json.loads(z.read('v35/manifest.json'));entries={r['path']:r for r in meta['files']};files=set(z.namelist());assert len(files)==len(z.namelist())==len(entries)+1
 for rel,row in entries.items():
  h=hashlib.sha256();size=0
  with z.open('v35/'+rel) as f:
   for b in iter(lambda:f.read(1024*1024),b''):h.update(b);size+=len(b)
  assert h.hexdigest()==row['sha256'] and size==row['bytes'],rel
 print('ALL_ARCHIVE_HASHES_PASS',len(files),flush=True)
 baseline={r['path']:r for r in json.loads(old.read('v35/manifest.json'))['files']};expected={r['path'] for r in build['changed_assets']};assert len(expected)==36
 differences={rel for rel in baseline if baseline[rel]!=entries[rel]};assert differences==expected|{'README.md','KNOWN_ISSUES.md'},differences-expected
 assert set(entries)-set(baseline)=={'FITTING_FIXES.md','FITTING_SOURCE_QA.json'}
 unchanged={rel for rel in baseline if baseline[rel]==entries[rel]};counts=collections.Counter(PurePosixPath(rel).suffix for rel in unchanged);assert counts['.qc']==16 and counts['.smd']==572 and counts['.vmt']==457 and counts['.vtf']==240 and counts['.vta']==15 and counts['.vrd']==1
 # Map each final SMD back to exactly the source candidate covered by component QA.
 mapping=dict(list(csv.reader(io.StringIO(z.read('v35/names.csv').decode())))[1:])
 for rec in rawrecs:
  dest=mapping['modelsrc/'+rec['file']];data=z.read('v35/'+dest);source=(R/'compile/v34/modelsrc'/rec['file']).read_bytes()
  def matset(blob):
   ls=blob.splitlines();i=ls.index(b'triangles')+1;return set(ls[i:-1:4])
  aa,bb=matset(source),matset(data);assert len(aa)==len(bb)==1;(a,),(b,)=tuple(aa),tuple(bb);restored=data.replace(b'\n'+b+b'\n',b'\n'+a+b'\n');assert hashlib.sha256(restored).hexdigest()==rec['candidate_sha256'],dest
 print('ONLY_REQUESTED_36_MODEL_ASSETS_CHANGED; ALL_16_QC_MATERIALS_VRD_UNCHANGED',flush=True)
 class APath:
  def __init__(self,key=''):self.key=key.strip('/')
  def __truediv__(self,key):return APath(self.key+'/'+str(key))
  @property
  def suffix(self):return PurePosixPath(self.key).suffix
  def is_file(self):return 'v35/'+self.key in files
  def stat(self):
   row=entries.get(self.key)
   if row:return SimpleNamespace(st_dev=1,st_ino=int(row['sha256'],16),st_size=row['bytes'],st_mtime_ns=0)
   inf=z.getinfo('v35/'+self.key);return SimpleNamespace(st_dev=1,st_ino=hash(self.key),st_size=inf.file_size,st_mtime_ns=0)
  def open(self,mode='r'):
   f=z.open('v35/'+self.key);return f if 'b' in mode else io.TextIOWrapper(f,encoding='utf8')
  def read_text(self,*a,**kw):return z.read('v35/'+self.key).decode()
  def __str__(self):return self.key
 code=z.read('v35/validate_inputs.py').decode();assert z.read('v35/validate_inputs.py')==old.read('v35/validate_inputs.py');needle='root=Path(__file__).resolve().parent';assert code.count(needle)==1;code=code.replace(needle,'root=archive_root');stdout=io.StringIO();prev=sys.argv;sys.argv=['validate_inputs.py','--hashes'];exitcode=0
 try:
  with contextlib.redirect_stdout(stdout):
   try:exec(compile(code,'DELIVERED_V35_FITTINGS_VALIDATOR','exec'),{'__name__':'__main__','__file__':'validate_inputs.py','archive_root':APath()})
   except SystemExit as e:exitcode=e.code or 0
 finally:sys.argv=prev
 (D/'DELIVERED_VALIDATOR.log').write_text(stdout.getvalue());assert exitcode==0,stdout.getvalue()[-4000:];assert 'LOCAL_INPUT_VALIDATION_PASSED 16' in stdout.getvalue()
 report={'version':'v35','revision':'requested_fittings1','status':'PASS_SOURCE_ARCHIVE_AND_EXACT_CHANGE_SCOPE_ONLY','archive_files_verified':len(files),'archive_bytes':build['bytes'],'archive_sha256':build['sha256'],'model_assets_changed':36,'field_belt_holster_files':3,'cyborg_lower_power_files':3,'officer_general_combat_boot_files':30,'qc_sets_unchanged':counts['.qc'],'unchanged_smd_files':counts['.smd'],'unchanged_vmt':counts['.vmt'],'unchanged_vtf':counts['.vtf'],'unchanged_vta':counts['.vta'],'unchanged_vrd':counts['.vrd'],'all_unselected_components_preserved':True,'rig_headers_and_animations_unchanged':True,'all_non_geometry_helpers_byte_identical':True,'delivered_validator_sets_passed':16,'delivered_validator_hashes_passed':True,'material_resolution_identity_preserved_by_no_changes':True,'compiler_executed':False,'runtime_accepted':False,'previews':'Actual serialized geometry/basecolor in Blender, NOT game screenshots'};(D/'QA_REPORT.json').write_text(json.dumps(report,indent=2)+'\n');(D/'FITTING_QA_REPORT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2),flush=True)
