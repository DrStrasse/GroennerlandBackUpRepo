"""Rebuild delivered VMT/VTF from material metadata and editable PNGs. Requires Pillow."""
from pathlib import Path
from PIL import Image,ImageChops
import json,random,struct,math,sys
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
M=ROOT/'materials/models/groennerland/railway_v07';M.mkdir(parents=True,exist_ok=True)
SRC=ROOT/'texture_sources';SRC.mkdir(exist_ok=True)
def srgb(x):return int(round(max(0,min(1,12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055))*255))
def vtf(path,im,alpha=False):
 im=im.convert('RGBA');w,h=im.size;levels=[]
 assert w&(w-1)==0 and h&(h-1)==0
 while True:
  levels.append(im.tobytes())
  if im.size==(1,1):break
  im=im.resize((max(1,im.width//2),max(1,im.height//2)),Image.Resampling.LANCZOS)
 hd=bytearray(80);hd[:4]=b'VTF\0';struct.pack_into('<IIIHHIHH',hd,4,7,2,80,w,h,2|(8192 if alpha else 0),1,0);struct.pack_into('<fff',hd,32,.2,.2,.2);struct.pack_into('<fI',hd,48,1.,0);hd[56]=len(levels);struct.pack_into('<I',hd,57,0xffffffff);struct.pack_into('<H',hd,63,1)
 path.write_bytes(bytes(hd)+b''.join(reversed(levels)))
for name,row in json.loads((ROOT/'metadata/materials.json').read_text()).items():
 if row['image']:im=Image.open(ROOT/row['image']).convert('RGBA')
 else:
  col=tuple(srgb(v) for v in row['color_linear'][:3]);alpha=125 if row['transparent'] else 255
  size=256 if row['noise'] else 32
  im=Image.new('RGBA',(size,size),col+(alpha,))
  if row['noise']:
   rng=random.Random(name);im.putdata([tuple(max(0,min(255,c+d)) for c in col)+(alpha,) for d in [rng.choice([-2,-1,0,0,0,1,2]) for _ in range(size*size)]])
  im.save(SRC/(name+'.png'))
 # Authoritative editable PNG source. Clamp emissive display UV edges only.
 if im.width&(im.width-1) or im.height&(im.height-1):im=im.resize((2**math.ceil(math.log2(im.width)),2**math.ceil(math.log2(im.height))),Image.Resampling.LANCZOS)
 vtf(M/(name+'.vtf'),im,row['transparent'])
 lines=['"VertexLitGeneric"','{','    "$basetexture" "models/groennerland/railway_v07/'+name+'"','    "$model" "1"']
 if row['transparent']:lines+=['    "$translucent" "1"','    "$nocull" "1"','    "$surfaceprop" "glass"']
 elif row['emission_strength']>0 or row['image']:lines+=['    "$selfillum" "1"']
 elif row['metallic']>.1:
  rough=row['roughness'];lines+=['    "$phong" "1"','    "$phongexponent" "'+str(round(8+(1-rough)*48))+'"','    "$phongboost" "0.3"','    "$phongfresnelranges" "[0.1 0.3 1]"']
 lines+=['}'];(M/(name+'.vmt')).write_text('\n'.join(lines)+'\n')
print('VMT_VTF_COMPLETE',len(list(M.glob('*.vmt'))))
