"""Clean per-model dependency folders, actual native facial source integrated separately.
Does NOT claim compiler or runtime acceptance. Archives/reports never go into model folders.
"""
from pathlib import Path
import json,re,shutil,zipfile,sys,numpy as np
from scipy.spatial import cKDTree
from smdkit_v16 import *
R=Path(__file__).resolve().parents[1];C=R/'compile/v16';Q=R/'reports/v16';Q.mkdir(parents=True,exist_ok=True);C.mkdir(parents=True,exist_ok=True);reports=json.loads((Q/'human_assembly.json').read_text()) if len(sys.argv)>1 and (Q/'human_assembly.json').exists() else []
archive=zipfile.ZipFile(R/'google_drive/GroennerOfficersUndScientists.zip');members={n.lower().replace('\\','/').split('/materials/',1)[-1]:n for n in archive.namelist() if '/materials/' in n.lower() and not n.endswith('/')}
def copy_head_materials(names,dest,runtime):
 dest.mkdir(parents=True,exist_ok=True);external=[];copied=[]
 for mat in names:
  paths=[k for k in members if k.endswith('/'+mat.lower()+'.vmt')];assert len(paths)==1,(mat,paths);text=archive.read(members[paths[0]]).decode('utf-8-sig');text=re.sub(r'//[^\n]*','',text)
  def sub(m):
   key,value=m[1],m[2];v=value.replace('\\','/').lower()
   if '/' not in v or not (key.lower() in ['$basetexture','$bumpmap','$iris','$ambientoccltexture','$envmap','$corneatexture','$lightwarptexture','$detail','$phongexponenttexture']):return m[0]
   src=members.get(v+'.vtf')
   if src is None:
    if v.startswith(('engine/','env_cubemap','models/debug/')):external.append(v);return m[0]
    raise ValueError('Missing native texture '+v)
   filename=v.split('/')[-1]+'.vtf';(dest/filename).write_bytes(archive.read(src));copied.append(filename);return '"'+key+'" "'+runtime+'/'+filename[:-4]+'"'
  text=re.sub(r'"(\$[^"\n]+)"\s+"([^"\n]+)"',sub,text);(dest/(mat+'.vmt')).write_text(text)
 return {'copied':sorted(set(copied)),'engine_dependencies':sorted(set(external))}
