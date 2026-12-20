"""Validate the three standalone holster sources; optionally use the real GMod StudioMDL."""
from pathlib import Path
import json,hashlib,struct,re,math,collections,argparse,subprocess,shutil,time,datetime
R=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def parse(p):
 s=p.read_text();assert s.startswith('version 1\n');lines=s.split('triangles\n',1)[1].splitlines();rows=[]
 for i in range(0,len(lines)-1,4):
  vs=[]
  for l in lines[i+1:i+4]:
   a=l.split();assert len(a)==12 and a[0]=='0' and a[9:]==['1','0','1'],(p,a);v=tuple(float(x) for x in a[1:9]);assert all(math.isfinite(x) for x in v);assert .98<math.sqrt(sum(x*x for x in v[3:6]))<1.02;vs.append(v)
  rows.append((lines[i],vs))
 return rows

def validate(hashes=True):
 if hashes:
  for e in json.loads((R/'manifest.json').read_text())['files']:
   p=R/e['path'];assert p.is_file() and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'],e['path']
 models=json.loads((R/'models.json').read_text());assert len(models)==3;report=[]
 for row in models:
  qc=R/row['qc'];s=qc.read_text();assert '$modelname "'+row['model'][7:]+'"' in s
  ts=parse(qc.parent/'reference.smd');assert len(ts)==548
  for mat,vs in ts:assert (R/'materials/models/groennerland/accessories/holsters_v01'/(mat+'.vmt')).is_file()
  coll=parse(qc.parent/'collision.smd');faces=[];verts=[];idx={}
  for m,vs in coll:
   f=[]
   for v in vs:
    p=tuple(round(x,6) for x in v[:3])
    if p not in idx:idx[p]=len(verts);verts.append(p)
    f.append(idx[p])
   faces.append(f)
  edges=collections.Counter(tuple(sorted((f[j],f[(j+1)%3]))) for f in faces for j in range(3));assert set(edges.values())=={2},'Open collision shell';center=tuple(sum(v[i] for v in verts)/len(verts) for i in range(3));volume=0
  for f in faces:
   a,b,c=[sub(verts[i],center) for i in f];n=cross(sub(b,a),sub(c,a));length=math.sqrt(dot(n,n));assert length>1e-8;volume+=dot(a,cross(b,c))/6
   assert all(dot(n,sub(sub(v,center),a))/length<.0001 for v in verts),'Nonconvex collision'
  assert volume>0;report.append({'model':row['name'],'render_triangles':548,'collision_triangles':len(faces),'collision_closed_convex_positive_volume':True,'collision_volume_su3':volume})
 for p in (R/'materials').rglob('*.vtf'):
  b=p.read_bytes();assert b[:4]==b'VTF\0' and struct.unpack_from('<II',b,4)==(7,2);w,h=struct.unpack_from('<HH',b,16);n=b[56];assert n==int(math.log2(max(w,h)))+1 and struct.unpack_from('<I',b,52)[0]==0;expected=80+sum(max(1,w>>i)*max(1,h>>i)*4 for i in range(n));assert len(b)==expected;assert bool(struct.unpack_from('<I',b,20)[0]&128)==('normal' in p.stem)
 for p in (R/'materials').rglob('*.vmt'):
  for ref in re.findall(r'"\$(?:basetexture|bumpmap)"\s+"([^"]+)"',p.read_text(),re.I):assert (R/'materials'/(ref+'.vtf')).is_file(),ref
 return models,{'status':'PASS','models':report,'vtf':13,'vmt':12,'compiler_executed':False,'game_executed':False}

def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--dry-run',action='store_true');a.add_argument('--studiomdl',type=Path);a.add_argument('--game',type=Path);a.add_argument('--install-materials',action='store_true');x=a.parse_args();models,qa=validate();print(json.dumps(qa,indent=2))
 if x.dry_run:return
 if not x.studiomdl or not x.studiomdl.is_file():a.error('Supply --studiomdl path to the real GMod StudioMDL')
 if not x.game or not (x.game/'gameinfo.txt').is_file():a.error('Supply --game .../GarrysMod/garrysmod')
 stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S');logs=R/'compile_logs'/stamp;logs.mkdir(parents=True)
 for p in (R/'materials').rglob('*'):
  if not p.is_file():continue
  dst=x.game/'materials'/p.relative_to(R/'materials')
  if x.install_materials:dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
  if not dst.is_file() or sha(dst)!=sha(p):a.error('Missing/different material: '+str(dst)+'; use --install-materials')
 receipts=[]
 for row in models:
  base=x.game/Path(row['model']).with_suffix('');expected=[Path(str(base)+e) for e in ['.mdl','.vvd','.dx90.vtx','.phy']]
  for ext in ['.mdl','.vvd','.dx90.vtx','.phy','.dx80.vtx','.sw.vtx','.ani']:
   p=Path(str(base)+ext)
   if p.exists():dst=logs/'previous_outputs'/p.name;dst.parent.mkdir(exist_ok=True);shutil.move(str(p),str(dst))
  start=time.time();log=logs/(row['name']+'.log');qc=(R/row['qc']).resolve()
  with log.open('wb') as f:proc=subprocess.run([str(x.studiomdl.resolve()),'-nop4','-game',str(x.game.resolve()),str(qc)],cwd=qc.parent,stdout=f,stderr=subprocess.STDOUT)
  text=log.read_text(errors='replace');ok=proc.returncode==0 and not re.search(r'(?im)^\s*(ERROR|FATAL)\b|EXCEPTION_ACCESS_VIOLATION|Aborted Processing',text) and all(p.is_file() and p.stat().st_mtime>=start-3 for p in expected)
  if ok:
   mdl,vvd,vtx=[p.read_bytes() for p in expected[:3]];ok=mdl[:4]==b'IDST' and vvd[:4]==b'IDSV' and mdl[8:12]==vvd[8:12]==vtx[16:20]
  receipts.append({'model':row['model'],'native_compile_and_output_checks_pass':bool(ok),'returncode':proc.returncode,'game_executed':False});(logs/'runs.json').write_text(json.dumps(receipts,indent=2))
  if not ok:raise SystemExit('Native build failed: '+str(log))
  for p in expected:dst=R/'addon'/p.relative_to(x.game);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
 shutil.copytree(R/'materials',R/'addon/materials',dirs_exist_ok=True);print('New files collected in addon/. In-game acceptance is still required.')
if __name__=='__main__':main()
