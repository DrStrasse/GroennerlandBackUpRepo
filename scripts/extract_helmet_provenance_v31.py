import bpy,json
from pathlib import Path
R=Path('/home/user');bpy.ops.wm.open_mainfile(filepath=str(R/'design/v19/cyborg_parade.blend'));bpy.context.view_layer.update();rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');out={}
for o in bpy.data.objects:
 if o.type!='MESH' or not (o.name.startswith('V18_helmet') or o.name=='V18_head_lead_collar'):continue
 out[o.name]={'points':[[*(o.matrix_world@v.co-rig.location)] for v in o.data.vertices],'triangles':[[*(o.matrix_world@o.data.vertices[i].co-rig.location)] for p in o.data.polygons for i in p.vertices],'materials':[m.name if m else None for m in o.data.materials]}
(R/'reports/v31/helmet_provenance.json').write_text(json.dumps(out));print('V31_HELMET_PROVENANCE_EXTRACTED',len(out),flush=True)
