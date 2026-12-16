"""Read-only Source female asset study. No compiler/decompiler/QC execution."""
from pathlib import Path
import re,json,hashlib,math,collections,struct,csv
import numpy as np
Q=Path(__file__).resolve().parents[1];ROOT=Q/'originals';SRC=ROOT/'female smd';OUT=Q/'analysis'/'recomputed';OUT.mkdir(parents=True,exist_ok=True);DATA=OUT
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(p):return str(p).replace('\\','/').strip('/').lower()
def save(n,d):(DATA/n).write_text(json.dumps(d,indent=2,ensure_ascii=False))
def text(p):return p.read_text(encoding='utf-8-sig',errors='replace')
def clean(s):return re.sub(r'/\*.*?\*/|//[^\n]*','',s,flags=re.S)
def block(s,start):
 i=s.find('{',start)
 if i<0:return ''
 depth=1;j=i+1
 while j<len(s) and depth:
  depth+=(s[j]=='{')-(s[j]=='}');j+=1
 return s[i+1:j-1]
def smd(p):
 lines=text(p).splitlines();section=None;nodes={};frames={};t=None;tris=0;verts=[];mats=collections.Counter();bonesused=collections.Counter();sumerr=0;neg=0;badrefs=set();hist=collections.Counter();i=0;degenerate=0;normbad=0
 while i<len(lines):
  line=lines[i].strip();i+=1
  if not line or line.startswith('//'):continue
  if line in ('nodes','skeleton','triangles'):section=line;continue
  if line=='end':section=None;continue
  if section=='nodes':
   m=re.fullmatch(r'(\d+)\s+"([^"]+)"\s+(-?\d+)',line);assert m,(p,line)
   nodes[int(m[1])]={'name':m[2],'parent':int(m[3])}
  elif section=='skeleton':
   if line.startswith('time '):t=int(line.split()[1]);frames[t]={}
   else:
    a=line.split();frames[t][int(a[0])]=list(map(float,a[1:7]))
  elif section=='triangles':
   mat=line;tri=[]
   for _ in range(3):
    a=lines[i].split();i+=1;primary=int(a[0]);v=list(map(float,a[1:9]));assert all(math.isfinite(x) for x in v),(p,a)
    links=[]
    if len(a)>9:
     n=int(a[9]);assert len(a)>=10+2*n,(p,a)
     links=[(int(a[10+2*j]),float(a[11+2*j])) for j in range(n)]
    if not links:links=[(primary,1.)]
    err=abs(sum(w for b,w in links)-1);sumerr=max(sumerr,err);neg+=sum(w<0 for b,w in links);hist[len(links)]+=1
    for b,w in links:
     if b not in nodes:badrefs.add(b)
     if w>0:bonesused[b]+=1
    length=math.sqrt(sum(x*x for x in v[3:6]));normbad+=abs(length-1)>.01
    verts.append(v);tri.append(v[:3])
   a,b,c=np.array(tri);degenerate+=np.linalg.norm(np.cross(b-a,c-a))<1e-9;tris+=1;mats[mat]+=1
 bounds=[[min(v[k] for v in verts) for k in range(3)],[max(v[k] for v in verts) for k in range(3)]] if verts else None
 bind=frames[min(frames)] if frames else {};named={n['name']:{'id':b,'parent':nodes[n['parent']]['name'] if n['parent'] in nodes else None,'bind':bind.get(b)} for b,n in nodes.items()}
 ret={'file':p.relative_to(SRC).as_posix(),'sha256':sha(p),'kind':'animation' if not tris else ('physics' if '_physics' in p.stem else 'render'),'triangles':tris,'triangle_vertex_records':len(verts),'unique_position_normal_records':len({tuple(v[:6]) for v in verts}),'materials':dict(mats),'bones':len(nodes),'frames':sorted(frames),'bounds_su':bounds,'bounds_m':[[v*.0254 for v in a] for a in bounds] if bounds else None,'max_weight_sum_error':sumerr,'negative_weight_count':neg,'missing_bone_indices':sorted(badrefs),'influences_per_triangle_vertex':dict(hist),'active_bones':{nodes[b]['name']:n for b,n in bonesused.items() if b in nodes},'normals_outside_1pct':normbad,'degenerate_triangles':int(degenerate),'skeleton':named}
 return ret
