"""User-authorized extra 4mm up, keep accepted inward distance exactly.
Isolated last-fit overlay only; immutable accepted V35 sources remain untouched.
"""
from pathlib import Path
import sys,json,copy,hashlib
import numpy as np
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,write_smd
B=Path('/var/tmp/gr36/final/v35');Q=Path('/var/tmp/gr40');W=Q/'holster_overlay';W.mkdir(parents=True,exist_ok=True);previous=Path('/var/tmp/gr39/trial_overlay');shift=np.array([.4,0,.45+4/25.4]);rows=[]
for src in sorted((B/'modelsrc/h').glob('*/*/svc/holster.smd')):
 rel=src.relative_to(B);orig=read_smd(src);d=copy.deepcopy(orig);oldtrial=read_smd(previous/rel)
 for (m,vs),(om,ovs),(pm,pvs) in zip(d['triangles'],orig['triangles'],oldtrial['triangles']):
  assert m==om==pm
  for v,ov,pv in zip(vs,ovs,pvs):
   p=np.array(list(map(float,ov[1:4])))+shift;v[1:4]=[f'{x:.9f}' for x in p];assert v[0]==ov[0] and v[4:]==ov[4:];assert abs(float(v[1])-float(pv[1]))<1e-8 and abs(float(v[2])-float(pv[2]))<1e-8;assert abs((float(v[3])-float(pv[3]))*25.4-4)<1e-6
 dest=W/rel;dest.parent.mkdir(parents=True,exist_ok=True);write_smd(dest,d);rows.append({'file':str(rel),'translation_SU_vs_final_fittings2':shift.tolist(),'translation_mm_vs_final_fittings2':(shift*25.4).tolist(),'additional_up_mm_vs_previous_preview':4,'accepted_inward_position_exact':True,'normals_uv_weights_shape_and_bind_exact':True,'original_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'new_sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
assert len(rows)==12
(Q/'HOLSTER_4MM_REPORT.json').write_text(json.dumps({'status':'USER_REQUESTED_SMALL_EXTRA_LIFT','selection_reason':'4mm is inside the requested 2–5mm range; horizontal distance unchanged','files':rows,'full_archive_replaced':False,'compiler_executed':False,'game_executed':False},indent=2)+'\n');print('HOLSTER_EXTRA_4MM_BUILT',len(rows),flush=True)
# Reuse independent dense ray tester, not the transform builder, for both coats.
audit=Path('/home/user/scripts/audit_cloth_holster_trials.py').read_text();audit=audit.split("\nfor row in report['fabric']['files']:")[0];audit=audit.replace("Q=Path('/var/tmp/gr39');W=Q/'trial_overlay';report=json.loads((Q/'CLOTH_HOLSTER_TRIAL_REPORT.json').read_text())","Q=Path('/var/tmp/gr40');W=Q/'holster_overlay';report={'holsters':json.loads((Q/'HOLSTER_4MM_REPORT.json').read_text())['files']}")
audit=audit.replace('np.array([.4,0,.45])','np.array([.4,0,.45+4/25.4])');namespace={};exec(compile(audit,'independent_dense_holster_audit','exec'),namespace)
qa={'status':'PASS_EXTRA_4MM_SERIALIZED_SOURCE_AND_DIRECTED_SUPPORT_CHECKS','cases':namespace['rows'],'source_sets':12,'coat_modes':2,'minimum_after_support_gap_SU':min(x['after']['min_horizontal_support_gap_SU'] for x in namespace['rows']),'accepted_horizontal_position_preserved':True,'dense_support_is_not_full_collision_or_game_test':True,'extra_up_mm':4,'compiler_executed':False,'game_executed':False};(Q/'HOLSTER_4MM_QA.json').write_text(json.dumps(qa,indent=2)+'\n');print('HOLSTER_EXTRA_4MM_QA_PASS',len(namespace['rows']),flush=True)
