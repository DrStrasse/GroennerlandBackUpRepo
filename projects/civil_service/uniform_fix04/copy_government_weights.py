from pathlib import Path
import sys,json,os
P=Path(__file__).resolve().parent;K=Path('/var/tmp/gr_uniform_fix04/kit');sys.path.insert(0,str(K/'tools'));from smd_io_v26 import read_smd,header
reports=[]
for ident in os.environ.get('MODELS','female_01').split(','):
 fg=read_smd(K/'modelsrc'/ident/'fg/armband.smd')
 for dep in ['orpo','gestapo','komitet']:
  file=K/'modelsrc'/ident/dep/'armband.smd';d=read_smd(file);assert d['nodes']==fg['nodes'] and d['frames']==fg['frames'] and len(d['triangles'])==len(fg['triangles'])
  for (mat,tr),(fm,ftr) in zip(d['triangles'],fg['triangles']):
   for v,fv in zip(tr,ftr):
    assert v[1:9]==fv[1:9],(ident,dep,'geometry/UV mismatch; cannot reuse fit')
    v[0]=fv[0];v[9:]=fv[9:]
  ls=header(d)+['triangles']
  for m,tr in d['triangles']:ls+=[m]+[' '.join(v) for v in tr]
  file.unlink();file.write_text('\n'.join(ls+['end'])+'\n');reports.append({'model':ident,'department':dep,'weight_source':'same woman FG rim, identical geometry/UV verified before reusing pose fit','status':'SOURCE_PASS'})
(P/'GOVERNMENT_WEIGHT_REUSE.json').write_text(json.dumps(reports,indent=2));print('GOVERNMENT_POSE_FITS_REUSED_AFTER_GEOMETRY_EQUIVALENCE',len(reports),flush=True)
