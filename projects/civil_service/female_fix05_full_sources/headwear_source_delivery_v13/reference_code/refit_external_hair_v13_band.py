"""Refit separate external-hair copies through the full seating band, never original Hair0.
Only upper fitted copies change; real hats remain rigid/uniform and native heads untouched.
"""
from pathlib import Path
import sys,json,copy,os,hashlib,collections
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_pack_v13');B=R/'women_published_V12';O=R/'women_hat_refit_v13';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd,weights
src=(P/'fit_women_v13_rigid_hats.py').read_text();a=src.index('def midpoint(');b=src.index('angles=np.linspace',a);ns={'np':np,'copy':copy,'collections':collections,'weights':weights};exec(src[a:b],ns);densify=ns['densify_hair'];src=(P/'fit_headwear_dual.py').read_text();a=src.index('def remake_normals(');b=src.index('\nmods=',a);nr={'np':np};exec(src[a:b],nr);remake=nr['remake_normals'];mods=json.loads((B/'MODELS.json').read_text());rows=[]
import re
for ident in sorted(set(m['model'] for m in mods)):
 if os.environ.get('MODELS') and ident not in os.environ['MODELS'].split(','):continue
 m=next(m for m in mods if m['model']==ident and m['department']=='fg');hg=next((g for g in m['bodygroups'] if g['name']=='Hair'),None)
 if not hg or not hg['states'][0]['file']:continue
 f=(B/m['qc']).parent;eye=np.mean(np.array(re.findall(r'eyeball\s+"[^"]+"\s+"[^"]+"\s+([-\d.eE]+)\s+([-\d.eE]+)\s+([-\d.eE]+)',(B/m['qc']).read_text()),float),axis=0);original=densify(read_smd(f/hg['states'][0]['file']),eye[2]+.8)
 for dm in [m for m in mods if m['model']==ident]:
  dep=dm['department']
  for hi,kind in enumerate(['peaked','cap','beret'],1):
   hat=read_smd(O/'modelsrc'/ident/dep/f'hat_{kind}_hair.smd');hp=np.array([list(map(float,v[1:4])) for ma,tr in hat['triangles'] for v in tr]);bt=BVHTree.FromPolygons(hp.tolist(),np.arange(len(hp)).reshape(-1,3).tolist(),all_triangles=True);c=np.array([eye[0],-.35,eye[2]+2.8]);d=copy.deepcopy(original);cache={};maxmove=0.
   for ma,tr in d['triangles']:
    for v in tr:
     key=tuple(v[1:4]);p=np.array(list(map(float,key)))
     if key not in cache:
      q=p.copy();t=np.clip((p[2]-(eye[2]+.75))/.65,0,1);blend=t*t*(3-2*t);dr=p-c;le=np.linalg.norm(dr)
      if blend>0 and le>1e-7:
       hit,no,idx,dist=bt.ray_cast(Vector(c),Vector(dr/le),18)
       if hit is not None and le>dist-.17:q=p+(c+dr/le*max(.1,dist-.17)-p)*blend
       roof,_,_,_=bt.ray_cast(Vector((q[0],q[1],80)),Vector((0,0,-1)),20)
       if roof is not None and q[2]>roof.z-.17:q[2]+=(roof.z-.17-q[2])*blend
      cache[key]=q;maxmove=max(maxmove,float(np.linalg.norm(q-p)))
     v[1:4]=[f'{x:.7f}' for x in cache[key]]
   remake(d,original);dst=O/'modelsrc'/ident/dep/f'fix05_hair_hat{hi}.smd';write_smd(dst,d);rows.append({'model':ident,'department':dep,'hat':kind,'triangles':len(d['triangles']),'maximum_fitted_copy_move_su':maxmove,'original_Hair0_and_native_head_edited':False,'hat_crown_visor_or_insignia_deformed':False});print('UPPER_HAIR_BAND_COPY',ident,dep,kind,round(maxmove,3),flush=True)
(R/'WOMEN_V13_FITTED_HAIR_BAND.json').write_text(json.dumps(rows,indent=2));(P/'WOMEN_V13_FITTED_HAIR_BAND_SUMMARY.json').write_text(json.dumps({'copies':len(rows),'originals_unchanged':True,'report':str(R/'WOMEN_V13_FITTED_HAIR_BAND.json')},indent=2))
