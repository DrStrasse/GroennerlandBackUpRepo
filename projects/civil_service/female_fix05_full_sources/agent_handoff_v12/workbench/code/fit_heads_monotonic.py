"""Geometric headwear fitting trial. No baseline/candidate writes, no QC approval."""
from pathlib import Path
import sys,os,json,copy,math,hashlib
import numpy as np
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';O=R/os.environ.get('OUTPUT_ROOT','head_final_raw');sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd,weights

def meshbvh(d,cloth=False):
 pts=[];fs=[]
 for m,tr in d['triangles']:
  if cloth and not m.startswith('hat_'):continue
  xyz=[tuple(map(float,v[1:4])) for v in tr]
  # Remove cap visor from containment envelope, not from delivered mesh.
  if cloth and max(x[2] for x in xyz)<67.7 and min(x[1] for x in xyz)<-4.85:continue
  fs.append(tuple(range(len(pts),len(pts)+3)));pts+=xyz
 return BVHTree.FromPolygons(pts,fs,all_triangles=True)

def hullbvh(points):
 bm=bmesh.new()
 for pt in set(tuple(np.round(p,5)) for p in points):bm.verts.new(pt)
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001);bmesh.ops.convex_hull(bm,input=list(bm.verts));bm.verts.ensure_lookup_table();bm.verts.index_update()
 pts=[tuple(v.co) for v in bm.verts];faces=[tuple(v.index for v in f.verts) for f in bm.faces];tree=BVHTree.FromPolygons(pts,faces);bm.free();return tree

def transform(d,func,rigid_head=False):
 out=copy.deepcopy(d);cache={};maxdelta=0;changed=0;head=next(i for i,(n,par) in d['nodes'].items() if n=='ValveBiped.Bip01_Head1')
 for mat,tr in out['triangles']:
  for v in tr:
   key=tuple(v[1:4]);p=np.array(list(map(float,key)))
   if key not in cache:
    q=func(p);cache[key]=(q,np.eye(3))
   q,jac=cache[key];n=np.array(list(map(float,v[4:7])))
   try:n=np.linalg.solve(jac.T,n)
   except np.linalg.LinAlgError:n=np.linalg.pinv(jac.T)@n
   n/=max(np.linalg.norm(n),1e-12);delta=np.linalg.norm(q-p);maxdelta=max(delta,maxdelta);changed+=int(delta>.0001)
   v[1:7]=[f'{x:.7f}' for x in (*q,*n)]
   if rigid_head:v[0]=str(head);v[9:]=['1',str(head),'1.00000000']
 return out,{'max_vertex_displacement_su':float(maxdelta),'changed_triangle_corners':changed,'unique_positions':len(cache)}

mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['department'] in os.environ.get('DEPTS','fg,party').split(',')];rows=[]
for m in mods:
 ident=m['model'];dep=m['department']
 if os.environ.get('MODELS') and ident not in os.environ['MODELS'].split(','):continue
 folder=(B/m['qc']).parent;dst=O/'modelsrc'/ident/dep;dst.mkdir(parents=True,exist_ok=True)
 hd=read_smd(folder/'../common/head.smd');skinpts=[np.array(list(map(float,v[1:4]))) for mat,tr in hd['triangles'] for v in tr if not any(x in mat for x in ['eyeball','mouth','eyelash'])];skull=[p for p in skinpts if p[2]>64.5 and p[1]<4.8]
 g=next((g for g in m['bodygroups'] if g['name']=='Hair'),None);hairfile=g['states'][0]['file'] if g else None
 if ident in ['female_fang','female_hawke','female_wraith'] and hairfile:
  proxy=read_smd(folder/hairfile);hpts=[np.array(list(map(float,v[1:4]))) for mat,tr in proxy['triangles'] for v in tr]
  pc=np.array([0.,-.4,65.7]);skull += [pc+(p-pc)*.90 for p in hpts if p[2]>65.3 and p[1]<4.5]
 hbvh=hullbvh(skull)
 # Native head is never modified; even integrated hair remains intact.
 center=np.array([0.,-.55,66.5]);width=np.percentile([abs(p[0]) for p in skull if p[2]<68.2],99);sx=float(np.clip((width+.22)/3.5,.88,1.18));front=np.percentile([p[1] for p in skull if p[2]<68.2],1);back=np.percentile([p[1] for p in skull if p[2]<68.2],99);sy=float(np.clip((back-front+.38)/8.1,.88,1.15));cy=float((back+front)/2)
 for hi,fn in enumerate(['hat_peaked.smd','hat_cap.smd','hat_beret.smd'],1):
  source=read_smd(folder/fn);cache={}
  def fit(p):
   # Individual opening width/depth and centering, then skull collision clearance.
   q=p.copy();q[0]*=sx;q[1]=(q[1]+.45)*sy+cy
   ray=q-center;length=np.linalg.norm(ray)
   if length>1e-5:
    loc,no,ix,dist=hbvh.ray_cast(Vector(center),Vector(ray/length),20)
    if loc is not None and dist+.14>length:
     deficit=dist+.14-length;assert deficit<2.1,(ident,fn,deficit)
     q=center+ray/length*(dist+.14-.06*deficit)
   if ident=='female_rochelle':
    # Forward tilt around the front support, not a global lift or a cut into native hair.
    # Rigid local correction preserves the crown/visor geometry and leaves the ponytail below the rear rim.
    angle=math.radians(14 if hi==3 else 12);cc=math.cos(angle);ss=math.sin(angle);yy=q[1]+4.4;zz=q[2]-66.8;q[1]=-4.4+cc*yy-ss*zz;q[2]=66.8+ss*yy+cc*zz
   return q
  hat,stats=transform(source,fit,True);write_smd(dst/fn,hat)
  # Determine lower opening per azimuth (keeps hair below the rim untouched).
  hpts=[np.array(list(map(float,v[1:4]))) for mat,tr in hat['triangles'] if mat.startswith('hat_') or mat=='u_584fd7ffd1fa11a8' for v in tr];ang=[math.atan2(p[1]-cy,p[0]) for p in hpts];rim=[]
  for j in range(72):
   a=-math.pi+(j+.5)*2*math.pi/72;vs=[p[2] for p,t in zip(hpts,ang) if abs(math.atan2(math.sin(t-a),math.cos(t-a)))<.14 and (p[1]>cy-4.6 or p[2]>67.)];rim.append(min(vs) if vs else 66.3)
  hatbvh=meshbvh(hat,False);hc=np.array([0.,cy,68.0])
  hair_stats=None
  if hairfile:
   hair=read_smd(folder/hairfile)
   def tuck(p):
    a=math.atan2(p[1]-cy,p[0]);jj=int((a+math.pi)*72/(2*math.pi))%72;lo=rim[jj]-.05
    if p[2]<lo-.6:return p
    v=p-hc;length=np.linalg.norm(v)
    if length<1e-5:return p
    loc,no,ix,dist=hatbvh.ray_cast(Vector(hc),Vector(v/length),25)
    top,_,_,_=hatbvh.ray_cast(Vector((p[0],p[1],80.)),Vector((0,0,-1)),20)
    q=p.copy()
    if top is not None and p[2]>top.z-.23:q[2]=top.z-.23
    if loc is None or length<dist-.23:return q
    amount=min(1.,max(0.,(p[2]-(lo-.6))/.6));amount=amount*amount*(3-2*amount)
    q=hc+v/length*max(.1,dist-.23)
    top,_,_,_=hatbvh.ray_cast(Vector((q[0],q[1],80.)),Vector((0,0,-1)),20)
    if top is not None and q[2]>top.z-.23:q[2]=top.z-.23
    return p+(q-p)*amount
   fitted,hair_stats=transform(hair,tuck,False);write_smd(dst/f'fix05_hair_hat{hi}.smd',fitted)
  row={'model':ident,'department':dep,'hat':fn,'head_only_opening_scale_xy':[sx,sy],'opening_y_center':cy,'hat_fit':stats,'hair_source':hairfile,'hair_fit':hair_stats,'hair_original_unchanged':True,'hat_Head1_weight1':True,'status':'GEOMETRIC_TRIAL_REQUIRES_VISUAL_REVIEW'};rows.append(row);print('HEADWEAR_TRIAL',ident,fn,stats,hair_stats,flush=True)
report=P/'HEAD_FINAL_FIT.json'
existing=json.loads(report.read_text()) if report.exists() else []
keys={(r['model'],r['department'],r['hat']) for r in rows};rows=[r for r in existing if (r['model'],r['department'],r['hat']) not in keys]+rows
report.write_text(json.dumps(rows,indent=2))
