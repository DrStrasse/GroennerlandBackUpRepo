import bpy
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
cyb='cyborg' in bpy.data.filepath;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
if cyb:
 for o in bpy.data.objects:
  if o.type!='MESH' or not o.name.startswith('V05_C_'):continue
  # Molded technical casings and attached seals/indicators: a single rigid assembly, not stretchable cloth.
  o.vertex_groups.clear();g=o.vertex_groups.new(name='NPCMedium-Spine2');g.add(list(range(len(o.data.vertices))),1,'REPLACE')
else:
 src=bpy.data.objects['04_tunic'];vs=[src.matrix_world@v.co for v in src.data.vertices];src.data.calc_loop_triangles();tris=[list(t.vertices) for t in src.data.loop_triangles];tree=BVHTree.FromPolygons(vs,tris,all_triangles=True);names={g.index:g.name for g in src.vertex_groups}
 for o in bpy.data.objects:
  if o.type!='MESH' or not o.name.startswith(('V05_center_fly','V05_parade_fly_edge','V05_welt','V05_collar_edge','V05_parade_waist_belt')):continue
  o.vertex_groups.clear()
  for v in o.data.vertices:
   hit,n,idx,d=tree.find_nearest(o.matrix_world@v.co);ids=tris[idx];ws={};bary=list(barycentric_transform(hit,*[vs[i] for i in ids],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))));bary=[max(0,f) for f in bary];tot=sum(bary)
   for i,f in zip(ids,bary):
    for g in src.data.vertices[i].groups:ws[names[g.group]]=ws.get(names[g.group],0)+f/tot*g.weight
   best=[(n,w) for n,w in sorted(ws.items(),key=lambda p:-p[1])[:3] if w>1e-8];tot=sum(w for n,w in best)
   for name,w in best:
    g=o.vertex_groups.get(name) or o.vertex_groups.new(name=name);g.add([v.index],w/tot,'REPLACE')
 bpy.context.scene['v05_weights']='Flexible additions: barycentric source triangle interpolation. Hard devices rigid.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('V05_WEIGHTS_REFINED',flush=True)
