import bpy,json,sys,hashlib,math
from pathlib import Path
from mathutils import Matrix,Vector,Euler
R=Path('/home/user');Q=Path('/var/tmp/gr_train_v04');O=Q/'renders';sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,weights
bpy.ops.wm.open_mainfile(filepath=str(Q/'cyberpunk_monorail_cab_v04.blend'));scene=bpy.context.scene;M={m.name:m for m in bpy.data.materials};s=(R/'scripts/blockout_cyberpunk_monorail_v02.py').read_text();exec(s[s.index('COL=None;ROOT=None;SOURCES={}'):s.index('# LOCOMOTIVE:')]);fit=bpy.data.collections['FIT_ONLY_V35_CHARACTERS_NOT_TRAIN_EXPORT'];fitroot=bpy.data.objects['READ_ONLY_V35_FITTING_INSTANCES'];loco=bpy.data.collections['gr_m1_locomotive_blockout']
# Fill missing ALWAYS-ON body.smd in addition to body_of.smd bodygroup; replace all fit copies for consistent pose.
for ob in list(fit.objects):
 if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
base=Path('/var/tmp/gr44/release/v35/modelsrc/h');data={};manifest=[]
for face in ['m04','m07','m09']:
 data[face]={}
 for part in ['body','body_of','lo_jb_std','head','hand_glove','belt','holster']:
  p=base/face/'army/svc'/(part+'.smd');data[face][part]=read_smd(p);manifest.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'used_read_only':True})
C=Matrix(((0,-1,0),(1,0,0),(0,0,1)));C4=C.to_4x4();landmarks={};src=(R/'scripts/refine_monorail_cab_v04.py').read_text();exec(src[src.index('def pose_character('):src.index('# Driver and observer')]);driver=pose_character('m07',(-16.50,-1.24,5.69),'M07_SEATED_DRIVER');observer=pose_character('m09',(-16.50,1.24,5.69),'M09_SEATED_SYSTEMS')
for ob in observer:ob.hide_render=True
# Correct screen aspect/orientation: surface local Y horizontal, local X vertical.
for i in range(2):
 ob=bpy.data.objects['main_terminal_screen'+('' if i==0 else '.001')];m=ob.data.materials[0].copy();m.name='v04_terminal_correct_UV_'+str(i);nt=m.node_tree;tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE');coord=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');comb=nt.nodes.new('ShaderNodeCombineXYZ');inv=nt.nodes.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;nt.links.new(coord.outputs['Generated'],sep.inputs[0]);nt.links.new(sep.outputs['Y'],inv.inputs[1]);nt.links.new(inv.outputs[0],comb.inputs['X']);nt.links.new(sep.outputs['X'],comb.inputs['Y']);nt.links.new(comb.outputs[0],tex.inputs[0]);ob.data.materials.clear();ob.data.materials.append(m)
qa=json.loads((Q/'CAB_FIT_QA.json').read_text());qa['source_character_files']=manifest;qa['posed_landmarks']=landmarks;qa['fit_includes_always_on_body_smd_and_bodygroup']=True
for row in manifest:assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256']
(Q/'CAB_FIT_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
cam=scene.camera;scene.cycles.samples=28;scene.render.resolution_x=1000;scene.render.resolution_y=760
exec(s[s.index('def render('):s.index("render('01_locomotive_assembly'")])
# Better rear-side doorway view; cutaway below is primary body-fitting evidence.
render('01_driver_station_with_v35',(-16.1,-.4,14.10),(-1.95,-1.5,.25),5,True)
for ob in driver:ob.hide_render=True
render('02_console_and_seats',(-15.85,0,13.97),(-2.6,-.1,.6),5,True)
hidden=[]
for ob in loco.objects:
 hide=ob.type=='FONT' or any(ob.name.startswith(k) for k in ['cab_lower_armour','cab_door_flanking','integrated_cab_pillar','cab_window','cab_armoured_brow','cab_side_inset','cab_sloped_shoulder','cab_back','cab_flat_integrated_roof','door_upper_lintel','open_entry_door','cab_end_upper_armour'])
 if ob.location.y>.4 and any(k in ob.name for k in ['seat','armrest','headrest','terminal','gauge','traction','switch','keycap','toggle','pedal']):hide=True
 if hide and not ob.hide_render:hidden.append(ob);ob.hide_render=True
for ob in driver:ob.hide_render=False
render('03_side_cutaway_actual_body',(-16.2,-1.24,13.91),(0,-12,.20),3.45)
for ob in hidden:ob.hide_render=False
cam.data.type='PERSP';cam.data.lens=20;t=Vector((-16.1,-.4,14.10));cam.location=t+Vector((-1.95,-1.5,.25));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();bpy.ops.wm.save_as_mainfile(filepath=str(Q/'cyberpunk_monorail_cab_v04.blend'),compress=True)
