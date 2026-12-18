from pathlib import Path
import bpy,numpy as np,json
P=Path(__file__).resolve().parent;S=P.parent/'christoph_waltz_v04'
bpy.ops.wm.open_mainfile(filepath=str(S/'delivery/Christoph_Waltz_Landa_HEAD_WIP_v04.blend'));bpy.context.scene.frame_set(1)
h=bpy.data.objects['CW_Head_Cage_WIP'];src=bpy.data.objects['SOURCE v03 accepted face and skull'];hair=next(o for o in bpy.context.scene.objects if o.name.startswith('Hair / reference-guided'))
co=np.array([v.co[:] for v in h.data.vertices]);fc=np.array([v.co[:] for v in src.data.vertices[:468]]);norm=np.array([v.normal[:] for v in src.data.vertices[:468]]);hc=np.array([v.co[:] for v in hair.data.vertices]);mp=json.loads((S/'work/V03_TO_V04_VERTEX_MAP.json').read_text());w=[p.color[0] for p in src.data.color_attributes['PhotoBlend'].data];protected=np.zeros(len(co),bool)
for k,v in mp.items():
 if w[int(k)]>=.99999:protected[v]=True
np.savez_compressed(P/'work/V04_GEOMETRY.npz',head=co,face=fc,face_normals=norm,hair=hc,protected=protected)
print('EXPORTED_REFERENCE_GEOMETRY',len(co),int(protected.sum()),flush=True)
