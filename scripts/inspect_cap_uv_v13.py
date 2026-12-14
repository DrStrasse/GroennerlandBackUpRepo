import bpy,json
from pathlib import Path
r={}
for name in ['V07_CAP_CROWN_AND_BAND','04_pants_slacks']:
 o=bpy.data.objects[name];me=o.data;u=me.uv_layers.active;r[name]={'uv':[{'v':list(p.vertices),'uv':[tuple(u.data[li].uv) for li in p.loop_indices],'mi':p.material_index} for p in me.polygons]}
Path('/home/user/design/v13/uv_before.json').write_text(json.dumps(r));print('UV_DUMP_COMPLETE',flush=True)
