"""Refine copied hair cards at actual hat contact; originals remain read-only.
Adaptive subdivision retains UV, material and interpolated skin weights. It lets
card interiors follow the rim instead of just tucking sparse corner vertices.
"""
from pathlib import Path
import sys,os,json,copy,hashlib
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';H=R/os.environ.get('HEAD_ROOT','head_dual_v8');ns={'__file__':str(P/'fit_headwear_dual.py')};exec((P/'fit_headwear_dual.py').read_text().split('mods=')[0],ns);read_smd=ns['read_smd'];write_smd=ns['write_smd'];normals=ns['remake_normals'];smooth=ns['smooth'];profiles=ns['PROFILES'];from smd_io_v26 import weights
rows=[]
def middle(a,b):
 n=(np.array(list(map(float,a[4:7])))+np.array(list(map(float,b[4:7]))))/2;n/=max(np.linalg.norm(n),1e-12);data=(np.array(list(map(float,a[1:9])))+np.array(list(map(float,b[1:9]))))/2;data[3:6]=n;w={}
 for v in [a,b]:
  for bone,value in weights(v):w[bone]=w.get(bone,0)+value*.5
 ww=sorted(w.items(),key=lambda q:-q[1]);return [str(ww[0][0])]+[f'{x:.7f}' for x in data]+[str(len(ww))]+[s for bone,value in ww for s in [str(bone),f'{value:.8f}']]
def subdivide(d):
 out=copy.deepcopy(d);out['triangles']=[]
 for mat,t in d['triangles']:
  todo=[(t,0)]
  while todo:
   tri,depth=todo.pop();p=np.array([list(map(float,v[1:4])) for v in tri]);lens=np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1);i=int(np.argmax(lens))
   if p[:,2].max()>65.0 and lens[i]>.48 and depth<10:
    j=(i+1)%3;k=(i+2)%3;mid=middle(tri[i],tri[j]);todo.extend([([tri[i],mid,tri[k]],depth+1),([mid,tri[j],tri[k]],depth+1)])
   else:out['triangles'].append((mat,tri))
 return out
for m in json.loads((B/'MODELS.json').read_text()):
 if m['department'] not in ['fg','party']:continue
 ident=m['model']
 if os.environ.get('MODELS') and ident not in os.environ['MODELS'].split(','):continue
 hg=next((g for g in m['bodygroups'] if g['name']=='Hair'),None)
 if not hg or not hg['states'][0]['file']:continue
 dep=m['department'];folder=(B/m['qc']).parent;root=H/'modelsrc'/ident/dep;sourcepath=folder/hg['states'][0]['file'];source=read_smd(sourcepath);sha=hashlib.sha256(sourcepath.read_bytes()).hexdigest();dense=subdivide(source);profile=profiles[ident]
 for hi,hat in enumerate(['hat_peaked','hat_cap','hat_beret'],1):
  d=copy.deepcopy(dense);target=read_smd(root/(hat+'_hair.smd'));vs=[tuple(map(float,v[1:4])) for _,tr in target['triangles'] for v in tr];bt=BVHTree.FromPolygons(vs,[tuple(range(i,i+3)) for i in range(0,len(vs),3)],all_triangles=True);hc=np.array([0.,-.65+profile[1],68.+profile[2]]);cache={};maxchange=0.;changed=0
  for _,tri in d['triangles']:
   for v in tri:
    key=tuple(v[1:4])
    if key not in cache:
     p=np.array(list(map(float,key)));q=p.copy();blend=float(smooth((p[2]-(65.45+profile[2]))/.55));ray=p-hc;length=np.linalg.norm(ray)
     if blend>0 and length>1e-6:
      hit,nn,ix,dist=bt.ray_cast(Vector(hc),Vector(ray/length),20)
      if hit is not None and length>dist-.24:q=p+(hc+ray/length*max(.1,dist-.24)-p)*blend
      roof,_,_,_=bt.ray_cast(Vector((q[0],q[1],80)),Vector((0,0,-1)),20)
      if roof is not None and q[2]>roof.z-.24:q[2]+=(roof.z-.24-q[2])*blend
     cache[key]=q;delta=float(np.linalg.norm(q-p));maxchange=max(maxchange,delta);changed+=int(delta>1e-7)
    v[1:4]=[f'{x:.7f}' for x in cache[key]]
  normals(d,dense);out=root/f'fix05_hair_hat{hi}.smd'
  if out.exists():out.unlink()
  write_smd(out,d);assert hashlib.sha256(sourcepath.read_bytes()).hexdigest()==sha;rows.append({'model':ident,'department':dep,'hat_copy':hat+'_hair.smd','hair_copy':out.name,'source_triangles':len(source['triangles']),'copy_triangles':len(d['triangles']),'max_contact_edge_before_mapping_su':.48,'max_local_copy_displacement_su':maxchange,'changed_unique_positions':changed,'source_unchanged_sha256':sha,'original_Hair_0_3_and_head_untouched':True,'UV_materials_and_interpolated_skinweights_preserved':True,'acceptance':'REQUIRES_INDIVIDUAL_VISUAL_AND_MOTION_REVIEW'});print('SUBDIVIDED_HAIR_COPY',ident,dep,hi,len(d['triangles']),maxchange,flush=True)
 (P/'HEADWEAR_DUAL_SUBDIVIDED_HAIR_FIT.json').write_text(json.dumps(rows,indent=2))
print('SUBDIVIDED_HAIR_COPIES_COMPLETE',len(rows),flush=True)
