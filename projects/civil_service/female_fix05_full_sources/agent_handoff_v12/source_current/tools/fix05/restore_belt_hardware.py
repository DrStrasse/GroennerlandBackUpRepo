"""Keep the owner's original buckle frame, faceplate and diamond geometrically intact.
Translate these three genuine disconnected parts together onto the fitted strap.
Do not reproject individual hardware vertices onto cloth (that hides the relief).
"""
from pathlib import Path
import sys,json,collections,copy,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';O=R/'belt_accepted'
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd,weights
ns={'__file__':str(P/'fit_waist_final.py')};exec((P/'fit_waist_final.py').read_text().split('rows=[]')[0],ns);skin=ns['skin']
an={'__file__':str(P/'audit_waist_fit.py')};exec((P/'audit_waist_fit.py').read_text().split('models=')[0],an)
rows=[]
for m in json.loads((B/'MODELS.json').read_text()):
 if m['department'] not in ['fg','party']:continue
 ident=m['model'];dep=m['department'];folder=(B/m['qc']).parent;src=read_smd(folder/'belt.smd');d=read_smd(R/'belt_final_pose/modelsrc'/ident/dep/'belt.smd');a=np.array([[list(map(float,v[1:4])) for v in tr] for mat,tr in src['triangles']]);p=a.reshape(-1,3);_,iv=np.unique(np.round(p,4),axis=0,return_inverse=True);par=list(range(iv.max()+1))
 def root(i):
  while par[i]!=i:par[i]=par[par[i]];i=par[i]
  return i
 def join(i,j):
  i,j=root(i),root(j)
  if i!=j:par[j]=i
 for t in iv.reshape(-1,3):join(t[0],t[1]);join(t[0],t[2])
 groups=collections.defaultdict(list)
 for i in range(len(a)):groups[root(iv[i*3])].append(i)
 hardware=[]
 for ix in groups.values():
  pts=a[ix].reshape(-1,3)
  if np.abs(pts[:,0]).max()<1.5 and pts[:,1].min()<-7.3:hardware+=ix
 assert len(hardware)==324,(ident,dep,len(hardware));hw=set(hardware);strip=[tr for i,(mat,tr) in enumerate(d['triangles']) if i not in hw];v=[tuple(map(float,v[1:4])) for tr in strip for v in tr];bt=BVHTree.FromPolygons(v,[tuple(range(i,i+3)) for i in range(0,len(v),3)],all_triangles=True);z=float(np.mean(a[hardware].reshape(-1,3)[:,2]));origin=Vector((0,-.2,z));direction=Vector((0,-1,0));last=None;travel=0.
 for _ in range(20):
  hit,n,i,dist=bt.ray_cast(origin+direction*travel,direction,20-travel)
  if hit is None:break
  last=hit;travel+=dist+.0001
 assert last is not None;hwpts=a[hardware].reshape(-1,3);dy=float(last.y-.025-hwpts[:,1].max());shift=np.array([0.,dy,0.]);center=(hwpts.min(0)+hwpts.max(0))/2+shift
 # One surface-derived binding for the complete buckle assembly, preserving relief ordering in motion.
 u=read_smd(folder/'upper_long.smd');utri=[t for _,t in u['triangles']];up=[tuple(map(float,v[1:4])) for t in utri for v in t];ut=BVHTree.FromPolygons(up,[tuple(range(i,i+3)) for i in range(0,len(up),3)],all_triangles=True);h,n,ix,dist=ut.find_nearest(Vector(center));ws=skin(utri[ix],np.array(h))
 # Preserve the complete assembly under all five diagnostic waist constraints.
 pose_spec={'rest':(0,'X'),'forward25':(25,'X'),'back15':(-15,'X'),'side20':(20,'Y'),'twist25':(25,'Z')};trees={p:an['surftree'](u,p) for p in pose_spec};pivot=an['world'](u)['ValveBiped.Bip01_Spine'][:3,3];ww=sum(w for i,w in ws if i!=0);hp=np.unique(np.round(hwpts,6),axis=0);extra=0.
 for iteration in range(8):
  worst=1e9
  for pose,(angle,axis) in pose_spec.items():
   rot=np.array(an['Matrix'].Rotation(math.radians(angle),3,axis));qq=hp+shift;posed=qq+ww*((qq-pivot)@rot.T+pivot-qq)
   for pp in posed:worst=min(worst,an['radial_gap'](trees[pose],pp))
  if worst>=.055:break
  step=min(.15,(.075-worst)/.75);shift[1]-=step;extra+=step
 assert extra<.55,(ident,dep,'excessive rigid buckle standoff',extra)
 for i in hardware:
  mat,tt=src['triangles'][i];nt=copy.deepcopy(tt)
  for v in nt:
   q=np.array(list(map(float,v[1:4])))+shift;v[1:4]=[f'{x:.7f}' for x in q];v[0]=str(ws[0][0]);v[9:]=[str(len(ws))]+[x for j,w in ws for x in [str(j),f'{w:.8f}']]
  d['triangles'][i]=(mat,nt)
 dest=O/'modelsrc'/ident/dep/'belt.smd';dest.parent.mkdir(parents=True,exist_ok=True);write_smd(dest,d);rows.append({'model':ident,'department':dep,'original_hardware_triangle_count':324,'extra_rigid_front_clearance_su':extra,'min_hardware_radial_gap_in_five_poses_su':worst,'original_hardware_positions_preserved_up_to_single_translation_su':shift.tolist(),'original_hardware_normals_UV_materials_retained':True,'hardware_binding':'one common surface-derived <=3-bone binding for frame/plate/diamond','strap_geometry_unchanged_from_pose_clearance_fit':True,'owner_holsters_changed':False});print('BELT_HARDWARE_RESTORED',ident,dep,dy,flush=True)
(P/'BELT_HARDWARE_PRESERVATION.json').write_text(json.dumps(rows,indent=2))
