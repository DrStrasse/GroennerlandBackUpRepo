"""Higher-sample 20cm cloth detail and unobstructed complete holster context."""
from pathlib import Path
src=Path('/home/user/scripts/render_cloth_holster_trials.py').read_text().split("\nfor STATE in ['baseline','pants','both']:")[0]
exec(compile(src,'render_cloth_holster_trials.py','exec'))
# Preserve real native texture scale; magnify camera, not the weave.
# Adjust samples identically for the paired baseline and revised shots.
# The imported script retains its evaluated loader+render source in `code`.
render_code=globals()['code'].replace('s.cycles.samples=12','s.cycles.samples=64')
# Do not reset configuration globals while redefining only the render function.
start=render_code.index('def render(');exec(compile(render_code[start:],'detail_render_function','exec'))
for STATE in ['baseline','pants']:
 files=[(root+'lo_sh_off.smd',None)]
 render('weave_macro_'+STATE,files,(-4,-3,30),(10,-70,3),8)
for STATE in ['baseline','both']:
 files=[(root+n+'.smd',None) for n in ['body','body_of']]
 render('tunic_macro_'+STATE,files,(-2,-3,51),(10,-70,3),8)
for STATE in ['holster_before','holster_after']:
 files=[(root+n+'.smd',None) for n in ['body','body_of','lo_cb_off','belt','holster']]
 render(STATE,files,(-6.5,0,41),(-35,-30,10),16)
print('CLOTH_MACRO_AND_CONTEXT_COMPLETE',flush=True)
