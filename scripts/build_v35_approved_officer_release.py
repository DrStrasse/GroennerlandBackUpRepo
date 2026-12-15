"""Complete ordinary V35 source tree, approved officer additions and cloth B.
Read-only accepted baseline; copy-on-write hardlinks in NEW gr40/release/v35 only.
Current GMod StudioMDL material budget64, official July2025 tool update.
"""
from pathlib import Path
import sys,os,shutil,json,re,struct,hashlib,copy,csv
import numpy as np
from PIL import Image
R=Path('/home/user');B=Path('/var/tmp/gr36/final/v35');Q=Path('/var/tmp/gr40');D=Q/'release/v35';A=Path('/var/tmp/gr39/approved_accessory_overlay');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,write_smd
from qc_order_v35 import units,bodypart_order
assert not D.exists(),'New tree already exists: inspect failed attempt before any rerun'
D.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(B,D,copy_function=os.link)
def write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():path.unlink()
 path.write_bytes(data) if isinstance(data,bytes) else path.write_text(data)
def cp(src,dst):write(dst,src.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for src in A.rglob('*'):
 if src.is_file():cp(src,D/src.relative_to(A))
for src in (Q/'holster_overlay').rglob('holster.smd'):cp(src,D/src.relative_to(Q/'holster_overlay'))
REV='approved_officers_clothB_holster4mm';index=json.loads((B/'index.json').read_text());vmtmap={p.stem:p for p in (B/'addon/materials').rglob('*.vmt')};texcache={};created={};colors={};clothfiles=[];qcreports=[]
M=D/'addon/materials/models/gr/v35/cloth';M.mkdir(parents=True,exist_ok=True)
# Trial weave was explicitly approved. Same RGB variation and normal pixels,
# now with a complete mip chain to reduce distant aliasing in Source.
trial=Path('/var/tmp/gr39/trial_overlay/addon/materials/models/gr/v35/cloth_trial');bl=(trial/'trial_cloth.vtf').read_bytes();variation=np.frombuffer(bl[-512*512*4:],dtype=np.uint8).reshape(512,512,4)[:,:,0].astype('int16')-69
nb=(trial/'weave_n.vtf').read_bytes();normal=np.frombuffer(nb[-512*512*4:],dtype=np.uint8).reshape(512,512,4).copy()
def vtf(dest,a,isnormal=False):
 im=Image.fromarray(a,'RGBA');levels=[im]
 while im.width>1 or im.height>1:
  im=im.resize((max(1,im.width//2),max(1,im.height//2)),Image.Resampling.BOX)
  if isnormal:
   x=np.asarray(im).astype(float);v=x[:,:,:3]/127.5-1;v/=np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1e-9);x[:,:,:3]=np.clip(np.rint((v+1)*127.5),0,255);x[:,:,3]=255;im=Image.fromarray(x.astype('uint8'),'RGBA')
  levels.append(im)
 h,w=a.shape[:2];hd=bytearray(80);hd[:4]=b'VTF\0';struct.pack_into('<III',hd,4,7,2,80);struct.pack_into('<HHIHH',hd,16,w,h,128 if isnormal else 0,1,0);struct.pack_into('<f',hd,48,1);struct.pack_into('<I',hd,52,0);hd[56]=len(levels);struct.pack_into('<I',hd,57,0xffffffff);struct.pack_into('<H',hd,63,1);write(dest,bytes(hd)+b''.join(x.tobytes() for x in reversed(levels)))
vtf(M/'weave_n.vtf',normal,True)
def color_texture(rgb):
 key=tuple(rgb)
 if key in colors:return colors[key]
 tag='c_'+''.join(f'{x:02x}' for x in rgb);a=np.zeros((512,512,4),dtype='uint8');a[:,:,3]=255
 for ch,col in enumerate(rgb):a[:,:,ch]=np.clip(col+variation,0,255).astype('uint8')
 assert np.max(abs(a[:,:,:3].mean((0,1))-np.array(rgb)))<.01;vtf(M/(tag+'.vtf'),a);colors[key]=tag;return tag

def fabric_pair(rgb0,rgb1):
 key=(tuple(rgb0),tuple(rgb1))
 if key in created:return created[key]
 tag='wc_'+hashlib.sha256(repr(key).encode()).hexdigest()[:9];names=[]
 for suffix,rgb in [('',rgb0),('_p',rgb1)]:
  tex=color_texture(rgb);name=tag+suffix;write(M/(name+'.vmt'),'"VertexLitGeneric"\n{\n    "$model" "1"\n    "$basetexture" "models/gr/v35/cloth/'+tex+'"\n    "$bumpmap" "models/gr/v35/cloth/weave_n"\n    "$phong" "0"\n}\n');names.append(name)
 created[key]=names;return names

def swatch(mat,uv):
 file=vmtmap[mat];m=re.search(r'"\$basetexture"\s+"([^"]+)"',file.read_text(),re.I);assert m;src=B/'addon/materials'/(m[1]+'.vtf')
 if src not in texcache:
  bb=src.read_bytes();w,h=struct.unpack_from('<HH',bb,16);assert struct.unpack_from('<I',bb,52)[0]==0;texcache[src]=np.frombuffer(bb[-w*h*4:],dtype=np.uint8).reshape(h,w,4)
 img=texcache[src];h,w=img.shape[:2];return img[int((1-float(uv[1]))*h)%h,int(float(uv[0])*w)%w,:3].tolist()

def skin_rows(text):
 m=re.search(r'\$texturegroup\s+"skinfamilies"\s*\{([\s\S]*?)\n\}',text);assert m;return m,[re.findall(r'"([^"]+)"',f) for f in re.findall(r'\{([^}]+)\}',m[1])]
for row in index['variants']:
 if not row['folder'].startswith('modelsrc/h/'):continue
 folder=Path(row['folder']);qc=D/row['qc'];oldtext=(B/row['qc']).read_text();text=qc.read_text();field=folder.name=='fld';pairs=[]
 if not field:
  match,skins=skin_rows(oldtext);assert len(skins)==2
  for filename in row['local_files']:
   if not(filename.startswith('lo_') and filename.endswith('.smd')) and filename not in ['body.smd','body_of.smd','body_pa.smd']:continue
   rel=folder/filename;data=read_smd(B/rel);n=0;noncloth=0
   for ti,(mat,vs) in enumerate(data['triangles']):
    tile=tuple(int(float(x)*16) for x in vs[0][7:9]);selected=tile==(6,3) if filename.startswith('lo_') else tile in [(0,0),(2,0)]
    if not selected:noncloth+=1;continue
    assert mat in skins[0];col=skins[0].index(mat);rgb0=swatch(skins[0][col],vs[0][7:9]);rgb1=swatch(skins[1][col],vs[0][7:9]);names=fabric_pair(rgb0,rgb1)
    if names not in pairs:pairs.append(names)
    p=np.array([list(map(float,v[1:4])) for v in vs]);normalface=np.cross(p[1]-p[0],p[2]-p[0]);repeat=4.
    if filename.startswith('lo_'):us=np.unwrap(np.arctan2(p[:,1],p[:,0]-np.where(p[:,0]>=0,3.8,-3.8)))*2.6/repeat
    else:us=p[:,1]/repeat if abs(normalface[0])>abs(normalface[1]) else p[:,0]/repeat
    for v,u in zip(vs,us):v[7:9]=[f'{u:.9f}',f'{float(v[3])/repeat:.9f}']
    data['triangles'][ti]=(names[0],vs);n+=1
   assert n>0;dest=D/rel
   if dest.exists():dest.unlink()
   write_smd(dest,data);clothfiles.append({'file':str(rel),'cloth_triangles':n,'noncloth_triangles':noncloth,'positions_normals_weights_bind_unchanged':True})
  # Keep original material columns and BOTH skin indices, append only woven pairs.
  sm,existing=skin_rows(text);assert existing==skins;newrows=[skins[i]+[pair[i] for pair in pairs] for i in range(2)]
  block='$texturegroup "skinfamilies"\n{\n\n'+''.join('{ '+' '.join('"'+s+'"' for s in line)+' }\n' for line in newrows)+'\n}'
  text=text[:sm.start()]+block+text[sm.end():];pos=text.index('\n',text.index('$cdmaterials'));text=text[:pos+1]+'$cdmaterials "models/gr/v35/cloth/"\n'+text[pos+1:]
  assert skin_rows(text)[1][0][:len(skins[0])]==skins[0] and skin_rows(text)[1][1][:len(skins[1])]==skins[1]
 # All approved new local SMD inputs, no omission from delivered validator/index.
 for src in sorted((D/folder).glob('*.smd')):
  if src.name not in row['local_files']:row['local_files'].append(src.name)
 row['expected_bodygroups']['glasses']=4
 if folder.parts[3] in ['orpo','sec']:row['expected_bodygroups']['armband']=2 if folder.parts[3]=='orpo' else 3
 row['cdmaterials_search_paths']=re.findall(r'\$cdmaterials\s+"([^"]+)"',text)
 oldunits=units(oldtext);newunits=units(text);oldorder=bodypart_order(oldunits);assert bodypart_order(newunits)[:len(oldorder)]==oldorder
 filtered=[(c,t) for c,t in newunits if not(c=='bodygroup' and any('"'+n+'"' in t.splitlines()[0] for n in ['glasses','armband'])) and not(c=='cdmaterials' and ('models/gr/v35/accessories/' in t or 'models/gr/v35/cloth/' in t))]
 assert [(c,t) for c,t in filtered if c!='texturegroup']==[(c,t) for c,t in oldunits if c!='texturegroup'];write(qc,text);qcreports.append({'QC':row['qc'],'old_skin_indices_and_column_prefix_preserved':True,'old_bodypart_indices_preserved':True,'new_cloth_pairs':pairs})
 print('RELEASE_HUMAN_BUILT',row['variant'],flush=True)
# Existing field UVs and accepted woodland image remain EXACT. Texture transform
# scales the new plain weave/bump only; woodland base transform is not changed.
tex=color_texture([82,97,89]);fm=D/'addon/materials/models/gr/v35/h/fld'
for name,base in [('fld_cloth','models/gr/v35/cloth/'+tex),('fld_wood','models/gr/v35/cyb/wood/wood_tex00')]:
 t='"VertexLitGeneric"\n{\n    "$model" "1"\n    "$basetexture" "'+base+'"\n'
 if name=='fld_cloth':t+='    "$basetexturetransform" "center .5 .5 scale 6 6 rotate 0 translate 0 0"\n'
 t+='    "$bumpmap" "models/gr/v35/cloth/weave_n"\n    "$bumptransform" "center .5 .5 scale 6 6 rotate 0 translate 0 0"\n    "$phong" "0"\n}\n';write(fm/(name+'.vmt'),t)
index.update(revision=REV,stage='APPROVED_ACCESSORIES_CLOTH_B_HOLSTER4MM_SOURCE_QA_NOT_NATIVE_ACCEPTANCE',target_material_limit=64,target_compiler='Modern Garrys Mod StudioMDL; official MAXSTUDIOSKINS64 tool update July2025',material_limit_reference='https://gmod.facepunch.com/changelist/4019');write(D/'index.json',json.dumps(index,ensure_ascii=False,indent=2)+'\n')
validator=(B/'validate_inputs.py').read_text();assert "if len(materials)>32:errors.append('More than32materials')" in validator;validator=validator.replace("if len(materials)>32:errors.append('More than32materials')","# GMod tool update July2025: https://gmod.facepunch.com/changelist/4019\n if len(materials)>int(index.get('target_material_limit',32)):errors.append('Material count exceeds selected compiler budget')");write(D/'validate_inputs.py',validator)
report={'revision':REV,'status':'BUILT_COMPLETE_TREE_PENDING_SOURCE_VALIDATION','baseline':'Accepted final_fittings2','baseline_archive_sha256':'916ae769ad695ce4ba60849686a31027f79f8e854a0d7c4b9f50dd65fbf9c47b','cloth_files':clothfiles,'service_cloth_changed_smd':len(clothfiles),'woven_RGB_pairs':[{'office':list(k[0]),'parade':list(k[1]),'materials':v} for k,v in created.items()],'color_texture_count':len(colors),'mipmapped_weave_normal':True,'QC':qcreports,'holster_total_translation_SU':[.4,0,.45+4/25.4],'holster_extra_up_mm_vs_last_trial':4,'old_colors_and_office_parade_skin_order_preserved':True,'field_mesh_UV_and_woodland_base_VTF_unchanged':True,'cyborg_source_and_materials_unchanged':True,'target_material_limit':64,'official_target_reference':'https://gmod.facepunch.com/changelist/4019','native_compiler_executed':False,'game_executed':False};write(Q/'RELEASE_BUILD_REPORT.json',json.dumps(report,indent=2)+'\n');print('APPROVED_FULL_RELEASE_TREE_BUILT',len(clothfiles),len(colors),flush=True)
