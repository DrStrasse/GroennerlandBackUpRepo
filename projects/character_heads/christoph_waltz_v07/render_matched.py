from pathlib import Path
import bpy,json,os
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;baseline=os.environ.get('BASELINE')=='1'
model=P.parent/'christoph_waltz_v06/delivery/Christoph_Waltz_Landa_HEAD_WIP_v06.blend' if baseline else P/'delivery/Christoph_Waltz_Landa_HEAD_WIP_v07.blend'
bpy.ops.wm.open_mainfile(filepath=str(model));scene=bpy.context.scene;scene.frame_set(1)
col=bpy.data.collections.get('SOURCE v03 / editable construction parts - hidden')
if col:
 for ob in list(col.objects):bpy.data.objects.remove(ob,do_unlink=True)
 bpy.data.collections.remove(col);bpy.data.orphans_purge(do_recursive=True)
scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=True;scene.render.resolution_x=760;scene.render.resolution_y=760;scene.render.resolution_percentage=100
cam=scene.camera;cam.data.type='ORTHO';clay=bpy.data.materials.new('Matched volume clay v05');clay.use_nodes=True;clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.34,.37,.40,1);clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.68;scene.view_layers[0].material_override=None
S=Matrix(((1,0,0),(0,0,-1),(0,1,0)));offset=Vector((0,0,10));views=json.loads((P/'research/FACE_LOCKED_CAMERAS.json').read_text())['views'];metadata=[]
for name,file,crop in [('portrait','images (2).jpeg',(100,0,300)),('film','HANSLANDA_(1).jpg',(65,0,300))]:
 v=next(v for v in views if v['file']==file);R=Matrix(v['rotation_canonical_to_image']);right=S@Vector([R[i][0] for i in range(3)]);up=S@Vector([R[i][1] for i in range(3)]);forward=S@Vector([R[i][2] for i in range(3)]);scale=v['scale'];tx,ty=v['translation_2d'];x,y,w=crop
 pos=right*(offset.dot(right)-(tx-x-w/2)/scale)+up*(offset.dot(up)-(ty+y+w/2)/scale)+forward*85;M=Matrix((right,up,forward)).transposed().to_4x4();M.translation=pos;cam.matrix_world=M;cam.data.ortho_scale=w/scale
 dest=P/'QA'/('matched_'+('v06_' if baseline else 'v07_')+name+'.png')
 if not dest.exists():scene.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('MATCHED_VOLUME_RENDER',dest.name,flush=True)
 metadata.append({'name':name,'source_user_photo':file,'square_crop_xywh':[x,y,w,w],'camera':'unchanged orthographic fit to accepted face; approximate, not calibrated','showing':'textured geometry; same face-locked approximate camera; not a calibrated scan'})
(P/'research/MATCHED_VIEW_SETTINGS.json').write_text(json.dumps(metadata,indent=2));print('MATCHED_VIEWS_COMPLETE',flush=True)
