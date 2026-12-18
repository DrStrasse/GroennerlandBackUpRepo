from pathlib import Path
import bpy,numpy as np,json,bmesh,hashlib
P=Path(__file__).resolve().parent;newpath=P/'delivery/Christoph_Waltz_Landa_HEAD_WIP_v05.blend';oldpath=P.parent/'christoph_waltz_v04/delivery/Christoph_Waltz_Landa_HEAD_WIP_v04.blend'
bpy.ops.wm.open_mainfile(filepath=str(newpath));scene=bpy.context.scene;head=bpy.data.objects['CW_Head_Cage_WIP'];rig=bpy.data.objects['CW_WIP_Rig / controls'];G=np.load(P/'work/V04_GEOMETRY.npz');mask=G['protected'];count=len(head.data.vertices)
with bpy.data.libraries.load(str(oldpath),link=False) as (src,dst):dst.objects=['CW_Head_Cage_WIP']
old=dst.objects[0];assert len(old.data.vertices)==count
report={'reopened':True,'frame_on_open':scene.frame_current,'vertices':count,'polygons':len(head.data.polygons),'protected_vertices':int(mask.sum()),'keys':{},'frames':[],'native_gmod_tested':False}
for key in head.data.shape_keys.key_blocks:
 a=np.array([p.co[:] for p in key.data]);b=np.array([p.co[:] for p in old.data.shape_keys.key_blocks[key.name].data]);err=float(np.max(np.linalg.norm((a-b)[mask],axis=1)));assert err<1e-6;report['keys'][key.name]={'max_protected_difference_cm':err}
for fr in [1,16,30,50,70]:
 scene.frame_set(fr);bpy.context.view_layer.update();report['frames'].append({'frame':fr,'keys':{k.name:float(k.value) for k in head.data.shape_keys.key_blocks},'eye_eulers':{n:list(rig.pose.bones[n].rotation_euler) for n in ['Eye.L','Eye.R']}})
assert report['frames'][1]['keys']['blink_L']>.99 and report['frames'][2]['keys']['jaw_open']>.99;assert report['frames'][0]['eye_eulers']!=report['frames'][-1]['eye_eulers']
bm=bmesh.new();bm.from_mesh(head.data);report['boundary_edges']=sum(e.is_boundary for e in bm.edges);report['edges_over2']=sum(len(e.link_faces)>2 for e in bm.edges);bm.free();assert report['boundary_edges']==128 and report['edges_over2']==0
report['all_original_file_images_packed']=all(i.packed_file for i in bpy.data.images if i.source=='FILE');assert report['all_original_file_images_packed'];report['source_v04_sha256']=hashlib.sha256(oldpath.read_bytes()).hexdigest();assert report['source_v04_sha256']=='e0298b406b72b0c9fd9f9ce36accc70150b4a58899a40af9e0f76afca6583909';report['master_sha256']=hashlib.sha256(newpath.read_bytes()).hexdigest()
(P/'work/REOPEN_AND_ANIMATION.json').write_text(json.dumps(report,indent=2));print('V05_REOPEN_VALIDATED',json.dumps({k:v for k,v in report.items() if k!='frames'}),flush=True)
