from pathlib import Path
import sys,json
R=Path('/var/tmp/gr_female_fix05');P=Path(__file__).resolve().parent;B=R/'baseline_FIX04';K=R/'candidate';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
for m in json.loads((K/'MODELS.json').read_text()):
 ident=m['model'];dep=m['department'];family='party' if dep=='party' else 'fg';dest=(K/m['qc']).parent/'belt.smd';native=read_smd((B/m['qc']).parent/'belt.smd');d=read_smd(R/'belt_complete/modelsrc'/ident/family/'belt.smd');assert len(d['triangles'])==len(native['triangles'])+12;assert d['nodes']==native['nodes'] and d['frames']==native['frames']
 for (_,t),(_,s) in zip(d['triangles'],native['triangles']):
  for a,b in zip(t,s):assert a[7:9]==b[7:9]
 d['triangles']=[(native['triangles'][i][0] if i<len(native['triangles']) else native['triangles'][0][0],t) for i,(_,t) in enumerate(d['triangles'])]
 if dest.exists():dest.unlink()
 write_smd(dest,d);print('COMPLETED_BELT_INSTALLED',ident,dep,flush=True)
for path in [P/'FIX05_FULL_SOURCE_ASSEMBLY.json',K/'FIX05_FULL_SOURCE_ASSEMBLY.json']:
 data=json.loads(path.read_text())
 for row in data:row['belt_source']='belt_complete: original 3880 fitted triangles + 12-triangle belt-owned holster attachment tab; owner holsters unchanged'
 if path.exists():path.unlink()
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2))
