"""Actual skeletal-LBS animated garment/board support, not a common rigid transform.
Author-generated shoulder motion clips sampled at nine frames each. Retains failed
contact findings. Clips are diagnostics, not imported Source game locomotion.
"""
import bpy,sys,json,math,ast,hashlib,collections
from pathlib import Path
import numpy as np
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,write_smd,weights
Q=R/'reports/v30';O=R/'staging/v30_shoulder_animations';O.mkdir(parents=True,exist_ok=True);S=R/'staging/v20/modelsrc/humans/male_04/sec';base=read_smd(S/'office/body.smd');nodes=base['nodes'];rest=base['frames'][0];names={n:i for i,(n,p) in nodes.items()};local={};glob={}
for i,v in rest.items():local[i]=Matrix.Translation(Vector(v[:3]))@__import__('mathutils').Euler(v[3:],'XYZ').to_matrix().to_4x4()
def globalize(ls):
 out={}
 def solve(i):
  if i not in out:out[i]=solve(nodes[i][1])@ls[i] if nodes[i][1]>=0 else ls[i]
  return out[i]
 for i in nodes:solve(i)
 return out
glob=globalize(local);inv={i:m.inverted() for i,m in glob.items()}
clips={
 'arms_down':{'L_UpperArm':[((0,1,0),35)],'R_UpperArm':[((0,1,0),-35)]},
 'arms_overhead':{'L_Clavicle':[((0,1,0),-12)],'R_Clavicle':[((0,1,0),12)],'L_UpperArm':[((0,1,0),-95)],'R_UpperArm':[((0,1,0),95)]},
 'forward_reach':{'L_UpperArm':[((1,0,0),-75),((0,1,0),18)],'R_UpperArm':[((1,0,0),-75),((0,1,0),-18)],'L_Forearm':[((1,0,0),-30)],'R_Forearm':[((1,0,0),-30)]},
 'torso_twist':{'Spine1':[((0,0,1),18)],'Spine2':[((0,0,1),18)],'L_Clavicle':[((0,1,0),-10)],'R_UpperArm':[((0,1,0),25)]},
 'natural_crouch':{'L_Thigh':[((1,0,0),-50)],'R_Thigh':[((1,0,0),-50)],'L_Calf':[((1,0,0),85)],'R_Calf':[((1,0,0),85)],'Spine':[((1,0,0),20)],'L_UpperArm':[((1,0,0),-35)],'R_UpperArm':[((1,0,0),-35)]}}
poses=[]
for label,angles in clips.items():
 frames={}
 for f in range(9):
  strength=math.sin(math.pi*f/8);ls={i:m.copy() for i,m in local.items()}
  for suffix,rotations in angles.items():
   i=names['ValveBiped.Bip01_'+suffix];delta=Matrix.Identity(4)
   for axis,deg in rotations:
    ax=glob[i].to_3x3().inverted()@Vector(axis);delta=delta@Quaternion(ax.normalized(),math.radians(deg*strength)).to_matrix().to_4x4()
   ls[i]=ls[i]@delta
  if label=='natural_crouch':i=names['ValveBiped.Bip01_Pelvis'];ls[i].translation.z-=8*strength
  frames[f]={i:[*m.translation,*m.to_euler('XYZ')] for i,m in ls.items()};gp=globalize(ls);trans={i:np.array(gp[i]@inv[i],dtype=float) for i in gp};poses.append((label,f,trans))
 write_smd(O/('qa_'+label+'.smd'),{'nodes':nodes,'frames':frames,'triangles':[]})
def mesh(ts):
 ps=[];ws=[];faces=[]
 for m,vs in ts:
  a=len(ps);faces.append((a,a+1,a+2))
  for v in vs:ps.append([*map(float,v[1:4]),1]);ws.append(weights(v))
 return np.array(ps),ws,faces
def pose_points(points,ws,trans):
 out=np.zeros((len(points),3))
 for b in nodes:
  indices=[];values=[]
  for i,ww in enumerate(ws):
   for bone,w in ww:
    if b==bone:indices.append(i);values.append(w)
  if indices:out[indices]+=(points[indices]@trans[b].T)[:,:3]*np.array(values)[:,None]
 return out
