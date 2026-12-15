"""Cyborg soft/hard skinning and explicit mount repairs on the existing rig.
No node, parent, bind-frame, physics, animation or material edits.
"""
from pathlib import Path
import sys,collections,math,json
import numpy as np
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).parent));from v35_final_common import *

def smooth_group(m,gi,W,iterations=10):
 points=sorted(m.groups[gi]);ids={p:i for i,p in enumerate(points)};indices=[[] for p in points];old=np.zeros((len(points),W.shape[1]));counts=np.zeros(len(points))
 for vi in np.where(m.vertex_groups==gi)[0]:j=ids[m.keys[vi]];old[j]+=W[vi];counts[j]+=1;indices[j].append(int(vi))
 old/=counts[:,None];rows=[];cols=[];vals=[]
 for p,i in ids.items():
  for q in m.adj[p]:
   if p==q or q not in ids:continue
   rows.append(i);cols.append(ids[q]);vals.append(1/max(.03,np.linalg.norm(np.array(q)-p)))
 A=csr_matrix((vals,(rows,cols)),shape=(len(points),len(points)));A=A.multiply(1/np.maximum(1e-9,np.asarray(A.sum(1)).ravel())[:,None]).tocsr()
 allowed=old+(A@old)>1e-8;allowed[:,0]=False
 # Do not soften fingers/hands or turn anchors into blended material.
 finger=[i for i,(n,p) in m.nodes.items() if 'Finger' in n or n.endswith('_Hand')];frozen=old[:,finger].sum(1)>.45
 clavicles=[i for i,(n,p) in m.nodes.items() if 'Clavicle' in n];frozen|=old[:,clavicles].sum(1)>.15
 dom=np.argmax(old,1);same=(A@np.eye(W.shape[1])[dom])[np.arange(len(points)),dom]>.999;frozen|=(old.max(1)>.999)&same
 x=old.copy()
 for _ in range(iterations):
  y=.60*old+.40*(A@x);y*=allowed;y[frozen]=old[frozen];s=y.sum(1);missing=s<1e-8;y[missing]=old[missing];s=y.sum(1);y/=s[:,None];x=y
 # Three Source-supported influences; normalize and preserve locked vertices.
 order=np.argsort(-x,axis=1);keep=np.zeros_like(x,dtype=bool);keep[np.arange(len(x))[:,None],order[:,:3]]=True;x*=keep;x/=x.sum(1)[:,None];x[frozen]=old[frozen]
 # Do not introduce the import/root node into any newly blended vertex.
 assert not np.any(x[~frozen,0]>1e-8)
 for j,vs in enumerate(indices):W[vs]=x[j]
 e0=float(np.mean(np.square(old-A@old)));e1=float(np.mean(np.square(x-A@x)));assert e1<=e0*1.04,(e0,e1)
 return {'group':gi,'vertices':len(points),'frozen_hand_or_constant_anchors':int(frozen.sum()),'weight_roughness_before':e0,'weight_roughness_after':e1,'max_weight_change':float(np.max(np.abs(x-old)))}

def rigid(W,ids,bone):W[ids]=0;W[ids,bone]=1

def front_plate(m,positions,W):
 # Existing broad sternum plate plus its bus/three lights: one hard assembly.
 candidates=[]
 for gi,g in enumerate(m.groups):
  p=np.array(list(g));lo=p.min(0);hi=p.max(0)
  if len(g) in [98,56] and hi[1]<-8.9 and lo[2]>50.5 and hi[2]<63.2 and abs(p[:,0].mean())<1:candidates.append(gi)
 plate=[gi for gi in candidates if len(m.groups[gi])==98];assert len(plate)==1
 sf=source_surface(m);surfacepoints=[]
 for x in [-4,0,4]:
  for z in [52,57,62]:
   h,_,_=sf.ray([x,-30,z],[0,1,0]);surfacepoints.append(h)
 target=min(p[1] for p in surfacepoints)-.12;oldback=max(p[1] for p in m.groups[plate[0]]);dy=target-oldback;selected=m.groupids(candidates);positions[selected,1]+=dy;rigid(W,selected,m.boneids['NPCMedium-Spine2'])
 backweights=0
 for vi in m.groupids(plate):
  old=m.pos[vi];frontness=(oldback-old[1])/.90
  if frontness>=.42:continue
  h,face,bar=sf.ray([old[0],-30,old[2]],[0,1,0]);t=max(0,1-frontness/.42)**2;positions[vi,1]=(1-t)*positions[vi,1]+t*(h[1]-.075);skin=weighted(sf,face,bar,len(m.nodes));W[vi]=(1-t)*W[vi]+t*skin;backweights+=1
 return {'groups':candidates,'plate_group':plate[0],'front_assembly_translation_y':dy,'front_rigid_bone':'NPCMedium-Spine2','backing_vertex_records_surface_weighted':backweights,'target_back_plane_y':target}

