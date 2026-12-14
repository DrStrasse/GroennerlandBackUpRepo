import bpy,numpy as np,json
from pathlib import Path
O=Path('/home/user/output')
for im in list(bpy.data.images):
 if not im.has_data or im.name in ['Render Result','Viewer Node']:continue
 w,h=im.size
 if not w or not h:continue
 a=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(a)
 a=a.reshape(h,w,4)[::-1].copy();im.pixels.foreach_set(a.ravel());im.update()
 im.filepath_raw=str(O/'textures'/(im.name+'.png'));im.file_format='PNG';im.save();im.pack()
# Preview-only eye shader: procedural projected iris, Source EyeRefract cannot be reproduced as UV diffuse.
for ob in list(bpy.data.objects):
 if ob.type!='MESH' or 'source_smd' not in ob:continue
 for slotno,slot in enumerate(ob.material_slots):
  if not slot.material or not slot.material.name.startswith('eyeball'):continue
  indices={v for f in ob.data.polygons if f.material_index==slotno for v in f.vertices}
  if not indices:continue
  coords=np.array([tuple(ob.data.vertices[v].co) for v in indices]);center=(coords.min(0)+coords.max(0))/2
  mat=slot.material.copy();mat.name=f'{ob.name}_{slot.material.name}_preview';slot.material=mat
  ns=mat.node_tree.nodes;ls=mat.node_tree.links;bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
  tc=ns.new('ShaderNodeTexCoord');sep=ns.new('ShaderNodeSeparateXYZ');ls.new(tc.outputs['Object'],sep.inputs[0])
  squares=[]
  for axis,k in [('X',0),('Z',2)]:
   sub=ns.new('ShaderNodeMath');sub.operation='SUBTRACT';sub.inputs[1].default_value=float(center[k]);ls.new(sep.outputs[axis],sub.inputs[0])
   sq=ns.new('ShaderNodeMath');sq.operation='MULTIPLY';ls.new(sub.outputs[0],sq.inputs[0]);ls.new(sub.outputs[0],sq.inputs[1]);squares.append(sq)
  add=ns.new('ShaderNodeMath');add.operation='ADD';ls.new(squares[0].outputs[0],add.inputs[0]);ls.new(squares[1].outputs[0],add.inputs[1])
  ramp=ns.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='EASE';ls.new(add.outputs[0],ramp.inputs[0])
  ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1]);e=ramp.color_ramp.elements[0];e.position=0;e.color=(.003,.005,.006,1)
  for pos,col in [(.014,(.004,.006,.008,1)),(.024,(.08,.16,.19,1)),(.085,(.05,.1,.11,1)),(.11,(.018,.024,.026,1)),(.125,(.72,.74,.68,1))]:
   e=ramp.color_ramp.elements.new(pos);e.color=col
  ls.new(ramp.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.28
  mat['preview_note']='Procedural iris approximation, not original EyeRefract shading.'
s=bpy.context.scene;s.cycles.use_denoising=False;s.cycles.samples=24;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_simplify=True;s.cycles.texture_limit='1024'
s.render.resolution_x=800;s.render.resolution_y=1000
bpy.ops.wm.save_as_mainfile(filepath=str(O/'Groenner_SMD_workbench.blend'),compress=True)
