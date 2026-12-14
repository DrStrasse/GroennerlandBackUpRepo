import bpy,bmesh,math,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
O=Path('/home/user/design/v06');role=Path(bpy.data.filepath).stem;PAR='parade' in role
rig=bpy.data.objects['male_04_rig'];tunic=bpy.data.objects['04_tunic'];cap=bpy.data.objects['04_cap_black_male04']
def cut(o,planes):
 bm=bmesh.new();bm.from_mesh(o.data)
 for point,normal in planes:bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=point,plane_no=normal,clear_outer=False,clear_inner=False)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
# Real geometric cuts, not material indices jumping across large unsplit triangles.
cut(cap,[(Vector((0,0,71.5)),Vector((0,0,1)))])
band=next(i for i,m in enumerate(cap.data.materials) if m.name.startswith('V06_collar'))
for p in cap.data.polygons:
 z=sum(cap.data.vertices[i].co.z for i in p.vertices)/len(p.vertices)
 if p.material_index!=1:p.material_index=band if z<71.50001 else 0
planes=[(Vector((0,0,61.7)),Vector((0,0,1))),(Vector((3.1,0,0)),Vector((1,0,0))),(Vector((-3.1,0,0)),Vector((1,0,0)))]
for side in ['L','R']:
 wrist=rig.data.bones[f'ValveBiped.Bip01_{side}_Hand'].head_local;elbow=rig.data.bones[f'ValveBiped.Bip01_{side}_Forearm'].head_local;axis=wrist-elbow;planes.append((elbow+.80*axis,axis.normalized()))
cut(tunic,planes)
idx=next(i for i,m in enumerate(tunic.data.materials) if m.name.startswith('V06_collar'))
for p in tunic.data.polygons:
 c=sum((tunic.data.vertices[i].co for i in p.vertices),Vector())/len(p.vertices);dark=c.z>61.69999 and abs(c.x)<3.10001
 for side in ['L','R']:
  wrist=rig.data.bones[f'ValveBiped.Bip01_{side}_Hand'].head_local;elbow=rig.data.bones[f'ValveBiped.Bip01_{side}_Forearm'].head_local;axis=wrist-elbow;t=(c-elbow).dot(axis)/axis.length_squared
  if t>.799999 and (c-wrist).length<3.8:dark=True
 p.material_index=idx if dark else 0
# Prune interpolated cut-edge weights to the Source limit, without auto-weighting the source garment.
for o in [tunic,cap]:
 for v in o.data.vertices:
  ws=sorted([(g.group,g.weight) for g in v.groups if g.weight>1e-8],key=lambda p:-p[1])[:3];total=sum(w for i,w in ws)
  for g in o.vertex_groups:g.remove([v.index])
  for i,w in ws:o.vertex_groups[i].add([v.index],w/total,'REPLACE')
# Reinforced shoulder boards are rigid to clavicle, not cloth stretching across the upper-arm joint.
for o in bpy.data.objects:
 if o.type!='MESH' or not o.name.startswith(('V06_shoulder_board','V06_shoulder_edge','V06_shoulder_fastener')):continue
 side='R' if o.name.endswith('_-1') else 'L';o.vertex_groups.clear();g=o.vertex_groups.new(name='ValveBiped.Bip01_'+side+'_Clavicle');g.add(list(range(len(o.data.vertices))),1,'REPLACE')
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
# Create visible belt/pocket clearance on the longer parade tunic; reproject to actual cloth.
tunic.data.calc_loop_triangles();vs=[tunic.matrix_world@v.co for v in tunic.data.vertices];ts=[list(t.vertices) for t in tunic.data.loop_triangles];tree=BVHTree.FromPolygons(vs,ts,all_triangles=True)
def front(x,z):
 h,n,i,d=tree.ray_cast(Vector((x,-40,z)),Vector((0,1,0)),80)
 if h is None:raise RuntimeError(('no cloth',x,z))
 return h
if PAR:
 for name in ['V05_welt_pocket.001','V05_welt_lower.001','V05_welt_pocket.003','V05_welt_lower.003']:
  o=bpy.data.objects[name]
  for v in o.data.vertices:
   p=o.matrix_world@v.co;old=front(p.x,p.z);new=front(p.x,p.z-1.05);p.z-=1.05;p.y=new.y+(p.y-old.y);v.co=o.matrix_world.inverted()@p
  # Barycentric cloth weights after moving, with identical normalized top-three policy.
  o.vertex_groups.clear();names={g.index:g.name for g in tunic.vertex_groups}
  for v in o.data.vertices:
   h,n,idx,d=tree.find_nearest(o.matrix_world@v.co);ids=ts[idx];bary=list(barycentric_transform(h,*[vs[i] for i in ids],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))));bary=[max(0,w) for w in bary];tot=sum(bary);ws={}
   for i,f in zip(ids,bary):
    for g in tunic.data.vertices[i].groups:ws[names[g.group]]=ws.get(names[g.group],0)+f/tot*g.weight
   best=[(n,w) for n,w in sorted(ws.items(),key=lambda p:-p[1])[:3] if w>1e-8];tot=sum(w for n,w in best)
   for n,w in best:
    g=o.vertex_groups.get(n) or o.vertex_groups.new(name=n);g.add([v.index],w/tot,'REPLACE')
# Preserve geometry/UV normalization after cuts.
for o in [tunic,cap]:
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.dissolve_degenerate(bm,dist=.000001,edges=list(bm.edges));bm.to_mesh(o.data);bm.free();o.data.update()
bpy.context.scene['v06_finish']='Cleanly split material boundaries; rigid clavicle shoulder boards; parade lower pockets moved down 1.05 units with reprojection.'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('V06_FINISH_READY',role,flush=True)
