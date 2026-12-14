import bpy
from pathlib import Path
# Purge orphaned texture datablocks inherited from unused characters/bodygroups.
used={slot.material for o in bpy.data.objects if o.type=='MESH' for slot in o.material_slots if slot.material}
for m in list(bpy.data.materials):
 if m not in used:bpy.data.materials.remove(m,do_unlink=True)
images={n.image for m in used if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image}
for im in list(bpy.data.images):
 if im not in images:bpy.data.images.remove(im,do_unlink=True)
# Imported workbench UI text refers to deleted bodygroups: don't ship obsolete controls.
for t in list(bpy.data.texts):bpy.data.texts.remove(t)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('V05_COMPACT_READY',flush=True)
