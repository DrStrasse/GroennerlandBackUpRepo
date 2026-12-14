from pathlib import Path
import hashlib,json,subprocess
R=Path(__file__).resolve().parents[1];P=R/'tools/packages';rows=[]
for p in sorted(P.rglob('*')):
 if p.is_file():
  h=hashlib.sha256()
  with p.open('rb') as f:
   for b in iter(lambda:f.read(1048576),b''):h.update(b)
  rows.append({'path':str(p.relative_to(R)),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
for p in [R/'tools/Crowbar_0.74/app/Crowbar.exe',R/'tools/Crowbar_0.74/Crowbar_2023-02-16_0.74.7z']:
 rows.append({'path':str(p.relative_to(R)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(R/'toolchain/LOCK.json').write_text(json.dumps({'format':1,'platform':'Linux x86_64 Debian 13 baseline; CPython wheels 3.13; Windows EXEs require a separately validated runtime','files':rows,'total_bytes':sum(x['bytes'] for x in rows),'compiled_game_compiler_included':False},indent=2))
ps=[]
for p in sorted((P/'wine').glob('*.deb')):
 ps.append({'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'metadata':subprocess.check_output(['dpkg-deb','-f',str(p),'Package','Version','Architecture','Source'],text=True)})
(R/'toolchain/WINE_PACKAGES.json').write_text(json.dumps({'origin':'Debian trixie amd64 main via signed apt metadata','packages':ps,'not_full_os':True,'wine32_i386_included':False},indent=2))
print('TOOL_LOCK_WRITTEN',len(rows),sum(x['bytes'] for x in rows),len(ps),flush=True)
