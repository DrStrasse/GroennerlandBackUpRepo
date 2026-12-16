from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
q=Path('/var/tmp/gr_train_v03');font='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
f=lambda n:ImageFont.truetype(font,n)
for i in range(3):
 im=Image.new('RGB',(1024,576),(8,20,25));d=ImageDraw.Draw(im)
 for x in range(32,1024,48):d.line((x,65,x,525),fill=(15,38,43))
 for y in range(65,530,48):d.line((24,y,1000,y),fill=(15,38,43))
 d.rectangle((0,0,1024,65),fill=(18,51,59));d.text((25,14),['GR-M1 / FORWARD SENSOR','DRIVE / THERMAL CONTROL','MONORAIL / ROUTE MONITOR'][i],font=f(29),fill=(162,226,222))
 if i==0:
  d.line((160,460,425,170,590,170,865,460),fill=(50,151,157),width=5);d.line((350,465,471,173,550,173,674,465),fill=(110,209,173),width=4)
  d.rectangle((375,270,640,435),outline=(86,164,158),width=3);d.line((512,220,512,480),fill=(121,219,190),width=2);d.line((330,350,695,350),fill=(121,219,190),width=2)
  d.text((36,85),'STANDBY',font=f(22),fill=(230,166,64));d.text((36,490),'V 000 / GUIDE ALIGN +00.00',font=f(25),fill=(168,213,200))
 elif i==1:
  for j in range(4):
   y=120+j*90;d.text((36,y),'BANK '+str(j+1),font=f(27),fill=(154,207,202));d.rectangle((225,y,845,y+30),outline=(49,103,112),width=2);d.rectangle((230,y+5,600+j*47,y+25),fill=(74,176,142));d.text((875,y),'OK',font=f(25),fill=(123,222,174))
  d.text((36,490),'BUS 04 / COOLANT NOMINAL',font=f(25),fill=(168,213,200))
 else:
  pts=[(140,460),(140,360),(310,360),(310,250),(680,250),(680,150),(855,150)]
  d.line(pts,fill=(95,218,173),width=8)
  for j,(x,y) in enumerate(pts):d.ellipse((x-12,y-12,x+12,y+12),fill=(13,30,34),outline=(171,231,208),width=3)
  d.text((36,490),'SECTOR 07 / SIGNAL HOLD',font=f(25),fill=(230,174,73))
 d.rectangle((18,558,1006,564),fill=(62,137,137));im.save(q/('display_'+str(i)+'.png'))
