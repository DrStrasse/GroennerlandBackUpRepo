"""Office+parade -> one service QC per real identity/department.
Shares exact common triangles, one paired rank group, nine lowerbody states,
separate optional caps/belt/hands. Skin families switch original cloth/materials;
bodygroup `uniform` selects only the non-common office/parade garment triangles.
Every original selected garment triangle is reconstructed exactly after lossless
palette-coordinate normalization. No arbitrary deletion and no runtime claims.
"""
from pathlib import Path
import sys,os,re,json,struct,hashlib,collections,copy
from PIL import Image
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,write_smd
from smdkit_v16 import block
_flat_cache={}
def flatnames(dep):
 rel=Path(dep).parent.relative_to('models/groennerland/v29_rc1')
 if rel not in _flat_cache:_flat_cache[rel]=list(json.loads((R/'compile/v15/modelsrc'/rel/'export_report.json').read_text())['flat_colors'])
 return _flat_cache[rel]
S=R/'compile/v29_rc1';O=R/'compile/v30_rc1';Q=R/'reports/v30';O.mkdir(parents=True,exist_ok=True);rows=[];records=[];images={};tex_written=set()
def ns(t):return t.replace('groennerland/v29_rc1/','groennerland/v30_rc1/').replace('groennerland/v20/','groennerland/v30_rc1/')
def link(a,b):
 b.parent.mkdir(parents=True,exist_ok=True)
 if not b.exists():os.link(a,b)