# Animation filenames repeat in subdirectories: keep a second path-keyed table so none are lost.
smdrows=[smd(p) for p in sorted(SRC.rglob('*.smd'))];smds={x['file']:x for x in smdrows}
save('smd_inventory.json',smdrows)
vtas=[]
for p in sorted(SRC.glob('*.vta')):
 sec=None;frame=None;counts=collections.Counter();ids={};nonfinite=0
 for l in text(p).splitlines():
  l=l.strip()
  if l in ['nodes','skeleton','vertexanimation']:sec=l;continue
  if l=='end':sec=None;continue
  if sec!='vertexanimation' or not l:continue
  if l.startswith('time '):frame=int(l.split()[1]);counts[frame]=0;ids[frame]=set();continue
  a=l.split();i=int(a[0]);v=list(map(float,a[1:]));nonfinite+=not all(math.isfinite(x) for x in v);ids[frame].add(i);counts[frame]+=1
 base=ids.get(0,set());vtas.append({'file':p.name,'sha256':sha(p),'frames':dict(counts),'frame_count':len(counts),'frame0_vertices':len(base),'frame0_contiguous':base==set(range(len(base))),'out_of_frame0_ids':sorted(set.union(set(),*[x-base for x in ids.values()])),'nonfinite_records':nonfinite,'vta_to_smd_vertex_order_verified':False})
save('vta_inventory.json',vtas)
qcs=[];matnames=set();matdirs=[];usedlocal=set();missinglocal=[]
for p in sorted(SRC.glob('*.qc')):
 s=clean(text(p));groups=[]
 for m in re.finditer(r'\$bodygroup\s+"([^"]+)"',s,re.I):
  b=block(s,m.end());choices=re.findall(r'\bstudio\s+"([^"]+)"|\b(blank)\b',b,re.I);groups.append({'name':m[1],'choices':[a or None for a,b in choices]})
 skins=[];m=re.search(r'\$texturegroup\s+"([^"]+)"',s,re.I)
 if m:
  for b in re.findall(r'\{([^{}]*)\}',block(s,m.end())):skins.append(re.findall(r'"([^"]+)"',b))
 md=re.findall(r'\$cdmaterials\s+"([^"]*)"',s,re.I);matdirs+=md
 heads=[{'name':a,'smd':b} for a,b in re.findall(r'\$model\s+"([^"]+)"\s+"([^"]+)"',s,re.I)]
 refs=sorted(set(re.findall(r'"([^"\n]+\.(?:smd|vta|qci|vrd))"',s,re.I)));deps=[]
 for ref in refs:
  rel=ref.replace('\\','/');exists=(SRC/rel).is_file();deps.append({'path':rel,'present':exists})
  if exists:usedlocal.add(rel)
  else:missinglocal.append({'qc':p.name,'file':rel})
 for skin in skins:matnames.update(skin)
 for ref in refs:
  if ref.endswith('.smd') and ref.replace('\\','/') in smds and smds[ref.replace('\\','/')]['kind']=='render':matnames.update(smds[ref.replace('\\','/')]['materials'])
 eyes=[]
 for m in re.finditer(r'\beyeball\s+"([^"]+)"\s+"([^"]+)"\s+([-\d.eE]+)\s+([-\d.eE]+)\s+([-\d.eE]+)\s+"([^"]+)"',s,re.I):
  eyes.append({'name':m[1],'bone':m[2],'position_su':[float(m[i]) for i in [3,4,5]],'material':m[6]});matnames.add(m[6])
 attachments=re.findall(r'\$attachment\s+"([^\n]+)',s,re.I)
 inc=re.findall(r'\$includemodel\s+"([^"]+)"',s,re.I)
 default=[x['smd'] for x in heads]+[g['choices'][0] for g in groups if g['choices'] and g['choices'][0]]
 bb=[smds[f]['bounds_su'] for f in default if f in smds and smds[f]['bounds_su']]
 bounds=[[min(b[0][k] for b in bb) for k in range(3)],[max(b[1][k] for b in bb) for k in range(3)]] if bb else None
 qcs.append({'qc':p.name,'sha256':sha(p),'modelname':re.search(r'\$modelname\s+"([^"]+)"',s,re.I)[1],'heads':heads,'bodygroups':groups,'bodygroup_cartesian_state_count':math.prod(len(g['choices']) for g in groups),'skin_families':skins,'cdmaterials':md,'dependencies':deps,'external_animation_models':inc,'eyeballs':eyes,'attachments_raw':attachments,'definebone_count':len(re.findall(r'\$definebone\b',s,re.I)),'procedural_bones_files':re.findall(r'\$proceduralbones\s+"([^"]+)"',s,re.I),'joint_constraints':len(re.findall(r'\$jointconstrain\b',s,re.I)),'default_smds':default,'default_assembly_bounds_su':bounds,'default_assembly_height_m':(bounds[1][2]-bounds[0][2])*.0254 if bounds else None,'default_assembly_triangle_count':sum(smds[f]['triangles'] for f in default if f in smds),'default_has_head':bool(heads)})
