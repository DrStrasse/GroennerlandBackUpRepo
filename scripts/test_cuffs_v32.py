"""Independent serialized, dense contact, authored FK/LBS and BST checks.
Preservation checks compare against immutable V30, not an already edited master.
Motion suite is the same 37 cases used to reject V31, with additional triangle
interior probes. No Source compiler/game or full-body collision certification.
"""
import bpy,sys,math,json,ast,collections,hashlib
from pathlib import Path
from mathutils import Vector,Matrix,Euler,Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
R=Path('/home/user');S=R/'compile/v30_rc1';Q=R/'reports/v32';C=R/('staging/v32_cuffs_weightfit' if '--weightfit' in sys.argv else 'staging/v32_cuffs');PREFIX='WF_' if '--weightfit' in sys.argv else '';sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,weights
sys.path.insert(0,str(R/'tools/BlenderSourceTools'));import io_scene_valvesource;io_scene_valvesource.register()
source=(R/'scripts/test_render_v31.py').read_text();tree=ast.parse(source)
for name in ['mats','posed']:
 node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name);exec(compile(ast.Module(body=[node],type_ignores=[]),'motion_helpers','exec'))
pose_code=source[source.index(' rest,ls=mats(b)'):source.index(' for label,frame,ts in poses:')];import textwrap;pose_code=textwrap.dedent(pose_code)
def tk(t):return (t[0],tuple(tuple(v) for v in t[1]))
def leather(v):return (int(float(v[7])*16),int(float(v[8])*16))==(7,3)
def baryprobe(vs,bc):
 p=sum((Vector(tuple(map(float,v[1:4])))*f for v,f in zip(vs,bc)),Vector());w=collections.defaultdict(float)
 for v,f in zip(vs,bc):
  for bb,ww in weights(v):w[bb]+=ww*f
 return p,dict(w)
def skinprobe(p,w,ts):
 q=Vector();hp=Vector((*p,1))
 for bb,ww in w.items():q+=(ts[bb]@hp).to_3d()*ww
 return q