def encode(im):
 levels=[im]
 while levels[-1].size!=(1,1):w,h=levels[-1].size;levels.append(levels[-1].resize((max(1,w//2),max(1,h//2)),Image.Resampling.BOX))
 w,h=im.size;head=bytearray(80);struct.pack_into('<4sIIIHHIHH',head,0,b'VTF\0',7,2,80,w,h,0,1,0);struct.pack_into('<3f',head,32,.2,.2,.2);struct.pack_into('<fIBI',head,48,1.,0,len(levels),0xffffffff);struct.pack_into('<BBH',head,61,0,0,1);return head+b''.join(x.tobytes() for x in reversed(levels))
def image(path):
 if path not in images:
  b=path.read_bytes();w,h=struct.unpack_from('<HH',b,16);assert struct.unpack_from('<I',b,52)[0]==0;images[path]=Image.frombytes('RGBA',(w,h),b[-w*h*4:])
 return images[path]
def copytex(dep):
 p=S/'addon/materials'/(dep+'.vtf');assert p.is_file(),p;dst=O/'addon/materials'/(ns(dep)+'.vtf');link(p,dst);return ns(dep)
def emit(path,data):
 write_smd(path,data)
 parts=list(path.parts)
 for ident in ['male_07','male_09']:
  if ident in parts and path.name not in ['head.smd','part_hands_bare.smd']:
   parts[parts.index(ident)]='male_04';peer=Path(*parts)
   if peer.is_file():
    with path.open('rb') as f:a=hashlib.file_digest(f,'sha256').hexdigest()
    with peer.open('rb') as f:b=hashlib.file_digest(f,'sha256').hexdigest()
    if a==b:path.unlink();os.link(peer,path)
   break

_shader_cache={}
def shader(roots,mat):
 key=(tuple(roots),mat)
 if key not in _shader_cache:
  p=next((rt/(mat+'.vmt') for rt in roots if (rt/(mat+'.vmt')).exists()),None);assert p,(roots,mat);text=p.read_text();m=re.search(r'"\$basetexture"\s+"([^"]+)"',text,re.I);_shader_cache[key]=(p,text,m)
 return _shader_cache[key]
def normalized_name(name):
 return re.sub(r'^humans_male_\d\d_[a-z]+_(?:office|parade)_','',name)
def normalized_color(name):return name.replace('_office_','_service_').replace('_parade_','_service_')
def trikey(t):return (t[0],tuple(tuple(v) for v in t[1]))
def subtract(tris,counter):
 out=[];used=counter.copy()
 for t in tris:
  k=trikey(t)
  if used[k]:used[k]-=1
  else:out.append(t)
 assert not +used;return out
for dept in ['army','fg','orpo','sec']:
 colors={'office':{},'parade':{}};atlas_keys=[];templates={};source_roots={};reports={}
 for role in ['office','parade']:
  reports[role]=json.loads((R/f'compile/v15/modelsrc/humans/male_04/{dept}/{role}/export_report.json').read_text());flats=list(reports[role]['flat_colors']);source_roots[role]=S/f'addon/materials/models/groennerland/v29_rc1/humans/male_04/{dept}/{role}'
  for m in sorted(source_roots[role].glob('*.vmt')):
   text=m.read_text();match=re.search(r'"\$basetexture"\s+"([^"]+)"',text,re.I)
   if not match or not match[1].endswith('_palette'):continue
   tex=S/'addon/materials'/(match[1]+'.vtf');im=image(tex)
   keys=[f'lower_{i}_{j}' for i in range(4) for j in range(4)] if match[1].endswith('_lowerbody_palette') else [('glove_' if match[1].endswith('_glove_palette') else '')+normalized_color(n) for n in flats]
   for i,key in enumerate(keys):
    if key.startswith('lower_'):_,iy,ix=key.split('_');u=(int(ix)+.5)/4;v=(int(iy)+.5)/4
    else:u=(i%16+.5)/16;v=(i//16+.5)/16
    rgb=im.getpixel((min(im.width-1,int(u*im.width)),min(im.height-1,int((1-v)*im.height))))
    if key in colors[role]:assert colors[role][key]==rgb,(dept,role,key)
    colors[role][key]=rgb
    if key not in atlas_keys:atlas_keys.append(key)
 assert len(atlas_keys)<=256
 atlasrel=f'models/groennerland/v30_rc1/humans/shared/{dept}'
 for role,other in [('office','parade'),('parade','office')]:
  im=Image.new('RGBA',(256,256),(0,0,0,255))
  for i,key in enumerate(atlas_keys):
   rgb=colors[role].get(key,colors[other][key] if key in colors[other] else None);assert rgb is not None;x=(i%16)*16;y=256-(i//16+1)*16;im.paste(rgb,(x,y,x+16,y+16))
  dst=O/'addon/materials'/atlasrel/f'uniform_{role}.vtf';dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(encode(im));images[dst]=im
 for ident in ['male_04','male_07','male_09']:
  rel=Path('humans')/ident/dept/'service';D=O/'modelsrc'/rel
  checkpoint=Q/'merge_checkpoints'/ident/(dept+'.json')
  if checkpoint.exists():
   done=json.loads(checkpoint.read_text());records.append(done['record']);rows.append(done['row']);print('V30_RESUMED_COMPLETE',ident,dept,flush=True);continue
  assert not D.exists(),D;D.mkdir(parents=True)
  slot_sources={'office':{},'parade':{}};palette_checks=0
  def convert(path,role):
   nonlocal_dummy=None
   d=read_smd(path);roots=[S/'addon/materials'/x for x in re.findall(r'\$cdmaterials\s+"([^"]+)"',(path.parent/'model.qc').read_text())] if (path.parent/'model.qc').exists() else [source_roots[role]];flats=list(reports[role]['flat_colors']);out=[]
   for mat,vs in d['triangles']:
    vmt,text,match=shader(roots,mat);slot=normalized_name(mat);nvs=[]
    palette=bool(match and match[1].endswith('_palette') and not match[1].endswith('_glove_palette'))
    for v in vs:
     v=v.copy()
     if palette:
      tex=S/'addon/materials'/(match[1]+'.vtf');im=image(tex);u,w=map(float,v[7:9]);lower=match[1].endswith('_lowerbody_palette');key=f'lower_{min(3,int(w*4))}_{min(3,int(u*4))}' if lower else ('glove_' if match[1].endswith('_glove_palette') else '')+normalized_color(flatnames(match[1])[int(w*16)*16+int(u*16)]);i=atlas_keys.index(key);uu=(i%16+.5)/16;vv=(i//16+.5)/16
      oldrgb=im.getpixel((min(im.width-1,int(u*im.width)),min(im.height-1,int((1-w)*im.height))));newim=images[O/'addon/materials'/atlasrel/f'uniform_{role}.vtf'];newrgb=newim.getpixel((int(uu*256),int((1-vv)*256)));assert oldrgb==newrgb,(path,mat,key,oldrgb,newrgb);v[7:9]=[f'{uu:.9f}',f'{vv:.9f}']
     nvs.append(v)
    template=(vmt,text,palette)
    if slot in slot_sources[role]:assert slot_sources[role][slot][1]==text,(slot,role)
    slot_sources[role][slot]=template;out.append((slot,nvs))
   return dict(d,triangles=out)
  roles={r:S/'modelsrc/humans'/ident/dept/r for r in ['office','parade']};a=convert(roles['office']/'body.smd','office');b=convert(roles['parade']/'body.smd','parade');assert a['nodes']==b['nodes'] and a['frames']==b['frames']
  ca=collections.Counter(map(trikey,a['triangles']));cb=collections.Counter(map(trikey,b['triangles']));common=ca&cb;commontris=subtract(a['triangles'],ca-common);office=subtract(a['triangles'],common);parade=subtract(b['triangles'],common);assert len(commontris)+len(office)==len(a['triangles']) and len(commontris)+len(parade)==len(b['triangles'])
  for name,ts in [('body.smd',commontris),('uniform_office.smd',office),('uniform_parade.smd',parade)]:emit(D/name,dict(a,triangles=ts))
  filedata={};geoshared=[]
  for name in ['part_hands_gloves.smd']+[f'rank_{i:02d}.smd' for i in range(17)]+[f'lower_{foot}_{kind}.smd' for foot in ['shoes','jackboots','combatboots'] for kind in ['plain','officer','general']]:
   # General candidates carry original SEC parade UVs/materials. Their mapping
   # to other departments is installed separately after QA, not guessed here.
   x=convert(roles['office']/name,'office');y=convert(roles['parade']/name,'parade');assert x==y,(ident,dept,name,'Cannot share differing normalized meshes')
   emit(D/name,x);geoshared.append(name)
  for role in ['office','parade']:
   x=convert(roles[role]/'part_cap.smd',role);emit(D/f'cap_{role}.smd',x)
  if (roles['parade']/'part_belt.smd').exists():emit(D/'part_belt.smd',convert(roles['parade']/'part_belt.smd','parade'))
  # Genuine identity-specific head/bare hands; single native head and flex set.
  H=S/'modelsrc/humans'/ident/'fg/parade'
  for name in ['head.smd','part_hands_bare.smd']:emit(D/name,convert(H/name,'parade'))
  for name in ['face.vta','idle.smd','ragdoll.smd','physics.smd']:link((H if name=='face.vta' else roles['office'])/name,D/name)
  hqc=(H/'model.qc').read_text();hb=block(hqc,hqc.index('$model "head"'))
  for m in set(re.findall(r'eyeball\s+"[^"]+"\s+"[^"]+"\s+\S+\s+\S+\s+\S+\s+"([^"]+)"',hb)):hb=hb.replace('"'+m+'"','"'+normalized_name(m)+'"')
  qc=(roles['office']/'model.qc').read_text();qc=qc.replace(block(qc,qc.index('$model "head"')),hb,1)
  for match in list(re.finditer(r'\$bodygroup\s+"([^"]+)"\s*\{([^}]+)\}',qc))[::-1]:
   if match[1] in ['cap','belt']:qc=qc[:match.start()]+qc[match.end():]
  qc+='\n$bodygroup "uniform" { studio "uniform_office.smd" studio "uniform_parade.smd" }\n$bodygroup "cap" { blank studio "cap_office.smd" studio "cap_parade.smd" }\n'
  if (D/'part_belt.smd').exists():qc+='$bodygroup "belt" { blank studio "part_belt.smd" }\n'
  slots=sorted(set(slot_sources['office'])|set(slot_sources['parade']));mtrel=f'models/groennerland/v30_rc1/{rel.as_posix()}';M=O/'addon/materials'/mtrel;M.mkdir(parents=True,exist_ok=True);families={'office':[],'parade':[]}
  for slot in slots:
   for role,other in [('office','parade'),('parade','office')]:
    vmt,text,palette=slot_sources[role].get(slot,slot_sources[other].get(slot));text=ns(text)
    if palette:text=re.sub(r'("\$basetexture"\s+)"[^"]+"',lambda m:m[1]+'"'+atlasrel+'/uniform_'+role+'"',text,flags=re.I)
    # Bundle every non-engine texture referred by the copied shader.
    for key,dep in re.findall(r'"(\$[^"\n]+)"\s+"([^"\n]+)"',vmt.read_text()):
     if key.lower() not in ['$basetexture','$bumpmap','$iris','$detail','$phongexponenttexture','$lightwarptexture','$ambientoccltexture','$envmap','$corneatexture','$envmapmask'] or dep.lower().startswith('engine/') or dep.lower()=='env_cubemap' or (palette and key.lower()=='$basetexture'):continue
     copytex(dep)
    name=slot if role=='office' else 'parade_'+slot;(M/(name+'.vmt')).write_text(text);families[role].append(name)
  qc=re.sub(r'\$modelname\s+"[^"]+"',f'$modelname "groennerland/v30_rc1/{rel.as_posix()}.mdl"',qc,count=1);qc=re.sub(r'\$cdmaterials\s+"[^"]+"','',qc);qc=f'// V30 UNIFIED SERVICE SOURCE TEST; fit and runtime acceptance remain open.\n$cdmaterials "{mtrel}/"\n'+qc
  qc+='\n$texturegroup "skinfamilies"\n{\n'+''.join(' { '+' '.join('"'+x+'"' for x in families[r])+' }\n' for r in ['office','parade'])+'}\n';(D/'model.qc').write_text(qc)
  refs=sorted(set(re.findall(r'"([^"\n]+\.(?:smd|vta|qci))"',qc)));assert set(p.name for p in D.iterdir())==set(refs)|{'model.qc'};assert qc.count('$bodygroup "rank"')==1
  modelname=f'groennerland/v30_rc1/{rel.as_posix()}.mdl';records.append({'variant':'_'.join(rel.parts),'qc':str((D/'model.qc').relative_to(O)),'folder':str(D.relative_to(O)),'modelname':modelname,'cdmaterials':mtrel+'/','local_files':['model.qc']+refs,'recommended_test':True,'known_blocked':False,'role':'unified_service_office_parade_not_runtime_accepted','expected_bodygroups':{'rank':18,'hands':2,'lowerbody':9,'uniform':2,'cap':3,'belt':2},'skin_families':2,'known_issues':['General repair installation pending; inherited seating/footwear/knee/garment/runtime defects remain.','Use uniform0/skin0 office, uniform1/skin1 parade; cap and belt independently optional.']})
  rows.append({'identity':ident,'department':dept,'common_body_triangles':len(commontris),'office_only_triangles':len(office),'parade_only_triangles':len(parade),'source_body_triangles':[len(a['triangles']),len(b['triangles'])],'exact_triangle_reconstruction_both_variants':True,'shared_rank_and_lowerbody_files':geoshared,'rank_group_count':1,'compiled':False,'runtime_accepted':False});checkpoint.parent.mkdir(parents=True,exist_ok=True);checkpoint.write_text(json.dumps({'record':records[-1],'row':rows[-1]},indent=2));print('V30_UNIFIED_SERVICE_PREPARED',ident,dept,len(commontris),len(office),len(parade),flush=True)
(Q/'service_merge.json').write_text(json.dumps(rows,indent=2));(O/'index.json').write_text(json.dumps({'version':'v30_rc1','stage':'UNIFIED_SOURCE_TEST_IN_PROGRESS','variants':records,'compiled_here':False,'game_accepted':False},indent=2));print('V30_TWELVE_UNIFIED_SERVICE_SETS_PREPARED',len(records),flush=True)