save('qc_models.json',qcs)
matnames.update(m for x in smdrows if x['kind']=='render' for m in x['materials'])
# Material dependency closure: resolve only materials referenced by female SMD/QC; do not include male-only assets.
allfiles=[{'name':'Sci-Fi Citizens v4/'+p.relative_to(ROOT).as_posix(),'directory':False} for p in ROOT.rglob('*') if p.is_file()];arc={norm(x['name'].split('/',1)[1]):x['name'] for x in allfiles if not x['directory']};selected_vmt=set();unresolved_mat=[];material_resolution=[]
for mat in sorted(matnames):
 candidates=['materials/'+norm(x)+'/'+norm(mat)+'.vmt' for x in dict.fromkeys(matdirs)]+['materials/'+norm(mat)+'.vmt']
 found=list(dict.fromkeys(arc[c] for c in candidates if c in arc))
 if not found:unresolved_mat.append(mat)
 selected_vmt.update(found);material_resolution.append({'material':mat,'vmt_candidates_in_female_cdmaterials':found})
selected=set(selected_vmt);external_tex=[];texrefs=[];todo=list(selected_vmt)
while todo:
 name=todo.pop();rel=name.split('/',1)[1];p=ROOT/rel;s=clean(text(p))
 for key,val in re.findall(r'"?(\$[\w]+|include)"?\s+"([^"\r\n]+)"',s,re.I):
  key=key.lower();v=norm(val)
  if key=='include':
   r='materials/'+v.removesuffix('.vmt')+'.vmt'
   if r in arc and arc[r] not in selected:selected.add(arc[r]);todo.append(arc[r])
  if key in ['$basetexture','$basetexture2','$bumpmap','$bumpmap2','$detail','$envmapmask','$phongexponenttexture','$selfillummask','$lightwarptexture','$blendmodulatetexture']:
   target='materials/'+v.removesuffix('.vtf')+'.vtf';present=target in arc;texrefs.append({'vmt':name,'key':key,'target':target,'in_archive':present})
   if present:selected.add(arc[target])
   else:external_tex.append(target)
selection={'female_source_files':sum(1 for x in allfiles if not x['directory'] and '/female smd/' in x['name']),'female_compiled_files':sum(1 for x in allfiles if not x['directory'] and '/models/lt_c/sci_fi/humans/female_' in x['name']),'female_material_targets':sorted(selected),'material_resolution':material_resolution,'unresolved_material_names':unresolved_mat,'external_texture_refs':sorted(set(external_tex)),'texture_refs':texrefs,'local_qc_missing':missinglocal,'external_animation_models':sorted({x for q in qcs for x in q['external_animation_models']})};save('dependencies.json',selection)
# All mesh materials, including supplied accessories not selected by any current QC, are also part of the female study.
all_mesh_mats=sorted({m for x in smdrows for m in x['materials']});save('unreferenced_female_smd.json',{'files':[x['file'] for x in smdrows if x['file'] not in usedlocal],'all_mesh_material_names':all_mesh_mats})
# Named skeleton comparisons: never assume the same numeric bone id means the same bone.
reference=smds['f_tunic.smd']['skeleton'];comparisons=[]
for x in smdrows:
 if x['kind']!='render':continue
 sk=x['skeleton'];common=set(sk)&set(reference);td=[];rd=[];parentdiff=[]
 for b in common:
  a=reference[b];c=sk[b]
  if a['parent']!=c['parent']:parentdiff.append(b)
  if a['bind'] is not None and c['bind'] is not None:
   td.append(math.dist(a['bind'][:3],c['bind'][:3]));rd += [abs((u-v+math.pi)%(2*math.pi)-math.pi) for u,v in zip(a['bind'][3:],c['bind'][3:])]
 comparisons.append({'smd':x['file'],'reference':'f_tunic.smd','common_bones':len(common),'extra_bones':sorted(set(sk)-set(reference)),'missing_bones':sorted(set(reference)-set(sk)),'parent_differences':parentdiff,'numeric_id_mismatches':sum(sk[b]['id']!=reference[b]['id'] for b in common),'max_local_translation_delta_su':max(td,default=0),'max_local_rotation_delta_rad':max(rd,default=0)})