def smooth_body(prefix):
 rel=f'modelsrc/cyb/{prefix}_body.smd';m=Asset(rel,original=True);p=m.pos.copy();W=m.W.copy();stats=[]
 soft=[i for i,g in enumerate(m.groups) if len(g)>400 and (i==0 or (max(x[2] for x in g)<12.3 and min(x[2] for x in g)<1))]
 for i in soft:stats.append(smooth_group(m,i,W))
 # Apply corrected body weights to the contact surface used by conformal backing.
 m.W=W.copy();mount=front_plate(m,p,W) if prefix!='pa' else None
 # Front groin guard: hard pelvis item, never spread across left/right thighs.
 groin=[i for i,g in enumerate(m.groups) if len(g)>150 and min(v[2] for v in g)>32 and max(v[2] for v in g)<44 and max(v[1] for v in g)<-3]
 for i in groin:rigid(W,m.groupids([i]),m.boneids['NPCMedium-Pelvis'])
 # Left/right lower hard abdominal panels share one rigid spine attachment each.
 for i,g in enumerate(m.groups):
  pp=np.array(list(g));c=pp.mean(0)
  if len(g)==56 and pp[:,1].max()<-8 and pp[:,2].min()>46.8 and pp[:,2].max()<52.2:rigid(W,m.groupids([i]),m.boneids['NPCMedium-Spine1'])
 # m.W was temporarily corrected for surface interpolation; restore for diff/save.
 original=Asset(rel,original=True);m.W=original.W
 changed=np.where(np.linalg.norm(p-m.pos,axis=1)>1e-10)[0];normals=recalc_changed_normals(m,p,changed) if len(changed) else None
 result=m.save(p,W,normals);result.update(soft_regions=stats,front_mount=mount,groin_guard_groups=groin,rig_unchanged=True)
 return result,mount

def move_chest_equipment(prefix,dy):
 out=[]
 for suffix in ['svc','term']:
  rel=f'modelsrc/cyb/{prefix}_{suffix}.smd';m=Asset(rel,original=True);p=m.pos.copy();W=m.W.copy();sel=[]
  for gi,g in enumerate(m.groups):
   pp=np.array(list(g));lo=pp.min(0);hi=pp.max(0)
   if lo[2]>52 and hi[2]<58 and hi[1]<-9:sel.append(gi)
  ids=m.groupids(sel);p[ids,1]+=dy;rigid(W,ids,m.boneids['NPCMedium-Spine2']);out.append(m.save(p,W))
 return out

def lower_terminal(prefix):
 rel=f'modelsrc/cyb/{prefix}_term.smd';m=Asset(rel);body=Asset(f'modelsrc/cyb/{prefix}_body.smd');sf=source_surface(body);ids=[i for i,g in enumerate(m.groups) if max(p[2] for p in g)<40];sel=m.groupids(ids);assert len(ids)>=2;pp=m.pos[sel];oldback=float(pp[:,1].max());centerx=float((pp[:,0].min()+pp[:,0].max())/2);z=float((pp[:,2].min()+pp[:,2].max())/2);hits=[]
 for xx in [centerx-.8,centerx,centerx+.8]:
  for zz in [z-1.8,z,z+1.8]:
   h,_,_=sf.ray([xx,-30,zz],[0,1,0]);hits.append(h[1])
 shift=min(hits)-.10-oldback;p=m.pos.copy();p[sel,1]+=shift;W=m.W.copy();rigid(W,sel,m.boneids['NPCMedium-R-Thigh']);r=m.save(p,W);r.update(lower_terminal_groups=ids,translation_y=shift,rigid_bone='NPCMedium-R-Thigh');return r

def power_cable(prefix):
 rel=f'modelsrc/cyb/{prefix}_power.smd';m=Asset(rel,original=True);body=Asset(f'modelsrc/cyb/{prefix}_body.smd');sf=source_surface(body);p=m.pos.copy();W=m.W.copy();cable=[]
 for i,g in enumerate(m.groups):
  pp=np.array(list(g));lo=pp.min(0);hi=pp.max(0)
  if len(g)==24 and lo[2]>43 and hi[2]<51 and lo[0]>4 and lo[1]>0:cable.append(i)
 coeffs={}
 for gi in cable:
  pp=np.array(list(m.groups[gi]));coeffs[gi]=np.polyfit(pp[:,2],pp[:,1],2)
 for vi in m.groupids(cable):
  q=m.pos[vi]
  try:h,face,bar=sf.ray([q[0],25,q[2]],[0,-1,0]);p[vi,1]=h[1]+.16+np.clip(q[1]-np.polyval(coeffs[m.vertex_groups[vi]],q[2]),-.075,.075);W[vi]=weighted(sf,face,bar,len(m.nodes))
  except AssertionError:raise AssertionError(('Power conduit support missing',rel,q))
 # The already corrected lower reserve pack remains exactly unchanged.
 r=m.save(p,W,recalc_changed_normals(m,p,m.groupids(cable)) if cable else None);r.update(flexible_conduit_groups=cable,lower_reserve_pack_preserved=True,upper_hard_cassettes_preserved=True);return r

if __name__=='__main__':
 report=[]
 for prefix in ['pa','ur','wd','wi']:
  r,mount=smooth_body(prefix);report.append(r);print('BODY_REWEIGHTED',prefix,flush=True)
  if mount:
   report.extend(move_chest_equipment(prefix,mount['front_assembly_translation_y']));report.append(lower_terminal(prefix));report.append(power_cable(prefix));print('GEAR_MOUNTED',prefix,flush=True)
 write_report('cyborg_refinement.json',{'changes':report,'skeleton_nodes_parentage_bind_unchanged':True,'new_bones':0,'bone_names_changed':0,'native_compiler_executed':False})
