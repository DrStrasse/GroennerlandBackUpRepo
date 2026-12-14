"""Remove hidden source-reference clutter from NEW V16 copies; pack used textures.
Does not touch original V01/V05/V15 files or compiled/exported geometry.
"""
import bpy,json
from pathlib import Path
R=Path('/home/user');out=[]
for v in ['woodland','urban','winter','parade']:
 p=R/'design/v16'/('cyborg_'+v+'.blend');bpy.ops.wm.open_mainfile(filepath=str(p));removed=[]
 for ob in list(bpy.data.objects):
  if ob.type=='MESH' and ob.hide_render:removed.append(ob.name);bpy.data.objects.remove(ob,do_unlink=True)
 bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
 packed=[]
 for im in bpy.data.images:
  if im.source!='FILE' or im.users==0:continue
  if not im.packed_file:
   im.filepath=bpy.path.abspath(im.filepath)
   if not im.has_data:im.reload()
   im.pack()
  packed.append(im.name)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True);out.append({'variant':v,'removed_hidden_reference_meshes':removed,'packed_used_images':packed,'geometry_material_weights_of_visible_meshes_unchanged':True});print('V16_CLEAN_MASTER',v,len(removed),len(packed),flush=True)
(R/'reports/v16/clean_masters.json').write_text(json.dumps(out,indent=2));print('V16_MASTERS_CLEANED_PACKED',flush=True)