idx=json.loads((R/'compile/v15/index.json').read_text())
for row in idx['variants']:
 if not row['variant'].startswith('male') or (len(sys.argv)>1 and row['variant'] not in sys.argv[1:]):continue
 ident=row['variant'].split('_')[0][-2:];native=R/('decompiled/male'+ident+'_dec');srcqc=(native/('male_'+ident+'.qc')).read_text();old=(R/'compile/v15'/row['qc']).parent;rel=Path(row['qc']).parent.relative_to('modelsrc');D=C/'modelsrc'/rel;D.mkdir(parents=True,exist_ok=True)
 # Nothing but compiler inputs in this folder.
 for p in old.joinpath('mesh').glob('*.smd'):shutil.copy2(p,D/p.name)
 shutil.copy2(old/'anim/idle.smd',D/'idle.smd');er=json.loads((old/'export_report.json').read_text());body=read_smd(D/'body.smd');nativehead=read_smd(native/('male_'+ident+'.smd'));head,refs,trans=convert_mesh(nativehead,body)
 native_mats={m for m,_ in nativehead['triangles']};remove={v['material'] for k,v in er['texture_map'].items() if re.sub(r'\.\d+$','',k) in native_mats or 'eyeball' in k.lower() or v.get('source_image','').startswith('eye_static_')};oldface=[v for m,vs in body['triangles'] if m in remove for v in vs];assert oldface
 before=np.array([list(map(float,v[1:4])) for v in oldface]);after=np.array([list(map(float,v[1:4])) for _,vs in head['triangles'] for v in vs]);head_error=max(cKDTree(before).query(after)[0]);assert head_error<.001 or row['variant']=='male04_army_field',('Native head does not match current master export',row['variant'],head_error)
 body['triangles']=[(m,vs) for m,vs in body['triangles'] if m not in remove];write_smd(D/'body.smd',body);write_smd(D/'head.smd',head);vta=transform_vta(native/('male_'+ident+'_01.vta'),D/'face.vta',head,refs,trans);neutral=vta.pop('neutral');vta['current_head_reference_match_max']=float(max(cKDTree(after).query(neutral)[0]));assert vta['current_head_reference_match_max']<.001
 hblock=block(srcqc,srcqc.index('$model '));hblock=re.sub(r'^\$model\s+"[^"]+"\s+"[^"]+"', '$model "head" "head.smd"',hblock);hblock=re.sub(r'flexfile\s+"[^"]+"','flexfile "face.vta"',hblock)
 # Transform actual eyeball world centers using head-bone native/common bind conversion.
 nm=matrices(nativehead);tm=matrices(head);ni=next(i for i,(n,_) in nativehead['nodes'].items() if n=='ValveBiped.Bip01_Head1');ti=next(i for i,(n,_) in head['nodes'].items() if n=='ValveBiped.Bip01_Head1');M=tm[ti]@np.linalg.inv(nm[ni])
 def eye(m):
  p=(M@np.array([*map(float,m.group(2).split()),1]))[:3];return m[1]+' '.join(f'{x:.9f}' for x in p)+' '
 hblock=re.sub(r'(eyeball\s+"[^"]+"\s+"[^"]+"\s+)([-+\d.eE]+\s+[-+\d.eE]+\s+[-+\d.eE]+)\s+',eye,hblock)
 # Common garment skeleton uses native male04 body/collision bind for ALL three face identities.
 physbase=R/'decompiled/male04_dec';phy=read_smd(physbase/'male_04_physics.smd');phy,_,_=convert_mesh(phy,body);write_smd(D/'physics.smd',phy);rag=read_smd(physbase/'male_04_anims/ragdoll.smd');write_smd(D/'ragdoll.smd',reindex_animation(rag,body))
 physicsqc=(physbase/'male_04.qc').read_text();physblock=block(physicsqc,physicsqc.index('$collisionjoints'));physblock=re.sub(r'\$collisionjoints\s+"[^"]+"','$collisionjoints "physics.smd"',physblock)
 qc=(old/'uniform_diagnostic.qc').read_text().replace('"mesh/','"').replace('"anim/','"');qc=re.sub(r'^//[^\n]*','// V16 complete local compile inputs; engine/animation tests still required.',qc,count=1);qc=qc.replace('$body "uniform" "body.smd"',hblock+'\n$body "uniform" "body.smd"');qc+='\n'+ '\n'.join(l for l in srcqc.splitlines() if l.startswith('$attachment '))+'\n$eyeposition 0 0 70\n$sequence "ragdoll" "ragdoll.smd" activity ACT_DIERAGDOLL 1 fps 30\n'
 for mdl in ['humans/male_shared.mdl','humans/male_ss.mdl','humans/male_gestures.mdl','humans/male_postures.mdl']:qc+='$includemodel "'+mdl+'"\n'
 qc+='\n'+physblock+'\n';(D/'model.qc').write_text(qc)
 runtime=row['cdmaterials'].rstrip('/');mt=C/'addon/materials'/runtime;mt.mkdir(parents=True,exist_ok=True);used={m for p in D.glob('*.smd') if p.name not in ['physics.smd','head.smd','ragdoll.smd','idle.smd'] for m,_ in read_smd(p)['triangles']}
 for name in used:
  for ext in ['.vmt','.vtf']:shutil.copy2(R/'compile/v15/addon/materials'/runtime/(name+ext),mt/(name+ext))
 matrep=copy_head_materials(native_mats,mt,runtime);reports.append({'variant':row['variant'],'folder':str(D.relative_to(C)),'source_head':str(native.relative_to(R)),'current_master_head_match_max':float(head_error),'native_head_restored_for_vta':row['variant']=='male04_army_field','vta':vta,'materials':matrep,'files':sorted(p.name for p in D.iterdir()),'external_animation_models':['humans/male_shared.mdl','humans/male_ss.mdl','humans/male_gestures.mdl','humans/male_postures.mdl'],'omitted_original_custom_animation_dependencies':['m_anm.mdl','m_shd.mdl','m_gst.mdl','m_pst.mdl'],'physics_source':'male04 native collision on common male04 garment rig; not armor-exact hull fitting','compiled':False,'runtime_validated':False});(Q/'human_assembly.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2));print('V16_HUMAN_ASSEMBLED',row['variant'],vta['frames'],head_error,flush=True)
print('V16_CLEAN_HUMANS_COMPLETE',len(reports),flush=True)
