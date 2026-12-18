from pathlib import Path
import bpy,numpy as np,json
P=Path(__file__).resolve().parent;S=P.parent/'christoph_waltz_v08/delivery/Christoph_Waltz_Landa_HEAD_WIP_v08.blend';bpy.ops.wm.open_mainfile(filepath=str(S));scene=bpy.context.scene;scene.frame_set(1);h=bpy.data.objects['CW_Head_Cage_WIP'];bpy.context.view_layer.update();ev=h.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();base=np.array([v.co[:] for v in h.data.vertices]);world=np.array([h.matrix_world@v.co for v in me.vertices]);G=np.load(P.parent/'christoph_waltz_v05/work/V04_GEOMETRY.npz');mp=json.loads((P.parent/'christoph_waltz_v04/work/V03_TO_V04_VERTEX_MAP.json').read_text());idx=np.array([mp.get(str(i),-1) for i in range(468)]);face=G['face'].copy()
for i,j in enumerate(idx):
 if j>=0:face[i]=world[j]
np.savez_compressed(P/'work/V08_GEOMETRY.npz',head=base,world=world,face=face,face_indices=idx)
print('TRANSFORM',h.matrix_world[:],flush=True);print('BASE_WORLD_MAX',np.max(abs(world-base)),flush=True);print('FACE_SOURCE_DELTA',np.max(abs(face-G['face'])),flush=True);print('EXPORTED',len(base),len(world),flush=True)
