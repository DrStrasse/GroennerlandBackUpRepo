from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import random
O=Path('/home/user/design/v16/textures');O.mkdir(parents=True,exist_ok=True)
palettes={'woodland':['#303b2d','#65704c','#807058','#1d2826'],'urban':['#424b4c','#737c7c','#a3a7a0','#273334'],'winter':['#ccd3cb','#e3e6dd','#8d9a9a','#46565b']}
for name,colors in palettes.items():
 r=random.Random(1616);im=Image.new('RGB',(1024,1024),colors[0]);d=ImageDraw.Draw(im)
 for layer in range(1,4):
  for j in range(58):
   x=r.randint(-160,1024);y=r.randint(-100,1024);w=r.randint(55,240);h=r.randint(35,145);poly=[(x,y),(x+w*.6,y-h*.2),(x+w,y+h*.25),(x+w*.68,y+h*.55),(x+w*.9,y+h),(x+w*.3,y+h*.86),(x-w*.12,y+h*.4)];d.polygon(poly,fill=colors[layer])
 # Fine material grain, deliberately low contrast, not white noise or high-gloss toy paint.
 import numpy as np
 a=np.array(im).astype('int16');noise=np.random.default_rng(16).integers(-3,4,(1024,1024,1));Image.fromarray((a+noise).clip(0,255).astype('uint8')).save(O/('camo_'+name+'.png'))
font='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf';im=Image.new('RGB',(1024,640),'#08171c');d=ImageDraw.Draw(im);f=lambda n:ImageFont.truetype(font,n)
d.rectangle((20,20,1003,619),outline='#49717b',width=5);d.text((48,40),'GROENNER  /  CORE-014',font=f(40),fill='#a9c6c8');d.line((48,104,975,104),fill='#3e7180',width=3)
for i,t in enumerate(['LINK  SECURE  /  LOCAL','CELL A  096%  48.2V','CELL B  094%  48.1V','TEMP    34.6C','SENSOR  04/04  ONLINE']):d.text((48,132+i*70),t,font=f(30),fill='#7bb9c2');d.rectangle((715,150+i*70,952,178+i*70),outline='#42717c',width=2);d.rectangle((722,157+i*70,900-i*17,171+i*70),fill='#639892')
d.text((48,540),'SERVICE  /  ISOLATE BEFORE REMOVAL',font=f(24),fill='#c3b887');im.save(O/'terminal.png')
print('V16_TEXTURES_COMPLETE')
