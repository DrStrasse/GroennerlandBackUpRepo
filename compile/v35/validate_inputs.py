"""Read-only, stdlib-only local source/dependency validation; NOT studiomdl."""
from pathlib import Path
import json,re,math,struct,hashlib,argparse,sys
"""VRD Source/XSI-name lookup lint. NOT a native StudioMDL compile.
Reference: public Source-family utils/studiomdl/simplify.cpp IsGlobalBoneXSI:
full equal names match only when the skeleton name has no dot; namespaced
bones match a suffix following a dot. Keep real SMD bone names untouched.
Functions below are also embedded in the delivered dependency validator.
"""
import re,math

def vrd_xsi_matches(reference,bone):
 return (len(reference)==len(bone) and '.' not in bone and reference.casefold()==bone.casefold()) or (len(bone)>len(reference) and bone[-len(reference)-1]=='.' and bone[-len(reference):].casefold()==reference.casefold())

def fix_vrd_references(data):
 """Only strip ValveBiped. from the three reference fields of helper records."""
 return re.sub(rb'(?m)^<helper>[^\r\n]*',lambda m:change_text(m),data)

def change_text(m):
 fields=m[0].decode('ascii').split();assert len(fields)==5 and fields[1].startswith('GroenKnee_')
 return ' '.join(fields[:2]+[v.removeprefix('ValveBiped.') for v in fields[2:]]).encode('ascii')

def vrd_source_errors(root,row,qctext):
 errors=[];checks=[]
 references=re.findall(r'\$proceduralbones\s+"([^"\n]+)"',qctext)
 if not references:return errors,checks
 D=root/row['folder'];nodes={}
 for name in row['local_files']:
  if not name.endswith('.smd') or not (D/name).is_file():continue
  current={};reading=False
  with (D/name).open() as f:
   for raw in f:
    line=raw.strip()
    if line=='nodes':reading=True;continue
    if reading and line=='end':break
    if reading:
     m=re.fullmatch(r'(\d+)\s+"([^"\n]+)"\s+(-?\d+)',line)
     if m:current[int(m[1])]=(m[2],int(m[3]))
  for _,(bone,parent) in current.items():
   parentname=current[parent][0] if parent!=-1 and parent in current else None
   if bone in nodes and nodes[bone]!=parentname:errors.append('VRD inconsistent source parent '+bone)
   nodes[bone]=parentname
 def resolve(ref):
  matches=[bone for bone in nodes if vrd_xsi_matches(ref,bone)]
  if len(matches)!=1:errors.append('VRD XSI reference '+ref+': expected one bone, found '+str(len(matches)));return None
  return matches[0]
 for filename in references:
  if not filename.endswith('.vrd'):errors.append('VRD extension required '+filename);continue
  if not (D/filename).is_file():errors.append('Missing VRD '+filename);continue
  tables=[];active=None
  for raw in (D/filename).read_text().splitlines():
   line=raw.split('//',1)[0].strip()
   if not line:continue
   w=line.split()
   if w[0]=='<helper>':
    if len(w)!=5:errors.append('Malformed VRD helper '+filename);active=None;continue
    active={'refs':w[1:],'triggers':0,'basepos':False};tables.append(active)
   elif w[0] in ['<basepos>','<trigger>']:
    if active is None:errors.append('VRD option outside helper '+filename);continue
    try:vals=[float(x) for x in w[1:]]
    except ValueError:errors.append('VRD nonnumeric data '+filename);continue
    needed=3 if w[0]=='<basepos>' else 10
    if len(vals)!=needed or not all(math.isfinite(x) for x in vals):errors.append('Invalid VRD numeric fields '+filename);continue
    if w[0]=='<trigger>':
     active['triggers']+=1
     if not 0<vals[0]<=180:errors.append('Invalid VRD trigger influence '+filename)
    else:active['basepos']=True
   else:errors.append('Unsupported VRD record '+w[0])
  if not tables:errors.append('Empty VRD '+filename)
  seen=set();dependencies={}
  for t in tables:
   helper,hparent,dparent,driver=t['refs'];resolved=list(map(resolve,t['refs']));h,hp,dp,d=resolved
   if h in seen:errors.append('Duplicate VRD helper '+helper)
   seen.add(h)
   if all(resolved):
    if nodes[h]!=hp:errors.append('VRD helper parent mismatch '+helper)
    if nodes[d]!=dp:errors.append('VRD driver parent mismatch '+driver)
    if h==d:errors.append('VRD helper drives itself '+helper)
    dependencies[h]=d
   if not 1<=t['triggers']<=32:errors.append('VRD needs 1..32 triggers '+helper)
   checks.append({'file':filename,'references':t['refs'],'resolved_bones':resolved,'triggers':t['triggers']})
  for h in dependencies:
   visited=set();n=h
   while n in dependencies:
    if n in visited:errors.append('VRD dependency cycle '+h);break
    visited.add(n);n=dependencies[n]
 return errors,checks

