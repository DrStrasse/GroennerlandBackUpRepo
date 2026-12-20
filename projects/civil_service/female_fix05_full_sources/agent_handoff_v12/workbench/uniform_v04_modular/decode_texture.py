from pathlib import Path
import sys,struct,io
from PIL import Image
def decode(p):
 dst=Path(sys.argv[2]);p=Path(sys.argv[1])

 raw=p.read_bytes();w,h=struct.unpack_from('<HH',raw,16);fmt=struct.unpack_from('<I',raw,52)[0]
 if fmt==0:im=Image.frombytes('RGBA',(w,h),raw[-w*h*4:])
 elif fmt in [2,3]:im=Image.frombytes('RGB',(w,h),raw[-w*h*3:],'raw','RGB' if fmt==2 else 'BGR')
 elif fmt==12:im=Image.frombytes('RGBA',(w,h),raw[-w*h*4:],'raw','BGRA')
 elif fmt in [13,14,15]:
  fourcc={12:b'DXT1',13:b'DXT1',14:b'DXT3',15:b'DXT5'}[fmt];bs=((w+3)//4)*((h+3)//4)*(8 if fourcc==b'DXT1' else 16);hdr=bytearray(128);hdr[:4]=b'DDS ';struct.pack_into('<7I',hdr,4,124,0x81007,h,w,bs,0,0);struct.pack_into('<II4s',hdr,76,32,4,fourcc);struct.pack_into('<I',hdr,108,0x1000);im=Image.open(io.BytesIO(hdr+raw[-bs:])).convert('RGBA')
 else:raise RuntimeError((p,fmt))
 im.save(dst)

decode(Path(sys.argv[1]))
