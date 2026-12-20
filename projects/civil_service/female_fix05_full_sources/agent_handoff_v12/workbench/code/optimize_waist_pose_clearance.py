"""Minimize local belt standoff subject to five diagnostic pose clearance constraints.
Belt-only edits. Does not claim native game animation coverage.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
ns={'__file__':str(P/'audit_waist_fit.py')};exec((P/'audit_waist_fit.py').read_text().split('models=')[0],ns);globals().update(ns)
from smd_io_v26 import write_smd
nn={'__file__':str(P/'fit_waist_belts.py')};exec((P/'fit_waist_belts.py').read_text().split('mods=')[0],nn);normals=nn['normals']
O=R/'belt_final_pose';rows=[]
poses={'rest':(0,'X'),'forward25':(25,'X'),'back15':(-15,'X'),'side20':(20,'Y'),'twist25':(25,'Z')}
for m in json.loads((B/'MODELS.json').read_text()):
 if m['department'] not in ['fg','party']:continue
 ident=m['model'];dep=m['department'];folder=(B/m['qc']).parent;u=read_smd(folder/'upper_long.smd');orig=read_smd(folder/'belt.smd');d=read_smd(R/'belt_final/modelsrc'/ident/dep/'belt.smd');trees={p:surftree(u,p) for p in poses};rot={p:np.array(Matrix.Rotation(math.radians(ang),3,ax)) for p,(ang,ax) in poses.items()};pivot=world(d)['ValveBiped.Bip01_Spine'][:3,3];sp=next(i for i,(n,p) in d['nodes'].items() if n=='ValveBiped.Bip01_Spine');sub=set()
 for i in d['nodes']:
  j=i
  while j>=0 and j!=sp:j=d['nodes'][j][1]
  if j==sp:sub.add(i)
 cache={};extras=[];worst=1e9
 for mat,tt in d['triangles']:
  for v in tt:
   key=tuple(v[1:4])+tuple(v[9:])
   if key not in cache:
    p=np.array(list(map(float,v[1:4])));q=p.copy();ww=sum(w for i,w in weights(v) if i in sub);direction=np.array([p[0],p[1]+.2,0.]);direction/=np.linalg.norm(direction)
    for iteration in range(16):
     need=0
     for pose in poses:
      r=rot[pose];J=(1-ww)*np.eye(3)+ww*r;pp=q+ww*((q-pivot)@r.T+pivot-q);gap=radial_gap(trees[pose],pp);sensitivity=(radial_gap(trees[pose],pp+.01*(J@direction))-gap)/.01
      if gap<.055:need=max(need,(.065-gap)/max(.25,sensitivity))
     if need<=0:break
     q+=direction*min(.15,need)
    shift=float(np.linalg.norm(q-p));assert shift<.70,(ident,dep,'excess pose clearance shift',shift,p.tolist(),q.tolist(),direction.tolist(),pose,gap,sensitivity);extras.append(shift);cache[key]=q
   v[1:4]=[f'{x:.7f}' for x in cache[key]]
 normals(d,orig);dest=O/'modelsrc'/ident/dep/'belt.smd';dest.parent.mkdir(parents=True,exist_ok=True);write_smd(dest,d);rows.append({'model':ident,'department':dep,'max_extra_local_radial_clearance_su':max(extras),'average_extra_local_radial_clearance_su':float(np.mean(extras)),'tested_pose_constraints':list(poses),'minimum_diagnostic_vertex_gap_target_su':.055,'holsters_changed':False,'UV_materials_topology_unchanged':True,'weights_from_surface_transfer_unchanged':True,'native_acceptance':False});print('BELT_POSE_OPTIMIZED',ident,dep,max(extras),flush=True)
(P/'BELT_POSE_CLEARANCE_FIT.json').write_text(json.dumps(rows,indent=2))
