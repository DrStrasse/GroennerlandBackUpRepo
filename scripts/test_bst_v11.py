import bpy,sys,json
from pathlib import Path
sys.path.insert(0,'/home/user/tools/BlenderSourceTools');import io_scene_valvesource;io_scene_valvesource.register()
from io_scene_valvesource.utils import State
s=bpy.context.scene;s.vs.export_path='/home/user/design/v11/source_probe';s.vs.export_format='SMD';s.vs.up_axis='Z';s.vs.qc_compile=False
bpy.context.preferences.edit.use_global_undo=False
bpy.app.debug_value=2
for o in bpy.data.objects:
 o.vs.export=False
 if o.type=='MESH' and o.name!='04_male_04' and o.data.shape_keys:o.shape_key_clear()
rig=bpy.data.objects['male_04_rig'];rig.data.vs.implicit_zero_bone=False
c=bpy.data.collections.new('body');s.collection.children.link(c)
for o in bpy.data.objects:
 if o.type=='MESH' and not o.name.startswith('V10_RANK_') and o.name!='Studio floor':o.vs.export=True;c.objects.link(o)
State.update_scene()
print('EXPORT_LIST',len(s.vs.export_list),flush=True)
print('EXPORT_RESULT',bpy.ops.export_scene.smd(collection=c.name),flush=True)
print('V11_BST_PROBE_COMPLETE',flush=True)
