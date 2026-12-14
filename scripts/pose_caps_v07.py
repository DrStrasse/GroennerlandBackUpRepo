import bpy,math,json
from pathlib import Path
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');cyb='cyborg' in bpy.data.filepath
new=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('V05_','V06_','V07_'))]
for p in rig.pose.bones:p.rotation_mode='XYZ';p.rotation_euler=(0,0,0)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def coords(o):
 e=o.evaluated_get(dg);me=e.to_mesh();out=[e.matrix_world@v.co for v in me.vertices];e.to_mesh_clear();return out
rest={o.name:coords(o) for o in new}
head='NPCMedium-Head' if cyb else 'ValveBiped.Bip01_Head1';spine='NPCMedium-Spine2' if cyb else 'ValveBiped.Bip01_Spine2'
presets={'head_turn_35':[(head,0,35)],'torso_15':[(spine,0,15)],'arms_local_25':[(('NPCMedium-'+s+'-UpperArm') if cyb else ('ValveBiped.Bip01_'+s+'_UpperArm'),2,25 if s=='L' else -25) for s in ['L','R']]}
r={'scope':'Synthetic small pose edge-length checks of new parts only; not Source animations, not collision/contact acceptance.','poses':{}}
for name,rot in presets.items():
 for p in rig.pose.bones:p.rotation_euler=(0,0,0)
 for bone,axis,angle in rot:rig.pose.bones[bone].rotation_euler[axis]=math.radians(angle)
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();flags=[];worst=1
 for o in new:
  pts=coords(o);ref=rest[o.name];ratios=[]
  for edge in o.data.edges:
   a,b=edge.vertices;d0=(ref[a]-ref[b]).length
   if d0>.03:ratios.append((pts[a]-pts[b]).length/d0)
  if ratios:
   mn,mx=min(ratios),max(ratios);worst=max(worst,mx)
   if mn<.55 or mx>1.6:flags.append({'object':o.name,'min':round(mn,4),'max':round(mx,4)})
 r['poses'][name]={'max_edge_ratio':round(worst,4),'flags':flags}
Path('/home/user/design/v07',Path(bpy.data.filepath).stem+'_pose.json').write_text(json.dumps(r,indent=2))
print('V05_POSE_CHECK',json.dumps(r),flush=True)
# Not saved. Rig is neutral in deliverable.
