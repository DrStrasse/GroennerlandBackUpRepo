import bpy
for o in bpy.data.objects:
 if o.type=='MESH' and o.name.startswith('V08_RANK_'):
  for p in o.data.polygons:
   if o.data.materials[p.material_index].name.endswith('_FIELD') and p.normal.z>.35:p.use_smooth=True
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True);print('V08_SHOULDER_FIELD_NORMALS_SMOOTH',flush=True)
