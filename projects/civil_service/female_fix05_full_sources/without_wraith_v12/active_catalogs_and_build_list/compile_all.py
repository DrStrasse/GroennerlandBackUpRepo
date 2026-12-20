"""Windows/Linux native StudioMDL driver. No bundled compiler, no Lua.
Default: list commands only. Add --run to actually invoke your own compiler.
"""
from pathlib import Path
import argparse,json,subprocess,sys,shutil
R=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--studiomdl',type=Path);p.add_argument('--game',type=Path);p.add_argument('--run',action='store_true');p.add_argument('--with-holsters',action='store_true');p.add_argument('--model',action='append',default=[]);p.add_argument('--department',action='append',default=[]);p.add_argument('--install-materials',action='store_true');p.add_argument('--overwrite-materials',action='store_true');a=p.parse_args()
models=json.loads((R/'MODELS.json').read_text());known={m['model'] for m in models};unknown=set(a.model)-known
if unknown:p.error('Unknown model IDs: '+', '.join(sorted(unknown)))
qcs=[(m['model']+'_'+m['department'],R/m['qc']) for m in models if (not a.model or m['model'] in a.model) and (not a.department or m['department'] in a.department)]
if a.with_holsters:qcs.extend((q.stem,q) for q in sorted((R/'accessories/holsters/modelsrc').glob('*/*.qc')))
if (a.run or a.install_materials) and (not a.game or not a.game.is_dir() or not (a.game/'gameinfo.txt').is_file()):p.error('--game must point to an existing Source game folder containing gameinfo.txt')
if a.run and (not a.studiomdl or not a.studiomdl.is_file()):p.error('--studiomdl must point to your existing native compiler executable')
if a.install_materials:
 for source in [R/'addon/materials']+([R/'accessories/holsters/materials'] if a.with_holsters else []):
  for src in source.rglob('*'):
   if not src.is_file():continue
   dst=a.game/'materials'/src.relative_to(source)
   if dst.exists() and dst.read_bytes()!=src.read_bytes() and not a.overwrite_materials:p.error('Refusing to overwrite different material: '+str(dst)+'; back it up and use --overwrite-materials explicitly if intended')
 # Check all conflicts before writing anything.
 for source in [R/'addon/materials']+([R/'accessories/holsters/materials'] if a.with_holsters else []):
  for src in source.rglob('*'):
   if src.is_file():dst=a.game/'materials'/src.relative_to(source);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
 print('Material files copied; native missing eye dependencies still apply. See KNOWN_LIMITATIONS.md.')
results=[]
for ident,qc in qcs:
 cmd=[str(a.studiomdl.resolve()) if a.studiomdl else 'studiomdl.exe','-nop4','-game',str(a.game.resolve()) if a.game else 'PATH_TO_GAME',str(qc.resolve())];print(subprocess.list2cmdline(cmd),flush=True)
 if a.run:
  logs=R/'compile_logs';logs.mkdir(exist_ok=True)
  with (logs/(ident+'.log')).open('w',encoding='utf-8') as log:ret=subprocess.run(cmd,cwd=qc.parent,stdout=log,stderr=subprocess.STDOUT).returncode
  results.append({'model':ident,'returncode':ret});print(ident,'compiler_exit',ret,flush=True)
if a.run:
 (R/'LOCAL_COMPILE_RESULTS.json').write_text(json.dumps({'compiler':str(a.studiomdl),'game':str(a.game),'results':results,'runtime_tested':False,'exit_codes_are_not_runtime_or_output_signature_acceptance':True},indent=2));sys.exit(1 if any(x['returncode'] for x in results) else 0)
print('Dry run only. No compiler executed. Add --run with your --studiomdl and --game paths.')
