"""Finalize and independently check a complete ordinary source ZIP. One shot.
No compiler/game claims. Never mutates baseline/historical deliveries.
"""
from pathlib import Path
import hashlib,json,zipfile,sys,subprocess,collections,shutil,os
from PIL import Image,ImageDraw,ImageFont
R=Path('/home/user');B=Path('/var/tmp/gr36/base/v35');O=Path('/var/tmp/gr36/overlay');D=Path('/var/tmp/gr36/final/v35');Q=Path('/var/tmp/gr36/reports');OUT=Path('/var/tmp/gr36/sources_v35.zip')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,data):
 if p.exists():p.unlink()
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def replace(src,dst):
 if dst.exists():dst.unlink()
 shutil.copyfile(src,dst)
if __name__=='__main__':
 assert not OUT.exists(),'One-shot ZIP already exists: inspect receipt instead of repeating'
 scope=json.loads((Q/'scope_audit.json').read_text());poses=json.loads((Q/'pose_tests.json').read_text());val=json.loads((Q/'delivered_validation.json').read_text());assert scope['status'].startswith('PASS') and len(val['sets'])==16 and not val['errors'];assert len(poses['mesh_tests'])==47
 assert all(x['finite'] and not x['faces_below_1pct_rest_area'] for m in poses['mesh_tests'] for x in m['samples'])
 # Verify every original member against immutable archived bytes, not stale hashes.
 baseline_zip=Path('/var/tmp/gr36/three_fixes_base.zip');assert sha(baseline_zip)=='fd0cdd6e030783ea3c6cb59204b4e5b5d78d6948bd71d8e4c87aadca5a49e0ca'
 with zipfile.ZipFile(baseline_zip) as z:
  for name in z.namelist():
   if name.endswith('/'):continue
   rel=Path(name).relative_to('v35');assert (D/rel).is_file();assert sha(B/rel)==hashlib.sha256(z.read(name)).hexdigest(),('Baseline mutated',str(rel))
 for p in O.rglob('*'):
  if p.is_file() and p.name!='index.json':assert sha(p)==sha(D/p.relative_to(O))
 # All original inputs outside explicit overlay stay exact, no omissions.
 for p in B.rglob('*'):
  if p.is_file() and p.parts[-1] not in ['README.md','KNOWN_ISSUES.md','manifest.json','index.json'] and not (O/p.relative_to(B)).exists():assert sha(p)==sha(D/p.relative_to(B))
 replace(Path('/var/tmp/gr36/delivered_validation.log'),D/'SOURCE_VALIDATION.log');replace(Q/'delivered_validation.json',D/'SOURCE_VALIDATION.json')
 # Actual-source neutral-preview summary, no image generation or engine claim.
 tiles=[('cyborg_side_before','Chest: before'),('cyborg_side_after','Chest: seated'),('field_plain','Field skin 0: plain'),('field_wood','Field skin 1: woodland'),('rank_09','Upper epaulettes: +3 mm'),('officer_holster','Separate holster bodygroup'),('cyborg_crouch','Diagnostic: crouch'),('cyborg_twist','Diagnostic: torso twist')]
 thumb=340;header=58;rowh=thumb+32;canvas=Image.new('RGB',(thumb*4,header+rowh*2+35),(30,35,40));draw=ImageDraw.Draw(canvas);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17);bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
 draw.text((16,14),'V35 | Final source fitting checks',fill='white',font=bold)
 for j,(name,label) in enumerate(tiles):
  im=Image.open('/var/tmp/gr36/previews/'+name+'.jpg').convert('RGB');im=im.resize((thumb,thumb),Image.Resampling.LANCZOS);x=(j%4)*thumb;y=header+(j//4)*rowh;canvas.paste(im,(x,y));draw.text((x+9,y+thumb+5),label,fill='white',font=font)
 draw.text((12,header+rowh*2+7),'Actual serialized meshes / authored FK-LBS poses / neutral Blender render. NOT StudioMDL or game execution.',fill=(195,204,213),font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15));canvas.save(D/'FINAL_PREVIEW.jpg',quality=88)
 files0=[p for p in D.rglob('*') if p.is_file()];oldfiles={p.relative_to(B).as_posix():sha(p) for p in B.rglob('*') if p.is_file()};changes=[p.relative_to(D).as_posix() for p in files0 if p.relative_to(D).as_posix() in oldfiles and sha(p)!=oldfiles[p.relative_to(D).as_posix()]];added=[p.relative_to(D).as_posix() for p in files0 if p.relative_to(D).as_posix() not in oldfiles]
 assert len([x for x in changes if x.endswith('.smd')])==199;assert len([x for x in added if x.endswith('.smd')])==12;assert len([x for x in changes if x.endswith('.qc')])==15
 qa={'version':'v35','revision':'final_fittings2','status':'PASS_COMPLETE_SOURCE_ARCHIVE_AND_DIAGNOSTIC_POSES_NOT_NATIVE_ACCEPTANCE','source_qc_sets':16,'changed_existing_smd_vs_checked_three_repair_base':199,'added_holster_smd':12,'changed_qc':15,'base_archive_sha256':sha(baseline_zip),'all_1350_baseline_members_retained_and_verified':True,'scope_audit':scope,'pose_meshes':47,'diagnostic_pose_samples_per_mesh':46,'mesh_pose_combinations':2162,'pose_minimum_nondegenerate_face_area_ratio':min(s['minimum_area_ratio_nondegenerate_faces'] for m in poses['mesh_tests'] for s in m['samples']),'faces_below_one_percent_rest_area':0,'existing_game_clips_used':False,'existing_ragdoll_frames_static':True,'all_16_sets_dependency_validation_passed':True,'source_skeletons_nodes_parents_bind_preserved':True,'old_boot_laces_field_belts_lower_power_vrd_preserved':True,'old_vtf_vmt_vta_physics_animations_preserved':True,'bodygroup_state_indices_preserved':True,'service_skin_indices_preserved':True,'field_skin_order':['plain','cyborg woodland'],'holster_states':['off','on'],'upper_epaulette_raise_mm':3,'all_original_source_paths_retained':True,'short_name_additions_mapping':'ADDITIONS.csv','changed_paths_vs_three_repair_base':sorted(changes),'added_paths_vs_three_repair_base':sorted(set(added+['FINAL_QA.json'])),'compiler_executed':False,'runtime_accepted':False,'full_volume_collision_acceptance':False}
 write(D/'FINAL_QA.json',qa)
 entries=[]
 for p in sorted(D.rglob('*')):
  if p.is_file() and p.name!='manifest.json':entries.append({'path':p.relative_to(D).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
 write(D/'manifest.json',{'version':'v35','revision':'final_fittings2','qc_sets':16,'compiler_executed_here':False,'runtime_accepted':False,'files':entries})
 # Delivered standalone validator, including full manifest hashes.
 proc=subprocess.run([sys.executable,str(D/'validate_inputs.py'),'--hashes','--report',str(Q/'final_delivered_validation.json')],capture_output=True,text=True);(Q/'final_delivered_validator.log').write_text(proc.stdout+proc.stderr);assert proc.returncode==0,proc.stdout[-5000:]+proc.stderr[-1000:];print('DELIVERED_16_SET_AND_MANIFEST_PASS',flush=True)
 with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
  for p in sorted(D.rglob('*')):
   if p.is_file():z.write(p,'v35/'+p.relative_to(D).as_posix())
 oid=sha(OUT);members=0
 with zipfile.ZipFile(OUT) as z:
  expected={'v35/'+x['path']:x for x in entries};assert len(z.namelist())==len(set(z.namelist()))==len(expected)+1
  for info in z.infolist():
   assert not info.filename.startswith('/') and '..' not in Path(info.filename).parts
   with z.open(info) as f:got=hashlib.file_digest(f,'sha256').hexdigest()
   if info.filename=='v35/manifest.json':assert got==sha(D/'manifest.json')
   else:e=expected[info.filename];assert got==e['sha256'] and info.file_size==e['bytes']
   members+=1
 receipt={'version':'v35','revision':'final_fittings2','archive':'sources_v35.zip','bytes':OUT.stat().st_size,'sha256':oid,'archive_members':members,'all_archive_members_hashed':True,'source_sets':16,'source_validation':'PASS','diagnostic_pose_meshes':47,'diagnostic_mesh_pose_combinations':2162,'requires_older_package':False,'compiler_executed':False,'runtime_accepted':False,'archive_temporary_path':str(OUT),'status':'PASS_READY_FOR_GITHUB_PUBLICATION'};write(Q/'package_verification.json',receipt)
 # Small persistent user-visible metadata. Large source tree/archive remain on root disk.
 C=R/'compile/v35'
 for name in ['README.md','KNOWN_ISSUES.md','FINAL_CHANGES.md','index.json','manifest.json','ADDITIONS.csv','FINAL_QA.json','SCOPE_AUDIT.json','CYBORG_REFINEMENT.json','HUMAN_REFINEMENT.json','POSE_TESTS.json','SOURCE_VALIDATION.log','SOURCE_VALIDATION.json','FINAL_PREVIEW.jpg']:replace(D/name,C/name)
 replace(Q/'package_verification.json',C/'FINAL_PACKAGE_VERIFICATION.json');replace(Q/'final_delivered_validator.log',C/'FINAL_DELIVERED_VALIDATOR.log');(C/'SHA256SUMS.txt').write_text(oid+'  sources_v35.zip\n')
 print('FINAL_COMPLETE_ARCHIVE_VERIFIED',json.dumps(receipt),flush=True)