records=[];coverage=[]
for role in ['office','parade']:
 body=read_smd(S/role/'body.smd');pts,ws,allfaces=mesh(body['triangles']);bodyvec=[Vector(p[:3]) for p in pts];faces=[]
 for face in allfaces:
  a,b,c=[bodyvec[i] for i in face];center=(a+b+c)/3;n=(b-a).cross(c-a)
  if 2.5<abs(center.x)<10 and .2<center.y<3.5 and 58<center.z<65 and n.normalized().z>.15:faces.append(face)
 assert faces;bvh=BVHTree.FromPolygons(bodyvec,faces,all_triangles=True);probes={}
 for rank in [0,3,6,9,12,13,16]:
  d=read_smd(S/role/f'rank_{rank:02d}.smd');field=[]
  if rank<13:
   flats=list(json.loads((R/f'compile/v15/modelsrc/humans/male_04/sec/{role}/export_report.json').read_text())['flat_colors'])
   field=[t for t in d['triangles'] if flats[int(float(t[1][0][8])*16)*16+int(float(t[1][0][7])*16)]==('V08_SEC_FIELD' if rank<9 else 'V10_CLOTH_SEC')]
  else:
   text=(R/'scripts/repair_rank_stripes_v26.py').read_text()
   for node in ast.parse(text).body:
    if isinstance(node,ast.FunctionDef) and node.name=='components':exec(ast.get_source_segment(text,node))
   field=[t for part in components(d['triangles']) if len(part)==2504 for t in part]
  samples=[]
  for m,vs in field:
   a,b,c=[Vector(tuple(map(float,v[1:4]))) for v in vs];n=(b-a).cross(c-a).normalized()
   if n.z>-.25:continue
   p=(a+b+c)/3;h,normal,ii,dist=bvh.find_nearest(p)
   if h is None:continue
   aa,bb,cc=[bodyvec[i] for i in faces[ii]];bc=barycentric_transform(h,aa,bb,cc,Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)));ww=weights(vs[0]);assert all(weights(v)==ww for v in vs);samples.append((p,ww,faces[ii],bc))
  assert samples;probes[rank]=samples
 # Exact shoulder-patch geometry/weights hash gives actual department coverage,
 # rather than asserting that identity filename changes are motion tests.
 def patchsig(path):
  ts=read_smd(path)['triangles'];ls=[]
  for m,vs in ts:
   p=[Vector(tuple(map(float,v[1:4]))) for v in vs];center=sum(p,Vector())/3;n=(p[1]-p[0]).cross(p[2]-p[0])
   if 2.5<abs(center.x)<10 and .2<center.y<3.5 and 58<center.z<65 and n.normalized().z>.15:ls.append(tuple(tuple(v[:7]+v[9:]) for v in vs))
  return hashlib.sha256(repr(sorted(ls)).encode()).hexdigest()
 ref=patchsig(S/role/'body.smd')
 for dept in ['army','fg','orpo','sec']:coverage.append({'role':role,'department':dept,'shoulder_patch_exactly_same_as_tested_SEC':patchsig(S.parent/dept/role/'body.smd')==ref})
 for label,f,trans in poses:
  posed=pose_points(pts,ws,trans)
  for rank,samples in probes.items():
   gaps=[];drifts=[]
   for p,ww,face,bc in samples:
    q=sum((Vector((trans[b]@np.r_[p,1])[:3])*w for b,w in ww),Vector());a,b,c=[Vector(posed[i]) for i in face];h=a*bc.x+b*bc.y+c*bc.z;n=(b-a).cross(c-a).normalized();delta=q-h;gap=delta.dot(n);drift=(delta-n*gap).length;gaps.append(gap);drifts.append(drift)
   penetrations=sum(g<-.03 and t<.25 for g,t in zip(gaps,drifts));lost=sum(t>=.25 for t in drifts);records.append({'role':role,'rank':rank,'clip':label,'frame':f,'samples':len(samples),'signed_support_gap_min':min(gaps),'signed_support_gap_max':max(gaps),'max_tangential_drift':max(drifts),'near_correspondence_penetration_samples':penetrations,'lost_support_correspondence_samples':lost,'pass':not penetrations and not lost and max(gaps)<.15})
  print('V30_SHOULDER_POSE_SAMPLED',role,label,f,flush=True)
(Q/'shoulder_motion_tests.json').write_text(json.dumps({'method':'Actual FK/LBS of garment vs board; rest garment-triangle material points tracked through authored clip frames. Local signs invalid when tangential drift >=.25; counted as failure, not ignored.','author_clips':list(clips),'frames_per_clip':9,'coverage':coverage,'results':records,'all_pass':all(r['pass'] for r in records),'game_animation_clips_used':False,'full_volume_collision_test':False,'compiled':False,'runtime_accepted':False},indent=2));print('V30_ANIMATED_SHOULDER_SUPPORT_TESTS_COMPLETE',sum(x['pass'] for x in records),'/',len(records),flush=True)
