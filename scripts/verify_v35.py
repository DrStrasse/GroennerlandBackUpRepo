"""Independent ZIP graph/content/QC syntax checks plus actual shipped validator
executed against a read-only ZIP filesystem adapter. No native StudioMDL invoked.
"""
from pathlib import Path,PurePosixPath
from types import SimpleNamespace
import hashlib,json,zipfile,csv,io,re,sys,contextlib,collections
from qc_order_v35 import units
from v35_naming import bodygroups
from v35_vrd import vrd_source_errors,fix_vrd_references
R=Path('/home/user');D=R/'compile/v35';B=R/'compile/v34';Z=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/groennerland-v35-delivery/sources_v35.zip');assert Z.is_file()
def sha(data):return hashlib.sha256(data).hexdigest()
def split_smd(data):
 lines=data.splitlines(keepends=True);mode=False;skip=0;geometry=[];materials=[]
 for line in lines:
  if not mode:
   geometry.append(line)
   if line.strip()==b'triangles':mode=True
  elif skip:geometry.append(line);skip-=1
  elif line.strip()==b'end':geometry.append(line);mode=False
  else:materials.append(line.strip().decode());skip=3
 return hashlib.sha256(b''.join(geometry)).hexdigest(),materials

def check_qc(text,expected):
 # Bodygroups have independent lines; no options may escape their block.
 spans=[];counts={}
 for m in re.finditer(r'\$bodygroup\s+"([^"]+)"\s*\{([^}]*)\}',text):
  assert re.match(r'\$bodygroup\s+"[^"]+"[ \t]*\n[ \t]*\{\n',m[0]),('Inline bodygroup',m[1]);lines=[l.strip() for l in m[2].splitlines() if l.strip()];assert all(re.fullmatch(r'studio\s+"[^"\n]+"|blank',l) for l in lines),m[1];spans.append(m.span());counts[m[1]]=len(lines)
 assert all(counts.get(k)==v for k,v in expected.items()),(counts,expected)
 for m in re.finditer(r'(?m)^\s*studio\b',text):assert any(a<=m.start()<b for a,b in spans),'studio outside a bodygroup'
 s=re.sub(r'//[^\n]*','',re.sub(r'"[^"\n]*"','""',text));depth=0
 for c in s:
  if c=='{':depth+=1
  elif c=='}':depth-=1;assert depth>=0
 assert depth==0
 return len(counts)