save('skeleton_compatibility.json',comparisons);save('reference_skeleton.json',reference)
# Compiled binaries supplied by user: headers/checksums only, not runtime/game validation.
compiled=[]
for p in sorted((ROOT/'models').rglob('*.mdl')):
 b=p.read_bytes();version,checksum=struct.unpack_from('<ii',b,4);numbones,boneindex=struct.unpack_from('<ii',b,156);vvd=p.with_suffix('.vvd');vtx=p.with_suffix('.dx90.vtx');vb=vvd.read_bytes();tb=vtx.read_bytes();vvd_checksum=struct.unpack_from('<i',vb,8)[0];vtx_checksum=struct.unpack_from('<i',tb,16)[0]
 compiled.append({'model':p.stem,'sha256':sha(p),'magic':b[:4].decode(errors='replace'),'version':version,'header_declared_bytes':struct.unpack_from('<i',b,76)[0],'actual_bytes':len(b),'bones':numbones,'checksum':checksum,'vvd_checksum':vvd_checksum,'dx90_vtx_checksum':vtx_checksum,'header_checksum_match':checksum==vvd_checksum==vtx_checksum,'vvd_lod0_vertices':struct.unpack_from('<i',vb,16)[0],'bones_names':[]})
 for i in range(numbones):
  off=boneindex+i*216;nameoff=struct.unpack_from('<i',b,off)[0];start=off+nameoff;compiled[-1]['bones_names'].append(b[start:b.index(0,start)].decode(errors='replace'))
save('compiled_headers.json',compiled)
summary={'archive_name':'Sci-Fi Citizens v4.7z','drive_file_id':'1HuIBBDCTLFQSpup4ZAe4lYDpmJu3aWzf','archive_md5_verified':'58582ef1a98b736b50a559d5b9389a8d','archive_sha256':json.loads((Q/'originals_manifest.json').read_text())['archive_sha256'],'female_qc_models':len(qcs),'female_heads':sum(bool(x['heads']) for x in qcs),'headless_models':[x['qc'] for x in qcs if not x['heads']],'female_smd_files':len(smdrows),'female_vta_files':len(vtas),'female_compiled_models':len(compiled),'weight_errors_gt_1e_4':[x['file'] for x in smdrows if x['max_weight_sum_error']>1e-4],'invalid_weight_bone_refs':[x['file'] for x in smdrows if x['missing_bone_indices']],'negative_weights':[x['file'] for x in smdrows if x['negative_weight_count']],'missing_local_qc_files':missinglocal,'unresolved_material_names':unresolved_mat,'all_supplied_compiled_header_checksums_match':all(x['header_checksum_match'] for x in compiled),'originals_modified':False,'male_geometry_analyzed_or_published':False,'native_compiler_executed':False,'game_executed':False,'neural_network_weights_trained':False};save('SUMMARY.json',summary)
with (DATA/'models.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['model','head','bodygroups','skins','default_triangles','height_m','source_bones']);
 for x in qcs:w.writerow([x['qc'],','.join(h['smd'] for h in x['heads']),len(x['bodygroups']),len(x['skin_families']),x['default_assembly_triangle_count'],x['default_assembly_height_m'],x['definebone_count']])
print(json.dumps(summary,indent=2),flush=True)