def vtf_mip_header_errors(head):
 """Source VTF header/one-mip flag consistency; no payload mutation."""
 if len(head)<80 or head[:4]!=b'VTF\0':return ['Invalid/truncated VTF header']
 w,h=struct.unpack_from('<HH',head,16)
 if not w or not h:return ['Invalid VTF dimensions']
 flags=struct.unpack_from('<I',head,20)[0];mips=head[56];out=[]
 if not mips:out.append('VTF has zero mip levels')
 if mips==1:
  if not flags&0x100:out.append('Single-mip VTF missing NoMIP flag')
  if not flags&0x200:out.append('Single-mip VTF missing NoLOD flag')
 return out

p=argparse.ArgumentParser();p.add_argument('--hashes',action='store_true');p.add_argument('--report',type=Path);a=p.parse_args();root=Path(__file__).resolve().parent;index=json.loads((root/'index.json').read_text());rows=[];allerrors=[];smdcache={};texturekeys={'$basetexture','$bumpmap','$iris','$detail','$phongexponenttexture','$lightwarptexture','$ambientoccltexture','$envmap','$corneatexture','$envmapmask'}
for r in index['variants']:
 D=root/r['folder'];text=(root/r['qc']).read_text();errors=[];materials=set();meshes=[];nameset=None
 if 'groennerland/v20/' in text:errors.append('Old model/material namespace')
 for name in r['local_files']:
  file=D/name
  if not file.is_file():errors.append('Missing local input '+name);continue
  if file.suffix!='.smd':continue
  st=file.stat();cachekey=(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
  if cachekey in smdcache:
   c=smdcache[cachekey];materials.update(c['materials']);errors.extend(c['errors']);ns=c['ns']
   if nameset is None:nameset=ns
   if ns!=nameset:errors.append('Bone-name set differs '+name)
   meshes.append(dict(c['mesh'],file=name));continue
  mesh_mats=set();errorstart=len(errors)
  with file.open() as f:
   it=iter(f);nodes={};triangles=0;bad=0;badn=0;in_nodes=False
   for raw in it:
    line=raw.strip()
    if line=='nodes':in_nodes=True;continue
    if in_nodes:
     if line=='end':in_nodes=False;continue
     m=re.fullmatch(r'(\d+)\s+"([^"]+)"\s+(-?\d+)',line)
     if not m:errors.append('Malformed nodes '+name);continue
     nodes[int(m[1])]=(m[2],int(m[3]));continue
    if line=='triangles':
     for raw in it:
      mat=raw.strip()
      if mat=='end':break
      if name!='phys.smd':materials.add(mat);mesh_mats.add(mat)
      triangles+=1
      for j in range(3):
       v=next(it).split();floats=list(map(float,v[1:9]));bad+=not all(math.isfinite(x) for x in floats);badn+=abs(math.sqrt(sum(x*x for x in floats[3:6]))-1)>5e-5
       count=int(v[9]) if len(v)>9 else 0;ws=[(int(v[10+2*k]),float(v[11+2*k])) for k in range(count)] if count else [(int(v[0]),1.)]
       bad+=not ws or len(ws)>3 or any(b not in nodes or w<0 or not math.isfinite(w) for b,w in ws) or abs(sum(w for b,w in ws)-1)>3e-6
   ns={v[0] for v in nodes.values()}
   if r['variant']=='humans_male_04_army_field':
    helpers={'GroenKnee_Shoes_L','GroenKnee_Shoes_R','GroenKnee_Jack_L','GroenKnee_Jack_R'}
    if name in ['knee.smd','knee_jb.smd','knee_cb.smd']:
     if not helpers.issubset(ns):errors.append('Missing integrated procedural helper bone '+name)
     ns=ns-helpers
    elif ns.intersection(helpers):errors.append('Unexpected helper bones outside knee assembly '+name)
   if nameset is None:nameset=ns
   if ns!=nameset:errors.append('Bone-name set differs '+name)
   for i,(n,parent) in nodes.items():
    if parent!=-1 and parent not in nodes:errors.append('Missing parent '+name)
   if bad or badn:errors.append(f'{name}: invalid vertex/weights={bad}, nonunit normals={badn}')
   meshes.append({'file':name,'triangles':triangles,'bad_vertices_weights':bad,'bad_unit_normals':badn})
   smdcache[cachekey]={'materials':mesh_mats,'errors':errors[errorstart:],'ns':ns,'mesh':meshes[-1]}
 vrd_errors,vrd_checks=vrd_source_errors(root,r,text);errors.extend(vrd_errors)
 skin=re.search(r'\$texturegroup\s+"skinfamilies"\s*\{([\s\S]*?)\n\}',text)
 if skin:materials.update(re.findall(r'"([^"]+)"',skin[1]))
 search=[root/'addon/materials'/x for x in r.get('cdmaterials_search_paths',[r['cdmaterials']])]
 for mat in materials:
  file=next((d/(mat+'.vmt') for d in search if (d/(mat+'.vmt')).is_file()),search[0]/(mat+'.vmt'))
  if not file.is_file():errors.append('Missing VMT '+mat);continue
  content=file.read_text()
  if 'groennerland/v20/' in content:errors.append('Old VMT namespace '+mat)
  for key,dep in re.findall(r'"(\$[^"\n]+)"\s+"([^"\n]+)"',content):
   if key.lower() not in texturekeys or dep.lower().startswith('engine/') or dep.lower()=='env_cubemap':continue
   tex=root/'addon/materials'/(dep+'.vtf')
   if not tex.is_file():errors.append('Missing texture '+dep);continue
   with tex.open('rb') as f:head=f.read(80)
   if len(head)<80 or head[:4]!=b'VTF\0' or min(struct.unpack_from('<HH',head,16))==0:errors.append('Bad VTF header '+dep)
 # GMod tool update July2025: https://gmod.facepunch.com/changelist/4019
 if len(materials)>int(index.get('target_material_limit',32)):errors.append('Material count exceeds selected compiler budget')
 groups={m[1]:len(re.findall(r'\bstudio\b|\bblank\b',m[2])) for m in re.finditer(r'\$bodygroup\s+"([^"]+)"\s*\{([^}]+)\}',text)}
 for group,n in r.get('expected_bodygroups',{}).items():
  if groups.get(group)!=n:errors.append('Unexpected bodygroup '+group)
 if r.get('skin_families'):
  skin=re.search(r'\$texturegroup\s+"skinfamilies"\s*\{([\s\S]*?)\n\}',text)
  fam=[re.findall(r'"([^"]+)"',f) for f in re.findall(r'\{([^}]+)\}',skin[1])] if skin else []
  if len(fam)!=r['skin_families'] or len({len(f) for f in fam})!=1:errors.append('Invalid skin families')
 if r['variant']=='cyborgs_core_parade':
  for group,n in [('helmet',2),('goggles',2)]:
   if groups.get(group)!=n:errors.append('Missing parade '+group+' bodygroup')
  for required in ['part_helmet.smd','part_goggles.smd']:
   if not any(m['file']==required and m['triangles']>0 for m in meshes):errors.append('Missing/empty parade input '+required)
 rows.append({'variant':r['variant'],'errors':errors,'mesh_tests':meshes,'materials':len(materials),'bodygroups':groups,'compiled':False});allerrors.extend((r['variant']+': '+e) for e in errors);print(('PASS ' if not errors else 'FAIL ')+r['variant'],flush=True)
# Whole archive VTF scan, including unreferenced swatches and shared accessories.
vtf_scan={'files_checked':0,'single_mip_files':0,'errors':[]}
for vf in sorted((root/'addon/materials').rglob('*.vtf')):
 with vf.open('rb') as f:vh=f.read(80)
 vtf_scan['files_checked']+=1
 if len(vh)>=80 and vh[56]==1:vtf_scan['single_mip_files']+=1
 for ve in vtf_mip_header_errors(vh):
  msg=str(vf.relative_to(root))+': '+ve;allerrors.append(msg);vtf_scan['errors'].append(msg)
print('VTF_HEADER_AUDIT',vtf_scan['files_checked'],'files,',vtf_scan['single_mip_files'],'single-mip,',len(vtf_scan['errors']),'errors',flush=True)

if a.hashes:
 manifest=json.loads((root/'manifest.json').read_text())
 for item in manifest['files']:
  file=root/item['path']
  if not file.is_file() or file.stat().st_size!=item['bytes']:allerrors.append('Missing/size mismatch '+item['path']);continue
  h=hashlib.sha256()
  with file.open('rb') as f:
   for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
  if h.hexdigest()!=item['sha256']:allerrors.append('Hash mismatch '+item['path'])
result={'version':'v35','sets':rows,'errors':allerrors,'hashes_checked':a.hashes,'vtf_header_audit':vtf_scan,'compiled':False,'game_accepted':False}
if a.report:a.report.write_text(json.dumps(result,ensure_ascii=False,indent=2))
print('LOCAL_INPUT_VALIDATION_PASSED' if not allerrors else 'LOCAL_INPUT_VALIDATION_FAILED',len(rows));
if allerrors:print('\n'.join(allerrors))
raise SystemExit(1 if allerrors else 0)
