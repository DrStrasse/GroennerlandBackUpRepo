from pathlib import Path
import bpy,numpy as np,json,bmesh,hashlib
P=Path(__file__).resolve().parent;newpath=P/'delivery/Christoph_Waltz_Landa_HEAD_WIP_v08.blend';oldpath=P.parent/'christoph_waltz_v07/delivery/Christoph_Waltz_Landa_HEAD_WIP_v07.blend'
bpy.ops.wm.open_mainfile(filepath=str(newpath));scene=bpy.context.scene;head=bpy.data.objects['CW_Head_Cage_WIP'];rig=bpy.data.objects['CW_WIP_Rig / controls'];G=np.load(P.parent/'christoph_waltz_v05/work/V04_GEOMETRY.npz');mask=G['protected'];count=len(head.data.vertices)
with bpy.data.libraries.load(str(oldpath),link=False) as (src,dst):dst.objects=['CW_Head_Cage_WIP']
old=dst.objects[0];assert len(old.data.vertices)==count
report={'reopened':True,'frame_on_open':scene.frame_current,'vertices':count,'polygons':len(head.data.polygons),'protected_vertices':int(mask.sum()),'keys':{},'frames':[],'native_gmod_tested':False}
for key in head.data.shape_keys.key_blocks:
 a=np.array([p.co[:] for p in key.data]);b=np.array([p.co[:] for p in old.data.shape_keys.key_blocks[key.name].data]);err=float(np.max(np.linalg.norm((a-b)[mask],axis=1)));assert err<1e-6;report['keys'][key.name]={'max_protected_difference_cm':err}
upper=np.load(P/'work/V08_NECK_DELTA.npz')['unchanged_upper_head']
for key in head.data.shape_keys.key_blocks:
 a=np.array([p.co[:] for p in key.data]);b=np.array([p.co[:] for p in old.data.shape_keys.key_blocks[key.name].data]);assert np.max(abs(a[upper]-b[upper]))==0
report['all_upper_head_vertices_exactly_unchanged']=True
# Hair objects retain their original mesh/curve geometry and transforms.
with bpy.data.libraries.load(str(oldpath),link=False) as (src,dst):dst.objects=[n for n in src.objects if n.startswith('Hair /')]
for other in dst.objects:
 original_name=other.name.rsplit('.',1)[0] if other.name.rsplit('.',1)[-1].isdigit() else other.name
 cur=bpy.data.objects.get(original_name)
 if cur is None:raise AssertionError('Hair object correspondence missing')
 if cur.type=='MESH':assert np.array_equal(np.array([v.co[:] for v in cur.data.vertices]),np.array([v.co[:] for v in other.data.vertices]))
 else:assert np.array_equal(np.array([p.co[:] for sp in cur.data.splines for p in sp.points]),np.array([p.co[:] for sp in other.data.splines for p in sp.points]))
 bpy.data.objects.remove(other,do_unlink=True)
report['hair_geometry_exactly_unchanged']=True
for fr in [1,16,30,50,70]:
 scene.frame_set(fr);bpy.context.view_layer.update();report['frames'].append({'frame':fr,'keys':{k.name:float(k.value) for k in head.data.shape_keys.key_blocks},'eye_eulers':{n:list(rig.pose.bones[n].rotation_euler) for n in ['Eye.L','Eye.R']}})
assert report['frames'][1]['keys']['blink_L']>.99 and report['frames'][2]['keys']['jaw_open']>.99;assert report['frames'][0]['eye_eulers']!=report['frames'][-1]['eye_eulers']
bm=bmesh.new();bm.from_mesh(head.data);report['boundary_edges']=sum(e.is_boundary for e in bm.edges);report['edges_over2']=sum(len(e.link_faces)>2 for e in bm.edges);bm.free();assert report['boundary_edges']==128 and report['edges_over2']==0
report['all_original_file_images_packed']=all(i.packed_file for i in bpy.data.images if i.source=='FILE');assert report['all_original_file_images_packed'];report['source_v07_sha256']=hashlib.sha256(oldpath.read_bytes()).hexdigest();assert report['source_v07_sha256']=='d698744f0cb20b304735155a366101748aba93ac5b8936ead7de95b28543a635';report['master_sha256']=hashlib.sha256(newpath.read_bytes()).hexdigest()
report['hair_objects']=[{'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None,'parent_type':o.parent_type,'parent_bone':o.parent_bone,'finite':all(all(__import__('math').isfinite(c) for c in v.co) for v in o.data.vertices) if o.type=='MESH' else True} for o in scene.objects if o.name.startswith('Hair /')]
assert all(o['finite'] for o in report['hair_objects'])
assert all(o['parent']==rig.name and o['parent_bone']=='Head' for o in report['hair_objects'])
scene.frame_set(1);bpy.context.view_layer.update()
ob=next(o for o in scene.objects if o.name.startswith('Hair / v07 swept'));before=ob.matrix_world.copy();pose=rig.pose.bones['Head'];mode=pose.rotation_mode;rot=pose.rotation_euler.copy();quat=pose.rotation_quaternion.copy();pose.rotation_mode='XYZ';pose.rotation_euler.y=.20;bpy.context.view_layer.update();after=ob.matrix_world.copy();report['hair_follows_head_pose']=sum(abs(before[i][j]-after[i][j]) for i in range(4) for j in range(4))>.1;assert report['hair_follows_head_pose'];pose.rotation_euler=rot;pose.rotation_quaternion=quat;pose.rotation_mode=mode;bpy.context.view_layer.update()
(P/'work/REOPEN_AND_ANIMATION.json').write_text(json.dumps(report,indent=2));print('V08_REOPEN_VALIDATED',json.dumps({k:v for k,v in report.items() if k!='frames'}),flush=True)
