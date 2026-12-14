import bpy
from pathlib import Path
O=Path('/home/user/design/v08');s=bpy.context.scene
for family in ['ARMY','FG','ORPO','SEC']:
 for o in bpy.data.objects:
  if o.name.startswith('V08_LIB_'):o.hide_render=o.get('family')!=family;o.hide_set(o.hide_render)
 s.render.filepath=str(O/('ranks_'+family+'.png'));bpy.ops.render.render(write_still=True);print('V08_CATALOG_RENDERED',family,flush=True)
# Emblem and braid close view for inspection.
for o in bpy.data.objects:
 if o.name.startswith('V08_LIB_'):o.hide_render=o.name!='V08_LIB_ARMY_16';o.hide_set(o.hide_render)
o=bpy.data.objects['V08_LIB_ARMY_16'];s.camera.location=(o.location.x,o.location.y-2.425,20);s.camera.data.ortho_scale=5.7;s.render.resolution_x=1100;s.render.resolution_y=1100;s.render.filepath=str(O/'rank16_detail.png');bpy.ops.render.render(write_still=True)
print('V08_CATALOGS_COMPLETE',flush=True)
