import bpy,json
from pathlib import Path
p=Path('/home/user/groenner_output/structure.json');r=json.loads(p.read_text());r['preview_selection']['Ranks']='Rank_SS.smd';r['notes']=[x for x in r['notes'] if not x.startswith('Ranks/')];r['notes'].append('Ranks/Rank_SS.smd preserved with original name and enabled as existing optional geometry in reference preview.');p.write_text(json.dumps(r,ensure_ascii=False,indent=2))
o=bpy.data.objects['Rank_SS'];o.hide_render=False;o.hide_set(False)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath='/home/user/groenner_output/AGroenner_workbench.blend',compress=True)
