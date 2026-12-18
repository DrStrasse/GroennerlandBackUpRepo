from pathlib import Path
import sys,json,re,os,shutil,hashlib,collections,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path('/var/tmp/gr_uniform_fix01');B=R/'baseline';K=R/'candidate';P=Path(__file__).resolve().parent
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,header,weights
sys.path.insert(0,str(P));from skinning import world
if not K.exists():shutil.copytree(B,K,copy_function=os.link)
report=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,s):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_text(s)
def save(p,d):
 s=header(d)+['triangles']
 for mat,vs in d['triangles']:s+=[mat]+[' '.join(v) for v in vs]
 put(p,'\n'.join(s+['end'])+'\n')
def record(p,**kw):report.append(dict(path=p.relative_to(K).as_posix(),baseline_sha256=sha(B/p.relative_to(K)) if (B/p.relative_to(K)).exists() else None,sha256=sha(p),**kw))
models=json.loads((B/'MODELS.json').read_text())
# Exact connected component removal, selected by button-sized isolated material islands.
for p in sorted((B/'modelsrc').glob('*/*/*.smd')):
 if p.name not in ['upper_long.smd','upper_short.smd','finish_A.smd','finish_B.smd']:continue
 d=read_smd(p);adj=collections.defaultdict(list)
 for i,(mat,vs) in enumerate(d['triangles']):
  for v in vs:adj[(mat,*v[1:4])].append(i)
 seen=set();buttons=[]
 for i,(mat,vs) in enumerate(d['triangles']):
  if i in seen:continue
  todo=[i];seen.add(i);comp=[]
  while todo:
   j=todo.pop();comp.append(j)
   for v in d['triangles'][j][1]:
    for k in adj[(mat,*v[1:4])]:
     if k not in seen:seen.add(k);todo.append(k)
  a=np.array([list(map(float,v[1:4])) for j in comp for v in d['triangles'][j][1]]);ext=np.ptp(a,axis=0);c=a.mean(0)
  if len(comp)==44 and ext.max()<.7 and abs(c[0])<.7:buttons.append((c[2],comp,ext.tolist()))
 if len(buttons)<3:continue
 buttons.sort();z,remove,extent=buttons[0];assert 30<z<42,(p,z)
 old=d['triangles'];d['triangles']=[t for i,t in enumerate(old) if i not in set(remove)];assert len(old)-len(d['triangles'])==44
 dest=K/p.relative_to(B);save(dest,d);record(dest,fix='remove_only_lowest_isolated_button',removed_triangles=44,center_z=z,component_extent=extent,all_other_triangle_rows_unchanged=True)
# Per-head lens registration; nose clearance and temple width measured on each native head.
for root in sorted((B/'modelsrc').glob('female_*')):
 q=next((root/'fg').glob('*.qc'));eye=np.array([list(map(float,m)) for m in re.findall(r'eyeball\s+"[^"]+"\s+"[^"]+"\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)',q.read_text())]).mean(0)
 hd=read_smd(root/'common/head.smd');head=np.array([list(map(float,v[1:4])) for mat,vs in hd['triangles'] if not any(x in mat for x in ['hair','mouth','eyeball','iris']) for v in vs]);temple=head[(abs(head[:,2]-eye[2])<1.3)&(head[:,1]<eye[1]+3)&(head[:,1]>eye[1]-.2)]
 # Nose bridge surface at lens centre + .45 model units, not a generic head-bone offset.
 nose=head[(abs(head[:,0]-eye[0])<.46)&(abs(head[:,2]-(eye[2]+.45))<.6)]
 nose_y=float(np.percentile(nose[:,1],8)) if len(nose) else eye[1]-.8
 target_y=min(eye[1]-.75,nose_y-.16)
 for kind in ['oval','round','dark']:
  src=root/('common/gl_'+kind+'.smd');d=read_smd(src);lens=np.array([list(map(float,v[1:4])) for mat,vs in d['triangles'] if mat=='gl_lens' for v in vs]);allp=np.array([list(map(float,v[1:4])) for mat,vs in d['triangles'] for v in vs]);c=(lens.min(0)+lens.max(0))/2
  width=np.percentile(abs(temple[:,0]-eye[0]),96) if len(temple) else 3.2;sx=float(np.clip((width+.08)/max(abs(allp[:,0])),.95,1.25));shift=np.array([eye[0],target_y-c[1],eye[2]-c[2]])
  for mat,vs in d['triangles']:
   for v in vs:
    p=np.array(list(map(float,v[1:4])));p[0]*=sx;p+=shift;n=np.array(list(map(float,v[4:7])));n[0]/=sx;n/=np.linalg.norm(n);v[1:7]=[f'{x:.6f}' for x in (*p,*n)]
  dest=K/src.relative_to(B);save(dest,d);record(dest,fix='female_glasses_per_head_eye_nose_temple_fit',eye_center=eye.tolist(),nose_bridge_y=nose_y,lens_y=target_y,scale_x=sx,translation=shift.tolist(),uv_topology_weights_preserved=True)
# PARTY cloth only. VMT multiplier leaves source pixels and all armband artwork untouched.
cloth=set()
for root in (B/'modelsrc').iterdir():
 p=root/'party/upper_long.smd'
 if p.exists():cloth.update(mat for mat,vs in read_smd(p)['triangles'])
