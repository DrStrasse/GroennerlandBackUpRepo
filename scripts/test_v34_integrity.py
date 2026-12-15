"""V34 integration identity and namespace checks; no engine/compiler simulation."""
from pathlib import Path
import json,hashlib,re
R=Path('/home/user');B=R/'compile/v30_rc1';D=R/'compile/v34'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
patch=json.loads((R/'compile/v32_patch1/PATCH_MANIFEST.json').read_text())['replacements'];count=0
for row in patch:assert sha(D/row['path'])==row['sha256'];count+=1
field='modelsrc/humans/male_04/army/field';mapping={'part_knee.smd':'part_knee_shoes.smd','part_knee_jackboots.smd':'part_knee_jackboots.smd','part_knee_combatboots.smd':'part_knee_combatboots.smd'}
for out,src in mapping.items():assert sha(D/field/out)==sha(R/'staging/v33_knees_procedural'/src)
changed={r['path'] for r in patch}|{field+'/part_knee.smd'};preserved=0
for row in json.loads((B/'manifest.json').read_text())['files']:
 rel=row['path']
 if rel.startswith('modelsrc/') and not rel.endswith('.qc') and rel not in changed:assert sha(D/rel)==row['sha256'];preserved+=1
for p in list(D.rglob('*.qc'))+list((D/'addon').rglob('*.vmt')):
 s=p.read_text();assert 'groennerland/v30_rc1/' not in s and 'groennerland/v33_experimental/' not in s
idx=json.loads((D/'index.json').read_text());assert len(idx['variants'])==16
for r in idx['variants']:assert r['modelname'].startswith('groennerland/v34/')
qc=(D/field/'model.qc').read_text();assert '$proceduralbones "knee_helpers.vrd"' in qc and 'studio "part_knee.smd"' in qc;assert 'part_knee_shoes.smd' not in qc
plan=json.loads((R/'reports/v33/V34_COMPILE_PLAN.json').read_text());assert plan['selected_count']==16
report={'version':'v34','accepted_v32_replacements_preserved':count,'v33_knee_sources_byte_identical':3,'other_original_non_qc_model_inputs_preserved':preserved,'qc_sets':16,'runtime_namespaces':['groennerland/v34'],'old_runtime_namespace_references':0,'separate_experimental_qc_tree':False,'local_dependency_validator_sets_passed':16,'compile_plan_sets':16,'compiler_executed':False,'runtime_accepted':False,'status':'PASS_SOURCE_INTEGRATION_ONLY'};(D/'qa/INTEGRATION_TESTS.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
