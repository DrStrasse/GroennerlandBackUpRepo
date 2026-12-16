import bpy
from mathutils import Vector
from pathlib import Path
Q=Path('/var/tmp/gr_train_v03');bpy.ops.wm.open_mainfile(filepath=str(Q/'cyberpunk_monorail_detail_v03.blend'));s=bpy.context.scene
for i in range(3):
 image=bpy.data.images.load(str(Q/('display_'+str(i)+'.png')));image.pack();m=bpy.data.materials.new('packed_preview_instrument_'+str(i));m.use_nodes=True;nt=m.node_tree;p=nt.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.3;p.inputs['Emission Strength'].default_value=.65
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=image;co=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');comb=nt.nodes.new('ShaderNodeCombineXYZ');nt.links.new(co.outputs['Generated'],sep.inputs[0]);mirror=nt.nodes.new('ShaderNodeMath');mirror.operation='SUBTRACT';mirror.inputs[0].default_value=1;nt.links.new(sep.outputs['Y'],mirror.inputs[1]);nt.links.new(mirror.outputs[0],comb.inputs['X']);nt.links.new(sep.outputs['Z'],comb.inputs['Y']);nt.links.new(comb.outputs[0],tex.inputs[0]);nt.links.new(tex.outputs['Color'],p.inputs['Base Color']);nt.links.new(tex.outputs['Color'],p.inputs['Emission Color'])
 name='forward_monitor_screen'+('' if i==0 else '.%03d'%i);ob=bpy.data.objects[name];ob.data.materials.clear();ob.data.materials.append(m)
 # Operator top displays use same packed source image with XY mapping.
 if i<2:
  top=m.copy();top.name='packed_preview_console_'+str(i);n=top.node_tree.nodes;link=top.node_tree.links;sp=n.get(sep.name);cb=n.get(comb.name);link.new(sp.outputs['X'],cb.inputs['X']);link.new(sp.outputs['Y'],cb.inputs['Y']);ob=bpy.data.objects['display'+('' if i==0 else '.001')];ob.data.materials.clear();ob.data.materials.append(top)
s.cycles.samples=48;s.cycles.use_denoising=False;s.cycles.sample_clamp_indirect=2
cam=s.camera;t=Vector((-14.8,0,14.4));cam.location=t+Vector((-3.0,-1.25,.35));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='PERSP';cam.data.lens=20;s.render.filepath=str(Q/'renders/04_cab_bridge.jpg');bpy.ops.render.render(write_still=True)
cam.data.type='ORTHO';cam.data.ortho_scale=58;t=Vector((0,0,10.8));cam.location=t+Vector((48,-45,16));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();bpy.ops.wm.save_as_mainfile(filepath=str(Q/'cyberpunk_monorail_detail_v03.blend'),compress=True)
