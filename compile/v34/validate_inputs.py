"""Read-only, stdlib-only local source/dependency validation; NOT studiomdl."""
from pathlib import Path
import json,re,math,struct,hashlib,argparse,sys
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
      if name!='physics.smd':materials.add(mat);mesh_mats.add(mat)
      triangles+=1
      for j in range(3):
       v=next(it).split();floats=list(map(float,v[1:9]));bad+=not all(math.isfinite(x) for x in floats);badn+=abs(math.sqrt(sum(x*x for x in floats[3:6]))-1)>5e-5
       count=int(v[9]) if len(v)>9 else 0;ws=[(int(v[10+2*k]),float(v[11+2*k])) for k in range(count)] if count else [(int(v[0]),1.)]
       bad+=not ws or len(ws)>3 or any(b not in nodes or w<0 or not math.isfinite(w) for b,w in ws) or abs(sum(w for b,w in ws)-1)>3e-6
   ns={v[0] for v in nodes.values()}
   if r['variant']=='humans_male_04_army_field':
    helpers={'GroenKnee_Shoes_L','GroenKnee_Shoes_R','GroenKnee_Jack_L','GroenKnee_Jack_R'}
    if name in ['part_knee.smd','part_knee_jackboots.smd','part_knee_combatboots.smd']:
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
 if len(materials)>32:errors.append('More than32materials')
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
if a.hashes:
 manifest=json.loads((root/'manifest.json').read_text())
 for item in manifest['files']:
  file=root/item['path']
  if not file.is_file() or file.stat().st_size!=item['bytes']:allerrors.append('Missing/size mismatch '+item['path']);continue
  h=hashlib.sha256()
  with file.open('rb') as f:
   for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
  if h.hexdigest()!=item['sha256']:allerrors.append('Hash mismatch '+item['path'])
result={'version':'v34','sets':rows,'errors':allerrors,'hashes_checked':a.hashes,'compiled':False,'game_accepted':False}
if a.report:a.report.write_text(json.dumps(result,ensure_ascii=False,indent=2))
print('LOCAL_INPUT_VALIDATION_PASSED' if not allerrors else 'LOCAL_INPUT_VALIDATION_FAILED',len(rows));
if allerrors:print('\n'.join(allerrors))
raise SystemExit(1 if allerrors else 0)
