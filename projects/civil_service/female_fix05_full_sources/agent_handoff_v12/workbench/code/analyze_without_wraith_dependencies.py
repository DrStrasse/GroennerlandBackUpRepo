"""Read-only dependency analysis before removing Wraith from the current source pack."""
from pathlib import Path
import json,re,collections,hashlib
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';mods=[m for m in json.loads((K/'MODELS.json').read_text()) if m['model']!='female_wraith'];registry={p.relative_to(K/'addon/materials').as_posix().lower():p for p in (K/'addon/materials').rglob('*') if p.is_file()};cache={};vmt_users=collections.defaultdict(set);input_users=collections.defaultdict(set)
for mi,m in enumerate(mods):
 q=K/m['qc'];text=q.read_text();cd=[s.replace('\\','/').strip('/').lower() for s in re.findall(r'\$cdmaterials\s+"([^"]+)"',text)];physics={s.replace('\\','/') for s in re.findall(r'\$collision(?:joints|model)\s+"([^"]+)"',text)}
 for fn in set(re.findall(r'"([^"\n]+\.(?:smd|vta))"',text,re.I)):
  f=(q.parent/fn.replace('\\','/')).resolve();assert f.is_relative_to(K.resolve()) and f.is_file();input_users[f.relative_to(K).as_posix()].add(m['model'])
  if f.suffix.lower()!='.smd' or fn.replace('\\','/') in physics:continue
  if f not in cache:
   names=set()
   with f.open() as stream:
    for line in stream:
     if line.strip()=='triangles':break
    else:cache[f]=names;continue
    while True:
     ma=stream.readline().strip()
     if ma=='end' or not ma:break
     names.add(ma)
     for _ in range(3):stream.readline()
   cache[f]=names
  for name in cache[f]:
   key=next((c+'/'+name.lower()+'.vmt' for c in cd if c+'/'+name.lower()+'.vmt' in registry),None)
   if key is None and name.lower()+'.vmt' in registry:key=name.lower()+'.vmt'
   assert key is not None,(m['qc'],name);vmt_users[key].add(m['model'])
 print('DEPENDENCY_QC',mi+1,'of',len(mods),m['model'],m['department'],flush=True)
# Resolve file-valued VMT parameters/includes conservatively; preserve any existing match.
used_material_paths=set();todo=list(vmt_users);seen=set()
while todo:
 key=todo.pop()
 if key in seen:continue
 seen.add(key);used_material_paths.add('addon/materials/'+key);p=registry[key]
 if p.suffix.lower()!='.vmt':continue
 text=p.read_text(errors='replace')
 for token in re.findall(r'"([^"\r\n]+)"',text):
  token=token.replace('\\','/').strip('/').lower()
  for candidate in [token,token+'.vmt',token+'.vtf']:
   if candidate in registry:
    used_material_paths.add('addon/materials/'+candidate)
    if candidate.endswith('.vmt') and candidate not in seen:todo.append(candidate)
report={'retained_QC':len(mods),'retained_models':sorted(set(m['model'] for m in mods)),'reachable_model_inputs':{k:sorted(v) for k,v in input_users.items()},'reachable_material_assets':sorted(used_material_paths),'retained_users_of_wraith_named_materials':{k:sorted(v) for k,v in vmt_users.items() if 'wraith' in k},'retained_inputs_in_wraith_paths':{k:sorted(v) for k,v in input_users.items() if 'wraith' in k}};(R/'without_wraith_retained_dependencies.json').write_text(json.dumps(report,indent=2));print('DEPENDENCY_ANALYSIS_COMPLETE',len(input_users),'inputs',len(used_material_paths),'material assets','Wraith-named VMT users',report['retained_users_of_wraith_named_materials'],flush=True)
