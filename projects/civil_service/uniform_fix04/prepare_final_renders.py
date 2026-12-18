"""Move obsolete preview renders out of final QA before rendering corrected geometry.
Never keep a stale image because a renderer skips an already-existing output.
"""
from pathlib import Path
import shutil,time
P=Path(__file__).resolve().parent;old=Path('/var/tmp/gr_uniform_fix04')/('obsolete_renders_'+str(time.time_ns()));old.mkdir(parents=True)
for p in (P/'QA').glob('*.png'):shutil.move(str(p),str(old/p.name))
for name in ['RENDER_RUN.json']:
 p=P/name
 if p.exists():shutil.move(str(p),str(old/name))
# The earlier comparison is clearly a first trial, but current final comparison
# is regenerated after the batch. Do not silently relabel a stale trial as final.
print('OLD_PREVIEWS_MOVED_FOR_FRESH_RERENDER',old,flush=True)
