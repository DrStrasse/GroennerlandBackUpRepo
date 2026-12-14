import bpy,bmesh
for o in bpy.data.objects:
 if o.type!='MESH' or not o.name.startswith('V05_'):continue
 o.data.calc_loop_triangles();before=sum(t.area<1e-10 for t in o.data.loop_triangles)
 if before:
  bm=bmesh.new();bm.from_mesh(o.data)
  bmesh.ops.dissolve_degenerate(bm,dist=.00001,edges=list(bm.edges))
  # Collapse exact duplicate bevel vertices; only near-zero tolerance, preserves intentional seams.
  bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
  bmesh.ops.dissolve_degenerate(bm,dist=.00001,edges=list(bm.edges))
  bm.to_mesh(o.data);bm.free();o.data.update();o.data.calc_loop_triangles();after=sum(t.area<1e-10 for t in o.data.loop_triangles)
  print('V05_DEGENERATE_CLEAN',o.name,before,after,flush=True)
 if 'waist_belt' in o.name:
  for p in o.data.polygons:p.use_smooth=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('V05_GEOMETRY_CLEAN',flush=True)
