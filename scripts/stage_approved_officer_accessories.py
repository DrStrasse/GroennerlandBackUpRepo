"""Integrate approved glasses and removable organization bands in isolated tree.
No final/archive release and no unapproved cloth/holster trial applied here.
"""
from pathlib import Path
import sys,shutil,json,hashlib,re
R=Path('/home/user');B=Path('/var/tmp/gr36/final/v35');G=Path('/var/tmp/gr38/approved_glasses_overlay');Q=Path('/var/tmp/gr39');W=Q/'approved_accessory_overlay';sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,write_smd,weights
from qc_order_v35 import units,bodypart_order
approval=json.loads((R/'backup/OFFICER_FIT2_APPROVAL.json').read_text());assert approval['user_statement']=='Всё хорошо. Утверждаю.';W.mkdir(parents=True,exist_ok=True)
for p in G.rglob('*'):
 if p.is_file():dest=W/p.relative_to(G);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
materials=Path('/var/tmp/gr38/band_overlay/addon/materials/models/gr/v35/accessories');destmat=W/'addon/materials/models/gr/v35/accessories';destmat.mkdir(parents=True,exist_ok=True)
for p in materials.glob('officer_band_*'):shutil.copyfile(p,destmat/p.name)
rows=[]
for who in ['m04','m07','m09']:
 source=read_smd(B/('modelsrc/h/'+who+'/fg/svc/body_of.smd'));band=[(m,vs) for m,vs in source['triangles'] if m==who+'_fg_s_tex05'];assert len(band)==1152
 for dept,styles in [('orpo',['orpo']),('sec',['komitet','gestapo'])]:
  folder=Path('modelsrc/h')/who/dept/'svc';header=read_smd(B/folder/'body_of.smd');assert header['nodes']==source['nodes'] and header['frames']==source['frames'];target=W/folder
  for style in styles:
   mat='officer_band_'+style;data={**source,'triangles':[(mat,vs) for m,vs in band]};write_smd(target/('armband_'+style+'.smd'),data)
  qc=target/'model.qc';text=qc.read_text();oldunits=units(text);assert '$bodygroup "armband"' not in text;block='$bodygroup "armband"\n{\n\nblank\n'+''.join('studio "armband_'+x+'.smd"\n' for x in styles)+'\n}\n\n';assert text.count('$texturegroup')==1;text=text.replace('$texturegroup',block+'$texturegroup');newunits=units(text);assert [(c,t) for c,t in newunits if not(c=='bodygroup' and '"armband"' in t.splitlines()[0])]==oldunits;qc.write_text(text);rows.append({'QC':str(qc.relative_to(W)),'arm':'right','states':['off']+styles,'triangles_per_band':1152,'geometry_normals_uv_weights_exact_FG':True,'skeleton_bind_header_exact':True})
sets=[]
for qc in sorted((W/'modelsrc/h').rglob('model.qc')):
 rel=qc.relative_to(W);old=units((B/rel).read_text());new=units(qc.read_text());clean=[(c,t) for c,t in new if not(c=='bodygroup' and any('"'+n+'"' in t.splitlines()[0] for n in ['glasses','armband'])) and not(c=='cdmaterials' and 'models/gr/v35/accessories/' in t)];assert clean==old;oldorder=bodypart_order(old);assert bodypart_order(new)[:len(oldorder)]==oldorder
 for cmd,txt in new:
  for name in re.findall(r'\bstudio\s+"([^"]+)"',txt):assert (qc.parent/name).is_file() or (B/rel.parent/name).is_file()
 sets.append({'QC':str(rel),'old_directive_units_exact':True,'old_bodypart_indices_preserved':True,'old_skin_families_exact':True})
assert len(sets)==15 and len(rows)==6
report={'status':'APPROVED_ACCESSORIES_INTEGRATED_IN_ISOLATED_WORKING_TREE','user_approval_reference':'backup/OFFICER_FIT2_APPROVAL.json','approved_preview_commit':approval['approved_preview_commit'],'human_source_sets':15,'new_glasses_smd':45,'new_armband_smd':9,'armband_source_sets':6,'glasses_states':['off','oval','round','dark'],'armband_QC':rows,'source_sets':sets,'original_FG_not_changed':True,'cyborg_tree_not_present_or_modified':True,'old_skin_bodypart_directives_preserved':True,'no_unapproved_cloth_holster_trials_applied':True,'not_a_distributable_patch':True,'accepted_full_archive_not_replaced':True,'native_compile_executed':False,'game_executed':False};(Q/'APPROVED_ACCESSORY_INTEGRATION.json').write_text(json.dumps(report,indent=2)+'\n');print('APPROVED_ACCESSORY_STAGE_OK',len(sets),len(rows),flush=True)
