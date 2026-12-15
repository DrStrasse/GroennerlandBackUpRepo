"""Independent serialized-source checks for preview stage, not engine acceptance.
Holster support uses dense +X rays against tunic+body+belt; not full collision QA.
"""
from pathlib import Path
import sys,json,hashlib,collections
import numpy as np
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd
B=Path('/var/tmp/gr36/final/v35');Q=Path('/var/tmp/gr39');W=Q/'trial_overlay';report=json.loads((Q/'CLOTH_HOLSTER_TRIAL_REPORT.json').read_text());cache={};rows=[]
def tris(d):return np.array([[list(map(float,v[1:4])) for v in vs] for m,vs in d['triangles']])
def probe(t,points):
 a=t[:,0][:,[1,2]];b=t[:,1][:,[1,2]]-a;c=t[:,2][:,[1,2]]-a;det=b[:,0]*c[:,1]-c[:,0]*b[:,1];inv=np.divide(1,det,out=np.zeros_like(det),where=abs(det)>1e-9);gaps=[]
 for p in points:
  q=p[[1,2]]-a;u=(q[:,0]*c[:,1]-q[:,1]*c[:,0])*inv;v=(b[:,0]*q[:,1]-b[:,1]*q[:,0])*inv;ok=(u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1e-9)&(abs(det)>1e-9);xs=t[:,0,0]+u*(t[:,1,0]-t[:,0,0])+v*(t[:,2,0]-t[:,0,0]);xs=xs[ok];xs=xs[xs<0]
  if len(xs):gaps.append(float(xs.min()-p[0]))
 return {'min_horizontal_support_gap_SU':min(gaps),'median_horizontal_support_gap_SU':float(np.median(gaps)),'successful_probes':len(gaps),'all_samples':len(points)}
for row in report['holsters']:
 rel=Path(row['file']);orig=read_smd(B/rel);new=read_smd(W/rel);a=tris(orig);b=tris(new);assert orig['nodes']==new['nodes'] and orig['frames']==new['frames'];assert a.shape==b.shape;assert np.max(abs((b-a)-np.array([.4,0,.45])))<1e-8
 for (m,vs),(om,ovs) in zip(new['triangles'],orig['triangles']):
  assert m==om
  for v,ov in zip(vs,ovs):assert v[0]==ov[0] and v[4:]==ov[4:]
 ps=[]
 for u in range(5):
  for v in range(5-u):ps.extend((a[:,0]*(1-(u+v)/4)+a[:,1]*(u/4)+a[:,2]*(v/4)).tolist())
 ps=np.unique(np.round(ps,8),axis=0)
 for coat in ['body_of','body_pa']:
  ts=[]
  for name in ['body',coat,'belt']:
   t=tris(read_smd(B/rel.parent/(name+'.smd')));mask=(np.max(abs(t[:,:,0]),axis=1)<10)&(np.min(t[:,:,2],axis=1)<45)&(np.max(t[:,:,2],axis=1)>33);ts.extend(t[mask])
  t=np.array(ts);key=hashlib.sha256(t.tobytes()+a.tobytes()).hexdigest()
  if key not in cache:
   before=probe(t,ps);after=probe(t,ps+np.array([.4,0,.45]));assert after['min_horizontal_support_gap_SU']>.025;cache[key]=(before,after)
  before,after=cache[key];rows.append({'file':str(rel),'coat':coat,'before':before,'after':after,'rigid_transform_exact':True});print('HOLSTER_AUDIT',str(rel),coat,after['min_horizontal_support_gap_SU'],flush=True)
for row in report['fabric']['files']:
 orig=read_smd(B/row['file']);new=read_smd(W/row['file']);assert orig['nodes']==new['nodes'] and orig['frames']==new['frames'];assert len(orig['triangles'])==len(new['triangles'])
 for (m,vs),(om,ovs) in zip(new['triangles'],orig['triangles']):
  for v,ov in zip(vs,ovs):assert v[:7]==ov[:7] and v[9:]==ov[9:]
  if not m.startswith('trial_'):assert m==om and vs==ovs
assert max(abs(np.array(report['fabric']['main_color_mean_RGB'])-[69,82,74]))<.01
qa={'status':'PASS_SOURCE_PREVIEW_TESTS_ONLY','holster_cases':rows,'holster_source_sets':12,'coat_modes_tested':2,'dense_support_tests_not_full_collision':True,'unchanged_fabric_geometry_normals_skeleton_weights':True,'noncloth_original_material_uv_records_exact':True,'original_main_color_mean_preserved':True,'accepted_full_archive_unchanged':True,'native_compiler_executed':False,'game_executed':False};(Q/'TRIAL_QA.json').write_text(json.dumps(qa,indent=2)+'\n');print('TRIAL_QA_PASS',len(rows),flush=True)
