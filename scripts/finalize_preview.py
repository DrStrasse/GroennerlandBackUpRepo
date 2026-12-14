import bpy
from pathlib import Path
for old in list(bpy.data.images):
 p=Path('/home/user/output/textures')/(old.name+'.png')
 if not p.exists():continue
 new=bpy.data.images.load(str(p),check_existing=False);new.colorspace_settings.name=old.colorspace_settings.name;new.alpha_mode='CHANNEL_PACKED';old.user_remap(new);bpy.data.images.remove(old);new.name=p.stem;new.pack()
for m in bpy.data.materials:
 if not m.use_nodes:continue
 for n in list(m.node_tree.nodes):
  if n.type=='MAPPING':m.node_tree.nodes.remove(n)
s=bpy.context.scene;s.render.resolution_percentage=100;s.cycles.samples=32
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath='/home/user/output/Groenner_SMD_workbench.blend',compress=True)
