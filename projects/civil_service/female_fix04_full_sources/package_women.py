"""Package exact female source subset; no geometry/material/QC edits."""
from pathlib import Path
import json,hashlib,zipfile,os,shutil,csv,re,collections,subprocess
P=Path(__file__).resolve().parent;B=Path('/var/tmp/gr_uniform_fix04/kit');R=Path('/var/tmp/gr_female_fix04_full');K=R/'kit';D=R/'delivery';D.mkdir(parents=True,exist_ok=True);assert not K.exists();K.mkdir()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def linktree(src,dst):shutil.copytree(src,dst,copy_function=os.link,ignore=shutil.ignore_patterns('__pycache__'))
def copy(src,rel):
 dst=K/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
# Verify exact installed FIX04 outputs before selecting files; never reconstruct an
# older KIT merely because its folder names resemble the current female version.
F=P.parent/'uniform_fix04';receipt=json.loads((F/'CHECKPOINT_RECEIPT.json').read_text());assert sha(F/receipt['archive'])==receipt['sha256']
with zipfile.ZipFile(F/receipt['archive']) as z:
 for row in json.loads(z.read('PATCH_MANIFEST.json'))['files']:assert sha(B/row['file'])==row['sha256'],row['file']
mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['model'].startswith('female_')];models=sorted({m['model'] for m in mods});assert len(models)==11 and len(mods)==66;assert collections.Counter(m['department'] for m in mods)==dict.fromkeys(['fg','orpo','gestapo','komitet','party','army'],11)
for ident in models:linktree(B/'modelsrc'/ident,K/'modelsrc'/ident)
for folder in ['addon','accessories','textures','tools']:linktree(B/folder,K/folder)
(K/'MODELS.json').write_text(json.dumps(mods,ensure_ascii=False,indent=2))
with (B/'BODYGROUPS_ALL.csv').open(newline='') as inp,(K/'BODYGROUPS_ALL.csv').open('w',newline='') as out:
 reader=csv.DictReader(inp);writer=csv.DictWriter(out,fieldnames=reader.fieldnames);writer.writeheader();writer.writerows(r for r in reader if r['model'] in models)
for name in ['README.md','KNOWN_LIMITATIONS.md','verify_sources.py']:copy(P/name,name)
copy(B/'compile_all.py','compile_all.py')
for name in ['VALIDATION.json','VISUAL_REVIEW.json','RIM_BUILD.json','RIM_POSE_WEIGHT_FIT.json','GOVERNMENT_WEIGHT_REUSE.json','POSE_CLEARANCE.json','TEXTURE_LAYOUT.json','RENDER_FILES.json','CHECKPOINT_RECEIPT.json']:copy(F/name,'qa_reports/fix04/'+name)
for name in ['ARMY_BUILD.json','EPAULETTES_BUILD.json']:copy(P.parent/'uniform_fix02'/name,'qa_reports/history_fix02/'+name)
for f in (F/'review').glob('*.jpg'):copy(f,'review/'+f.name)
copy(F/'FIX04_ALL_DEPARTMENTS_REVIEW.jpg','review/FIX04_ALL_DEPARTMENTS_REVIEW.jpg')
# QC and actual state/mat references, not just copying stale 81-model metadata.
matroot=K/'addon/materials';registry={p.relative_to(matroot).as_posix().lower():p for p in matroot.rglob('*.vmt')};cache={};pre=[];targets=set()
for m in mods:
 qc=K/m['qc'];text=qc.read_text();modelname=re.search(r'\$modelname\s+"([^"]+)"',text)[1];assert modelname==m['mdl'] and modelname not in targets;targets.add(modelname)
 actual=[(name,[a or None for a,b in re.findall(r'\bstudio\s+"([^"\n]+)"|\b(blank)\b',body)]) for name,body in re.findall(r'\$bodygroup\s+"([^"]+)"\s*\{([^{}]*)\}',text,re.S)]
 assert actual==[(g['name'],[s['file'] for s in g['states']]) for g in m['bodygroups']],qc
 inputs=[];materials=set();physics={s.replace('\\','/') for s in re.findall(r'\$collision(?:joints|model)\s+"([^"]+)"',text)}
 for name in sorted(set(re.findall(r'"([^"\n]+\.(?:smd|vta))"',text,re.I))):
  f=(qc.parent/name.replace('\\','/')).resolve();assert f.is_relative_to(K.resolve()) and f.is_file(),(qc,name);inputs.append(f.relative_to(K).as_posix())
  if f.suffix.lower()=='.smd' and name.replace('\\','/') not in physics:
   if f not in cache:
    lines=f.read_text().splitlines();cache[f]=set()
    if 'triangles' in lines:
     start=lines.index('triangles')+1;end=lines.index('end',start);cache[f]={lines[i].strip() for i in range(start,end,4)}
   materials|=cache[f]
 paths=[s.replace('\\','/').strip('/').lower() for s in re.findall(r'\$cdmaterials\s+"([^"]+)"',text)];missing=[]
 for name in materials:
  if not any((path+'/'+name+'.vmt').lower() in registry for path in paths) and (name+'.vmt').lower() not in registry:missing.append(name)
 assert not missing,(qc,missing)
 pre.append({'model':m['model'],'department':m['department'],'qc':m['qc'],'model_target':modelname,'bodygroup_count':len(actual),'material_slots_from_smd':len(materials),'referenced_local_inputs':inputs,'missing_local_inputs':[],'missing_material_definitions':[],'bodygroup_order_indices_blank_states_equal_FIX04':True,'all_character_source_files_byte_identical_to_FIX04':True})
