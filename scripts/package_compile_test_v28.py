"""Self-contained source TEST delivery, not an assertion of repaired field/cyborgs.
Hardlink only immutable binary/SMD inputs to save disk. QC/VMT are newly written
under a separate v28_rc1 namespace; internal staging is never modified.
"""
from pathlib import Path
import re,json,os,shutil,hashlib,csv,time
R=Path('/home/user');SRC=R/'staging/v20';O=R/'compile/v28_rc1';O.mkdir(parents=True,exist_ok=True);records=[]
def link(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():
  assert dst.read_bytes()==src.read_bytes(),str(dst);return
 os.link(src,dst)
for qc in sorted((SRC/'modelsrc').rglob('model.qc')):
 rel=qc.parent.relative_to(SRC/'modelsrc');D=O/'modelsrc'/rel;D.mkdir(parents=True,exist_ok=True);text=qc.read_text();refs=sorted(set(re.findall(r'"([^"\n]+\.(?:smd|vta|qci))"',text,re.I)))
 for name in refs:
  assert Path(name).name==name,('Nonlocal dependency',qc,name);link(qc.parent/name,D/name)
 text=re.sub(r'^// V20 REPAIR STAGING ONLY:[^\n]*', '// V28 RC1 SOURCE TEST: uncompiled; see README and KNOWN_ISSUES before testing.',text,flags=re.M).replace('groennerland/v20/','groennerland/v28_rc1/');(D/'model.qc').write_text(text)
 key='_'.join(rel.parts);model=re.search(r'\$modelname\s+"([^"]+)"',text)[1];mat=re.search(r'\$cdmaterials\s+"([^"]+)"',text)[1];blocked=rel.parts[0]=='cyborgs' or rel.name=='field'
 records.append({'variant':key,'qc':str((D/'model.qc').relative_to(O)),'folder':str(D.relative_to(O)),'modelname':model,'cdmaterials':mat,'local_inputs_complete':True,'local_files':['model.qc']+refs,'recommended_test':not blocked,'known_blocked':blocked,'role':'reference_ragdoll_only_no_full_NPC_locomotion' if rel.parts[0]=='cyborgs' else 'human_external_animation_includes_runtime_unverified','known_issues':['Old field vest/equipment still installed; V23 failed candidate deliberately excluded. Motion/contact unresolved.'] if rel.name=='field' else ['Floating equipment/helmet/eyes/optics/material and full NPC locomotion repairs incomplete.'] if rel.parts[0]=='cyborgs' else ['Not compiled or game-tested. Officers 9-12 braid not rebaked; general 13-16 high-to-low installed. Cuff/eyes/flex/physics/runtime contact still need game checks.'],'external_animation_models':re.findall(r'\$includemodel\s+"([^"]+)"',text)})
for p in sorted((SRC/'addon/materials').rglob('*')):
 if not p.is_file():continue
 rel=Path(str(p.relative_to(SRC/'addon/materials')).replace('groennerland/v20/','groennerland/v28_rc1/'));dst=O/'addon/materials'/rel;dst.parent.mkdir(parents=True,exist_ok=True)
 if p.suffix.lower()=='.vmt':dst.write_text(p.read_text().replace('groennerland/v20/','groennerland/v28_rc1/'))
 elif p.suffix.lower()=='.vtf':link(p,dst)
 else:raise RuntimeError('Unexpected runtime file '+str(p))
(O/'index.json').write_text(json.dumps({'stage':'LOCAL_SOURCE_TEST_NOT_FINAL_RELEASE','version':'v28_rc1','compiled_here':False,'game_accepted':False,'variants':records},ensure_ascii=False,indent=2))
with (O/'paths.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['variant','qc','modelname','cdmaterials','recommended_test'])
 for r in records:w.writerow([r[k] for k in ['variant','qc','modelname','cdmaterials','recommended_test']])
for name in ['check_compiled_set.py']:shutil.copy2(R/'scripts'/name,O/name)
for v in ['v21','v22','v23']:
 for p in (R/'reports'/v).glob('*.json'):
  if p.name in ['staging_validation.json','general_export_tests.json','installed_general_import_tests.json','general_integration.json','field_lowerbody_integration.json','field_independent_import.json','field_motion_support_repaired.json','field_motion_support_audit.json','carrier_export_tests.json','lowerbody_tests.json','lace_binding.json']:
   dst=O/'qa'/v/p.name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
shutil.copy2(R/'reports/v23/REPAIR_STATUS.md',O/'KNOWN_ISSUES.md')
assert len(records)==15 and sum(r['recommended_test'] for r in records)==10
print('V28_SOURCE_TEST_TREE_PREPARED',len(records),'recommended',sum(r['recommended_test'] for r in records),flush=True)
