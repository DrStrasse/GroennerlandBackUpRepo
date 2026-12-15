"""Render actual preview SMD with accepted uniform; no source installation."""
from pathlib import Path
code=Path('/home/user/scripts/preview_v35_final.py').read_text().split("\nif MODE in ['all','mount']:")[0]
exec(compile(code,'preview_v35_final.py','exec'))
BASE=Path('/var/tmp/gr36/final/v35');W=Path('/var/tmp/gr38/band_overlay');O=Path('/var/tmp/gr38/bands');vmtmap={p.stem:p for p in (BASE/'addon/materials').rglob('*.vmt')};vmtmap.update({p.stem:p for p in (W/'addon/materials').rglob('*.vmt')})
for key,dept in [('orpo','orpo'),('komitet','sec'),('gestapo','sec')]:
 root='modelsrc/h/m04/'+dept+'/svc/';files=[(root+n+'.smd',None) for n in ['body','body_of','armband_'+key]]
 render(key+'_right_arm',files,(-10.8,1.5,54.5),(-35,-20,8),19)
