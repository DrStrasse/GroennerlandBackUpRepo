"""READ-ONLY male holster/belt attachment and placement audit. No asset writes.
Uses the original male body skeleton for attachment-drift comparison; not native game proof.
"""
from pathlib import Path
import sys,json,hashlib,collections,copy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_pack_v13');M=R/'men_readonly_sources';B=R/'women_published_V12';sys.path[:0]=[str(B/'tools'),str(P),str(P.parent/'uniform_fix02')];from smd_io_v26 import read_smd,weights;from diagnostic_poses import matrices
lock=json.loads((R/'MEN_ORIGINAL_ASSET_LOCK.json').read_text());mods=json.loads((M/'MODELS.json').read_text());rows=[]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def posed(d,body,mm):
 ids={n:i for i,(n,pa) in body['nodes'].items()};result=[]
 for ma,tr in d['triangles']:
  for v in tr:
   p=np.r_[list(map(float,v[1:4])),1.];q=np.zeros(3)
   for bi,w in weights(v):q+=w*(mm[ids[d['nodes'][bi][0]]]@p)[:3]
   result.append(q)
 return np.array(result)
def btree(p):return BVHTree.FromPolygons(p.tolist(),np.arange(len(p)).reshape(-1,3).tolist(),all_triangles=True)
for m in mods:
 f=(M/m['qc']).parent;body=read_smd(f/'upper_long.smd');belt_group=next(g for g in m['bodygroups'] if g['name']=='belt');belt=read_smd(f/next(s['file'] for s in belt_group['states'] if s['file']));belt_v=[v for ma,tr in belt['triangles'] for v in tr];restmm=matrices(body,'rest');bp=posed(belt,body,restmm);bt=btree(bp);holsters=next(g for g in m['bodygroups'] if g['name']=='holster')
 for state in holsters['states']:
  if not state['file']:continue
  path=(f/state['file']).resolve();d=read_smd(path);vv=[v for ma,tr in d['triangles'] for v in tr];hp=posed(d,body,restmm);uniq,inv=np.unique(np.round(hp,5),axis=0,return_inverse=True);adj=collections.defaultdict(set)
  for tri in inv.reshape(-1,3):
   for k in range(3):adj[int(tri[k])].add(int(tri[(k+1)%3]));adj[int(tri[(k+1)%3])].add(int(tri[k]))
  seen=set();components=[]
  for start in adj:
   if start in seen:continue
   todo=[start];c=[]
   while todo:
    i=todo.pop()
    if i in seen:continue
    seen.add(i);c.append(i);todo+=list(adj[i]-seen)
   components.append(c)
  comp=max(components,key=lambda c:float(np.median(uniq[c,2])));mount_ids=set(comp);indices=[i for i,j in enumerate(inv) if int(j) in mount_ids];unique_idx=[];seenpos=set()
  for i in indices:
   key=tuple(np.round(hp[i],6))
   if key not in seenpos:seenpos.add(key);unique_idx.append(i)
  if len(unique_idx)>150:unique_idx=unique_idx[::int(np.ceil(len(unique_idx)/150))]
  anchors=[];rest_dist=[]
  for i in unique_idx:
   hit,no,ti,dist=bt.find_nearest(Vector(hp[i]));tri=np.arange(3*ti,3*ti+3);w=barycentric_transform(hit,*[Vector(bp[j]) for j in tri],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)));anchors.append((i,tri,np.array(w)));rest_dist.append(float(dist))
  poses=[]
  for pose in ['rest','arms_forward','arms_up','crouch']:
   mm=matrices(body,pose);ph=posed(d,body,mm);pb=posed(belt,body,mm);pt=btree(pb);distance=[];drift=[];gap_change=[]
   for i,tri,w in anchors:
    hit,no,ix,di=pt.find_nearest(Vector(ph[i]));distance.append(float(di));restvec=hp[i]-w@bp[tri];currentvec=ph[i]-w@pb[tri];drift.append(float(np.linalg.norm(currentvec-restvec)));gap_change.append(float(abs(np.linalg.norm(currentvec)-np.linalg.norm(restvec))))
   poses.append({'pose':pose,'mount_samples':len(anchors),'mount_to_actual_belt_min_su':min(distance),'mount_to_actual_belt_median_su':float(np.median(distance)),'mount_samples_within_.25_su':int(np.sum(np.array(distance)<.25)),'relative_anchor_vector_change_max_su':max(drift),'rotation_invariant_attachment_gap_change_max_su':max(gap_change),'vector_metric_includes_rigid_rotation':True,'scope':'Source-skeleton metric, not a compiled constraint or gameplay acceptance'})
  row={'model':m['model'],'department':m['department'],'holster_state':state['index'],'holster_file':path.relative_to(M).as_posix(),'original_sha256':sha(path),'triangles':len(d['triangles']),'attachment_component_selection':'highest connected component; diagnostic estimate requiring visual inspection','attachment_component_bbox_su':[uniq[comp].min(0).tolist(),uniq[comp].max(0).tolist()],'belt_bbox_su':[bp.min(0).tolist(),bp.max(0).tolist()],'holster_primary_bones':sorted(set(d['nodes'][bi][0] for v in vv for bi,w in weights(v))),'source_skeleton_matches_body':d['nodes']==body['nodes'] and d['frames']==body['frames'],'poses':poses,'geometry_weights_materials_QC_edited':False,'placement_status':'REQUIRES_VISUAL_REVIEW_UNMODIFIED'};rows.append(row);print('MALE_HOLSTER_READONLY',m['model'],m['department'],state['index'],'min',round(poses[0]['mount_to_actual_belt_min_su'],3),'median',round(poses[0]['mount_to_actual_belt_median_su'],3),flush=True)
for row in lock['files']:assert sha(M/row['file'])==row['sha256'],row['file']
report={'status':'READ_ONLY_SOURCE_AUDIT_COMPLETE_NO_MALE_ASSET_EDITS','characters':lock['characters'],'models':len(mods),'departments':lock['departments'],'Army_male_QC_in_original_source':False,'holster_cases':len(rows),'all_original_asset_files_SHA256_unchanged':len(lock['files']),'native_compiler_game_and_animations':'NOT_RUN','rows':rows};(R/'MEN_V13_HOLSTER_READONLY_AUDIT.json').write_text(json.dumps(report,indent=2));(P/'MEN_V13_READONLY_SUMMARY.json').write_text(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2));print('MALE_READONLY_AUDIT_PASS_IMMUTABILITY',len(rows),'cases',flush=True)
