"""Independent FK/LBS sampling of final serialized sources. Diagnostic motions,
not game clips. Does not claim native compilation, exhaustive collisions or engine parity.
"""
from pathlib import Path
import sys,json,math,re,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
sys.path.insert(0,str(Path(__file__).parent));from v35_final_common import *
from smd_io_v26 import read_smd
POSEDIR=Path('/var/tmp/gr36/posed');POSEDIR.mkdir(exist_ok=True)
CLIPS={
 'down':{'L_UpperArm':[('y',35)],'R_UpperArm':[('y',-35)]},
 'up':{'L_Clavicle':[('y',-12)],'R_Clavicle':[('y',12)],'L_UpperArm':[('y',-95)],'R_UpperArm':[('y',95)]},
 'reach':{'L_UpperArm':[('x',-75),('y',18)],'R_UpperArm':[('x',-75),('y',-18)],'L_Forearm':[('x',-30)],'R_Forearm':[('x',-30)]},
 'twist':{'Spine1':[('z',18)],'Spine2':[('z',18)],'L_Clavicle':[('y',-10)],'R_UpperArm':[('y',25)]},
 'crouch':{'L_Thigh':[('x',-50)],'R_Thigh':[('x',-50)],'L_Calf':[('x',85)],'R_Calf':[('x',85)],'Spine':[('x',20)],'L_UpperArm':[('x',-35)],'R_UpperArm':[('x',-35)]}}
def local_frames(frame):
 out={}
 for i,v in frame.items():
  t=np.eye(4);t[:3,:3]=Rotation.from_euler('xyz',v[3:]).as_matrix();t[:3,3]=v[:3];out[i]=t
 return out
def globalize(nodes,ls):
 out={}
 def solve(i):
  if i not in out:out[i]=solve(nodes[i][1])@ls[i] if nodes[i][1]>=0 else ls[i]
  return out[i]
 for i in nodes:solve(i)
 return out
def diagnostic_poses(rel):
 d=read_smd(path(rel));nodes=d['nodes'];ls=local_frames(d['frames'][0]);bind=globalize(nodes,ls);inv={i:np.linalg.inv(v) for i,v in bind.items()};cyb=any(n.startswith('NPCMedium-') for n,p in nodes.values());names={n:i for i,(n,p) in nodes.items()};out=[('rest',0,np.repeat(np.eye(4)[None],len(nodes),axis=0))]
 for clip,targets in CLIPS.items():
  for f in range(9):
   strength=math.sin(math.pi*f/8);posed={i:t.copy() for i,t in ls.items()}
   for suffix,rots in targets.items():
    n='NPCMedium-'+suffix.replace('L_','L-').replace('R_','R-').replace('UpperArm','Upperarm') if cyb else 'ValveBiped.Bip01_'+suffix
    # Actual cyborg spelling uses Upperarm/Forearm with an uppercase A in bone list.
    if n not in names:
     matches=[k for k in names if k.lower()==n.lower()];assert len(matches)==1,(n,matches);n=matches[0]
    i=names[n]
    for axis,degrees in rots:
     v=np.eye(3)['xyz'.index(axis)];ax=bind[i][:3,:3].T@v;posed[i][:3,:3]=posed[i][:3,:3]@Rotation.from_rotvec(ax*math.radians(degrees*strength)).as_matrix()
   if clip=='crouch':i=names['NPCMedium-Pelvis' if cyb else 'ValveBiped.Bip01_Pelvis'];posed[i][2,3]-=8*strength
   gp=globalize(nodes,posed);out.append((clip,f,np.array([gp[i]@inv[i] for i in range(len(nodes))])))
 return nodes,out

def lbs(m,trans):
 out=np.zeros_like(m.pos)
 for b in np.where(np.any(m.W>1e-8,axis=0))[0]:
  mask=m.W[:,b]>1e-8;out[mask]+=(m.pos[mask]@trans[b,:3,:3].T+trans[b,:3,3])*m.W[mask,b,None]
 return out

