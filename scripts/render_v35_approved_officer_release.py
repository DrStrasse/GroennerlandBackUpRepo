"""Spot-render the exact complete-tree cloth geometry and mipmapped maps."""
from pathlib import Path
src=Path('/home/user/scripts/render_cloth_holster_trials.py').read_text().split("\nfor STATE in ['baseline','pants','both']:")[0]
src=src.replace("m.startswith('trial_')", "m.startswith('wc_')")
exec(compile(src,'render_cloth_holster_trials.py','exec'))
BASE=Path('/var/tmp/gr40/release/v35');W=BASE;O=Path('/var/tmp/gr40/final_previews');O.mkdir(parents=True,exist_ok=True)
(O/'normal_blender.png').write_bytes(Path('/var/tmp/gr39/previews/normal_blender.png').read_bytes())
vmtmap={p.stem:p for p in (BASE/'addon/materials').rglob('*.vmt')}
def path(rel):return BASE/rel
STATE='both';files=[(root+n+'.smd',None) for n in ['body','body_of','lo_cb_off','belt']]
render('complete_tree_cloth_army',files,(0,0,39),(14,-75,9),56)
files=[('modelsrc/h/m04/sec/svc/'+n+'.smd',None) for n in ['body','body_of','lo_cb_off','belt','armband_komitet']]
render('complete_tree_cloth_sec',files,(0,0,39),(-25,-75,9),56)
print('COMPLETE_TREE_SPOT_RENDER_DONE',flush=True)
