import sys,bpy,json
sys.path.insert(0,'/home/user/tools/BlenderSourceTools')
import io_scene_valvesource
io_scene_valvesource.register()
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.smd(filepath='/home/user/decompiled/male04_dec/male_04.smd',doAnim=False)
for o in bpy.data.objects:
 if o.type in ['MESH','ARMATURE']:
  print('OBJECT',o.name,o.type,list(o.dimensions),[m.name for m in o.data.materials] if o.type=='MESH' else len(o.data.bones))
