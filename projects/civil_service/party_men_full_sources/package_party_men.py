"""Separate full PARTY male source archive. Selection only, no asset edits."""
from pathlib import Path
import json,hashlib,zipfile,os,shutil,csv,re,collections,subprocess
P=Path(__file__).resolve().parent;B=Path('/var/tmp/gr_uniform_fix04/kit');R=Path('/var/tmp/gr_party_men_full');K=R/'kit';D=R/'delivery';D.mkdir(parents=True,exist_ok=True);assert not K.exists();K.mkdir()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
original={r['file']:r for r in json.loads((B/'FILES_SHA256_FIX02.json').read_text())['files']};assets={}
def install(src):
 rel=src.relative_to(B).as_posix();dst=K/rel
 if rel in assets:return
 assert rel in original and sha(src)==original[rel]['sha256'],('CHANGED_MALE_OR_SHARED_ASSET_SINCE_VERIFIED_FIX02',rel)
 dst.parent.mkdir(parents=True,exist_ok=True);os.link(src,dst);assets[rel]=original[rel]['sha256']
def copy(src,rel):
 dst=K/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['model'].startswith('male_') and m['department']=='party'];assert [m['model'] for m in mods]==['male_04','male_07','male_09'];assert len(mods)==3
materialroot=B/'addon/materials';registry={p.relative_to(materialroot).as_posix().lower():p for p in materialroot.rglob('*') if p.is_file()};usedvmts=set();rows=[];targets=set();smdcache={}
for m in mods:
 qc=B/m['qc'];text=qc.read_text();install(qc);install(qc.parent/'BODYGROUPS.json');mdl=re.search(r'\$modelname\s+"([^"]+)"',text)[1];assert mdl==m['mdl'] and mdl not in targets;targets.add(mdl)
 actual=[(name,[a or None for a,b in re.findall(r'\bstudio\s+"([^"\n]+)"|\b(blank)\b',body)]) for name,body in re.findall(r'\$bodygroup\s+"([^"]+)"\s*\{([^{}]*)\}',text,re.S)];assert actual==[(g['name'],[s['file'] for s in g['states']]) for g in m['bodygroups']]
 assert next(g for g in m['bodygroups'] if g['name']=='rank')['states'][0]['file'] is None
 assert next(v for n,v in actual if n=='armband')==['band2.smd','band2.smd',None]
 assert not any('epaulette' in name.lower() for name,v in actual)
 paths=[s.replace('\\','/').strip('/').lower() for s in re.findall(r'\$cdmaterials\s+"([^"]+)"',text)];physics={s.replace('\\','/') for s in re.findall(r'\$collision(?:joints|model)\s+"([^"]+)"',text)};inputs=[];materials=set();resolutions={}
 for name in sorted(set(re.findall(r'"([^"\n]+\.(?:smd|vta|qci))"',text,re.I))):
  f=(qc.parent/name.replace('\\','/')).resolve();assert f.is_relative_to(B.resolve()) and f.is_file(),(qc,name);install(f);inputs.append(f.relative_to(B).as_posix())
  if f.suffix.lower()=='.smd' and name.replace('\\','/') not in physics:
   if f not in smdcache:
    lines=f.read_text().splitlines();smdcache[f]=set()
    if 'triangles' in lines:
     a=lines.index('triangles')+1;b=lines.index('end',a);smdcache[f]={lines[i].strip() for i in range(a,b,4)}
   materials|=smdcache[f]
 for name in sorted(materials):
  candidates=[(path+'/'+name+'.vmt').lower() for path in paths]+[(name+'.vmt').lower()];key=next((x for x in candidates if x in registry),None);assert key,(qc,name,'missing VMT');usedvmts.add(key);resolutions[name]=key
 rows.append({'model':m['model'],'department':'party','qc':m['qc'],'model_target':mdl,'bodygroups':len(actual),'material_slots_from_smd':len(materials),'local_inputs':inputs,'resolved_materials':resolutions,'missing_local_inputs':[],'missing_VMT_definitions':[],'bodygroup_order_indices_blank_states_unchanged':True,'band_selection':['band2.smd','band2.smd',None]})
# Follow every existing path-like VMT value, including nested shader fallbacks,
# eye AO/cubemap, bump/normal/detail/lightwarp and Patch include dependencies.
queue=list(usedvmts);seen=set();external=[];texturekeys={'$basetexture','$basetexture2','$bumpmap','$bumpmap2','$normalmap','$detail','$envmap','$envmapmask','$lightwarptexture','$phongexponenttexture','$phongwarptexture','$iris','$ambientoccltexture','$corneatexture','$dudvmap','$refracttinttexture','$selfillummask','$blendmodulatetexture','$flowmap','$texture2','$fallbackmaterial','include'}
while queue:
 key=queue.pop()
 if key in seen:continue
 seen.add(key);source=registry[key];install(source)
 for k,value in re.findall(r'"([^"\n]+)"\s+"([^"\n]+)"',source.read_text(errors='strict')):
  value=value.replace('\\','/').strip('/');low=value.lower();low=low[10:] if low.startswith('materials/') else low;matches=[]
  for item in [low,low+'.vtf',low+'.vmt']:
   if item in registry:
    matches.append(item);install(registry[item])
    if item.endswith('.vmt'):queue.append(item)
  if not matches and k.lower() in texturekeys and value and not value.startswith(('$','[','!')):
   if value.replace('.','',1).isdigit():continue
   external.append({'material':key,'key':k,'resource':value,'kind':'engine_builtin' if low.startswith('engine/') or low=='env_cubemap' else 'external_resource_not_substituted'})
