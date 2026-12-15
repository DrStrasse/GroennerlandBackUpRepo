import bpy,sys,json,math,ast,struct,zlib,re,collections
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
R=Path('/home/user');S=R/'compile/v30_rc1';Q=R/'reports/v31';O=R/'design/v31/qa';sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,weights
sys.path.insert(0,str(R/'tools/BlenderSourceTools'));import io_scene_valvesource;io_scene_valvesource.register()
rel=Path('modelsrc/cyborgs/core/unified/parade_part_helmet.smd');path=R/'staging/v31_antenna'/rel;d=read_smd(path);old=read_smd(S/rel);report={'skeleton_exact':d['nodes']==old['nodes'] and d['frames']==old['frames'],'bad_normals':0,'bad_weights':0,'zero_area':0,'nonfinite':0,'new_closed_components':{},'compiled':False,'runtime_accepted':False};prov=json.loads((Q/'helmet_provenance.json').read_text());tree=KDTree(len(prov['V18_helmet_antenna']['points']))
for i,p in enumerate(prov['V18_helmet_antenna']['points']):tree.insert(Vector(p),i)
tree.balance();antenna_indices=[]
for i,(m,vs) in enumerate(old['triangles']):
 if max(tree.find(Vector(tuple(map(float,v[1:4]))))[2] for v in vs)<1e-4:antenna_indices.append(i)
# The existing 960 cable triangles are removed; match all other old faces by UV+weight and order.
wiretree=KDTree(len(prov['V18_helmet_rail_power_lead']['points']))
for i,p in enumerate(prov['V18_helmet_rail_power_lead']['points']):wiretree.insert(Vector(p),i)
wiretree.balance();kept=[i for i,(m,vs) in enumerate(old['triangles']) if max(wiretree.find(Vector(tuple(map(float,v[1:4]))))[2] for v in vs)>=1e-4];assert len(kept)==4756
for j,i in enumerate(kept):
 am,av=old['triangles'][i];bm,bv=d['triangles'][j];assert am==bm
 for a,b in zip(av,bv):assert a[0]==b[0] and a[7:]==b[7:]
for m,vs in d['triangles']:
 ps=[Vector(tuple(map(float,v[1:4]))) for v in vs];report['zero_area']+=(ps[1]-ps[0]).cross(ps[2]-ps[0]).length<1e-9
 for v in vs:
  nn=Vector(tuple(map(float,v[4:7])));report['bad_normals']+=abs(nn.length-1)>3e-5;ww=weights(v);report['bad_weights']+=len(ww)!=1 or abs(ww[0][1]-1)>3e-6 or d['nodes'][ww[0][0]][0]!='NPCMedium-Head';report['nonfinite']+=not all(math.isfinite(float(x)) for x in v[1:9])
firstnew=len(kept);mapped={i:j for j,i in enumerate(kept)}
components={'antenna_with_end_caps':[d['triangles'][mapped[i]] for i in antenna_indices]+d['triangles'][firstnew:firstnew+16],'fitted_saddle':d['triangles'][firstnew+16:firstnew+336],'rerouted_cable':d['triangles'][firstnew+336:]}
for name,tris in components.items():
 edges=collections.Counter();volume=0.;signs=[]
 for m,vs in tris:
  p=[Vector(tuple(map(float,v[1:4]))) for v in vs];keys=[tuple(round(x,5) for x in q) for q in p];volume+=p[0].dot(p[1].cross(p[2]))/6
  for a,b in zip(keys,keys[1:]+keys[:1]):edges[tuple(sorted([a,b]))]+=1
  signs.append((p[1]-p[0]).cross(p[2]-p[0]).dot(sum((Vector(tuple(map(float,v[4:7]))) for v in vs),Vector())))
 report['new_closed_components'][name]={'triangles':len(tris),'nonmanifold_or_boundary_edges':sum(n!=2 for n in edges.values()),'signed_volume':volume,'normal_winding_disagreements':sum(v< -1e-8 for v in signs),'pass':all(n==2 for n in edges.values()) and volume>0 and all(v>=-1e-8 for v in signs)}
bpy.ops.wm.read_factory_settings(use_empty=True);assert bpy.ops.import_scene.smd(filepath=str(path),doAnim=False,append='NEW_ARMATURE',createCollections=False,boneMode='NONE')=={'FINISHED'};actual=[o.matrix_world@v.co for o in bpy.data.objects if o.type=='MESH' for v in o.data.vertices];expected=[Vector(tuple(map(float,v[1:4]))) for m,vs in d['triangles'] for v in vs]
def kd(ps):
 t=KDTree(len(ps))
 for i,p in enumerate(ps):t.insert(p,i)
 t.balance();return t
ka,kb=kd(actual),kd(expected);err=max(max(ka.find(p)[2] for p in expected),max(kb.find(p)[2] for p in actual));report['independent_bst_bidirectional_coordinate_error']=err;report['retained_vertex_uv_material_and_weights_exact']=True
report['pass']=report['skeleton_exact'] and not any(report[k] for k in ['bad_normals','bad_weights','zero_area','nonfinite']) and err<1e-4 and all(r['pass'] for r in report['new_closed_components'].values());(Q/'antenna_final_tests.json').write_text(json.dumps(report,indent=2));print('V31_FINAL_ANTENNA_TESTS',json.dumps(report),flush=True)
# Reuse only the rendering function, without running the rejected cuff tests again.
tree=ast.parse((R/'scripts/test_render_v31.py').read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='render');exec(compile(ast.Module(body=[node],type_ignores=[]),'v31_render_function','exec'));render(path,'antenna_final','helmet');print('V31_FINAL_ANTENNA_PREVIEW_COMPLETE',flush=True)
assert report['pass'],'Antenna topology/import/weights checks failed; do not publish'
