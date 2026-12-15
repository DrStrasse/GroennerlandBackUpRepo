"""Read exact accepted VTF base textures; originals remain untouched."""
from pathlib import Path
import re,struct,io,sys
from PIL import Image
sys.path.insert(0,str(Path(__file__).parent));from smd_io_v26 import read_smd
B=Path('/var/tmp/gr36/final/v35');O=Path('/var/tmp/gr38/glasses_fit');O.mkdir(parents=True,exist_ok=True);M={p.stem:p for p in (B/'addon/materials').rglob('*.vmt')}
for who in ['m04','m07','m09']:
 for n in set(m for m,vs in read_smd(B/('modelsrc/h/'+who+'/army/svc/head.smd'))['triangles']):
  if '_eye' in n:continue
  ref=re.search(r'"\$basetexture"\s+"([^"]+)"',M[n].read_text(),re.I);assert ref;b=(B/'addon/materials'/(ref[1]+'.vtf')).read_bytes();w,h=struct.unpack_from('<HH',b,16);fmt=struct.unpack_from('<I',b,52)[0]
  if fmt in [0,2,3,12,16]:
   mode={0:'RGBA',2:'RGB',3:'BGR',12:'BGRA',16:'BGRX'}[fmt];cnt=3 if fmt in [2,3] else 4;im=Image.frombytes('RGB' if cnt==3 else 'RGBA',(w,h),b[-w*h*cnt:],'raw',mode)
  elif fmt in [13,14,15]:
   compression={13:'DXT1',14:'DXT3',15:'DXT5'}[fmt];buf=io.BytesIO();Image.new('RGBA',(w,h)).save(buf,format='DDS',pixel_format=compression);size=((w+3)//4)*((h+3)//4)*(8 if fmt==13 else 16);im=Image.open(io.BytesIO(buf.getvalue()[:128]+b[-size:])).convert('RGBA')
  else:raise RuntimeError((n,fmt))
  im.putalpha(255);im.save(O/(n+'.png'));print(n,fmt)
