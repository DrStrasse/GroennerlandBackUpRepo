"""Surface-overlap candidates, not a substitute for final animation/native review."""
from pathlib import Path
import sys,json,os
from mathutils.bvhtree import BVHTree
R=Path('/var/tmp/gr_female_fix05');P=Path(__file__).resolve().parent;B=R/'baseline_FIX04';H=R/os.environ.get('HEAD_ROOT','head_final');sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd

def tree(d):
 pts=[];faces=[]
 for m,tr in d['triangles']:faces.append(tuple(range(len(pts),len(pts)+3)));pts += [tuple(map(float,v[1:4])) for v in tr]
 return BVHTree.FromPolygons(pts,faces,all_triangles=True)
mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['department'] in ['fg','party']];rows=[]
for m in mods:
 ident=m['model'];dep=m['department'];folder=(B/m['qc']).parent;hd=read_smd(folder/'../common/head.smd');ht=tree(hd);acc=[]
 for g in m['bodygroups']:
  if g['name'].lower() not in ['glasses','headset']:continue
  for s in g['states']:
   if s['file']:acc.append((g['name'],s['index'],s['file'],tree(read_smd(folder/s['file']))))
 for hi,fn in enumerate(['hat_peaked.smd','hat_cap.smd','hat_beret.smd'],1):
  fn=fn.replace('.smd','_hair.smd') if os.environ.get('FIT_ROLE')=='hair' else fn;d=read_smd(H/'modelsrc'/ident/dep/fn);t=tree(d);ov=ht.overlap(t);ar=[]
  for gn,idx,f,at in acc:ar.append({'group':gn,'state':idx,'file':f,'surface_overlap_candidates':len(t.overlap(at))})
  hfile=H/'modelsrc'/ident/dep/f'fix05_hair_hat{hi}.smd';hc=None;high=None
  if hfile.exists():
   hd2=read_smd(hfile);ho=tree(hd2).overlap(t);hc=len(ho);high=sum(1 for a,b in ho if sum(float(v[3]) for v in d['triangles'][b][1])/3>67.6)
  row={'model':ident,'department':dep,'hat':fn,'head_surface_overlap_candidates':len(ov),'hair_surface_overlap_candidates_including_expected_exit_at_opening':hc,'hair_overlap_hat_triangles_above_z67_6':high,'accessories':ar,'status':'DIAGNOSTIC_ONLY_NO_NATIVE_ACCEPTANCE'};rows.append(row);print('CLEARANCE',ident,fn,'head',len(ov),'hair_high',high,'accessories',[(x['group'],x['state'],x['surface_overlap_candidates']) for x in ar],flush=True)
  (P/os.environ.get('ACCESSORY_REPORT','FINAL_HEADWEAR_ACCESSORY_DIAGNOSTIC.json')).write_text(json.dumps(rows,indent=2))
