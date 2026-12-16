from PIL import Image,ImageDraw
from pathlib import Path
import math
q=Path('/var/tmp/gr_rail_v07_3/screen_art');q.mkdir(exist_ok=True)
for kind,count in [('console',2),('instrument',3)]:
 for idx in range(count):
  im=Image.new('RGB',(1024,512),(7,18,24));d=ImageDraw.Draw(im)
  for x in range(24,1024,48):d.line((x,24,x,490),fill=(15,37,43))
  for y in range(24,512,48):d.line((24,y,1000,y),fill=(15,37,43))
  d.rounded_rectangle((12,12,1012,500),radius=12,outline=(47,92,98),width=3)
  if (kind=='console' and idx==0) or (kind=='instrument' and idx==0):
   d.line([(105,452),(428,94),(596,94),(918,452)],fill=(49,159,160),width=5);d.line([(330,452),(477,94),(548,94),(700,452)],fill=(110,209,173),width=4)
   d.rectangle((375,209,650,385),outline=(100,213,182),width=3);d.line((512,160,512,424),fill=(110,209,173),width=2);d.line((343,300,682,300),fill=(110,209,173),width=2)
  elif idx==1:
   for j in range(4):
    y=73+j*104;d.rectangle((75,y,844,y+44),outline=(45,101,109),width=3);d.rectangle((82,y+7,552+j*70,y+37),fill=(74,176,142));d.ellipse((891,y+5,922,y+36),fill=(112,215,158))
  else:
   pts=[(140,440),(140,340),(310,340),(310,230),(680,230),(680,130),(855,130)];d.line(pts,fill=(95,218,173),width=8)
   for x,y in pts:d.ellipse((x-12,y-12,x+12,y+12),fill=(13,30,34),outline=(171,231,208),width=3)
  im.save(q/f'{kind}_{idx}.png')
