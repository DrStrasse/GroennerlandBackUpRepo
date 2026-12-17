from pathlib import Path
import zipfile,json,sys,hashlib,io,struct
from PIL import Image
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));from smd_io_v26 import read_smd,write_smd
z=zipfile.ZipFile(R/'accepted_v35.zip');S=R/'original_government_bands';S.mkdir(exist_ok=True);rows=[]
def decode(raw):
 w,h=struct.unpack_from('<HH',raw,16);fmt=struct.unpack_from('<I',raw,52)[0]
 if fmt in [13,14,15,20]:
  pixel='DXT1' if fmt in [13,20] else 'DXT3' if fmt==14 else 'DXT5';buf=io.BytesIO();Image.new('RGBA',(w,h)).save(buf,format='DDS',pixel_format=pixel);size=((w+3)//4)*((h+3)//4)*(8 if fmt in [13,20] else 16);return Image.open(io.BytesIO(buf.getvalue()[:128]+raw[-size:])).convert('RGBA')
 modes={0:('RGBA','RGBA',4),1:('RGBA','ABGR',4),2:('RGB','RGB',3),3:('RGB','BGR',3),12:('RGBA','BGRA',4),5:('L','L',1),6:('LA','LA',2)}
 if fmt not in modes:raise RuntimeError(('VTF format',fmt,w,h))
 mode,rawmode,b=modes[fmt];return Image.frombytes(mode,(w,h),raw[-w*h*b:],'raw',rawmode).convert('RGBA')

for male in ['04','07','09']:
 for dept in ['fg','orpo','gestapo','komitet']:
  if dept=='fg':src=f'v35/modelsrc/h/m{male}/fg/svc/body_pa.smd';mat=f'm{male}_fg_s_pa_tex04' if male!='04' else 'm04_fg_s_tex04'
  else:src=f'v35/modelsrc/h/m{male}/{"sec" if dept in ["gestapo","komitet"] else dept}/svc/armband_{dept}.smd';mat=None
  p=S/f'male_{male}_{dept}.smd';raw=z.read(src);p.write_bytes(raw);d=read_smd(p)
  if dept=='fg':
   mats={m for m,t in d['triangles'] if 'tex04' in m};assert len(mats)==1,mats;mat=mats.pop();d['triangles']=[(m,t) for m,t in d['triangles'] if m==mat];write_smd(p,d)
  assert len(d['triangles'])==1152,(src,len(d['triangles']))
  rows.append({'model':'male_'+male,'department':dept,'source_zip_member':src,'source_member_sha256':hashlib.sha256(raw).hexdigest(),'extracted_smd':p.relative_to(R).as_posix(),'extracted_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'triangles':len(d['triangles']),'filter_material':mat})
for dept in ['fg','orpo','gestapo','komitet']:
 n='v35/addon/materials/models/gr/v35/h/m04/fg/par/tex04.vtf' if dept=='fg' else 'v35/addon/materials/models/gr/v35/accessories/officer_band_'+dept+'.vtf'
 raw=z.read(n);(S/(dept+'.vtf')).write_bytes(raw);decode(raw).save(S/(dept+'.png'))
(R/'BAND_PROVENANCE.json').write_text(json.dumps({'archive_sha256':'ca4002fe9b63fa90e5c7157a0624b2c4f5e4b23ee94b3e428b117d0e9a383332','restored_originals':rows,'female_adaptation':'Retarget the original male04 tall band to each female native skeleton; fit to female sleeve without changing UV art or axial height design. Not an existing accepted female band.'},indent=2))
print('EXTRACTED_ORIGINAL_BANDS',len(rows))
