"""Explicit restoration of decimated stars, using ONLY genuine same-family project stars.
The 09..12 donor boards/braid/fasteners, counts and 2D placements remain authentic.
Not an exact-byte donor copy: the repair is disclosed with provenance and fingerprints.
No male donor file is modified. No mirrored insignia or invented rank pattern.
"""
from pathlib import Path
import sys,copy,json,hashlib
import numpy as np
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';O=R/'rank_star_restored'
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
# Read only pure fitting helpers, not the builder's generation loop.
ns={'__file__':str(P/'build_ranks_v2.py')};exec((P/'build_ranks_v2.py').read_text().split('plan=')[0],ns);frame=ns['frame'];points=ns['points']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clusters(p,k):
 centers=[p[np.argmin(p[:,0])]]
 for _ in range(1,k):centers.append(p[np.argmax(np.min(np.linalg.norm(p[:,None,:]-np.array(centers)[None,:,:],axis=2),axis=1))])
 centers=np.array(centers)
 for _ in range(50):
  lab=np.argmin(np.linalg.norm(p[:,None,:]-centers[None,:,:],axis=2),axis=1);new=np.array([p[lab==i].mean(0) for i in range(k)]);assert np.isfinite(new).all()
  if np.max(np.abs(new-centers))<1e-9:break
  centers=new
 return lab
rows=[]
for family in ['fg','army']:
 D=R/'donor_FIX02/modelsrc/male_04/fg' if family=='fg' else R/'donor_V35/v35/modelsrc/h/m04/army/svc';blank=read_smd(D/'rank_00.smd');canonical=read_smd(D/'rank_07.smd');frames={s:frame(points(blank,s),s) for s in [-1,1]}
 for grade,k in [(9,4),(10,1),(11,2),(12,3)]:
  src=read_smd(D/f'rank_{grade:02d}.smd');out=copy.deepcopy(src);removed=set();added=[];details=[]
  for side in [-1,1]:
   c,M,ext=frames[side]
   is_star=lambda tr,uv:all(abs(float(v[7])-uv)<1e-6 and abs(float(v[8])-.09375)<1e-6 for v in tr) and np.mean([float(v[1])*side for v in tr])>5
   inds=[i for i,(_,tr) in enumerate(src['triangles']) if is_star(tr,.34375)];assert inds,(family,grade,side,'no source stars')
   old=np.array([[list(map(float,v[1:4])) for v in src['triangles'][i][1]] for i in inds]);local=(old-c)@M;labels=clusters(local[:,:,:2].mean(1),k)
   # Canonical rank07 has two genuine small stars, including their genuine mounting stems.
   ct=[(mat,tr) for mat,tr in canonical['triangles'] if is_star(tr,.09375)];cp=np.array([[list(map(float,v[1:4])) for v in tr] for mat,tr in ct]);cl=(cp-c)@M;clevel=clusters(cl[:,:,:2].mean(1),2);sel=next(i for i in range(2) if cl[clevel==i,:,1].mean()==min(cl[clevel==j,:,1].mean() for j in range(2)));ci=np.where(clevel==sel)[0];template=[ct[i] for i in ci];tl=cl[ci];tflat=tl.reshape(-1,3);tcenter=(tflat[:,:2].min(0)+tflat[:,:2].max(0))/2;tsize=np.ptp(tflat[:,:2],axis=0);tbottom=tflat[:,2].min()
   bodypts=np.array([list(map(float,v[1:4])) for i,(mat,tr) in enumerate(src['triangles']) if i not in inds for v in tr if float(v[1])*side>2.8]);top=float(((bodypts-c)@M)[:,2].max())
   for j in range(k):
    op=local[labels==j].reshape(-1,3);lo=op.min(0);hi=op.max(0);center=(lo[:2]+hi[:2])/2;size=hi[:2]-lo[:2];scale=float(np.clip(np.max(size/tsize),.5,1.8));bottom=max(float(lo[2]),top+.025)
    for mat,tr in template:
     nt=copy.deepcopy(tr)
     for v in nt:
      p=np.array(list(map(float,v[1:4])));q=(p-c)@M;q[:2]=(q[:2]-tcenter)*scale+center;q[2]=(q[2]-tbottom)*scale+bottom;q=c+M@q;v[1:4]=[f'{x:.7f}' for x in q];v[7:9]=['0.343750','0.093750']
     added.append((src['triangles'][inds[0]][0],nt))
    details.append({'side':side,'original_star_cluster':j,'source_local_center_xy':center.tolist(),'canonical_uniform_scale':scale,'restored_symbol_triangles':len(template),'actual_palette_UV':[.34375,.09375],'bottom_placed_above_actual_braid_top_su':bottom-top})
   removed.update(inds)
  out['triangles']=[t for i,t in enumerate(src['triangles']) if i not in removed]+added;dest=O/family/f'rank_{grade:02d}.smd';dest.parent.mkdir(parents=True,exist_ok=True);write_smd(dest,out);rows.append({'family':family,'grade':grade,'original_donor_sha256':sha(D/f'rank_{grade:02d}.smd'),'canonical_same_family_rank07_sha256':sha(D/'rank_07.smd'),'original_triangles':len(src['triangles']),'restored_triangles':len(out['triangles']),'removed_decimated_star_triangles':len(removed),'all_nonstar_triangles_byte_token_unchanged':out['triangles'][:len(src['triangles'])-len(removed)]==[t for i,t in enumerate(src['triangles']) if i not in removed],'star_count_per_shoulder':k,'mirroring':False,'details':details,'status':'EXPLICIT_SYMBOL_RESTORATION_REQUIRES_VISUAL_APPROVAL_NOT_EXACT_DONOR_COPY'});print('RESTORED_PROJECT_STARS',family,grade,len(removed),len(added),flush=True)
(P/'RANK_STAR_DETAIL_RESTORATION.json').write_text(json.dumps(rows,indent=2))