records=json.loads((Q/('cuff_weightfit.json' if PREFIX else 'cuff_rebuild.json')).read_text());unique={r['sha256']:r for r in records['results']};static=[];motion=[];imports=[]
for rec in unique.values():
 rel=rec['file'];a=read_smd(S/rel);b=read_smd(C/rel);assert a['nodes']==b['nodes'] and a['frames']==b['frames'];kept=collections.Counter(tk(t) for t in b['triangles'][:rec['preserved_triangles']]);expected=[t for t in a['triangles'] if not leather(t[1][0]) or max(float(v[3]) for v in t[1])<=11.000001];assert not (collections.Counter(map(tk,expected))-kept),'Lost cloth/trim or lower boot faces';sourcecounter=collections.Counter(map(tk,a['triangles']));assert not(kept-sourcecounter),'Unexplained modified preserved triangles';badn=badw=zero=flip=0
 for i,(m,vs) in enumerate(b['triangles']):
  ps=[Vector(tuple(map(float,v[1:4]))) for v in vs];fn=(ps[1]-ps[0]).cross(ps[2]-ps[0]);zero+=fn.length<1e-9
  if i>=rec['preserved_triangles']:flip+=fn.dot(sum((Vector(tuple(map(float,v[4:7]))) for v in vs),Vector()))< -1e-9
  for v in vs:
   assert all(math.isfinite(float(x)) for x in v[1:9]);badn+=abs(Vector(tuple(map(float,v[4:7]))).length-1)>3e-5;ww=weights(v);badw+=len(ww)>3 or abs(sum(w for bb,w in ww)-1)>3e-6 or any(bb not in b['nodes'] or w<0 for bb,w in ww)
 static.append({'file':rel,'expected_cloth_trim_lower_triangles_preserved':len(expected),'all_preserved_triangles_are_original':True,'source_triangles':len(a['triangles']),'candidate_triangles':len(b['triangles']),'bad_normals':badn,'bad_weights':badw,'zero_area_triangles':zero,'new_normal_winding_disagreements':flip,'pass':not(badn or badw or zero or flip)})
 # Fixed material-point probes on wall, roll and lining. Mid-edges and centroids
 # detect chord/cloth penetration which a ring vertex-only test would miss.
 probes={-1:{},1:{}};cloth={-1:[],1:[]}
 for ti,(m,vs) in enumerate(b['triangles']):
  sign=1 if sum(float(v[1]) for v in vs)>0 else -1
  if not leather(vs[0]):cloth[sign].append(vs);continue
  if ti<rec['preserved_triangles'] or min(float(v[3]) for v in vs)<rec['contact_from_z']-1e-5:continue
  for bc in [(1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(0,.5,.5),(.5,0,.5),(1/3,1/3,1/3)]:
   p,w=baryprobe(vs,bc);k=tuple(round(x,6) for x in p);probes[sign][k]=(p,w)
 exec(pose_code)
 # Held-out combinations were not used by fit_cuff_weights_v32.py.
 for hi,angles in enumerate([
  {'L_Thigh':('X',-40),'L_Calf':('X',70),'R_Thigh':('X',15),'R_Calf':('X',25),'L_Foot':('Y',12)},
  {'L_Thigh':('Z',18),'L_Calf':('X',95),'R_Thigh':('Z',-15),'R_Calf':('X',65)},
  {'L_Thigh':('X',-60),'L_Calf':('X',95),'R_Thigh':('X',-15),'R_Calf':('X',80),'R_Foot':('Y',-12)},
  {'L_Thigh':('Y',15),'L_Calf':('X',50),'R_Thigh':('Y',-15),'R_Calf':('X',50)},
  {'L_Calf':('X',115),'R_Calf':('X',100),'L_Foot':('X',20),'R_Foot':('X',-20)},
  {'L_Thigh':('Z',-12),'L_Calf':('X',35),'R_Thigh':('Z',12),'R_Calf':('X',75),'R_Foot':('Y',10)}]):
  loc={i:m.copy() for i,m in ls.items()}
  for suffix,(ax,deg) in angles.items():
   i=ids['ValveBiped.Bip01_'+suffix];axis=rest[i].to_3x3().inverted()@Vector({'X':(1,0,0),'Y':(0,1,0),'Z':(0,0,1)}[ax]);loc[i]=loc[i]@Quaternion(axis.normalized(),math.radians(deg)).to_matrix().to_4x4()
  gp={}
  def solve_holdout(i):
   if i not in gp:gp[i]=solve_holdout(b['nodes'][i][1])@loc[i] if b['nodes'][i][1]>=0 else loc[i]
   return gp[i]
  for i in loc:solve_holdout(i)
  poses.append(('heldout_'+str(hi),0,{i:gp[i]@inv[i] for i in gp}))
 for label,frame,ts in poses:
  gaps=[]
  for sign in [-1,1]:
   ps=[];faces=[]
   for vs in cloth[sign]:
    points=[posed(v,ts) for v in vs];orig=[Vector(tuple(map(float,v[1:4]))) for v in vs];on=(orig[1]-orig[0]).cross(orig[2]-orig[0]);c=sum(orig,Vector())/3;rad=Vector((c.x-sign*4.4,c.y,0))
    if on.dot(rad)<0:points=[points[0],points[2],points[1]]
    i=len(ps);ps.extend(points);faces.append((i,i+1,i+2))
   tree=BVHTree.FromPolygons(ps,faces,all_triangles=True)
   for p,w in probes[sign].values():
    v=skinprobe(p,w,ts);h,no,ii,dist=tree.find_nearest(v);gaps.append((v-h).dot(no))
  motion.append({'file':rel,'clip':label,'frame':frame,'dense_vertex_edge_and_face_probes':len(gaps),'signed_gap_min':min(gaps),'signed_gap_max':max(gaps),'pass':min(gaps)>=-.06 and max(gaps)<=.24,'stricter_fit_target_pass':min(gaps)>=-.015 and max(gaps)<=.18})
 print('V32_STATIC_MOTION',rel,'static',static[-1]['pass'],'motion',sum(r['pass'] for r in motion if r['file']==rel),'/',len(poses),'gaprange',min(r['signed_gap_min'] for r in motion if r['file']==rel),max(r['signed_gap_max'] for r in motion if r['file']==rel),flush=True)
 # Independent BST roundtrip, not merely parsing our own emitted rows.
 bpy.ops.wm.read_factory_settings(use_empty=True);assert bpy.ops.import_scene.smd(filepath=str(C/rel),doAnim=False,append='NEW_ARMATURE',createCollections=False,boneMode='NONE')=={'FINISHED'};actual=[o.matrix_world@v.co for o in bpy.data.objects if o.type=='MESH' for v in o.data.vertices];expected=[Vector(tuple(map(float,v[1:4]))) for m,vs in b['triangles'] for v in vs]
 def kd(ps):
  t=KDTree(len(ps))
  for i,p in enumerate(ps):t.insert(p,i)
  t.balance();return t
 ka,kb=kd(actual),kd(expected);err=max(max(ka.find(p)[2] for p in expected),max(kb.find(p)[2] for p in actual));imports.append({'file':rel,'bidirectional_position_error':err,'pass':err<1e-4})
 (Q/(PREFIX+'cuff_tests_progress.json')).write_text(json.dumps({'static':static,'motion':motion,'imports':imports},indent=2))
result={'static':static,'motion':motion,'imports':imports,'unique_files':len(unique),'covered_variants':len(records['results']),'training_poses_per_file':37,'held_out_poses_per_file':6,'motion_cases':len(motion),'passed_motion_cases':sum(r['pass'] for r in motion),'stricter_fit_target_passed':sum(r['stricter_fit_target_pass'] for r in motion),'all_pass':all(r['pass'] for r in static+motion+imports),'full_volume_collision_test':False,'game_animations_used':False,'compiled':False,'game_accepted':False};(Q/(PREFIX+'CUFF_TESTS.json')).write_text(json.dumps(result,indent=2));print('V32_DENSE_CUFF_TESTS_COMPLETE',result['all_pass'],result['passed_motion_cases'],'/',len(motion),flush=True)
# Verify every propagated file, not only the six canonical geometry payloads.
coverage=[]
for r in records['results']:
 p=C/r['file'];sha=hashlib.sha256(p.read_bytes()).hexdigest();assert sha==r['sha256'];assert hashlib.sha256((S/r['file']).read_bytes()).hexdigest()==r['base_sha256'];coverage.append({'file':r['file'],'candidate_sha256':sha,'identical_to_tested_payload':True})
(Q/(PREFIX+'VARIANT_COVERAGE.json')).write_text(json.dumps(coverage,indent=2));print('V32_VARIANT_HASH_COVERAGE',len(coverage),flush=True)
