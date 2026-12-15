"""Isolated source-real cloth material trials and rigid officer holster adjustment.
No accepted source/package writes. Position, normals, rig, hardware and original
non-cloth triangle records remain unchanged in fabric trials.
"""
from pathlib import Path
import sys,json,hashlib,struct,collections,copy
import numpy as np
from PIL import Image
R=Path('/home/user');B=Path('/var/tmp/gr36/final/v35');O=Path('/var/tmp/gr39');W=O/'trial_overlay';W.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,write_smd
M=W/'addon/materials/models/gr/v35/cloth_trial';M.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def vtf(path,a,normal=False):
 a=np.asarray(a,dtype=np.uint8);h,w=a.shape[:2];hd=bytearray(80);hd[:4]=b'VTF\0';struct.pack_into('<III',hd,4,7,2,80);struct.pack_into('<HHIHH',hd,16,w,h,0x2000|(0x80 if normal else 0),1,0);struct.pack_into('<f',hd,48,1);struct.pack_into('<I',hd,52,0);hd[56]=1;struct.pack_into('<I',hd,57,0xffffffff);struct.pack_into('<H',hd,63,1);path.write_bytes(hd+a.tobytes())
# A small woven twill, with periodic fibers. No baked lighting/shadows in color.
N=512;yy,xx=np.mgrid[:N,:N];rng=np.random.default_rng(39);warp=.5+.5*np.cos(2*np.pi*xx/4);weft=.5+.5*np.cos(2*np.pi*yy/4);over=((xx//4+yy//4)%3)<2;height=np.where(over,warp*.85+weft*.15,weft*.85+warp*.15);height+=.07*np.cos(2*np.pi*(xx+yy)/128);dy,dx=np.gradient(height);nx=-dx*.55;ny=-dy*.55;nz=np.ones_like(nx);norm=np.sqrt(nx*nx+ny*ny+nz*nz);nm=np.stack([(nx/norm*.5+.5)*255,(ny/norm*.5+.5)*255,(nz/norm*.5+.5)*255,np.ones_like(nx)*255],axis=-1).astype('uint8');vtf(M/'weave_n.vtf',nm,True);Image.fromarray(nm).save(O/'weave_normal.png')
variation=(height-height.mean())*3.1+.65*np.cos(2*np.pi*xx/64)*np.sin(2*np.pi*yy/128)+rng.normal(0,.28,(N,N));variation-=variation.mean();material_cache={}
def material(rgb,label):
 key=tuple(rgb)
 if key in material_cache:return material_cache[key]
 name='trial_'+label;a=np.zeros((N,N,4),dtype='uint8');a[:,:,3]=255
 for ch,col in enumerate(rgb):
  vals=np.clip(np.rint(col+variation),0,255).astype('uint8');# quantized mean remains within .01 RGB of original swatch
  delta=int(round(col*N*N-int(vals.sum())));flat=vals.ravel();eligible=np.where((flat<255) if delta>0 else (flat>0))[0];flat[eligible[:abs(delta)]]=flat[eligible[:abs(delta)]].astype('int16')+(1 if delta>0 else -1);a[:,:,ch]=vals
 vtf(M/(name+'.vtf'),a);Image.fromarray(a).save(O/(name+'.png'));(M/(name+'.vmt')).write_text('"VertexLitGeneric"\n{\n    "$model" "1"\n    "$basetexture" "models/gr/v35/cloth_trial/'+name+'"\n    "$bumpmap" "models/gr/v35/cloth_trial/weave_n"\n    "$phong" "0"\n}\n');material_cache[key]=name;return name
palette=(B/'addon/materials/models/gr/v35/h/shared/army/cloth_of.vtf').read_bytes();pal=np.array(Image.frombytes('RGBA',(256,256),palette[-256*256*4:]));reports=[]
for filename in ['lo_sh_off','lo_jb_off','lo_cb_off','body','body_of']:
 rel=Path('modelsrc/h/m04/army/svc')/(filename+'.smd');d=read_smd(B/rel);original=copy.deepcopy(d);ncloth=0;untouched=0;bad=0
 for ti,(mat,vs) in enumerate(d['triangles']):
  tile=tuple(int(float(x)*16) for x in vs[0][7:9]);iscloth=tile==(6,3) if filename.startswith('lo_') else tile in [(0,0),(2,0)]
  if not iscloth:untouched+=1;continue
  rgb=pal[int((1-(tile[1]+.5)/16)*256),int((tile[0]+.5)/16*256),:3].tolist();name=material(rgb,'cloth' if tile in [(0,0),(6,3)] else 'collar');p=np.array([list(map(float,v[1:4])) for v in vs]);n=np.cross(p[1]-p[0],p[2]-p[0]);repeat=4.
  if filename.startswith('lo_'):
   centers=np.where(p[:,0]>=0,3.8,-3.8);angles=np.unwrap(np.arctan2(p[:,1],p[:,0]-centers));us=angles*2.6/repeat
  else:us=p[:,1]/repeat if abs(n[0])>abs(n[1]) else p[:,0]/repeat
  for v,u in zip(vs,us):v[7:9]=[f'{u:.9f}',f'{float(v[3])/repeat:.9f}']
  d['triangles'][ti]=(name,vs);ncloth+=1
 assert d['nodes']==original['nodes'] and d['frames']==original['frames']
 for (m,vs),(om,ovs) in zip(d['triangles'],original['triangles']):
  for v,ov in zip(vs,ovs):assert v[:7]==ov[:7] and v[9:]==ov[9:]
  if m==om:assert vs==ovs
 target=W/rel;target.parent.mkdir(parents=True,exist_ok=True);write_smd(target,d);reports.append({'file':str(rel),'cloth_triangles':ncloth,'untouched_noncloth_triangles':untouched,'source_sha256':sha(B/rel),'positions_normals_weights_bind_exact':True,'noncloth_records_exact':True})
# Holster: entire existing pouch, pistol and attachment remain rigid together.
holsters=[];shift=np.array([.40,0,.45])
for src in sorted((B/'modelsrc/h').glob('*/army/svc/holster.smd'))+sorted((B/'modelsrc/h').glob('*/fg/svc/holster.smd'))+sorted((B/'modelsrc/h').glob('*/orpo/svc/holster.smd'))+sorted((B/'modelsrc/h').glob('*/sec/svc/holster.smd')):
 d=read_smd(src);orig=copy.deepcopy(d)
 for mat,vs in d['triangles']:
  for v in vs:v[1:4]=[f'{x:.9f}' for x in np.array(list(map(float,v[1:4])))+shift]
 for (m,vs),(om,ovs) in zip(d['triangles'],orig['triangles']):
  assert m==om
  for v,ov in zip(vs,ovs):assert v[0]==ov[0] and v[4:]==ov[4:]
 target=W/src.relative_to(B);target.parent.mkdir(parents=True,exist_ok=True);write_smd(target,d);holsters.append({'file':str(src.relative_to(B)),'translation_SU':shift.tolist(),'translation_mm':(shift*25.4).tolist(),'rigid_shape_normals_uv_weights_bind_unchanged':True,'source_sha256':sha(src)})
assert len(holsters)==12
report={'preview_only':True,'fabric':{'style':'Subtle woven twill; matte, no recolor, no new geometry or physics','repeat_SU':4,'main_accepted_swatch_RGBA':[69,82,74,255],'main_color_mean_RGB':np.array(Image.open(O/'trial_cloth.png'))[:,:,:3].mean((0,1)).tolist(),'shader_maps_are_actual_VTF_VMT':True,'materials':material_cache and list(material_cache.values()),'source_sets_in_visual_trial':'male_04 army service only; expand after visual approval preserving other department colors/skins','files':reports},'holsters':holsters,'accepted_glasses_and_bands_design_not_changed':True,'accepted_archive_modified':False,'native_compile_executed':False,'game_executed':False};(O/'CLOTH_HOLSTER_TRIAL_REPORT.json').write_text(json.dumps(report,indent=2)+'\n');print('CLOTH_HOLSTER_TRIAL_BUILT',len(reports),len(holsters),flush=True)