with zipfile.ZipFile(Z) as z:
 manifest=json.loads(z.read('v35/manifest.json'));entries={r['path']:r for r in manifest['files']};files=set(z.namelist());assert len(files)==len(z.namelist())==len(entries)+1
 for rel,row in entries.items():
  h=hashlib.sha256();size=0
  with z.open('v35/'+rel) as f:
   for b in iter(lambda:f.read(1024*1024),b''):h.update(b);size+=len(b)
  assert size==row['bytes'] and h.hexdigest()==row['sha256'],rel
 print('V35_ALL_ARCHIVE_HASHES_PASS',len(entries),flush=True)
 mapping=dict(list(csv.reader(io.StringIO(z.read('v35/names.csv').decode())))[1:]);newidx=json.loads(z.read('v35/index.json'));oldidx=json.loads((B/'index.json').read_text());assert len(newidx['variants'])==16;all_smd=0;all_vtf=0;all_vta=0;all_vmt=0;physics=0;source_group_count=0;old_inline=0;max_resolved=0;vrd_files=0
 for old,new in zip(oldidx['variants'],newidx['variants']):
  assert old['variant']==new['variant'];qc=z.read('v35/'+new['qc']).decode();source_group_count+=check_qc(qc,new['expected_bodygroups']);oldqc=(B/old['qc']).read_text();old_inline+=len(re.findall(r'(?m)^\$bodygroup[^\n]*\{',oldqc))
  assert re.findall(r'\$modelname\s+"([^"]+)"',qc)==[new['modelname']];assert len(new['modelname'].encode())<=63
  assert re.findall(r'\$includemodel\s+"([^"]+)"',qc)==re.findall(r'\$includemodel\s+"([^"]+)"',oldqc)
  # Independently invert all permitted name changes and compare whole directive
  # units, not just presence of files. Internal parameters/lines stay identical.
  inv={PurePosixPath(mapping[old['folder']+'/'+n]).name:n for n in old['local_files']}
  inv[new['modelname']]=old['modelname']
  for a,b in zip(old.get('cdmaterials_search_paths',[old['cdmaterials']]),new.get('cdmaterials_search_paths',[new['cdmaterials']])):inv[b]=a
  for a,b in mapping.items():
   if a.endswith('.vmt'):inv[PurePosixPath(b).stem]=PurePosixPath(a).stem
  restored=re.sub(r'"([^"\n]+)"',lambda m:'"'+inv.get(m[1],m[1])+'"',qc)
  before_units=units(bodygroups(oldqc));after_units=units(restored)
  assert collections.Counter(before_units)==collections.Counter(after_units),('QC parameter or block bytes changed',new['variant'])
  def indices(us):return [(c,re.search(r'\$'+c+r'\s+"([^"]+)"',t)[1]) for c,t in us if c in ['model','body','bodygroup']]
  assert indices(before_units)==indices(after_units),'Bodypart/group indices changed'
  stages={'modelname':0,'cdmaterials':0,'surfaceprop':0,'contents':0,'illumposition':0,'eyeposition':0,'model':1,'body':1,'bodygroup':2,'texturegroup':3,'attachment':4,'proceduralbones':4,'sequence':5,'includemodel':5,'collisionjoints':6}
  order=[stages[c] for c,t in after_units];assert order==sorted(order),'QC sections not contiguous/ordered'
  assert after_units[0][0]=='modelname'

  oldsearch=old.get('cdmaterials_search_paths',[old['cdmaterials']]);newsearch=new.get('cdmaterials_search_paths',[new['cdmaterials']]);assert re.findall(r'\$cdmaterials\s+"([^"]+)"',qc)==newsearch
  for ref in re.findall(r'"([^"\n]+\.(?:smd|vta|vrd|qci))"',qc,re.I):assert 'v35/'+new['folder']+'/'+ref in files,ref
  # All SMD materials resolve to the same original VMT identity after renaming.
  for name in old['local_files']:
   rel=old['folder']+'/'+name;dest=mapping[rel]
   if name.endswith('.smd'):
    before=(B/rel).read_bytes();after=z.read('v35/'+dest);g0,m0=split_smd(before);g1,m1=split_smd(after);assert g0==g1 and len(m0)==len(m1),dest;all_smd+=1
    if name=='physics.smd':assert before==after;physics+=1;continue
    for mat0,mat1 in set(zip(m0,m1)):
     resolved0=next(('addon/materials/'+p+mat0+'.vmt' for p in oldsearch if (B/('addon/materials/'+p+mat0+'.vmt')).is_file()),None);assert resolved0
     resolved1=next(('addon/materials/'+p+mat1+'.vmt' for p in newsearch if 'v35/addon/materials/'+p+mat1+'.vmt' in files),None);assert resolved1==mapping[resolved0],(dest,mat0,mat1,resolved1,mapping[resolved0]);max_resolved=max(max_resolved,len(resolved1[len('addon/materials/'):]))
   elif name.endswith('.vta'):assert sha((B/rel).read_bytes())==entries[dest]['sha256'];all_vta+=1
   elif name.endswith('.vrd'):assert fix_vrd_references((B/rel).read_bytes())==z.read('v35/'+dest);vrd_files+=1
 for old,new in mapping.items():
  if old.endswith('.vtf'):assert sha((B/old).read_bytes())==entries[new]['sha256'];all_vtf+=1
 # Invert texture reference rewrites and compare every other VMT byte exactly.
 runtime={new[len('addon/materials/'):-4]:old[len('addon/materials/'):-4] for old,new in mapping.items() if old.endswith(('.vtf','.vmt'))}
 for old,new in mapping.items():
  if not old.endswith('.vmt'):continue
  before=(B/old).read_bytes();after=z.read('v35/'+new);inverted=re.sub(rb'"([^"\n]+)"',lambda m:('"'+runtime[m[1].decode()]+'"').encode() if m[1].decode() in runtime else m[0],after);assert before==inverted,new;all_vmt+=1
  for val in re.findall(r'"([^"\n]+)"',after.decode()):
   assert 'groennerland/v34' not in val
   if val.startswith('models/gr/v35/'):
    assert 'v35/addon/materials/'+val+'.vtf' in files or 'v35/addon/materials/'+val+'.vmt' in files,(new,val)
 assert all_smd==608 and all_vtf==240 and all_vmt==457 and old_inline==36
 # Execute the exact delivered generic source validator without needing 1.7GB
 # of duplicate extracted files. SHA-based inode cache mirrors identical files.
 class APath:
  def __init__(self,key=''):self.key=key.strip('/')
  def __truediv__(self,other):return APath(self.key+'/'+str(other))
  @property
  def suffix(self):return PurePosixPath(self.key).suffix
  def is_file(self):return 'v35/'+self.key in files
  def stat(self):
   row=entries.get(self.key)
   if row:return SimpleNamespace(st_dev=1,st_ino=int(row['sha256'],16),st_size=row['bytes'],st_mtime_ns=0)
   info=z.getinfo('v35/'+self.key);return SimpleNamespace(st_dev=1,st_ino=hash(self.key),st_size=info.file_size,st_mtime_ns=0)
  def open(self,mode='r'):
   f=z.open('v35/'+self.key)
   return f if 'b' in mode else io.TextIOWrapper(f,encoding='utf-8')
  def read_text(self,*args,**kwargs):return z.read('v35/'+self.key).decode('utf-8')
  def __str__(self):return self.key
 vrd_tables=[]
 for r in newidx['variants']:
  errors,checks=vrd_source_errors(APath(),r,z.read('v35/'+r['qc']).decode());assert not errors,errors;vrd_tables.extend(checks)
 assert vrd_files==1 and len(vrd_tables)==4
 assert all(t['triggers']==14 for t in vrd_tables)
 print('VRD_XSI_REFERENCES_PARENTS_AND_TRIGGERS_PASS',len(vrd_tables),flush=True)
 code=z.read('v35/validate_inputs.py').decode();needle='root=Path(__file__).resolve().parent';assert code.count(needle)==1;code=code.replace(needle,'root=archive_root');out=io.StringIO();prev=sys.argv;sys.argv=['validate_inputs.py','--hashes'];exitcode=0
 try:
  with contextlib.redirect_stdout(out):
   try:exec(compile(code,'V35_DELIVERED_VALIDATOR','exec'),{'__name__':'__main__','__file__':'validate_inputs.py','archive_root':APath()})
   except SystemExit as e:exitcode=e.code or 0
 finally:sys.argv=prev
 (D/'DELIVERED_VALIDATOR.log').write_text(out.getvalue());assert exitcode==0,out.getvalue()[-5000:]
 report={'version':'v35','revision':'vrd_fix1','vrd_files_checked':vrd_files,'vrd_helper_tables_checked':len(vrd_tables),'vrd_reference_resolution_and_parentage_passed':True,'vrd_trigger_counts':[t['triggers'] for t in vrd_tables],'status':'PASS_ARCHIVE_SOURCE_REFERENCES_AND_QC_LINT_ONLY','archive_files_verified':len(files),'qc_sets':16,'bodygroups_multiline_checked':source_group_count,'qc_section_order_and_original_directive_content_checked':16,'bodypart_and_state_indices_preserved':True,'old_inline_bodygroups_reformatted':old_inline,'orphan_studio_options':0,'smd_non_material_content_unchanged':all_smd,'physics_files_byte_identical':physics,'vtf_byte_identical':all_vtf,'vta_byte_identical':all_vta,'vmt_non_path_content_unchanged':all_vmt,'material_resolution_identity_preserved':True,'max_resolved_material_file_path_bytes':max_resolved,'delivered_source_validator':'16 sets + hashes PASS on read-only ZIP filesystem','compiler_executed':False,'native_compile_success_claimed':False,'user_v34_compile_error':'unknown command studio','initial_v35_user_native_compile':'FAILED Missing control bone GroenKnee_Shoes_L for procedural bone ValveBiped.Bip01_L_Calf','revised_v35_native_compile':'NOT_RUN'};(D/'QA_REPORT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2),flush=True)
