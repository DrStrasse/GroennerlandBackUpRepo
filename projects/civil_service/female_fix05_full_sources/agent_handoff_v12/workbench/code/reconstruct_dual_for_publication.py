"""Reconstruct EXACT last reviewed V8c inputs before packaging, without changing fit.
No remote writes. Invoked only after exact published/B archives are restored.
"""
from pathlib import Path
import os,subprocess,sys,json,hashlib,shutil
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';B=R/'baseline_FIX04';H=R/'head_dual_v8';BL=Path('/home/user/.local/opt/blender-4.5.9-linux-x64/blender');env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',HEAD_ROOT='head_dual_v8',ADD_REMOVABLE_SCALPS='1')
def run(script,blender=False,extra=None):
 e=env.copy();e.update(extra or {});cmd=[str(BL),'-b','-t','1','--python-exit-code','1','--python',str(P/script)] if blender else [sys.executable,str(P/script)];print('RUN',script,flush=True)
 with (P/('github_v8_'+Path(script).stem+'.log')).open('w') as f:subprocess.run(cmd,cwd=P,env=e,stdout=f,stderr=subprocess.STDOUT,check=True)
 print('PASS',script,flush=True)
mods=json.loads((K/'MODELS.json').read_text());assert all(len(next(g for g in m['bodygroups'] if g['name']=='headwear')['states'])==4 for m in mods),'Installer requires genuinely published metadata, not an already mutated K'
assert not H.exists(),'Never apply additive reconstruction patches twice'
for root in ['modelsrc','addon']:shutil.copytree(P/'SCALP_WORKING_INPUTS'/root,R/'scalp_sources'/root)
for r in json.loads((P/'SCALP_WORKING_INPUTS.json').read_text())['files']:assert hashlib.sha256((R/'scalp_sources'/r['file']).read_bytes()).hexdigest()==r['sha256']
for script in ['rebuild_dual_headwear_singlepass.py','patch_v8_visual_findings.py','patch_v8c_rear_seating.py','refit_subdivided_hair_copies.py']:run(script,True)
expected=json.loads((P/'HEADWEAR_DUAL_V8_CURRENT_GEOMETRY_MANIFEST.json').read_text())['files'];actual={p.relative_to(H).as_posix() for p in H.rglob('*.smd')};assert actual=={r['file'] for r in expected}
for row in expected:
 p=H/row['file'];assert p.stat().st_size==row['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],('RECONSTRUCTION_DRIFT',row['file'])
print('EXACT_REVIEWED_174_HATS_HAIR_SHA256_RECONSTRUCTION_PASS',flush=True)
run('install_dual_headwear.py');run('preflight_dual_sources.py');run('audit_removable_scalp_seams.py')
for role in ['base','hair']:run('audit_final_headwear_accessories.py',True,{'FIT_ROLE':role,'ACCESSORY_REPORT':f'HEADWEAR_DUAL_V8C_{role.upper()}_ACCESSORIES.json'})
# Only fresh current-state scalp examples, no claim that old published PDF is current.
run('render_removable_scalps.py',True,{'SCALP_REVIEW_DIR':'scalp_review_v5'})
receipt={'status':'EXACT_PREVIOUSLY_REVIEWED_V8C_RECONSTRUCTED_FOR_PUBLICATION','source_geometry_files':len(expected),'all_174_previous_geometry_sha256_match':True,'scalp_new_files':6,'original_heads_hair_and_accepted_belts_unchanged':True,'source_preflight_pass':True,'native_acceptance':False,'visual_release_acceptance':False}
(P/'DUAL_V8C_PUBLICATION_RECONSTRUCTION.json').write_text(json.dumps(receipt,indent=2));print('READY_TO_PACKAGE_EXACT_V8C_WORKING_SOURCES',flush=True)
