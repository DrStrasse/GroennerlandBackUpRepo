"""One-shot: derive scripts/build_training_gear_v14.py from the v13 builder.
v14 changes live in geomlib/belt-builder (single-mesh outline armband applique, radio
small-elements reseating, belt buckle/eyelet/stitch fixes) — this generator only bumps
the version stamp (protecting the geomlib function name lc2_suspenders_v13)."""
import pathlib

p = pathlib.Path('scripts/build_training_gear_v13.py')
src = p.read_text()
assert src.count('lc2_suspenders_v13') >= 3, src.count('lc2_suspenders_v13')
src = src.replace('lc2_suspenders_v13', 'lc2_suspenders@@KEEP@@')
src = src.replace('v13', 'v14')
src = src.replace('lc2_suspenders@@KEEP@@', 'lc2_suspenders_v13')

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old[:90])
    src = src.replace(old, new)

rep("'base': 'v14: armbands retrained tapered cloth (A in kit); belt waist order + loop placement rebuilt; pads/watch removed',",
    "'base': 'v14: small-elements cleanup — armband applique as single-mesh outline solids (was overlapping ribbons), radio keys/screws/LCD/PTT reseated flush (was floating/proud), belt twin-prong buckle + seated eyelets (roller disc removed) + arc-length stitch pitch + keeper loops tightened; v13 forms otherwise',")

pathlib.Path('scripts/build_training_gear_v14.py').write_text(src)
print('v14 script written')
