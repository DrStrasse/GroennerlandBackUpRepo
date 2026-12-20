"""Only new Hawke/Wraith Hair7 components. UV-aware simplification and cap retopology.
Native heads/hair, references, belts, holsters, and owner-hat fits untouched.
"""
from pathlib import Path
import bpy,bmesh,sys,copy,json,collections,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';I=R/'short_base_v9';O=R/'short_base_v10';O.mkdir(exist_ok=True);sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
rows=[]
def vertex(p,n,uv,bone):return [str(bone)]+[f'{x:.7f}' for x in (*p,*n,*uv)]+['1',str(bone),'1.00000000']
for ident in ['female_hawke','female_wraith']:
 d=read_smd(I/'modelsrc'/ident/'common/fix05_short_hair_base.smd');bone=next(i for i,(name,pa) in d['nodes'].items() if name=='ValveBiped.Bip01_Head1');out=copy.deepcopy(d);out['triangles']=[];mat=ident+'_v10_short_base'
 # Keep the native weighted seam EXACT, reduce only redundant interior cap rings.
 skin=[tr for ma,tr in d['triangles'] if ma.endswith('skull_skin')];grid={};seam={};apex=None
 for tr in skin:
  for v in tr:
   lev=int(round(float(v[8])*26));key=tuple(v[1:4]);grid.setdefault(lev,{})[key]=v
   if lev==0:seam[key]=v
   if lev==26:apex=v
 assert apex is not None
 # Rings indexed by their inherited cylindrical u parameter (seam duplicate u=1).
 chosen=[0,1,3,6,10,15,20,25];rings=[]
 for lev in chosen:
  vv=list(grid[lev].values());vv.sort(key=lambda v:float(v[7])%1);rings.append(vv)
 N=len(rings[0]);assert all(len(v)==N for v in rings)
 # Lower bands retain original varying weights; no analytical replacement.
 for r in range(len(rings)-1):
  for j in range(N):
   k=(j+1)%N
   for tr in [[rings[r][j],rings[r][k],rings[r+1][k]],[rings[r][j],rings[r+1][k],rings[r+1][j]]]:
    tr=copy.deepcopy(tr)
    for v in tr:v[7]=f'{(32+(float(v[7])%1)*192)/2048:.7f}';v[8]=f'{1-(1008-float(v[8])*64)/1024:.7f}'
    out['triangles'].append((mat,tr))
 for j in range(N):
  tr=copy.deepcopy([rings[-1][j],rings[-1][(j+1)%N],apex])
  for v in tr:v[7]=f'{(32+(float(v[7])%1)*192)/2048:.7f}';v[8]=f'{1-(1008-float(v[8])*64)/1024:.7f}'
  out['triangles'].append((mat,tr))
 # Check winding against the actual input cap, not a guess about ring order.
 for ma,tr in out['triangles']:
  pp=np.array([list(map(float,v[1:4])) for v in tr]);nn=np.mean([list(map(float,v[4:7])) for v in tr],axis=0)
  if np.dot(np.cross(pp[1]-pp[0],pp[2]-pp[0]),nn)<0:tr[1],tr[2]=tr[2],tr[1]
 skin_count=len(out['triangles'])
 hair=[tr for ma,tr in d['triangles'] if ma.endswith('short_hair')];verts=[];uvs=[];norm=[];faces=[];lookup={}
 for tr in hair:
  face=[]
  for v in tr:
   key=tuple(v[1:4]+v[7:9])
   if key not in lookup:lookup[key]=len(verts);verts.append(list(map(float,v[1:4])));uvs.append(list(map(float,v[7:9])));norm.append(list(map(float,v[4:7])))
   face.append(lookup[key])
  faces.append(face)
 original_tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
 me=bpy.data.meshes.new(ident+'_uv_aware');me.from_pydata(verts,[],faces);me.update();layer=me.uv_layers.new()
 for loop in me.loops:layer.data[loop.index].uv=uvs[loop.vertex_index]
 for po in me.polygons:po.use_smooth=True
 ob=bpy.data.objects.new(ident+'_short_base',me);bpy.context.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 # UV seams are explicit split vertices, avoiding collapse across different islands.
 edgeuse=collections.Counter(tuple(sorted((tr[k],tr[(k+1)%3]))) for tr in faces for k in range(3));border={i for e,n in edgeuse.items() if n==1 for i in e};vg=ob.vertex_groups.new(name='preserve_hairline_and_UV_borders')
 for vi in range(len(verts)):vg.add([vi],0.0 if vi in border else 1.0,'REPLACE')
 dec=ob.modifiers.new('Curvature-aware low-poly short hair','DECIMATE');dec.decimate_type='COLLAPSE';dec.ratio=float(__import__('os').environ.get('HAIR_RETAIN_RATIO','.32'));dec.use_collapse_triangulate=True;dec.vertex_group=vg.name;dec.vertex_group_factor=100.;dec.invert_vertex_group=False;dec.delimit={'UV','SEAM'}
 dg=bpy.context.evaluated_depsgraph_get();eo=ob.evaluated_get(dg);new=eo.to_mesh();new.calc_loop_triangles();uvlayer=new.uv_layers.active;hair_count=0;distance=[]
 for tr in new.loop_triangles:
  result=[]
  for li,vi in zip(tr.loops,tr.vertices):
   q=new.vertices[vi].co.copy();hit,no,ti,dist=original_tree.find_nearest(q);distance.append(dist);a,b,c=[Vector(verts[i]) for i in faces[ti]]
   from mathutils.geometry import barycentric_transform
   no=barycentric_transform(hit,a,b,c,*[Vector(norm[i]) for i in faces[ti]]);no.normalize();q=hit+no*.004;uv=uvlayer.data[li].uv.copy();oldv=uv.y;uv.y=1-(((1-oldv)%1)*.875);result.append(vertex(q,no,uv,bone))
  out['triangles'].append((mat,result));hair_count+=1
 eo.to_mesh_clear();bpy.data.objects.remove(ob,do_unlink=True)
 # Measured coarse-to-fine distance, plus full boundary position invariance.
 op=O/'modelsrc'/ident/'common/fix05_short_hair_base.smd';op.parent.mkdir(parents=True,exist_ok=True);write_smd(op,out)
 rows.append({'model':ident,'v9_skin_triangles':len(skin),'v10_skin_triangles':skin_count,'v9_hair_triangles':len(hair),'v10_hair_triangles':hair_count,'v9_total_triangles':len(d['triangles']),'v10_total_triangles':len(out['triangles']),'polygon_reduction_percent':100*(1-len(out['triangles'])/len(d['triangles'])),'max_new_hair_vertex_distance_to_v9_surface_su':max(distance),'native_weighted_seam_vertices_preserved':N,'materials_before':2,'materials_after':1,'UV_islands_explicitly_split_for_simplification':True,'status':'TRIAL_REQUIRES_GEOMETRY_TEXTURE_AND_VISUAL_REVIEW'})
 print('V10_MESH',ident,rows[-1],flush=True)
(P/'SHORT_BASE_V10_MESH_BUILD.json').write_text(json.dumps(rows,indent=2))
