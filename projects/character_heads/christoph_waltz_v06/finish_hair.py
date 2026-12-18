import bpy

def finish_hair():
 scene=bpy.context.scene;scene.frame_set(1);rig=bpy.data.objects['CW_WIP_Rig / controls']
 for ob in [o for o in scene.objects if o.name.startswith('Hair /')]:
  world=ob.matrix_world.copy();ob.parent=rig;ob.parent_type='BONE';ob.parent_bone='Head';bpy.context.view_layer.update();ob.matrix_world=world
 for m in bpy.data.materials:
  if not m.name.startswith('Hair v06 /') or not m.use_nodes:continue
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.72
  if 'Specular IOR Level' in bs.inputs:bs.inputs['Specular IOR Level'].default_value=.22
  if 'Anisotropic IOR Level' in bs.inputs:bs.inputs['Anisotropic IOR Level'].default_value=.3
 bpy.context.view_layer.update()

if __name__=='__main__':
 from pathlib import Path
 P=Path(__file__).resolve().parent;dest=P/'delivery/Christoph_Waltz_Landa_HEAD_WIP_v06.blend';bpy.ops.wm.open_mainfile(filepath=str(dest));finish_hair();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(dest));print('HAIR_PARENT_AND_MATERIAL_FINISHED',flush=True)
