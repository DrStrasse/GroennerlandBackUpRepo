"""Real re-imported diagnostic SMD view, not the untouched Blender master."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
sys.path[:0]=['/home/user/tools/BlenderSourceTools'];import io_scene_valvesource;io_scene_valvesource.register()
R=Path('/home/user');C=R/'compile/v15';row=next(x for x in json.loads((C/'index.json').read_text())['variants'] if x['variant']=='male04_army_field');D=(C/row['qc']).parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);rig=None
for name in ['body.smd']+[g['smd'] for g in row['field_gear_bodygroups']]:
 bpy.ops.object.select_all(action='DESELECT')
 if rig:rig.select_set(True);bpy.context.view_layer.objects.active=rig
 assert bpy.ops.import_scene.smd(filepath=str(D/'mesh'/name),doAnim=False,append='APPEND' if rig else 'NEW_ARMATURE',createCollections=False,boneMode='NONE')=={'FINISHED'}
 if rig is None:rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
T=C/'materialsrc/humans/male_04/army/field'
for m in bpy.data.materials:
 p=T/(m.name.split('.')[0]+'.png')
 if not p.exists():continue
 m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.65;tx=m.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(p),check_existing=True);m.node_tree.links.new(tx.outputs['Color'],bs.inputs['Base Color'])
meshes=[o for o in bpy.data.objects if o.type=='MESH'];pts=[o.matrix_world@Vector(c) for o in meshes for c in o.bound_box];zmin=min(p.z for p in pts);zmax=max(p.z for p in pts);height=zmax-zmin;target=Vector((0,0,(zmin+zmax)/2));s=bpy.context.scene
bpy.ops.object.camera_add(location=(height*.55,-height*2.8,height*.9));s.camera=bpy.context.object;s.camera.data.type='ORTHO';s.camera.data.ortho_scale=height*1.23;s.camera.rotation_euler=(target-s.camera.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size in [((height,-height,height*1.5),2200,90),((-height,-height*.3,height),1400,80),((0,height,height*1.5),2400,70)]:
 bpy.ops.object.light_add(type='AREA',location=pos);ob=bpy.context.object;ob.data.energy=power*height*height/100;ob.data.shape='DISK';ob.data.size=size;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
s.world.color=(.12,.12,.12);s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=1;s.render.resolution_x=800;s.render.resolution_y=1100;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=str(R/'design/v15/male04_army_field_smd_check.png');bpy.ops.render.render(write_still=True);print('V15_FIELD_SMD_RENDER_COMPLETE',flush=True)
