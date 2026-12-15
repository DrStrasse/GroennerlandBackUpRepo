"""Only authorized human changes: upper epaulette relief, optional holster,
and field cloth skin using the existing cyborg woodland pattern. QC additions
preserve every existing directive block and bodygroup/state order.
"""
from pathlib import Path
import sys,re,json,collections,struct,hashlib,os
import numpy as np
sys.path.insert(0,str(Path(__file__).parent));from v35_final_common import *
from qc_order_v35 import units,bodypart_order
INDEX=json.loads((BASE/'index.json').read_text());RAISE_MM=float(os.environ.get('RANK_RAISE_MM','3'));RAISE=RAISE_MM/25.4;rank_cache={}

def rank_raise(rel):
 m=Asset(rel,original=True);key=hashlib.sha256(m.pos.tobytes()+repr([v[4:7] for v in m.tokens]).encode()).hexdigest()
 if key in rank_cache:
  p,normals,stats=rank_cache[key];r=m.save(p,normals=normals);r.update(stats);return r
 p=m.pos.copy();basegroups=[];lower_fixed=0
 for gi,g in enumerate(m.groups):
  pp=np.array(list(g));center=pp.mean(0)
  # Broad closed board bases, not stripe/star/braid components.
  xy=collections.defaultdict(list)
  for q in g:xy[(round(q[0],5),round(q[1],5))].append(q[2])
  paired=len(g)>500 and all(len(v)==2 for v in xy.values()) and np.median([max(v)-min(v) for v in xy.values()])>.055
  special=False
  if not paired and len(g)<=40:
   tis=[t for t in m.tris if m.vertex_groups[t[0]]==gi];tiles={(int(float(m.tokens[t[0]][7])*16),int(float(m.tokens[t[0]][8])*16)) for t in tis};special=tiles=={(2,1)}
  # Constant side-local upper-normal estimate; no change to attachment bones.
  side=1 if center[0]>0 else -1;normal=unit([side*.32,0,.948]);dz=RAISE/normal[2]
  if paired or special:basegroups.append(gi)
  avg={}
  if special:
   for vi in m.groupids([gi]):avg.setdefault(m.keys[vi],[]).append(np.array(list(map(float,m.tokens[vi][4:7]))))
  for vi in m.groupids([gi]):
   q=m.pos[vi];amount=1.
   if paired:
    zs=xy[(round(q[0],5),round(q[1],5))];amount=(q[2]-min(zs))/(max(zs)-min(zs));lower_fixed+=amount<.001
   elif special:amount=float(np.clip((np.mean(avg[m.keys[vi]],axis=0)@normal+.15)/.30,0,1));lower_fixed+=amount<.001
   p[vi,2]+=dz*amount
 sel=np.where(np.linalg.norm(p-m.pos,axis=1)>1e-10)[0];normals=recalc_changed_normals(m,p,sel);stats={'upper_normal_raise_mm':RAISE_MM,'lower_base_vertex_records_unchanged':lower_fixed,'base_components_thickened':basegroups,'skeleton_weights_uv_unchanged':True};rank_cache[key]=(p,normals,stats);r=m.save(p,normals=normals);r.update(stats);return r

def holster_for(row):
 folder=row['folder'];src=Asset('modelsrc/h/m04/army/fld/belt.smd',original=True);belt=Asset(folder+'/belt.smd',original=True);reference=Asset(folder+'/body.smd',original=True);assert src.nodes==reference.nodes==belt.nodes
 groups=[i for i,g in enumerate(src.groups) if max(p[0] for p in g)<-5.5 and max(p[2] for p in g)<46.3];assert len(groups)>=5;indices=src.groupids(groups);pp=src.pos[indices];shift=np.array([float(belt.pos[:,0].min())-.10-float(pp[:,0].max()),0,float(belt.pos[:,2].max())-.05-float(pp[:,2].max())]);bone=int(np.argmax(belt.W.sum(0)));mat=re.search(r'\ntriangles\n([^\n]+)',(BASE/folder/'belt.smd').read_text())[1]
 header=''.join(reference.lines[:reference.lineids[0]-1]);lines=[header];tris=0
 for t in src.tris:
  if src.vertex_groups[t[0]] not in groups:continue
  lines.append(mat+'\n');tris+=1
  for vi in t:
   v=src.tokens[vi].copy();v[1:4]=[f'{x:.9f}' for x in src.pos[vi]+shift];v[0]=str(bone);v=v[:9]+['1',str(bone),'1.000000000'];lines.append(' '.join(v)+'\n')
 lines.append('end\n');dest=WORK/folder/'holster.smd';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(''.join(lines));return {'file':folder+'/holster.smd','triangles':tris,'bone':belt.nodes[bone][0],'translation':shift.tolist(),'source':'existing field holster and pistol; not a new design'}

