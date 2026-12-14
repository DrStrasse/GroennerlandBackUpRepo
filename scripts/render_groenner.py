import bpy,json,sys
from pathlib import Path
from mathutils import Vector
O=Path('/home/user/groenner_output');r=json.loads((O/'structure.json').read_text());s=bpy.context.scene;cam=s.camera
obs=[o for o in bpy.data.objects if o.type=='MESH' and 'source_smd' in o]
def select(choices):
 for o in obs:
  g=o['bodygroup'];v=g=='Head' or choices.get(g)==o['source_smd'];o.hide_render=not v;o.hide_set(not v)
def shot(name,pos,target,scale,res=(850,1100),samples=32):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.cycles.samples=samples;s.render.filepath=str(O/f'renders/{name}.png');bpy.ops.render.render(write_still=True);print('RENDERED',name,flush=True)
shot('Groenner_reference',(95,-210,85),(0,0,35),84)
if '--first-only' in sys.argv:sys.exit(0)
shot('Groenner_back',(-95,210,85),(0,0,35),84)
shot('Groenner_armband',(-150,-95,83),(-9,0,52),39,(1000,950),40)
shot('Groenner_portrait',(42,-180,85),(0,-1,62),29,(950,1000),40)
select({k:vs[0] for k,vs in r['bodygroups'].items()})
shot('Groenner_QC_default',(95,-210,85),(0,0,35),84)
print('ALL_DONE',flush=True)