assert len(list((K/'modelsrc').iterdir()))==11 and all(p.name.startswith('female_') for p in (K/'modelsrc').iterdir())
# Every selected character source and shared binary is an exact existing-file link.
exact=0
for folder in ['modelsrc','addon','accessories','textures','tools']:
 for f in (K/folder).rglob('*'):
  if f.is_file():assert f.stat().st_ino==(B/f.relative_to(K)).stat().st_ino;exact+=1
report={'status':'PACKAGE_SOURCE_PATHS_MATERIALS_AND_BODYGROUPS_PASS_NOT_NATIVE_ACCEPTANCE','characters':11,'character_department_models':66,'departments':dict(collections.Counter(m['department'] for m in mods)),'no_male_character_sources':True,'geometry_QC_material_assets_unmodified':True,'exact_linked_source_files':exact,'max_character_material_slots':max(m['material_slots_from_smd'] for m in pre),'models':pre,'known_external_eye_VTF_count':5,'native_compiled':False,'native_gmod_tested':False}
(K/'qa_reports/PACKAGE_PREFLIGHT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));(P/'PACKAGE_PREFLIGHT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
run=subprocess.run(['python',str(K/'compile_all.py')],capture_output=True,text=True,check=True);assert run.stdout.count('studiomdl.exe')==66;(K/'COMPILE_DRY_RUN.txt').write_text(run.stdout)
rows=[]
for f in sorted(K.rglob('*')):
 if f.is_file() and '__pycache__' not in f.parts:rows.append({'file':f.relative_to(K).as_posix(),'bytes':f.stat().st_size,'sha256':sha(f)})
manifest={'status':'FULL_FEMALE_SOURCE_INTEGRITY_NOT_NATIVE_ACCEPTANCE','characters':11,'models':66,'standalone_relative_to_previous_patches':True,'source_FIX04_commit':'40f45825ceb18ea8a09686bf1119232e6a2d66b4','files':rows};(K/'FILES_SHA256.json').write_text(json.dumps(manifest,indent=2));shutil.copy2(K/'FILES_SHA256.json',P/'FILES_SHA256.json');print('FEMALE_FULL_KIT_PREFLIGHT_PASS',len(rows),'files',sum(r['bytes'] for r in rows),'bytes',flush=True)
archive=D/'CIVIL_SERVICE_WOMEN_ALL_6_DEPARTMENTS_FIX04_SOURCES.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for i,row in enumerate(rows):
  z.write(K/row['file'],row['file'])
  if i%500==0:print('ZIP_MEMBER',i,'of',len(rows),flush=True)
 z.write(K/'FILES_SHA256.json','FILES_SHA256.json')
print('FULL_FEMALE_ZIP_WRITTEN',archive.stat().st_size,flush=True)
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(rows)+1 and not any(n.startswith('modelsrc/male_') for n in z.namelist())
 for i,row in enumerate(rows):
  h=hashlib.sha256()
  with z.open(row['file']) as f:
   while chunk:=f.read(1048576):h.update(chunk)
  assert h.hexdigest()==row['sha256'],row['file']
  if i%500==0:print('ZIP_HASH_VERIFIED',i,'of',len(rows),flush=True)
result={'archive':archive.name,'transient_archive_path':str(archive),'bytes':archive.stat().st_size,'sha256':sha(archive),'source_files':len(rows)+1,'characters':11,'models':66,'departments':report['departments'],'no_male_character_sources':True,'standalone_relative_to_previous_patches':True,'all_source_member_hashes_verified':True,'geometry_QC_material_assets_unmodified':True,'native_compiled':False,'native_gmod_tested':False,'known_external_eye_VTF_count':5,'source_FIX04_commit':'40f45825ceb18ea8a09686bf1119232e6a2d66b4'};(P/'DELIVERY_RECEIPT.json').write_text(json.dumps(result,indent=2));print('FULL_FEMALE_PACKAGE_VERIFIED',json.dumps(result),flush=True)
