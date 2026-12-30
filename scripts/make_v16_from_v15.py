"""One-shot: derive scripts/build_training_gear_v16.py (+ showcase_v16.py) from the v15 pair.
v16 changes live in geomlib (glyph precision pass: full-ellipse P bowl, concentric U/D arcs,
connected G spur+stem; earcut collinear-merge fix in _applique_solid; denser panel_patch loft
so panel facets no longer poke through seated letters) — this generator only bumps the
version stamp. Safety audit: every 'v15' occurrence in the builder is output-side.
Inputs carry no 'v15': build_training_gear_v3 module, training_gear_v5/github_adapted
source, lc2_suspenders_v13, cloth_armband_parts_v10.
"""
import pathlib

p = pathlib.Path('scripts/build_training_gear_v15.py')
src = p.read_text()
assert src.count('lc2_suspenders_v13') >= 3, src.count('lc2_suspenders_v13')
assert "Path('training_gear_v5/github_adapted')" in src
src = src.replace('v15', 'v16')

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old[:90])
    src = src.replace(old, new)

rep('"""Build training_gear_v16/ — v16 glyph pass: designed typographic armband letter outlines (single-mesh solids, 0.10cm felt, x3 curvature subdivision, wall-UV inset) on top of v14 small-elements cleanup + belt placement logic.',
    '"""Build training_gear_v16/ — v16 letter-precision pass (full-ellipse P bowl, concentric counter arcs, connected G; earcut collinear fix; dense panel loft) on top of v15 glyphs + v14 small-elements cleanup + belt placement logic.')
rep("'base': 'v16: armband lettering rebuilt with designed typographic outlines (M/P/G/U/I/D/E proper counters and arcs) as single-mesh felt solids 0.10cm thick with x3 curvature subdivision — v14 stroke-buffer glyphs had faceted folds at P bowl and lopsided counters; wall UVs inset from clip band (micro-tri collapse at G seam); v14 radio/belt/pouch small-elements cleanup and v13 forms otherwise',",
    "'base': 'v16: letter/symbol precision pass — P bowl full ellipse with concentric counter (v15 -58deg jog made pointy bowl/blob counter), U concentric arcs (v15 offset centre made bottom bar 0.23 vs stroke 0.17), G spur+stem united into ring (v15 spur floated disjoint), M vertex tuned, D arcs denser; _applique_solid drops collinear ring points before earcut (earcut merges them -> wall/top subdivision mismatch nm=96 on G); panel_patch loft densified 13x3 -> 25x7 (coarse panel facets poked through D-panel letters); v15 single-mesh felt 0.10cm x3 subdivision and v14 radio/belt/pouch cleanup retained',")
rep("v16: повязки — типографские контуры букв единым мешем (войлок 0.10 см, строчка по периметру); пояс — порядок предметов и петля у каждого (plate 03); щитков и часов НЕТ.",
    "v16: повязки — буквы точными типографскими контурами единым мешем (войлок 0.10 см, строчка по периметру); пояс — порядок предметов и петля у каждого (plate 03); щитков и часов НЕТ.")

pathlib.Path('scripts/build_training_gear_v16.py').write_text(src)
print('v16 builder written')

q = pathlib.Path('scripts/showcase_v15.py')
ssrc = q.read_text()
assert "Path('training_gear_v15')" in ssrc
ssrc = ssrc.replace('v15', 'v16')
pathlib.Path('scripts/showcase_v16.py').write_text(ssrc)
print('v16 showcase written')
