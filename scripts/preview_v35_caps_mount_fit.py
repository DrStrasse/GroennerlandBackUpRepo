from pathlib import Path
p=Path('/home/user/scripts/diagnose_caps_holster_v35.py').read_text();exec(compile(p[:p.index("for who in ['m04'")],'import_render_helpers','exec'))
O=Path('/var/tmp/gr43/previews');O.mkdir(exist_ok=True)
def path(rel):return W/rel if (W/rel).exists() else B/rel
for who in ['m07','m09']:
 for cap in ['cap_of','cap_pa']:
  for state in ['before','after']:
   HEAD=B/('modelsrc/h/'+who+'/army/svc/head.smd');D=read_smd(HEAD);qc=(HEAD.parent/'model.qc').read_text();EYES={s:(float(x),0,float(z)) for s,x,y,z in re.findall(r'eyeball "eye_(right|left)" "[^\"]+" ([^ ]+) ([^ ]+) ([^ ]+)',qc)}
   bpy.ops.wm.read_factory_settings(use_empty=True);reference_head();load('modelsrc/h/'+who+'/army/svc/'+cap+'.smd',before=state=='before');cam=light((0,0,68.5));cam.data.ortho_scale=17;s=bpy.context.scene;s.cycles.samples=10;s.render.resolution_x=600;s.render.resolution_y=600;s.render.filepath=str(O/(who+'_'+cap+'_'+state+'.jpg'));bpy.ops.render.render(write_still=True)
   if cap=='cap_of':
    cam.location=Vector((20,-12,71));cam.rotation_euler=(Vector((0,0,68.5))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(O/(who+'_'+cap+'_side_'+state+'.jpg'));bpy.ops.render.render(write_still=True)
for state in ['before','after']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 for f in ['body_of','belt','holster']:load('modelsrc/h/m04/army/svc/'+f+'.smd',before=state=='before')
 cam=light((-8.3,-.5,41.3));s=bpy.context.scene;s.cycles.samples=12;s.render.resolution_x=650;s.render.resolution_y=650
 for view,offset,scale in [('overview',(-27,-50,10),18),('mount_detail',(13,-25,8),8)]:
  target=Vector((-8.3,-.5,41.3));cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.filepath=str(O/('holster_'+view+'_'+state+'.jpg'));bpy.ops.render.render(write_still=True)
print('CAP_MOUNT_COMPARISONS_RENDERED',flush=True)