def inspect_mesh(rel,poses,tag):
 m=Asset(rel);orig=Asset(rel,True) if (BASE/rel).exists() else None
 if orig:assert m.nodes==orig.nodes;assert m.lines[:m.lineids[0]-1]==orig.lines[:orig.lineids[0]-1]
 assert np.isfinite(m.pos).all() and np.isfinite(m.W).all();assert np.max(np.abs(m.W.sum(1)-1))<3e-6;assert np.max((m.W>1e-7).sum(1))<=3
 basearea=np.linalg.norm(np.cross(m.pos[m.tris[:,1]]-m.pos[m.tris[:,0]],m.pos[m.tris[:,2]]-m.pos[m.tris[:,0]]),axis=1);stats=[]
 for clip,f,tr in poses:
  q=lbs(m,tr);assert np.isfinite(q).all();area=np.linalg.norm(np.cross(q[m.tris[:,1]]-q[m.tris[:,0]],q[m.tris[:,2]]-q[m.tris[:,0]]),axis=1);ratio=area/np.maximum(basearea,1e-12);valid=basearea>1e-7
  stats.append({'clip':clip,'frame':f,'minimum_area_ratio_nondegenerate_faces':float(ratio[valid].min()),'faces_below_1pct_rest_area':int(np.sum(valid&(ratio<.01))),'finite':True})
  if (clip,f) in [('rest',0),('down',4),('reach',4),('crouch',4),('twist',4),('up',4)]:np.save(POSEDIR/(tag+'_'+clip+'.npy'),q.astype(np.float32))
 return {'file':rel,'vertices':len(m.pos),'triangles':len(m.tris),'samples':stats,'rest_degenerate_faces_preexisting':int(np.sum(basearea<=1e-7))}

if __name__=='__main__':
 out=[];coverage=[]
 for pre in ['pa','ur','wd','wi']:
  nodes,poses=diagnostic_poses('modelsrc/cyb/'+pre+'_body.smd');files=[pre+'_body.smd'] if pre=='pa' else [pre+'_'+s+'.smd' for s in ['body','power','svc','term','radio','sens']]
  for name in files:
   out.append(inspect_mesh('modelsrc/cyb/'+name,poses,name[:-4]));print('POSE_TEST',name,flush=True)
  coverage.append({'variant':pre,'poses':len(poses),'bones':len(nodes)})
 for ident in ['m04','m07','m09']:
  folder='modelsrc/h/'+ident+'/army/fld/';nodes,poses=diagnostic_poses(folder+'body.smd')
  for name in ['body','lo_cb_off','lo_cb_gen','lo_sh_std','lo_jb_off','belt','vest']:
   if not path(folder+name+'.smd').exists():continue
   out.append(inspect_mesh(folder+name+'.smd',poses,ident+'_'+name));print('POSE_TEST',ident,name,flush=True)
  coverage.append({'variant':ident+'_field','poses':len(poses),'bones':len(nodes)})
 # Representative officer rank types, over both office and parade coats.
 folder='modelsrc/h/m04/army/svc/';nodes,poses=diagnostic_poses(folder+'body.smd')
 for name in ['body_of','body_pa','rank_04','rank_09','rank_13','holster','belt']:
  out.append(inspect_mesh(folder+name+'.smd',poses,'svc_'+name));print('POSE_TEST svc',name,flush=True)
 sourceclips=[]
 for rel in ['modelsrc/cyb/rag.smd','modelsrc/h/m04/army/fld/rag.smd']:
  d=read_smd(BASE/rel);frames=list(d['frames'].values());sourceclips.append({'file':rel,'frames':len(frames),'all_frames_identical':all(v==frames[0] for v in frames),'used_as_moving_animation':False})
 write_report('pose_tests.json',{'method':'World-axis authored diagnostic motions; exact original bind hierarchy, FK plus vertex linear-blend skinning of serialized candidate','coverage':coverage,'mesh_tests':out,'existing_ragdoll_clips':sourceclips,'game_animation_clips_used':False,'native_compiler_executed':False,'game_executed':False,'full_volume_collision_acceptance':False,'all_samples_finite':True})
