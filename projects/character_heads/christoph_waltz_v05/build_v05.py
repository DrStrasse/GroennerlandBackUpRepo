from pathlib import Path
import sys,json,hashlib,math
import bpy,numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
from cranial_fields import displacement
from hair_volume import hair_displacement
S=P.parent/'christoph_waltz_v04/delivery/Christoph_Waltz_Landa_HEAD_WIP_v04.blend';G=np.load(P/'work/V04_GEOMETRY.npz');D=np.load(P/'work/V05_DEFORMATION.npz')
print('LOAD_V04',flush=True);bpy.ops.wm.open_mainfile(filepath=str(S));scene=bpy.context.scene;scene.frame_set(1);head=bpy.data.objects['CW_Head_Cage_WIP'];base=np.array([v.co[:] for v in head.data.vertices]);assert base.shape==G['head'].shape and np.max(np.abs(base-G['head']))<1e-5
report={'source_v04_sha256':hashlib.sha256(S.read_bytes()).hexdigest(),'status':'EDITABLE_V05_CANDIDATE_NOT_LIKENESS_APPROVED','protected_face_vertices':int(G['protected'].sum()),'shape_key_checks':{},'hair_separate_from_cranial_correction':True,'not_a_bone_scan':True,'native_gmod_tested':False}
mask=G['protected'];delta=D['head_delta'];assert np.max(np.linalg.norm(delta[mask],axis=1))==0
for key in head.data.shape_keys.key_blocks:
 old=np.array([v.co[:] for v in key.data]);new=old+delta
 for i,p in enumerate(new):key.data[i].co=p
 actual=np.array([v.co[:] for v in key.data]);err=float(np.max(np.linalg.norm(actual[mask]-old[mask],axis=1)));assert err<1e-6;report['shape_key_checks'][key.name]={'max_protected_displacement_cm':err,'relative_animation_displacement_unchanged':True}
for i,v in enumerate(head.data.vertices):v.co=head.data.shape_keys.key_blocks['Basis'].data[i].co
head.data.update()
cap=next(o for o in scene.objects if o.name.startswith('Hair / reference-guided'));hc=np.array([v.co[:] for v in cap.data.vertices]);assert np.max(np.abs(hc-G['hair']))<1e-5
hd=displacement(hc,D['skull'])+hair_displacement(hc,D['hair'],G['hair_taper'])
for i,p in enumerate(hc+hd):cap.data.vertices[i].co=p
rest=cap.data.attributes.get('RestPositionV04') or cap.data.attributes.new(name='RestPositionV04',type='FLOAT_VECTOR',domain='POINT')
for pt,q in zip(rest.data,hc):pt.vector=q
for mat in cap.data.materials:
 if not mat or not mat.use_nodes:continue
 for node in mat.node_tree.nodes:
  if node.type=='SEPXYZ':
   attr=mat.node_tree.nodes.new('ShaderNodeAttribute');attr.attribute_name='RestPositionV04';mat.node_tree.links.new(attr.outputs['Vector'],node.inputs[0])
cap.data.update();cap.name='Hair / separate Landa volume study v05'
bpy.context.view_layer.update()
from mathutils.bvhtree import BVHTree
capbvh=BVHTree.FromObject(cap,bpy.context.evaluated_depsgraph_get())
kd=KDTree(len(hc))
for i,p in enumerate(hc):kd.insert(Vector(p),i)
kd.balance()
for ob in scene.objects:
 if not ob.name.startswith('Hair / combed'):continue
 pts=[pt for sp in ob.data.splines for pt in sp.points];old=np.array([pt.co[:3] for pt in pts]);taper=[]
 for p in old:
  near,index,dist=kd.find(Vector(p));taper.append(G['hair_taper'][index])
 change=displacement(old,D['skull'])+hair_displacement(old,D['hair'],np.array(taper))
 for pt,p in zip(pts,old+change):
  hit,normal,index,dist=capbvh.find_nearest(Vector(p))
  if hit is not None:
   radial=hit-Vector((0,2.5,13.5))
   if normal.dot(radial)<0:normal=-normal
   p=hit+normal*.022
  pt.co=(*p,1)
 ob.name='Hair / combed volume study v05'
# v04 remains the immutable construction source. Avoid duplicating its hidden
# old, unmodified scalp/neck/ear parts inside this new deformed master.
source_collection=bpy.data.collections.get('SOURCE v03 / editable construction parts - hidden')
if source_collection:
 for ob in list(source_collection.objects):bpy.data.objects.remove(ob,do_unlink=True)
 bpy.data.collections.remove(source_collection)
bpy.data.orphans_purge(do_recursive=True)
head['revision']='v05: posterior/temporal/vault correction with exact inner-face mask; separate hair-volume study';head['likeness_user_approved']=False
scene.frame_set(1);report['head_bounds_before_cm']=[base.min(0).tolist(),base.max(0).tolist()];current=np.array([v.co[:] for v in head.data.vertices]);report['head_bounds_after_cm']=[current.min(0).tolist(),current.max(0).tolist()];report['nonfinite_vertices']=int(np.sum(~np.isfinite(current).all(1)));assert report['nonfinite_vertices']==0
head.data.calc_loop_triangles();report['near_zero_tessellation_triangles']=sum((head.data.vertices[t.vertices[1]].co-head.data.vertices[t.vertices[0]].co).cross(head.data.vertices[t.vertices[2]].co-head.data.vertices[t.vertices[0]].co).length<1e-10 for t in head.data.loop_triangles)
for im in bpy.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
report['file_images_packed']=all(im.packed_file for im in bpy.data.images if im.source=='FILE');assert report['file_images_packed']
text=bpy.data.texts.new('V05_README_RU');text.write('v05 — новая проверочная объёмная ревизия. Исправлены преждевременное сужение теменной области и слишком короткая задняя часть; скорректирован свод. Лицевая внутренняя маска из 10032 используемых вершин сохранена точно во всех ключах. Объём причёски задаётся отдельно. Это не точное восстановление скрытой под волосами кости: черепная коррекция художественная и требует визуального одобрения. Отвергнутая совместная подгонка из предыдущей итерации НЕ применена. Исходные конструкции сохраняются в v04, скрытая коллекция с неизменёнными частями сюда не дублировалась. Нативный Source/GMod не подготовлен.')
for ob in bpy.context.selected_objects:ob.select_set(False)
head.select_set(True);bpy.context.view_layer.objects.active=head
out=P/'delivery/Christoph_Waltz_Landa_HEAD_WIP_v05.blend';bpy.ops.wm.save_as_mainfile(filepath=str(out));(P/'work/BUILD_VALIDATION.json').write_text(json.dumps(report,indent=2));print('V05_MODEL_SAVED',json.dumps(report),flush=True)
