"""Fit genuine restored star PLATES above actual fitted braid, while stems remain mounts.
Insignia counts, planar positions, original same-project star geometry and UV are retained.
Every per-star change is one translation along that owner's shoulder normal.
"""
from pathlib import Path
import sys,json,os,shutil,copy,collections
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';I=R/'rank_full';O=R/'rank_accepted'
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
ns={'__file__':str(P/'build_ranks_v2.py')};exec((P/'build_ranks_v2.py').read_text().split('plan=')[0],ns);frame=ns['frame'];points=ns['points']
if not O.exists():shutil.copytree(I,O,copy_function=os.link)
restoration={(r['family'],r['grade']):r for r in json.loads((P/'RANK_STAR_DETAIL_RESTORATION.json').read_text())};rows=[]
models=[m['model'] for m in json.loads((B/'MODELS.json').read_text()) if m['department']=='fg']
for ident in models:
 for family in ['fg','army']:
  blank=read_smd(B/'modelsrc'/ident/family/'rank_approved_V04_blank.smd');frames={s:frame(points(blank,s),s) for s in [-1,1]}
  for grade,k in [(9,4),(10,1),(11,2),(12,3)]:
   path=I/'modelsrc'/ident/family/f'project_f_rank_{grade:02d}.smd';d=read_smd(path);rr=restoration[family,grade];bodycount=rr['original_triangles']-rr['removed_decimated_star_triangles'];body=[t for m,t in d['triangles'][:bodycount]];pts=[tuple(map(float,v[1:4])) for tr in body for v in tr];bt=BVHTree.FromPolygons(pts,[tuple(range(i,i+3)) for i in range(0,len(pts),3)],all_triangles=True);details=[]
   for j,desc in enumerate(rr['details']):
    start=bodycount+j*desc['restored_symbol_triangles'];end=start+desc['restored_symbol_triangles'];tt=[t for m,t in d['triangles'][start:end]];a=np.array([[list(map(float,v[1:4])) for v in t] for t in tt]);flat=a.reshape(-1,3);_,iv=np.unique(np.round(flat,5),axis=0,return_inverse=True);par=list(range(iv.max()+1))
    def root(i):
     while par[i]!=i:par[i]=par[par[i]];i=par[i]
     return i
    def join(a,b):
     a,b=root(a),root(b)
     if a!=b:par[b]=a
    for x in iv.reshape(-1,3):join(x[0],x[1]);join(x[0],x[2])
    comp=collections.defaultdict(list)
    for n in range(len(tt)):comp[root(iv[n*3])].append(n)
    c,M,ext=frames[desc['side']];plate=max(comp.values(),key=lambda ix:float(np.ptp(((a[ix].reshape(-1,3)-c)@M)[:,:2],axis=0).prod()));assert len(plate)==38,(ident,family,grade,'canonical star plate topology',len(plate));N=M[:,2];gaps=[]
    for p in np.unique(np.round(a[plate].reshape(-1,3),6),axis=0):
     hit,no,ix,dist=bt.ray_cast(Vector(p+N*4),Vector(-N),8)
     if hit is not None:gaps.append(float(np.dot(p-np.array(hit),N)))
    assert gaps;lift=max(0.,.025-min(gaps));assert lift<.7,(ident,family,grade,lift)
    for _,tr in d['triangles'][start:end]:
     for v in tr:v[1:4]=[f'{x:.7f}' for x in np.array(list(map(float,v[1:4])))+N*lift]
    details.append({'side':desc['side'],'star_cluster':desc['original_star_cluster'],'plate_triangles':38,'mount_triangles':36,'minimum_actual_plate_vs_braid_gap_before_su':min(gaps),'rigid_outward_translation_su':lift,'minimum_actual_plate_vs_braid_gap_after_su':min(gaps)+lift})
   for dep in (['fg','orpo','gestapo','komitet'] if family=='fg' else ['army']):
    dd=copy.deepcopy(d);prefix={'orpo':'m04_orpo_s','gestapo':'m04_sec_s','komitet':'m04_sec_s'}.get(dep)
    if prefix:dd['triangles']=[(mat.replace('m04_fg_s',prefix),tr) for mat,tr in dd['triangles']]
    dest=O/'modelsrc'/ident/dep/path.name
    if dest.exists():dest.unlink()
    write_smd(dest,dd)
   rows.append({'model':ident,'family':family,'grade':grade,'details':details,'UV_topology_planar_placements_and_real_canonical_detail_preserved':True,'native_acceptance':False});print('STAR_PLATE_CLEARANCE',ident,family,grade,max(x['rigid_outward_translation_su'] for x in details),flush=True)
(P/'RANK_STAR_PLATE_CLEARANCE.json').write_text(json.dumps(rows,indent=2))
