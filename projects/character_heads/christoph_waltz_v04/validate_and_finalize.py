from pathlib import Path
import bpy,bmesh,math,json
P=Path(__file__).resolve().parent;path=P/'delivery/Christoph_Waltz_Landa_HEAD_WIP_v04.blend'
bpy.ops.wm.open_mainfile(filepath=str(path));scene=bpy.context.scene;head=bpy.data.objects['CW_Head_Cage_WIP'];old=bpy.data.objects['SOURCE v03 accepted face and skull'];rig=bpy.data.objects['CW_WIP_Rig / controls'];mapping={int(k):v for k,v in json.loads((P/'work/V03_TO_V04_VERTEX_MAP.json').read_text()).items()};D=json.loads((P/'work/landmarks.json').read_text())
for m in head.modifiers:
 if m.type=='SUBSURF':m.levels=0;m.render_levels=0;m.show_viewport=False;m.show_render=False;m.name='Optional subdivision - off for boolean cage'
used={i for f in old.data.polygons for i in f.vertices};core={i for i,p in enumerate(old.data.color_attributes['PhotoBlend'].data) if p.color[0]>=.99999};protected=core&used
report={'protected_used_face_vertices':len(protected),'omitted_unused_source_points':sorted(core-used),'missing_used_core_vertices':sorted(protected-set(mapping)),'shape_keys':{},'frames':[],'native_gmod_tested':False}
assert not report['missing_used_core_vertices']
for key in head.data.shape_keys.key_blocks:
 prev=old.data.shape_keys.key_blocks[key.name];d=max((key.data[mapping[i]].co-prev.data[i].co).length for i in protected);report['shape_keys'][key.name]={'max_core_displacement_cm':d};assert d<1e-5
report['images']=[{'name':im.name,'packed':bool(im.packed_file),'resolution':list(im.size)} for im in bpy.data.images if im.source=='FILE'];assert all(im['packed'] for im in report['images'])
def area(ids,key):
 pts=[head.data.shape_keys.key_blocks[key].data[mapping[i]].co for i in ids];return abs(sum(a.x*b.z-b.x*a.z for a,b in zip(pts,pts[1:]+pts[:1])))/2
report['blink']={}
for side in ['L','R']:
 ids=D['aperture_loops']['eye_'+side];a=area(ids,'Basis');b=area(ids,'blink_'+side);report['blink'][side]={'neutral_aperture_cm2':a,'closed_aperture_cm2':b,'remaining_ratio':b/a};assert b/a<.005
basis=head.data.shape_keys.key_blocks['Basis'];jaw=head.data.shape_keys.key_blocks['jaw_open'];report['jaw_lip_gap_cm']={'neutral':(basis.data[mapping[13]].co-basis.data[mapping[14]].co).length,'open':(jaw.data[mapping[13]].co-jaw.data[mapping[14]].co).length}
for fr in [1,16,30,50,70]:
 scene.frame_set(fr);bpy.context.view_layer.update();report['frames'].append({'frame':fr,'keys':{k.name:float(k.value) for k in head.data.shape_keys.key_blocks},'eyes':{n:list(rig.pose.bones[n].rotation_euler) for n in ['Eye.L','Eye.R']}})
assert report['frames'][1]['keys']['blink_L']>.99 and report['frames'][2]['keys']['jaw_open']>.99
assert report['frames'][0]['eyes']!=report['frames'][-1]['eyes']
head.data.calc_loop_triangles();report['zero_area_triangles']=sum((head.data.vertices[t.vertices[1]].co-head.data.vertices[t.vertices[0]].co).cross(head.data.vertices[t.vertices[2]].co-head.data.vertices[t.vertices[0]].co).length<1e-10 for t in head.data.loop_triangles);report['nonfinite_vertices']=sum(not all(math.isfinite(x) for x in v.co) for v in head.data.vertices);assert not report['nonfinite_vertices']
report['extra_subdivision_enabled']=False
report['subdivision_note']='Optional global subdivision disabled: exact-boolean cage with ngons has high memory cost; renders use the existing dense smooth-shaded cage.'
report['visible_skin_meshes']=[o.name for o in scene.objects if o.type=='MESH' and not any(c.hide_render for c in o.users_collection) and not o.hide_render]
text=bpy.data.texts.get('V04_README_RU');text.clear();text.write('v04: единый связный меш кожи головы, ушных раковин и шеи. Локальное точное boolean-объединение и сглаживание переходов. Все 10032 используемые вершины принятой внутренней лицевой области и их мимические формы скопированы точно. 2 прежние неиспользуемые точки удалены. Исходные раздельные части v03 сохранены в скрытой коллекции SOURCE v03 / editable construction parts - hidden. Два отдельных глаза, временный риг и тестовые мимические ключи. Дополнительный глобальный Subdivision отключён: сетка после boolean требует дальнейшей ретопологии; QA показывает существующий плотный меш с гладкими нормалями. Нативная интеграция в Source/GMod не выполнена; это всё ещё WIP, не скан и не завершённая ручная игровая ретопология.')
scene.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(path));(P/'work/FINAL_VALIDATION.json').write_text(json.dumps(report,indent=2));print('FINAL_VALIDATED',json.dumps({k:v for k,v in report.items() if k not in ['images','frames','visible_skin_meshes']}),flush=True)
