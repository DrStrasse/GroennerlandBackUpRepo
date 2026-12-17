from pathlib import Path
from PIL import Image,ImageDraw
import json,sys,hashlib,struct
p=json.load(sys.stdin);R=Path(__file__).resolve().parent;region=json.loads((R/'source/references/state_symbol_trace_from_train.json').read_text())['regions']['crest'];cw,ch=region['crop_px'][2:];W,H,SS=2048,1024,2
im=Image.new('RGBA',(W*SS,H*SS),(163,35,42,255));draw=ImageDraw.Draw(im)
for key,color in [('outer_relief',(199,203,201,255)),('dark_inlay',(21,25,24,255))]:
 for poly in region[key]:
  vs=[((p['center_u']+(x-(cw-1)/2)/(cw-1)*p['width_u'])*W*SS,((1-p['center_v'])+(z-(ch-1)/2)/(ch-1)*p['height_v'])*H*SS) for x,z in poly['vertices']]
  for a,b,c in poly['triangles']:draw.polygon([vs[a],vs[b],vs[c]],fill=color)
im=im.resize((W,H),Image.Resampling.LANCZOS).convert('RGB');out=R/'textures'/(p['name']+'.png');out.parent.mkdir(exist_ok=True);im.save(out,optimize=True)
M=R/'materials/models/gr/uniform_v04';M.mkdir(parents=True,exist_ok=True);header=bytearray(80);header[:4]=b'VTF\0';struct.pack_into('<III',header,4,7,2,80);struct.pack_into('<HHIHH',header,16,W,H,0x300,1,0);struct.pack_into('<fI',header,48,1.,0);header[56]=1;struct.pack_into('<I',header,57,0xffffffff);struct.pack_into('<H',header,63,1)
(M/(p['name']+'.vtf')).write_bytes(bytes(header)+im.convert('RGBA').tobytes());(M/(p['name']+'.vmt')).write_text('"VertexLitGeneric"\n{\n "$basetexture" "models/gr/uniform_v04/'+p['name']+'"\n "$model" "1"\n "$phong" "0"\n}\n')
p.update({'resolution':[W,H],'sha256_png':hashlib.sha256(out.read_bytes()).hexdigest(),'rendering':'Exact source contour raster, opaque cloth diffuse; no emblem mesh or alpha cutouts','new_vtf':'RGBA8888 single mip7.2, same opaque diffuse pixels; native runtime not tested'});(R/'textures'/(p['name']+'.json')).write_text(json.dumps(p,indent=2));print(str(out))
