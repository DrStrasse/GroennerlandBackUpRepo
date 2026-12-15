"""Install ONLY this test version's material namespace. No other versions touched.
Direct game/materials placement is deliberate: matching studiomdl may not mount
GMod addon folders the same way the running game does.
"""
from pathlib import Path
import argparse,shutil,hashlib,os
p=argparse.ArgumentParser();p.add_argument('--game',type=Path,required=True);p.add_argument('--verify-only',action='store_true');a=p.parse_args();root=Path(__file__).resolve().parent
if not (a.game/'gameinfo.txt').is_file():p.error('Game folder must contain gameinfo.txt')
source=root/'addon/materials/models/groennerland/v30_rc1';dest=a.game/'materials/models/groennerland/v30_rc1';bad=[];copied=0;count=0
for src in sorted(source.rglob('*')):
 if not src.is_file():continue
 count+=1;dst=dest/src.relative_to(source);same=dst.is_file() and dst.stat().st_size==src.stat().st_size and hashlib.sha256(dst.read_bytes()).digest()==hashlib.sha256(src.read_bytes()).digest()
 if same:continue
 if a.verify_only:bad.append(str(dst));continue
 dst.parent.mkdir(parents=True,exist_ok=True);tmp=dst.with_name(dst.name+'.groennerland-tmp');shutil.copyfile(src,tmp);os.replace(tmp,dst);copied+=1
print('Version-specific material files:',count,'copied:',copied,'missing/different:',len(bad));print('Only destination used:',dest)
if bad:print('\n'.join(bad[:20]));raise SystemExit(1)
