"""Final small lift, actual serialized new holster; unchanged accepted context."""
from pathlib import Path
src=Path('/home/user/scripts/render_cloth_holster_detail.py').read_text().split("\nfor STATE in ['baseline','pants']:")[0]
exec(compile(src,'render_cloth_holster_detail.py','exec'))
BASE=Path('/var/tmp/gr36/final/v35');W=Path('/var/tmp/gr40/holster_overlay');O=Path('/var/tmp/gr40/previews');O.mkdir(parents=True,exist_ok=True)
def path(rel):return W/rel if Path(rel).name=='holster.smd' and (W/rel).exists() else BASE/rel
vmtmap={p.stem:p for p in (BASE/'addon/materials').rglob('*.vmt')};files=[(root+n+'.smd',None) for n in ['body','body_of','lo_cb_off','belt','holster']]
render('holster_extra4mm',files,(-6.5,0,41),(-35,-30,10),16)
render('holster_mount_close',files,(-6.8,0,43),(-35,-30,10),9)
print('EXTRA4MM_PREVIEW_DONE',flush=True)
