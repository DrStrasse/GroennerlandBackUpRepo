"""One cyborg core QC with all four configurations and optional equipment.
Real source bind/physics/idle/ragdoll equality is a prerequisite. No invented NPC
contracts and no collision-switching claim. Original body meshes/materials kept.
"""
from pathlib import Path
import re,json,os,hashlib
R=Path('/home/user');S=R/'compile/v29_rc1';O=R/'compile/v30_rc1';Q=R/'reports/v30';D=O/'modelsrc/cyborgs/core/unified';assert not D.exists();D.mkdir(parents=True)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def link(a,b):
 b.parent.mkdir(parents=True,exist_ok=True)
 if not b.exists():os.link(a,b)
def ns(t):return t.replace('groennerland/v29_rc1/','groennerland/v30_rc1/')
roles=['parade','urban','woodland','winter'];base=S/'modelsrc/cyborgs/core/parade';checks=json.loads((Q/'merge_feasibility.json').read_text())['cyborgs'];assert all(x['same_bind_as_parade'] for x in checks);assert all(len({x[k] for x in checks})==1 for k in ['physics_sha256','idle_sha256','ragdoll_sha256'])
qc=(base/'model.qc').read_text();qc=re.sub(r'\$body\s+"uniform"\s+"body.smd"','',qc)
for match in list(re.finditer(r'\$bodygroup\s+"([^"]+)"\s*\{([^}]+)\}',qc))[::-1]:qc=qc[:match.start()]+qc[match.end():]
qc=re.sub(r'\$cdmaterials\s+"[^"]+"','',qc);qc=re.sub(r'\$modelname\s+"[^"]+"','$modelname "groennerland/v30_rc1/cyborgs/core/unified.mdl"',qc,count=1);groups={};paths=[]
for role in roles:
 src=S/'modelsrc/cyborgs/core'/role;text=(src/'model.qc').read_text();runtime=re.search(r'\$cdmaterials\s+"([^"]+)"',text)[1];paths.append(ns(runtime));link(src/'body.smd',D/(role+'_body.smd'))
 for match in re.finditer(r'\$bodygroup\s+"([^"]+)"\s*\{([^}]+)\}',text):
  studios=re.findall(r'\bstudio\s+"([^"]+)"',match[2]);assert len(studios)==1,(role,match[1],studios)
  name=role+'_'+studios[0];link(src/studios[0],D/name);groups.setdefault(match[1],[]).append({'role':role,'file':name})
 M=S/'addon/materials'/runtime
 for f in M.iterdir():
  if not f.is_file():continue
  out=O/'addon/materials'/ns(runtime)/f.name;out.parent.mkdir(parents=True,exist_ok=True)
  if f.suffix=='.vmt':out.write_text(ns(f.read_text()))
  elif f.suffix=='.vtf':link(f,out)
  else:raise AssertionError(f)
for name in ['physics.smd','idle.smd','ragdoll.smd']:link(base/name,D/name)
qc='// V30 ONE CYBORG SOURCE MODEL: four real configurations, shared matching physics/rig/animations. NOT runtime/NPC accepted.\n'+''.join('$cdmaterials "'+p+'"\n' for p in paths)+ns(qc)
qc+='\n$bodygroup "configuration"\n{\n'+''.join(' studio "'+r+'_body.smd"\n' for r in roles)+'}\n'
for group,choices in groups.items():qc+='\n$bodygroup "'+group+'"\n{\n blank\n'+''.join(' studio "'+c['file']+'"\n' for c in choices)+'}\n'
qc=qc.replace('$bodygroup \"helmet\"\n{\n blank\n studio \"parade_part_helmet.smd\"', '$bodygroup \"helmet\"\n{\n studio \"parade_part_helmet.smd\"\n blank');(D/'model.qc').write_text(qc);refs=sorted(set(re.findall(r'"([^"\n]+\.(?:smd|vta|qci))"',qc)));assert set(p.name for p in D.iterdir())==set(refs)|{'model.qc'}
rec={'variant':'cyborgs_core_unified','qc':str((D/'model.qc').relative_to(O)),'folder':str(D.relative_to(O)),'modelname':'groennerland/v30_rc1/cyborgs/core/unified.mdl','cdmaterials':paths[0],'cdmaterials_search_paths':paths,'local_inputs_complete':True,'local_files':['model.qc']+refs,'recommended_test':False,'known_blocked':True,'role':'reference_ragdoll_only_no_full_NPC_locomotion','expected_bodygroups':{'configuration':4,**{k:1+len(v) for k,v in groups.items()}},'known_issues':['Body configuration0parade/1urban/2woodland/3winter; optional equipment independent, choose matching role or deliberate mixes.','Shared existing physics (exact source hashes) is not fitted collision for every optional accessory. Full NPC locomotion, gear support, head/eyes/optics/material/runtime acceptance unresolved.']}
(Q/'cyborg_merge.json').write_text(json.dumps({'record':rec,'configuration_order':roles,'optional_bodygroup_choices':groups,'bind_equal':True,'physics_idle_ragdoll_hashes_equal':True,'physics_sets_before':4,'physics_sets_after':1,'model_qcs_before':4,'model_qcs_after':1,'geometry_preserved':True,'body_meshes_not_globally_deduplicated':True,'compiled':False,'runtime_accepted':False},indent=2));print('V30_ONE_CYBORG_QC_FOUR_CONFIGURATIONS_READY',flush=True)
