from pathlib import Path
import json,re,collections,os
P=Path(__file__).resolve().parent;K=Path('/var/tmp/gr_uniform_fix02/kit');models=json.loads((K/'MODELS.json').read_text());cache={};materials={p.relative_to(K/'addon/materials').as_posix().lower():p for p in (K/'addon/materials').rglob('*') if p.is_file()};reports=[]
def mats(p):
 key=p.stat().st_ino
 if key not in cache:
  text=p.read_text();body=text.split('triangles\n',1)[1].splitlines() if 'triangles\n' in text else [];cache[key]={x.strip() for x in body[:-1:4]} if body else set()
 return cache[key]
for m in models:
 q=K/m['qc'];s=q.read_text();used=set();files=[]
 collision=set(re.findall(r'\$collision(?:joints|model)\s+"([^"\n]+\.smd)"',s,re.I))
 for name in re.findall(r'"([^"\n]+\.smd)"',s,re.I):
  p=(q.parent/name.replace('\\','/')).resolve();assert p.exists(),p;files.append(name)
  if name not in collision:used|=mats(p)
 cds=[c.replace('\\','/').strip('/') for c in re.findall(r'\$cdmaterials\s+"([^"]+)"',s)];missingvmt=[]
 for mat in used:
  if not any((cd+'/'+mat+'.vmt').lower() in materials for cd in cds):missingvmt.append(mat)
 assert not missingvmt,(q,missingvmt)
 reports.append({'model':m['model'],'department':m['department'],'qc':m['qc'],'bodygroup_count':len(m['bodygroups']),'referenced_smd_count':len(set(files)),'material_slots_from_smd':len(used),'exceeds_sdk2013_32_materials':len(used)>32,'exceeds_64_materials':len(used)>64,'missing_material_definitions':missingvmt,'model_target':m['mdl']})
(P/'QC_PREFLIGHT_FIX02.json').write_text(json.dumps({'status':'SOURCE_DEFINITIONS_FOUND_NOT_COMPILER_ACCEPTANCE','models':reports,'maximum_material_slots':max(r['material_slots_from_smd'] for r in reports),'qcs_above_32_slots':sum(r['exceeds_sdk2013_32_materials'] for r in reports),'native_compiler_tested':False,'texture_content_and_eye_shader_external_dependencies_inherited':True},indent=2));print('CURRENT_QCS_AUDITED',len(reports),flush=True)
