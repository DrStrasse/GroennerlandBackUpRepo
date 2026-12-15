"""Expand real male07/male09 to the existing 9 garment roles each.
Common garment skeleton is deliberate; real identity-specific heads, VTA, eyes,
and bare hands retained. Field bind differs and is explicitly transformed.
Creates NEW self-contained compilation tree; never edits immutable older inputs.
No claim of visual fit, engine, or full NPC acceptance.
"""
from pathlib import Path
import os,re,json,sys,hashlib,shutil
import numpy as np
from scipy.spatial import cKDTree
from smdkit_v16 import read_smd,write_smd,matrices,convert_mesh,transform_vta,block
R=Path('/home/user');S=R/'staging/v20';O=R/'compile/v29_rc1';Q=R/'reports/v29';Q.mkdir(parents=True,exist_ok=True)
assert not O.exists(),'Versioned output already exists; do not overwrite'
O.mkdir(parents=True)
def link(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True);os.link(src,dst)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def namespace(t):return t.replace('groennerland/v20/','groennerland/v29_rc1/').replace('groennerland/v28_rc1/','groennerland/v29_rc1/')
# Existing 15 source sets, with newly written namespace-isolated QCs.
records=[];oldindex=json.loads((R/'compile/v28_rc1/index.json').read_text())
for row in oldindex['variants']:
 row=dict(row);rel=Path(row['folder']).relative_to('modelsrc');D=O/'modelsrc'/rel;D.mkdir(parents=True)
 old=S/'modelsrc'/rel;qc=namespace((old/'model.qc').read_text());(D/'model.qc').write_text(qc)
 refs=set(re.findall(r'"([^"\n]+\.(?:smd|vta|qci))"',qc,re.I))
 for name in refs:link(old/name,D/name)
 row.update(modelname=namespace(row['modelname']),cdmaterials=namespace(row['cdmaterials']),local_files=['model.qc']+sorted(refs));row['cdmaterials_search_paths']=[row['cdmaterials']];records.append(row)
# Full material library of actual dependency sets, no guessed/renamed face textures.
for p in sorted((S/'addon/materials').rglob('*')):
 if not p.is_file():continue
 dst=O/'addon/materials'/namespace(str(p.relative_to(S/'addon/materials')));dst.parent.mkdir(parents=True,exist_ok=True)
 if p.suffix=='.vmt':dst.write_text(namespace(p.read_text()))
 else:link(p,dst)
