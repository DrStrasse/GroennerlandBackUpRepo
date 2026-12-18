from pathlib import Path
import bpy,os,math,json
from mathutils import Vector
P=Path(__file__).resolve().parent
baseline=os.environ.get('BASELINE')=='1'
model=P.parent/'christoph_waltz_v07/delivery/Christoph_Waltz_Landa_HEAD_WIP_v07.blend' if baseline else P/'delivery/Christoph_Waltz_Landa_HEAD_WIP_v08.blend'
print('OPEN_MODEL',str(model),flush=True)
bpy.ops.wm.open_mainfile(filepath=str(model))
print('MODEL_OPENED',flush=True)
# Construction parts are stored for editing, not required in the render dependency graph.
col=bpy.data.collections.get('SOURCE v03 / editable construction parts - hidden')
if col:
 for ob in list(col.objects):bpy.data.objects.remove(ob,do_unlink=True)
 bpy.data.collections.remove(col)
 bpy.data.orphans_purge(do_recursive=True)
print('RENDER_ONLY_GRAPH_READY',flush=True)
if os.environ.get('CAGE_ONLY')=='1':
 for m in bpy.data.objects['CW_Head_Cage_WIP'].modifiers:
  if m.type=='SUBSURF':m.show_render=False
 print('CAGE_RENDER_MODE',flush=True)
s=bpy.context.scene;print('SET_FRAME',flush=True);s.frame_set(1);cam=s.camera;print('FRAME_READY',flush=True)
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True
s.render.resolution_x=760;s.render.resolution_y=860;s.render.resolution_percentage=100
clay=bpy.data.materials.new('v05 sculpt review clay');clay.use_nodes=True;clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.34,.37,.40,1);clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.68
hair=[o for o in s.objects if o.name.startswith('Hair /')]
requests=[
 ('neck_clay_front',(0,-1,.025),(0,1,8.2),32,True,False),
 ('neck_clay_profile',(1,0,.025),(0,1,8.2),32,True,False),
 ('neck_textured_threequarter',(.7,-1,.025),(0,1,8.2),32,False,True)]
only=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else None
for name,direction,target,scale,override,showhair in requests:
 if only and name not in only:continue
 dest=P/'QA'/((('v07_' if baseline else '')+name)+'.png')
 if dest.exists():continue
 s.frame_set(16 if name=='blink_front' else 30 if name=='jaw_open_front' else 1)
 for o in hair:o.hide_render=not showhair
 s.view_layers[0].material_override=clay if override else None
 target=Vector(target);cam.location=target+Vector(direction).normalized()*85;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
 s.render.filepath=str(dest);print('RENDER_START',name,flush=True);bpy.ops.render.render(write_still=True);print('SCULPT_RENDERED',name,flush=True)
print('SCULPT_QA_COMPLETE',flush=True)
