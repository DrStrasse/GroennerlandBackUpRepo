import bpy,json,math
from pathlib import Path
O=Path('/home/user/design/v03');s=bpy.context.scene;rig=bpy.data.objects['army_male_04_rig'];head=bpy.data.objects['army_male_04_male_04_reference'];r=json.loads((O/'engineering_report.json').read_text());out={}
objects=[o for o in bpy.data.objects if o.type=='MESH' and (o.get('v03_bound') or o==bpy.data.objects.get('army_male_04_wehrmachtbody'))]
for n in ['head_turn','knee_flex','arms_up','torso_twist']:
 rig.animation_data.action=bpy.data.actions['V03_TEST_'+n];s.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();flags=[]
 for o in objects:
  e=o.evaluated_get(dg);me=e.to_mesh();ratios=[]
  if len(me.vertices)==len(o.data.vertices):
   for ed in o.data.edges:
    a,b=ed.vertices;l=(o.data.vertices[a].co-o.data.vertices[b].co).length
    if l<.03:continue
    new=(me.vertices[a].co-me.vertices[b].co).length;ratios.append(new/l)
  if ratios and (max(ratios)>1.6 or min(ratios)<.55):flags.append({'object':o.name,'min_edge_ratio':min(ratios),'max_edge_ratio':max(ratios),'policy':o.get('weight_policy','source')})
  e.to_mesh_clear()
 out[n]=sorted(flags,key=lambda a:-a['max_edge_ratio'])
r['strain_checks']={'poses':out,'threshold':'Flag edge length >1.6x or <0.55x rest for edges >=0.03 units; flags require inspection, not automatic geometric failures.','note':'Normalised weights and finite vertices do not prove good strap/contact deformation.'}
(O/'engineering_report.json').write_text(json.dumps(r,indent=2));print(json.dumps(out,indent=2))