for name in cloth:
 p=K/'addon/materials/models/gr/uniform_v04_compile'/(name+'.vmt');s=p.read_text();assert '$color' not in s.lower();s=s.rsplit('}',1)[0]+' "$color2" "[0.88 0.88 0.88]"\n}\n';put(p,s);record(p,fix='party_cloth_only_slight_darken',linear_color2=[.88,.88,.88])
# PARTY band1 compatibility slot now points at corrected band2, without renumbering groups.
for m in models:
 if m['department']!='party':continue
 q=K/m['qc'];s=q.read_text();assert 'studio "band1.smd"' in s;s=s.replace('studio "band1.smd"','studio "band2.smd"');put(q,s);record(q,fix='discard_rejected_first_party_band_keep_indices')
 g=next(g for g in m['bodygroups'] if g['name']=='armband');g['states'][0]['file']='band2.smd';g['states'][0]['label']='second_band_compatibility_alias';g['states'][1]['label']='second_band';put(q.parent/'BODYGROUPS.json',json.dumps(m,ensure_ascii=False,indent=2))
# Transfer female band skinning from the actual sleeve surface; modest outward collision correction.
if os.environ.get('EXPERIMENTAL_BANDS')=='1':
 for root in sorted((K/'modelsrc').glob('female_*')):
  for dep in ['fg','orpo','gestapo','komitet','party']:
   folder=root/dep;upper=read_smd(folder/'upper_long.smd');W=world(upper);nodes=upper['nodes'];sel=[]
   for mat,vs in upper['triangles']:
    pp=np.array([list(map(float,v[1:4])) for v in vs]);arm=sum(w for v in vs for i,w in weights(v) if any(t in nodes[i][0] for t in ['R_UpperArm','R_Forearm','R_Clavicle','R_Shoulder','R_Elbow']))/3
    if arm>.45 and pp[:,0].mean()<-3.8:sel.append(vs)
   vv=[tuple(map(float,v[1:4])) for vs in sel for v in vs];bvh=BVHTree.FromPolygons(vv,[tuple(range(i,i+3)) for i in range(0,len(vv),3)],all_triangles=True);assert sel
   name='band2.smd' if dep=='party' else 'armband.smd';dest=folder/name;d=read_smd(dest);cache={};maxshift=0;changed=0
   for mat,vs in d['triangles']:
    for v in vs:
     key=tuple(v[1:4])
     if key not in cache:
      p=np.array(list(map(float,v[1:4])));hit,no,ix,dist=bvh.find_nearest(Vector(p));assert hit is not None
      # Preserve band layout/height; only lift penetrating shell points away from the sleeve.
      hit=np.array(hit);no=np.array(no);signed=float(np.dot(p-hit,no));delta=no*max(0,.07-signed) if dist<.65 else np.zeros(3);delta*=min(1.,.28/max(np.linalg.norm(delta),1e-10));new=p+delta;maxshift=max(maxshift,float(np.linalg.norm(delta)))
      tr=sel[ix];a,b,c=np.array([list(map(float,w[1:4])) for w in tr]);ab=b-a;ac=c-a;h=hit-a;den=np.dot(ab,ab)*np.dot(ac,ac)-np.dot(ab,ac)**2
      v1=(np.dot(ac,ac)*np.dot(h,ab)-np.dot(ab,ac)*np.dot(h,ac))/den if abs(den)>1e-12 else 0;v2=(np.dot(ab,ab)*np.dot(h,ac)-np.dot(ab,ac)*np.dot(h,ab))/den if abs(den)>1e-12 else 0;ww=np.maximum([1-v1-v2,v1,v2],0);ww/=sum(ww);skin=collections.defaultdict(float)
      for coeff,tv in zip(ww,tr):
       for bone,w in weights(tv):skin[bone]+=coeff*w
      skin=sorted(skin.items(),key=lambda t:-t[1])[:3];total=sum(w for i,w in skin);skin=[(i,w/total) for i,w in skin];cache[key]=(new,skin)
     new,skin=cache[key];v[0]=str(skin[0][0]);v[1:4]=[f'{x:.6f}' for x in new];v[9:]=[str(len(skin))]+[token for i,w in skin for token in [str(i),f'{w:.8f}']];changed+=1
   save(dest,d);record(dest,fix='female_band_surface_skin_transfer_bounded_clearance',max_position_delta_su=maxshift,vertices_sampled=len(cache),uv_materials_triangle_order_preserved=True,fit_status='FIRST_PASS_REQUIRES_POSED_RENDER_REVIEW_NOT_FINAL')
put(K/'MODELS.json',json.dumps(models,ensure_ascii=False,indent=2))
(P/'BUILD_REPORT.json').write_text(json.dumps({'baseline_commit':'93071abc70a78f71b7b0e807070ba7471507e946','changes':report,'pending':['female_band_geometry_and_skinning','female_project_epaulettes_replacement','female_army_module','posed_visual_approval_band_fit','per_head_eyewear_visual_review'],'native_gmod_tested':False},ensure_ascii=False,indent=2));print('FIX_FIRST_PASS_BUILT',len(report),flush=True)
