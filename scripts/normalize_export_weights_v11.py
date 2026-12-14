from pathlib import Path
import json
O=Path('/home/user/design/v11/source')
for D in sorted(p for p in O.iterdir() if p.is_dir()):
 corrections=[]
 for p in sorted(D.glob('*.smd')):
  lines=p.read_text().splitlines()
  if 'triangles' not in lines:continue
  i=lines.index('triangles')+1;count=0;discard=0
  while lines[i]!='end':
   for j in range(1,4):
    row=lines[i+j].split();pairs=list(zip(map(int,row[10::2]),map(float,row[11::2])));best=sorted(pairs,key=lambda p:-p[1])[:3];drop=sum(w for b,w in pairs)-sum(w for b,w in best);discard=max(discard,drop)
    if len(pairs)>3 or abs(sum(w for b,w in pairs)-1)>1e-6:
     count+=1;total=sum(w for b,w in best);micro=[round(w/total*1000000) for b,w in best];micro[0]+=1000000-sum(micro);rows=[str(len(best))]
     for (bone,w),mw in zip(best,micro):rows.extend([str(bone),f'{mw/1000000:.6f}'])
     lines[i+j]=' '.join(row[:9]+rows)
   i+=4
  if count:p.write_text('\n'.join(lines)+'\n')
  corrections.append({'file':p.name,'corrected_triangle_corners':count,'max_discarded_fourth_plus_influence':discard})
 (D/'weight_normalization.json').write_text(json.dumps(corrections,indent=2));print('WEIGHTS_NORMALIZED',D.name,sum(c['corrected_triangle_corners'] for c in corrections),flush=True)
