"""Apply verified full-head eye bake + planar UV correction to already exported body SMDs.
Future full exports perform this in prepare_source_v11.py directly.
"""
from pathlib import Path
from PIL import Image
import json,shutil
R=Path('/home/user');O=R/'design/v11/source';cache=R/'.cache/v11_eye_bake'
for p in sorted(O.glob('*/export_report.json')):
 D=p.parent;r=json.loads(p.read_text());lines=(D/'body.smd').read_text().splitlines();changes=[]
 for old,info in r['texture_map'].items():
  image=info['source_image']
  if not image.startswith('eye_static_'):continue
  src=cache/(image+'.png');im=Image.open(src).convert('RGB');extrema=im.getextrema();assert min(v[0] for v in extrema)<40 and max(v[1] for v in extrema)>150,'Eye bake must contain iris/pupil and sclera'
  mat=info['material'];rows=[];i=lines.index('triangles')+1
  while lines[i]!='end':
   if lines[i]==mat:rows.extend([i+1,i+2,i+3])
   i+=4
  points=[list(map(float,lines[i].split()[1:4])) for i in rows];xmin=min(p[0] for p in points);xmax=max(p[0] for p in points);zmin=min(p[2] for p in points);zmax=max(p[2] for p in points)
  for i in rows:
   v=lines[i].split();x,y,z=map(float,v[1:4]);v[7]=f'{(x-xmin)/(xmax-xmin):.6f}';v[8]=f'{(z-zmin)/(zmax-zmin):.6f}';lines[i]=' '.join(v)
  target=next(D.rglob(info['file']));shutil.copy2(src,target);changes.append({'material':mat,'triangle_corners':len(rows),'uv_projection':'planar X/Z on original eye bounds; original Source eyes lacked usable iris UVs','bake_full_head_bounds_preserved':True})
 (D/'body.smd').write_text('\n'.join(lines)+'\n');r['eye_uv_correction']=changes;p.write_text(json.dumps(r,ensure_ascii=False,indent=2));print('EYE_UV_FIXED',D.name,len(changes),flush=True)