# Copy available project texture authoring PNG only for the included material maps.
for rel in list(assets):
 if rel.startswith('addon/materials/') and rel.endswith('.vtf'):
  png=B/'textures'/Path(rel).relative_to('addon/materials').with_suffix('.png')
  if png.is_file():install(png)
(K/'MODELS.json').write_text(json.dumps(mods,ensure_ascii=False,indent=2))
with (B/'BODYGROUPS_ALL.csv').open(newline='') as inp,(K/'BODYGROUPS_ALL.csv').open('w',newline='') as out:
 reader=csv.DictReader(inp);writer=csv.DictWriter(out,fieldnames=reader.fieldnames);writer.writeheader();writer.writerows(r for r in reader if r['model'] in {m['model'] for m in mods} and r['department']=='party')
for name in ['README.md','verify_sources.py']:copy(P/name,name)
copy(B/'compile_all.py','compile_all.py')
limits='''# Статус и ограничения\n\nЭто полный исходный комплект трёх партийных мужчин, не скомпилированный аддон. StudioMDL/GMod при упаковке не запускались. Нужен собственный совместимый компилятор и игра; лимиты материалов проверяйте в своей целевой ветке. Максимум material slots по SMD: MAX_SLOTS.\n\nСохранены исходные skeleton/flex/VTA/physics/reference idle и имеющиеся QA-позы. Это не обещание полной игровой системы ходьбы/боевых анимаций или приёмки всех аксессуаров во всех позах. Последние женские исправления повязок FIX03/FIX04 к мужчинам не применялись. Текущие мужские PARTY-исходники упакованы без переделки.\n\nОбнаруженные ссылки на внешние ресурсы (не подменялись похожими файлами):\n'''.replace('MAX_SLOTS',str(max(r['material_slots_from_smd'] for r in rows)))
for r in sorted({(r['resource'],r['kind']) for r in external}):limits+='- `'+r[0]+'` — '+r[1]+'\n'
if not external:limits+='Не обнаружены среди явно проверяемых текстурных ключей VMT. Шейдеры/движок и игровые библиотеки всё равно не вкладываются.\n'
(K/'KNOWN_LIMITATIONS.md').write_text(limits);(P/'KNOWN_LIMITATIONS.md').write_text(limits)
assert {p.name for p in (K/'modelsrc').iterdir()}=={'male_04','male_07','male_09'}
for d in (K/'modelsrc').iterdir():assert {p.name for p in d.iterdir()}=={'party','common'}
assert not list((K/'modelsrc').rglob('band1.smd'))
for rel,h in assets.items():assert sha(K/rel)==h
report={'status':'PARTY_MEN_SELECTION_LOCAL_QC_MATERIAL_BODYGROUPS_PASS_NOT_NATIVE_ACCEPTANCE','characters':3,'character_department_models':3,'department':'party','only_PARTY_character_QC':True,'female_army_and_other_male_department_sources_excluded':True,'unused_band1_excluded':True,'all_existing_asset_bytes_unchanged_from_verified_FIX02':True,'verified_original_asset_files':len(assets),'max_character_material_slots':max(r['material_slots_from_smd'] for r in rows),'models':rows,'external_material_resources':external,'native_compiled':False,'native_gmod_tested':False};(K/'qa_reports').mkdir();(K/'qa_reports/PACKAGE_PREFLIGHT.json').write_text(json.dumps(report,indent=2));(P/'PACKAGE_PREFLIGHT.json').write_text(json.dumps(report,indent=2))
run=subprocess.run(['python',str(K/'compile_all.py')],capture_output=True,text=True,check=True);assert run.stdout.count('studiomdl.exe')==3;(K/'COMPILE_DRY_RUN.txt').write_text(run.stdout)
manifestrows=[{'file':f.relative_to(K).as_posix(),'bytes':f.stat().st_size,'sha256':sha(f)} for f in sorted(K.rglob('*')) if f.is_file()];manifest={'status':'FULL_PARTY_MALE_SOURCE_INTEGRITY_NOT_NATIVE_ACCEPTANCE','characters':3,'models':3,'department':'party','standalone_relative_to_previous_patches':True,'no_source_asset_edits':True,'files':manifestrows};(K/'FILES_SHA256.json').write_text(json.dumps(manifest,indent=2));shutil.copy2(K/'FILES_SHA256.json',P/'FILES_SHA256.json');print('PARTY_MEN_FULL_PREFLIGHT_PASS',len(manifestrows),'files',sum(r['bytes'] for r in manifestrows),'bytes',flush=True)
archive=D/'CIVIL_SERVICE_PARTY_MEN_ONLY_FULL_SOURCES.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for row in manifestrows:z.write(K/row['file'],row['file'])
 z.write(K/'FILES_SHA256.json','FILES_SHA256.json')
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(manifestrows)+1;assert z.read('FILES_SHA256.json')==(K/'FILES_SHA256.json').read_bytes()
 for row in manifestrows:
  h=hashlib.sha256()
  with z.open(row['file']) as f:
   while block:=f.read(1048576):h.update(block)
  assert h.hexdigest()==row['sha256'],row['file']
result={'archive':archive.name,'transient_archive_path':str(archive),'bytes':archive.stat().st_size,'sha256':sha(archive),'source_files':len(manifestrows)+1,'characters':3,'models':3,'department':'party','female_army_and_other_male_department_sources_excluded':True,'standalone_relative_to_previous_patches':True,'all_source_member_hashes_verified':True,'geometry_QC_material_assets_unmodified':True,'native_compiled':False,'native_gmod_tested':False};(P/'DELIVERY_RECEIPT.json').write_text(json.dumps(result,indent=2));print('PARTY_MEN_FULL_PACKAGE_VERIFIED',json.dumps(result),flush=True)
