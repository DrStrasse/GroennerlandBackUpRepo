import bpy
for m in bpy.data.materials:
 if not m.use_nodes:continue
 ns=m.node_tree.nodes;ls=m.node_tree.links
 textures=[n for n in ns if n.type=='TEX_IMAGE']
 if not textures:continue
 uv=ns.new('ShaderNodeTexCoord');mp=ns.new('ShaderNodeMapping');mp.inputs['Scale'].default_value[1]=-1;mp.inputs['Location'].default_value[1]=1
 ls.new(uv.outputs['UV'],mp.inputs['Vector'])
 for tx in textures:ls.new(mp.outputs[0],tx.inputs['Vector'])
s=bpy.context.scene;s.cycles.samples=8;s.render.resolution_percentage=70;s.render.filepath='/home/user/output/uv_test.png';bpy.ops.render.render(write_still=True)
bpy.context.preferences.filepaths.save_version=0
s.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath='/home/user/output/Groenner_SMD_workbench.blend',compress=True)
