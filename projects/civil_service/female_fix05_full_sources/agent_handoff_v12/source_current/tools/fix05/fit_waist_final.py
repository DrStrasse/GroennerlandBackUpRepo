"""Belt-only surface skinning and clearance correction. Owner holsters never written."""
from pathlib import Path
import sys,json,copy,collections,os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';I=R/'belt_fitted';O=R/'belt_final'
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd,weights
# Reuse tested normal reconstruction, without executing the fitter's top level.
ns={'__file__':str(P/'fit_waist_belts.py')};exec((P/'fit_waist_belts.py').read_text().split('mods=')[0],ns);normals=ns['normals']

def skin(tr,hit):
 a,b,c=np.array([list(map(float,v[1:4])) for v in tr]);ab=b-a;ac=c-a;h=hit-a;den=np.dot(ab,ab)*np.dot(ac,ac)-np.dot(ab,ac)**2
 b1=(np.dot(ac,ac)*np.dot(h,ab)-np.dot(ab,ac)*np.dot(h,ac))/den if abs(den)>1e-12 else 0;b2=(np.dot(ab,ab)*np.dot(h,ac)-np.dot(ab,ac)*np.dot(h,ab))/den if abs(den)>1e-12 else 0;ww=np.maximum([1-b1-b2,b1,b2],0);ww/=sum(ww);out=collections.defaultdict(float)
 for t,v in zip(ww,tr):
  for i,w in weights(v):out[i]+=t*w
 pairs=sorted(out.items(),key=lambda a:-a[1])[:3];ss=sum(w for _,w in pairs);return [(i,w/ss) for i,w in pairs if w/ss>1e-7]
rows=[]
for m in json.loads((B/'MODELS.json').read_text()):
 if m['department'] not in os.environ.get('DEPTS','fg,party').split(','):continue
 ident=m['model'];dep=m['department'];folder=(B/m['qc']).parent;u=read_smd(folder/'upper_long.smd');orig=read_smd(folder/'belt.smd');d=read_smd(I/'modelsrc'/ident/dep/'belt.smd');tr=[tr for _,tr in u['triangles']];up=[tuple(map(float,v[1:4])) for t in tr for v in t];ut=BVHTree.FromPolygons(up,[tuple(range(i,i+3)) for i in range(0,len(up),3)],all_triangles=True);cache={};correction=[]
 for mat,tt in d['triangles']:
  for v in tt:
   key=tuple(v[1:4])
   if key not in cache:
    p=np.array(list(map(float,key)));q=p.copy()
    for k in range(4):
     hit,no,ix,dist=ut.find_nearest(Vector(q));h=np.array(hit);n=np.array(no);n*=1 if np.dot(n[:2],h[:2]-[0,-.2])>0 else -1;gap=np.dot(q-h,n)
     if gap>=.115:break
     q+=n*(.12-gap)
    hit,no,ix,dist=ut.find_nearest(Vector(q));ws=skin(tr[ix],np.array(hit));cache[key]=(q,ws);correction.append(float(np.linalg.norm(q-p)))
   q,ws=cache[key];v[1:4]=[f'{x:.7f}' for x in q];v[0]=str(ws[0][0]);v[9:]=[str(len(ws))]+[x for i,w in ws for x in [str(i),f'{w:.8f}']]
 normals(d,orig);dest=O/'modelsrc'/ident/dep/'belt.smd';dest.parent.mkdir(parents=True,exist_ok=True);write_smd(dest,d);rows.append({'model':ident,'department':dep,'triangle_count':len(d['triangles']),'UV_materials_topology_unchanged':True,'weights':'Surface-barycentric transfer from actual owner upper_long; maximum 3 influences; holsters not changed','rest_clearance_floor_su':.115,'max_extra_surface_clearance_correction_su':max(correction),'status':'REQUIRES_POSED_AND_VISUAL_AUDIT'});print('BELT_SURFACE_SKIN',ident,dep,max(correction),flush=True)
(P/'BELT_FINAL_FIT.json').write_text(json.dumps(rows,indent=2))
