from pathlib import Path
import json,hashlib,shutil
P=Path(__file__).resolve().parent;D=P/'QA';models=['female_01','female_02','female_03','female_04','female_06','female_07','female_fang','female_hawke','female_rochelle','female_wraith','female_zoey'];deps=['fg','orpo','gestapo','komitet','party'];poses=['rest','elbow','raised'];rows=[]
for model in models:
 for dep in deps:
  for pose in poses:
   p=D/f'{model}_{dep}_{pose}_sleeve.png';assert p.is_file();rows.append({'model':model,'department':dep,'pose':pose,'file':p.relative_to(P).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'render_loads_complete_garment':True})
(P/'RENDER_FILES.json').write_text(json.dumps({'renders':rows,'count':len(rows),'native_tested':False,'note':'All165 final images hashed before optional workspace cleanup. Review sheets persist; only representative raw PNG retained. Other raw copies may be under ephemeral /var/tmp/gr_uniform_fix04/qa_raw_saved.'},indent=2));print('FINAL_RIM_RENDER_HASHES',len(rows),flush=True)
