"""Create additive, ASCII/lowercase Source layout. Never move or overwrite legacy originals."""
from pathlib import Path
import shutil,json,re,sys
R=Path(__file__).resolve().parents[1];rows=[]
(R/'release/ready').mkdir(parents=True,exist_ok=True)
ready=R/'release/ready/index.json'
if ready.exists() and json.loads(ready.read_text()).get('models'):raise SystemExit('Verified release index exists: refusing any diagnostic regeneration.')
if (R/'source/project.json').exists() and '--refresh-diagnostic' not in sys.argv:raise SystemExit('Structured project exists. Refusing overwrite; explicitly use --refresh-diagnostic only after reviewing working-file changes.')
for d in sorted((R/'design/v11/source').iterdir()):
 if not d.is_dir() or not (d/'static_verification.json').exists():continue
 family,role=d.name.split('_');rel=Path('humans/male_04')/family/role;dest=R/'source/modelsrc'/rel;mat=R/'source/materialsrc'/rel;runtime='models/groennerland/'+rel.as_posix();modelname='groennerland/'+rel.as_posix()+'.mdl';stage=R/'release/candidate_addon/materials'/runtime
 for p in [dest/'mesh',dest/'anim',mat,stage]:p.mkdir(parents=True,exist_ok=True)
 for p in d.glob('rank_*.smd'):shutil.copy2(p,dest/'mesh'/p.name)
 shutil.copy2(d/'body.smd',dest/'mesh/body.smd');shutil.copy2(d/'idle.smd',dest/'anim/idle.smd')
 qc=(d/'uniform_diagnostic.qc').read_text();qc=re.sub(r'\$modelname "[^"]+"',f'$modelname "{modelname}"',qc);qc=re.sub(r'\$cdmaterials "[^"]+"',f'$cdmaterials "{runtime}/"',qc)
 qc=qc.replace('"body.smd"','"mesh/body.smd"').replace('"idle.smd"','"anim/idle.smd"');qc=re.sub(r'"(rank_\d+\.smd)"',r'"mesh/\1"',qc)
 (dest/'uniform.qc').write_text('// V12 structured DIAGNOSTIC candidate; not a production release. See source/policy.json\n'+qc)
 for p in d.rglob('*.png'):shutil.copy2(p,mat/p.name)
 for p in d.rglob('*.vtf'):shutil.copy2(p,stage/p.name)
 for p in d.rglob('*.vmt'):
  text=p.read_text().replace('models/groennerland/v11/'+d.name,runtime);(stage/p.name).write_text(text)
 status={'source_export':str(d.relative_to(R)),'identity':'male_04 only, officer rig','compiled':False,'runtime_tested':False,'release_ready':False,'modelname':modelname,'material_root':runtime,'known_issues':['VTA/flex not integrated; 0 shape keys in V11 office/parade masters','Static baked eyes, no game tracking','Diagnostic braid reduction, not final normal bake/LOD','All-variant aggregate triangle budget requires review before adding armor','Original FG armband has 128 degenerate-UV triangles pending unwrap'] if family=='fg' else ['VTA/flex not integrated; 0 shape keys in V11 office/parade masters','Static baked eyes, no game tracking','Diagnostic braid reduction, not final normal bake/LOD','All-variant aggregate triangle budget requires review before adding armor']}
 (dest/'status.json').write_text(json.dumps(status,indent=2));rows.append({'variant':d.name,'qc':str((dest/'uniform.qc').relative_to(R)),'modelname':modelname,'materials':str(stage.relative_to(R)),'compiled':False,'ready':False})
(R/'source/project.json').write_text(json.dumps({'revision':'v12_handoff','engine':'Source 1 / Garrys Mod target, compiler branch still external','variants':rows,'do_not_assume_male_05_to_09_compatible':True},indent=2))
for name,text in {
 'source/README.md':'# Source inputs\n\n`modelsrc/`: QC, mesh SMD and animation inputs. `materialsrc/`: editable PNG inputs. Current structured candidates cover male_04 only. They are not production-ready. See `project.json`, `policy.json`, `../reports/` and the canonical `../GROENNERLAND_MEMORY.md`. Original V11 inputs remain unchanged.\n',
 'release/README.md':'# Build outputs\n\n- `candidate_addon/`: actual staged VMT/VTF for testing; no newly compiled model yet.\n- `ready/`: verified compiled artifacts only; currently empty except status documentation.\n\nNever copy legacy input MDLs here and label them new builds. Required runtime companions are `.mdl`, `.vvd`, `.dx90.vtx`; `.phy` for verified physics, optional `.ani`. `.vta` is facial animation SOURCE, not a texture or obligatory runtime file. There is no standard Source `.vte` or `.x90` file extension.\n',
 'release/candidate_addon/README.md':'# Candidate addon — NOT READY\n\nMaterials are real VMT/VTF files generated from the V11 diagnostic exports, with structured lowercase paths. No compiled model is present. Do not distribute as a finished addon. Compilation, high-to-low bake, flex, animation and physics acceptance are still blocked.\n',
 'release/ready/README.md':'# Ready builds\n\n**No new verified compiled models available yet.**\n\nThis folder is intentionally free of copied source MDLs, dummy binaries and misleading download links. Publication requires the compiler log, matching MDL/VVD/VTX checksums, materials, bodygroup tests, animation/face/physics acceptance and a build receipt. The current tool only verifies candidate binary companions; it does not certify visual/runtime quality.\n'}.items():(R/name).write_text(text)
(R/'release/ready/index.json').write_text(json.dumps({'status':'NO_VERIFIED_COMPILED_RELEASE','models':[],'reason':'Matching game studiomdl/compiler libraries and runtime acceptance still missing'},indent=2))
print('SOURCE_LAYOUT_CREATED',len(rows),flush=True)
