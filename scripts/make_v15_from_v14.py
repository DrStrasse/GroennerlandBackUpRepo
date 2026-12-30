"""One-shot: derive scripts/build_training_gear_v15.py (+ showcase_v15.py) from the v14 pair.
v15 changes live in geomlib (designed typographic glyph outlines, 0.10cm felt, x3
subdivision, wall-UV inset fix) — this generator only bumps the version stamp.
Safety audit: every 'v14' occurrence in the builder is output-side (OUT dir, model
names, qa keys, captions). Inputs carry no 'v14': build_training_gear_v3 module,
training_gear_v5/github_adapted source, lc2_suspenders_v13, cloth_armband_parts_v10.
"""
import pathlib

p = pathlib.Path('scripts/build_training_gear_v14.py')
src = p.read_text()
assert src.count('lc2_suspenders_v13') >= 3, src.count('lc2_suspenders_v13')
assert "Path('training_gear_v5/github_adapted')" in src
src = src.replace('v14', 'v15')

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old[:90])
    src = src.replace(old, new)

rep('"""Build training_gear_v15/ — armbands retrained (tapered cloth) + belt placement logic rebuilt.',
    '"""Build training_gear_v15/ — v15 glyph pass: designed typographic armband letter outlines (single-mesh solids, 0.10cm felt, x3 curvature subdivision, wall-UV inset) on top of v14 small-elements cleanup + belt placement logic.')
rep("'base': 'v15: small-elements cleanup — armband applique as single-mesh outline solids (was overlapping ribbons), radio keys/screws/LCD/PTT reseated flush (was floating/proud), belt twin-prong buckle + seated eyelets (roller disc removed) + arc-length stitch pitch + keeper loops tightened; v13 forms otherwise',",
    "'base': 'v15: armband lettering rebuilt with designed typographic outlines (M/P/G/U/I/D/E proper counters and arcs) as single-mesh felt solids 0.10cm thick with x3 curvature subdivision — v14 stroke-buffer glyphs had faceted folds at P bowl and lopsided counters; wall UVs inset from clip band (micro-tri collapse at G seam); v14 radio/belt/pouch small-elements cleanup and v13 forms otherwise',")
rep("v15: повязки — конусная лента и строчка по периметру букв; пояс — новый порядок предметов, петля на ремне у каждого (plate 03); щитков и часов НЕТ.",
    "v15: повязки — типографские контуры букв единым мешем (войлок 0.10 см, строчка по периметру); пояс — порядок предметов и петля у каждого (plate 03); щитков и часов НЕТ.")
rep("Audit v9 -> v15 minDist", "Audit v9 -> v14 minDist")  # historical comment stays truthful

pathlib.Path('scripts/build_training_gear_v15.py').write_text(src)
print('v15 builder written')

q = pathlib.Path('scripts/showcase_v14.py')
ssrc = q.read_text()
assert "Path('training_gear_v14')" in ssrc
ssrc = ssrc.replace('v14', 'v15')
pathlib.Path('scripts/showcase_v15.py').write_text(ssrc)
print('v15 showcase written')
