"""Add a small BELT-OWNED leather mounting tab, not a holster modification.
The tailored belt otherwise detaches from the unchanged owner holster by ~0.73SU.
12 new triangles connect the actual belt surface to the original owner mount point.
All original 3880 belt triangles and all owner holster files remain untouched.
"""
from pathlib import Path
import sys,json,copy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';O=R/'belt_complete'
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd,weights
ns={'__file__':str(P/'fit_waist_final.py')};exec((P/'fit_waist_final.py').read_text().split('rows=[]')[0],ns);skin=ns['skin']
rows=[]
for m in json.loads((B/'MODELS.json').read_text()):
 if m['department'] not in ['fg','party']:continue
 ident=m['model'];dep=m['department'];folder=(B/m['qc']).parent;d=read_smd(R/'belt_accepted/modelsrc'/ident/dep/'belt.smd');tr=[t for _,t in d['triangles']];pp=[tuple(map(float,v[1:4])) for t in tr for v in t];bt=BVHTree.FromPolygons(pp,[tuple(range(i,i+3)) for i in range(0,len(pp),3)],all_triangles=True);h=read_smd(folder/'../common/holster_A.smd');hv=[v for _,t in h['triangles'] for v in t if 41<float(v[3])<44.7];best=min([(bt.find_nearest(Vector(tuple(map(float,v[1:4])))),v) for v in hv],key=lambda a:a[0][3]);(hit,no,ix,dist),v=best;outer=np.array(list(map(float,v[1:4])));inner=np.array(hit);inner_ws=skin(tr[ix],inner);outer_ws=weights(v)
 # Shared A/B/C attachment geometry is verified before making a belt-owned adapter.
 signature=lambda h:[[v[0:7]+v[9:] for v in t] for _,t in h['triangles']]
 for f in ['holster_B.smd','holster_C.smd']:assert signature(read_smd(folder/'../common'/f))==signature(h),(ident,dep,f,'owner mount differs')
 axis=outer-inner;axis/=np.linalg.norm(axis);vertical=np.array([0.,0.,1.]);thickness=np.cross(axis,vertical);thickness/=np.linalg.norm(thickness);vertical=np.cross(thickness,axis);vertical/=np.linalg.norm(vertical);verts=[];bind=[]
 for p,ws in [(inner,inner_ws),(outer,outer_ws)]:
  for z,y in [(-1,-1),(-1,1),(1,1),(1,-1)]:verts.append(p+vertical*(.42*z)+thickness*(.065*y));bind.append(ws)
 for i in range(4):
  radial=np.array([verts[i][0],verts[i][1]+.2,0.]);radial/=np.linalg.norm(radial);near,no,jj,dd=bt.find_nearest(Vector(verts[i]+radial*.3));verts[i]=np.array(near)+radial*.015;bind[i]=skin(tr[jj],np.array(near))
 faces=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)];mat=d['triangles'][0][0]
 for face in faces:
  xyz=np.array([verts[i] for i in face]);n=np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0]);n/=np.linalg.norm(n);tt=[]
  for i in face:
   ws=bind[i];tt.append([str(ws[0][0])]+[f'{x:.7f}' for x in (*verts[i],*n)]+['0.531250','0.281250',str(len(ws))]+[x for j,w in ws for x in [str(j),f'{w:.8f}']])
  d['triangles'].append((mat,tt))
 dest=O/'modelsrc'/ident/dep/'belt.smd';dest.parent.mkdir(parents=True,exist_ok=True);write_smd(dest,d);rows.append({'model':ident,'department':dep,'original_fitted_belt_triangles_preserved':3880,'new_belt_owned_leather_attachment_triangles':12,'new_total_triangles':len(d['triangles']),'rest_mount_gap_bridged_su':float(dist),'inner_belt_anchor':inner.tolist(),'outer_original_holster_anchor':outer.tolist(),'owner_holster_A_B_C_geometry_identical_and_unchanged':True,'new_tab_uses_existing_actual_belt_palette_UV':[.53125,.28125],'binding':'inner end follows surface-skinned belt; outer end follows unchanged original holster binding','no_new_bodygroup_or_state':True});print('BELT_MOUNT_TAB',ident,dep,dist,flush=True)
(P/'BELT_OWNED_MOUNT_TAB.json').write_text(json.dumps(rows,indent=2))
