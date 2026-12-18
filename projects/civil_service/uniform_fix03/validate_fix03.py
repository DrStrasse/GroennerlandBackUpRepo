from pathlib import Path
import json,hashlib,sys,re
P=Path(__file__).resolve().parent;B=Path('/var/tmp/gr_uniform_fix02/kit');K=Path('/var/tmp/gr_uniform_fix03/kit');sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd
D=K/'addon/materials/models/gr/uniform_fix03/female_bands'
# Remove unused common projection-test materials; only assigned model-specific bakes ship.
for dep in ['fg','orpo','gestapo','komitet','party']:
 for ext in ['.vmt','.vtf']:
  p=D/(dep+'_female_upright'+ext)
  if p.exists():p.unlink()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
expected=set();meshrows=[]
for r in json.loads((P/'FEMALE_PRINT_BAKE.json').read_text())['reports']:
 ident=r['model'];dep=r['department'];name='band2.smd' if dep=='party' else 'armband.smd';rel='modelsrc/'+ident+'/'+dep+'/'+name;src=read_smd(B/rel);out=read_smd(K/rel);assert src['nodes']==out['nodes'] and src['frames']==out['frames'];assert len(src['triangles'])==len(out['triangles']);changes=0
 for (m,tr),(nm,ntr) in zip(src['triangles'],out['triangles']):
  assert (tr==ntr if dep!='party' else all(v[:7]==nv[:7] and v[9:]==nv[9:] for v,nv in zip(tr,ntr))),('UNREQUESTED_GEOMETRY_NORMAL_OR_WEIGHT_EDIT',rel)
  if dep=='party' and m=='u_2eaaf00a6d94f24c':assert nm==m
  else:assert nm==r['material'];changes+=1
 folder=(K/rel).parent;qc=next(folder.glob('*.qc'));qrel=qc.relative_to(K).as_posix();s=(B/qrel).read_text();t=qc.read_text();addition='\n$cdmaterials "models/gr/uniform_fix03/female_bands/"\n';assert t==s+addition,('UNRELATED_QC_EDIT',qrel)
 expected|={rel,qrel}
 for ext in ['.vmt','.vtf']:
  p=D/(r['material']+ext);assert p.exists();expected.add(p.relative_to(K).as_posix())
 meshrows.append({'model':ident,'department':dep,'all_original_non_UV_vertex_tokens_exact':True,'original_UV_exact':dep!='party','triangles_with_material_replacement':changes})
assert len(meshrows)==55
changed=[];added=[];same=0
for p in sorted(K.rglob('*')):
 if not p.is_file() or '__pycache__' in p.parts:continue
 rel=p.relative_to(K).as_posix();old=B/rel
 if old.exists() and (old.stat().st_ino==p.stat().st_ino or sha(old)==sha(p)):same+=1;continue
 assert rel in expected,('OUT_OF_SCOPE_FILE',rel)
 rec={'file':rel,'bytes':p.stat().st_size,'sha256':sha(p),'baseline_sha256':sha(old) if old.exists() else None};(changed if old.exists() else added).append(rec)
assert len(changed)==110 and len(added)==110,(len(changed),len(added));assert not any(not (K/p.relative_to(B)).exists() for p in B.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
report={'status':'FEMALE_PRINT_SCOPE_PASS_NOT_VISUAL_OR_NATIVE_ACCEPTANCE','baseline_commit':'14cb0eab387b2994a190b414d5dbed12e533a8c9','changed_files':changed,'added_files':added,'unchanged_files':same,'mesh_checks':meshrows,'male_sources_and_all_original_materials_unchanged':True,'all55_original_geometry_normals_weights_preserved_exactly':True,'government44_original_UV_exact':True,'party11_dedicated_female_UV_to_remove_legacy_atlas_overlap':True,'only_female_band_print_material_bindings_PARTY_print_UV_and_QC_material_search_path_changed':True,'native_tested':False};(P/'VALIDATION.json').write_text(json.dumps(report,indent=2));print('FIX03_SCOPE_PASS',len(changed),len(added),same,flush=True)