def add_holster_qc(row):
 rel=row['qc'];text=(BASE/rel).read_text();old=units(text);block='$bodygroup "holster"\n{\n\nblank\nstudio "holster.smd"\n\n}\n\n';marker='// Skin families';assert text.count(marker)==1;text=text.replace(marker,block+marker,1);new=units(text);assert len(new)==len(old)+1;assert [u for u in new if not (u[0]=='bodygroup' and '"holster"' in u[1].splitlines()[0])]==old;dest=WORK/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(text);row['local_files'].append('holster.smd');row['expected_bodygroups']['holster']=2

def plain_vtf():
 # The existing field coat and trousers both use this exact RGBA cloth swatch.
 w=h=16;head=bytearray(80);struct.pack_into('<4sIIIHHIHH',head,0,b'VTF\0',7,2,80,w,h,0x300,1,0);struct.pack_into('<3f',head,32,.2,.2,.2);struct.pack_into('<fIBI',head,48,1.,0,1,0xffffffff);struct.pack_into('<BBH',head,61,0,0,1);return bytes(head)+bytes([82,97,89,255])*w*h

def camo_field(row):
 folder=row['folder'];records=[]
 for name in row['local_files']:
  if name!='body.smd' and not name.startswith('lo_'):continue
  m=Asset(folder+'/'+name,original=True);uv={};materials={};selected=0
  for ti,t in enumerate(m.tris):
   tile=(int(float(m.tokens[t[0]][7])*16),int(float(m.tokens[t[0]][8])*16));iscloth=(name=='body.smd' and tile==(2,0)) or (name.startswith('lo_') and tile==(2,2))
   if not iscloth:continue
   q=m.pos[t];normal=unit(np.cross(q[1]-q[0],q[2]-q[0]));axis=1 if abs(normal[0])>.65 else 0;materials[ti]='fld_cloth'
   for vi in t:uv[vi]=[m.pos[vi,axis]/24,m.pos[vi,2]/24]
   selected+=1
  assert selected>0;records.append(m.save(uv=uv,materials=materials));records[-1]['cloth_triangles_re_uv_mapped']=selected
 rel=row['qc'];text=(BASE/rel).read_text();before=units(text);oldsearch=row.get('cdmaterials_search_paths',[row['cdmaterials']]);last='$cdmaterials "'+oldsearch[-1]+'"';assert text.count(last)==1;text=text.replace(last,last+'\n\n$cdmaterials "models/gr/v35/h/fld/"',1);row['cdmaterials_search_paths']=oldsearch+['models/gr/v35/h/fld/']
 block='// Field cloth skins: 0 original plain, 1 existing cyborg woodland pattern\n\n$texturegroup "skinfamilies"\n{\n\n{ "fld_cloth" }\n{ "fld_wood" }\n\n}\n\n';marker='// Attachments and procedural bones';assert text.count(marker)==1;text=text.replace(marker,block+marker,1);after=units(text);filtered=[u for u in after if not(u[0]=='cdmaterials' and 'models/gr/v35/h/fld/' in u[1]) and u[0]!='texturegroup'];assert filtered==before
 dest=WORK/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(text);row['skin_families']=2;return records

if __name__=='__main__':
 ranks=[];holsters=[];camo=[]
 for row in INDEX['variants']:
  if row['folder'].startswith('modelsrc/cyb'):continue
  for name in row['local_files'].copy():
   mt=re.fullmatch(r'rank_(\d+)\.smd',name)
   if mt and int(mt[1])>=4:ranks.append(rank_raise(row['folder']+'/'+name))
  if row['folder'].endswith('/svc'):holsters.append(holster_for(row));add_holster_qc(row)
  elif row['folder'].endswith('/fld'):camo.extend(camo_field(row))
  print('HUMAN_REFINED',row['variant'],flush=True)
 assert len(ranks)==156 and len(holsters)==12 and len(camo)==30
 matdir=WORK/'addon/materials/models/gr/v35/h/fld';matdir.mkdir(parents=True,exist_ok=True);(matdir/'plain.vtf').write_bytes(plain_vtf())
 for name,tex in [('fld_cloth','models/gr/v35/h/fld/plain'),('fld_wood','models/gr/v35/cyb/wood/wood_tex00')]:
  (matdir/(name+'.vmt')).write_text('"VertexLitGeneric"\n{\n\n"$model" "1"\n"$basetexture" "'+tex+'"\n\n}\n')
 (WORK/'index.json').write_text(json.dumps(INDEX,ensure_ascii=False,indent=2)+'\n');write_report('human_refinement.json',{'rank_files':ranks,'holsters':holsters,'field_cloth':camo,'camouflage_source':'Exact existing cyborg woodland VTF, byte-identical','skin_order':['original plain','cyborg woodland'],'existing_bodygroup_indices_preserved':True,'holster_states':['blank','holster'],'bone_changes':0})
