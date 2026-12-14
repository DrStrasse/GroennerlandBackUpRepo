import bpy
from pathlib import Path
s=bpy.context.scene
for o in list(bpy.data.objects):
 if o.get('model_id') and o.type=='MESH' and o.hide_render:bpy.data.objects.remove(o,do_unlink=True)
used={slot.material for o in bpy.data.objects if o.type=='MESH' for slot in o.material_slots if slot.material}
for m in list(bpy.data.materials):
 if m not in used:bpy.data.materials.remove(m,do_unlink=True)
usedimages={node.image for m in used if m.use_nodes for node in m.node_tree.nodes if node.type=='TEX_IMAGE' and node.image}
for im in list(bpy.data.images):
 if im not in usedimages:bpy.data.images.remove(im,do_unlink=True)
for text in list(bpy.data.texts):bpy.data.texts.remove(text)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('COMPACT_DONE')
