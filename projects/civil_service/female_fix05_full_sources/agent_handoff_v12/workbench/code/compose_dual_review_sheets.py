from pathlib import Path
from PIL import Image,ImageDraw
import os
D=Path('/var/tmp/gr_female_fix05/head_dual_review')
for stage in os.environ.get('SHEET_STAGES','dual_v8_base,dual_v8_hair,dual_v8b_base,dual_v8b_hair').split(','):
 for p in sorted(D.glob(stage+'_*_front*.png')):
  ident=p.name.split(stage+'_',1)[1].split('_front')[0];im=Image.new('RGB',(960,1520),(36,40,47));dr=ImageDraw.Draw(im);dr.text((15,8),f'WORKING {stage} - {ident} - no hat / peaked / cap / beret',fill='white');complete=True
  for i,view in enumerate(['front','side','back','top']):
   fn=p.with_name(p.name.replace('_front',f'_{view}'))
   if fn.exists():im.paste(Image.open(fn).convert('RGB'),(0,40+i*370));dr.text((5,42+i*370),view,fill='white')
   else:complete=False
  if complete:im.save(D/f'sheet_{stage}_{ident}.jpg',quality=90);print('REVIEW_SHEET',stage,ident)
