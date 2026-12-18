from pathlib import Path
import sys,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix02');K=R/'kit';O=R/'band_trial';B=Path('/var/tmp/gr_uniform_fix01/candidate');sys.path.insert(0,str(K/'tools'));from smd_io_v26 import read_smd,weights
sys.path.insert(0,str(P));from skinning import pose_matrices,world

def pts(d):return np.array([[list(map(float,v[1:4])) for v in vs] for m,vs in d['triangles']])
def deform(d,T):
 p=pts(d).reshape(-1,3);out=np.zeros_like(p);group={i:[] for i in d['nodes']};j=0
 for mat,vs in d['triangles']:
  for v in vs:
   for i,w in weights(v):group[i].append((j,w))
   j+=1
 for i,rows in group.items():
  if not rows:continue
  ids=np.array([j for j,w in rows]);ws=np.array([w for j,w in rows]);out[ids]+=(p[ids]@T[i][:3,:3].T+T[i][:3,3])*ws[:,None]
 return out.reshape(-1,3,3)
reports=[]
idents=sorted({m['model'] for m in json.loads((K/'MODELS.json').read_text()) if m['model'].startswith('female')})
for ident in idents:
 upper=read_smd(B/'modelsrc'/ident/'fg/upper_long.smd');W=world(upper);a=W['ValveBiped.Bip01_R_UpperArm'][:3,3];ax=W['ValveBiped.Bip01_R_Forearm'][:3,3]-a;ax/=np.linalg.norm(ax);posed_upper={}
 for pose in ['rest','elbow','raised']:
  T=pose_matrices(upper,pose);p=deform(upper,T);bvh=BVHTree.FromPolygons(p.reshape(-1,3).tolist(),[tuple(range(i,i+3)) for i in range(0,len(p)*3,3)],all_triangles=True);posed_upper[pose]=(T,bvh)
 for dep in ['fg','orpo','gestapo','komitet','party']:
  name='band2.smd' if dep=='party' else 'armband.smd';orig=read_smd(B/'modelsrc'/ident/dep/name);d=read_smd(O/'modelsrc'/ident/dep/name);assert d['nodes']==orig['nodes']==upper['nodes'] and d['frames']==orig['frames'];p=pts(d);area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);assert np.isfinite(p).all() and area.min()>1e-10,(ident,dep,'geometry')
  err=max(abs(sum(w for i,w in weights(v))-1) for mat,vs in d['triangles'] for v in vs);assert err<2e-6
  row={'model':ident,'department':dep,'triangles':len(d['triangles']),'near_zero_triangles':0,'max_weight_sum_error':err}
  if dep!='party':
   assert len(d['triangles'])==len(orig['triangles']);max_uv=0
   for (m,vs),(om,ovs) in zip(d['triangles'],orig['triangles']):
    assert m==om
    for v,ov in zip(vs,ovs):max_uv=max(max_uv,max(abs(float(x)-float(y)) for x,y in zip(v[7:9],ov[7:9])))
   drift=float(np.max(np.abs((p-pts(orig))@ax)));assert drift<1.5e-6 and max_uv<1e-6;row.update(government_max_axial_drift_su=drift,government_max_UV_error=max_uv)
  else:assert len(d['triangles'])==len(orig['triangles'])*16
  if dep in ['fg','party']:
   checks=[]
   for pose,(T,bvh) in posed_upper.items():
    q=deform(d,T);assert np.isfinite(q).all();points=q.reshape(-1,3)[::max(1,len(q)*3//1500)];signed=[];distances=[]
    for point in points:
     co,no,ix,dist=bvh.find_nearest(Vector(point));signed.append(float(np.dot(point-np.array(co),np.array(no))));distances.append(float(dist))
    checks.append({'pose':pose,'sample_points':len(points),'minimum_signed_nearest_distance_su':min(signed),'samples_below_minus_0_05_su':sum(v<-.05 for v in signed),'max_nearest_distance_su':max(distances),'diagnostic_only_not_collision_certificate':True})
   row['diagnostic_pose_surface_samples']=checks
  reports.append(row)
 print('FEMALE_BAND_SOURCE_POSE_CHECK',ident,flush=True)
(P/'BAND_VALIDATION.json').write_text(json.dumps({'status':'ALL55_SOURCE_CHECKED_DIAGNOSTIC_POSE_SAMPLES_NOT_NATIVE_ACCEPTANCE','files':reports,'images_and_print_artwork_not_repainted':True,'government_UV_and_axial_height_preserved_with_serialisation_tolerance':True,'party_topology_densified_16x_UV_interpolated':True,'native_gmod_tested':False,'nearest_signed_distances_are_not_exhaustive_triangle_collision_detection':True},indent=2))
