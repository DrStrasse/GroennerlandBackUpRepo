import bpy
for o in bpy.data.objects:
 if o.name.startswith('V08_LIB_'):visible=o.get('family')=='ARMY';o.hide_render=not visible;o.hide_set(not visible)
s=bpy.data.texts.new('V08_CATALOG_SWITCH.py');s.write('''# Show the full rank catalog for one color family.\nimport bpy\nFAMILY = "ARMY" # ARMY / FG / ORPO / SEC\nfor obj in bpy.data.objects:\n    if obj.name.startswith("V08_LIB_"):\n        show = obj.get("family") == FAMILY\n        obj.hide_render = not show\n        obj.hide_set(not show)\n''')
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True);print('V08_LIBRARY_OPEN_VISIBLE',flush=True)