provenance=[]
for ident in ['male_07','male_09']:
 I=S/'modelsrc/humans'/ident/'fg/parade';iqc=(I/'model.qc').read_text();ih=read_smd(I/'head.smd');im=matrices(ih);headblock=block(iqc,iqc.index('$model "head"'));headmat=f'models/groennerland/v29_rc1/humans/{ident}/fg/parade/'
 for donor in sorted((S/'modelsrc/humans/male_04').glob('*/*/model.qc')):
  dept,role=donor.parent.parts[-2:]
  if (dept,role)==('fg','parade'):continue
  rel=Path('humans')/ident/dept/role;D=O/'modelsrc'/rel;D.mkdir(parents=True)
  body=read_smd(donor.parent/'body.smd');bm=matrices(body);assert ih['nodes']==body['nodes']
  binderror=max(float(np.abs(im[i]-bm[i]).max()) for i in im);hb=headblock;vta_report=None
  if binderror<1e-10:
   link(I/'head.smd',D/'head.smd');link(I/'face.vta',D/'face.vta');link(I/'part_hands_bare.smd',D/'part_hands_bare.smd');assert role!='field'
  else:
   assert role=='field'
   h,refs,trans=convert_mesh(ih,body);write_smd(D/'head.smd',h)
   vta_report=transform_vta(I/'face.vta',D/'face.vta',h,refs,trans);neutral=vta_report.pop('neutral');xyz=np.array([list(map(float,v[1:4])) for _,vs in h['triangles'] for v in vs]);vta_report['head_neutral_max_error']=float(cKDTree(xyz).query(neutral)[0].max());assert vta_report['head_neutral_max_error']<1e-6
   bare,_,_=convert_mesh(read_smd(I/'part_hands_bare.smd'),body);write_smd(D/'part_hands_bare.smd',bare)
   hi=next(i for i,(n,_) in ih['nodes'].items() if n=='ValveBiped.Bip01_Head1');M=bm[hi]@np.linalg.inv(im[hi])
   def eye(m):
    p=(M@np.r_[list(map(float,m[2].split())),1])[:3];return m[1]+' '.join(f'{x:.9f}' for x in p)+' '
   hb=re.sub(r'(eyeball\s+"[^"]+"\s+"[^"]+"\s+)([-+\d.eE]+\s+[-+\d.eE]+\s+[-+\d.eE]+)\s+',eye,hb)
  qc=donor.read_text();oldhead=block(qc,qc.index('$model "head"'));qc=qc.replace(oldhead,hb,1);qc=namespace(qc)
  modelname=f'groennerland/v29_rc1/{rel.as_posix()}.mdl';qc=re.sub(r'\$modelname\s+"[^"]+"',f'$modelname "{modelname}"',qc,count=1)
  garmentmat=f'models/groennerland/v29_rc1/humans/male_04/{dept}/{role}/'
  qc=re.sub(r'\$cdmaterials\s+"[^"]+"',f'$cdmaterials "{garmentmat}"\n$cdmaterials "{headmat}"',qc,count=1)
  # Material names retain honest source provenance; the two local search roots
  # are bundled in this same archive, with no dependency on V28 installation.
  qc='// V29 IDENTITY EXPANSION: authentic '+ident+' head/flex/eyes; garment fit and runtime UNACCEPTED.\n'+qc
  (D/'model.qc').write_text(qc);refs=set(re.findall(r'"([^"\n]+\.(?:smd|vta|qci))"',qc,re.I))
  for name in refs:
   assert Path(name).name==name
   if not (D/name).exists():link(donor.parent/name,D/name)
  field=role=='field';key='_'.join(rel.parts);records.append({'variant':key,'qc':str((D/'model.qc').relative_to(O)),'folder':str(D.relative_to(O)),'modelname':modelname,'cdmaterials':garmentmat,'cdmaterials_search_paths':[garmentmat,headmat],'local_inputs_complete':True,'local_files':['model.qc']+sorted(refs),'recommended_test':not field,'known_blocked':field,'role':'human_external_animation_includes_runtime_unverified','known_issues':['Authentic head and shared garment rig assembled, NOT final identity-specific collar/cap/helmet/hands contact acceptance.','Inherited footwear/knee/insignia/garment/field defects remain; see KNOWN_ISSUES.md.'],'external_animation_models':re.findall(r'\$includemodel\s+"([^"]+)"',qc),'identity_source':str(I.relative_to(R)),'garment_source':str(donor.parent.relative_to(R))})
  provenance.append({'variant':key,'real_identity':ident,'head_source':str((I/'head.smd').relative_to(R)),'source_head_sha256':sha(I/'head.smd'),'installed_head_sha256':sha(D/'head.smd'),'source_face_sha256':sha(I/'face.vta'),'installed_face_sha256':sha(D/'face.vta'),'field_bind_conversion':binderror>=1e-10,'original_bind_matrix_max_difference':binderror,'vta':vta_report,'barehands_source':str((I/'part_hands_bare.smd').relative_to(R)),'garments_unchanged':all(sha(D/name)==sha(donor.parent/name) for name in refs-{'head.smd','face.vta','part_hands_bare.smd'}),'visual_fit_accepted':False,'compiled':False});assert provenance[-1]['garments_unchanged']
  print('V29_REAL_IDENTITY_ASSEMBLED',key,'FIELD_REBIND' if field else 'EXACT_COMMON_BIND',flush=True)
assert len(records)==31 and len(provenance)==16
for ident in ['male_04','male_07','male_09']:assert len([r for r in records if r['variant'].startswith('humans_'+ident+'_')])==9
(O/'index.json').write_text(json.dumps({'version':'v29_rc1','stage':'IDENTITY_EXPANSION_SOURCE_TEST_NOT_FINAL_RELEASE','compiled_here':False,'game_accepted':False,'variants':records},ensure_ascii=False,indent=2))
(Q/'identity_expansion.json').write_text(json.dumps({'new_sets':16,'human_sets':27,'total_sets':31,'results':provenance,'all_garments_exact':all(x['garments_unchanged'] for x in provenance),'visual_fit_accepted':False,'compiled':False},ensure_ascii=False,indent=2))
import csv
with (O/'paths.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['variant','qc','modelname','cdmaterials','recommended_test'])
 for r in records:w.writerow([r[k] for k in ['variant','qc','modelname','cdmaterials','recommended_test']])
print('V29_EXPANSION_COMPLETE',len(records),flush=True)
