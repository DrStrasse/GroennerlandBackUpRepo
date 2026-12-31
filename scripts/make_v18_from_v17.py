"""One-shot: derive scripts/build_training_gear_v18.py (+ showcase_v18.py) from the v17 pair.
v18 changes live in geomlib (patch_v18_geom.py): shipped LC-2 canteen cover rebuilt (flap ears
and front pocket/flap swept on the superellipse cover curvature instead of rotated/flat slabs,
collar+seam piping seated on full-density rings pushed out half a tube radius, pocket snap on
the flap face; the legacy tactical_canteen cover got the same treatment) and field knife rebuilt
(46-ring grip loft, profile-seated flush scale pins, deeper pommel with end-face latch button,
muzzle ring pulled into the guard end, retention strap with per-station frames hugging the grip,
rib stitches removed). Placement geometry (loop channels, envelopes) unchanged. This generator
only bumps the version stamp and updates doc/base/plate strings.
Inputs carry no 'v17': build_training_gear_v3 module, compile/v16 corpus, training_gear_v5
github_adapted source, lc2_suspenders_v13, cloth_armband_parts_v10, prc148_radio_v11.
"""
import pathlib, re

p = pathlib.Path('scripts/build_training_gear_v17.py')
src = p.read_text()
assert src.count('lc2_suspenders_v13') >= 3, src.count('lc2_suspenders_v13')
assert "Path('training_gear_v5/github_adapted')" in src
assert 'training_gear_v17' in src
assert src.count('compile/v17/') == 0, 'v17 builder must not read from a v17 compile tree'
src = src.replace('v17', 'v18')
assert 'compile/v18/' not in src

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old[:90])
    src = src.replace(old, new)

m = re.search(r'"""Build training_gear_v18/.*?\n', src, re.S)
assert m, 'docstring not found'
src = m.start(), src[:m.start()] + ('"""Build training_gear_v18/ — v18 LC-2 canteen-cover + field-knife rebuild (flap ears and front pocket swept on the cover curvature, piping seated on full-density rings; 46-ring grip loft, flush profile-seated scale pins, deeper pommel with end-face latch, muzzle ring seated in the guard end, grip-hugging retention strap) on top of v17 PRC-148 radio face + v16 letter-precision armbands + v14 small-elements cleanup + belt placement logic.\n') + src[m.end():]
src = src[1]

m = re.search(r"'base': 'v18: radio face rebuilt from PRC-148 photos.*?retained',", src, re.S)
assert m, 'base string not found'
src = src[:m.start()] + ("'base': 'v18: shipped LC-2 canteen cover rebuilt (lc2_canteen_cover_v11: flap ears and front pocket+flap swept on the superellipse cover curvature with tapered widths/rounded tips instead of rotated slabs and flat boxes floating off the wall; collar and seam piping re-seated on full-density ring paths pushed out by pr*0.45 (subsampled chords floated as fins); pocket snap moved onto the flap face, pocket stitch row follows the curved flap; legacy tactical_canteen cover rebuilt the same way in geomlib: profile-following rings +0.42 to a yoke cone at the neck, curvature flap, round snap, closed bottom); field knife rebuilt (46-ring grip loft n_corner=4 kills washer faceting; scale pins seated flush by the grip profile formula per pin; pommel seated deeper with round latch button on the end face; muzzle ring centre pulled to x=2.80 R=0.88 tube=0.24 into the guard end; retention strap path hugs the grip sides with per-station orthonormal frames + round snap/stud; white ladder rib stitches removed, smaller edge stitches kept); v17 PRC-148 radio face, v16 armband letterforms and v14 small-elements cleanup retained; placement geometry (loop channels, envelopes) unchanged',") + src[m.end():]

rep("v18: рация — лицо по фото PRC-148 (планка динамика сверху, панель LCD+клавиши с подписями MENU/SCAN/LOCK/MODE/GR/ESC/ALT/LAMP/THALES); повязки v16 без изменений; пояс — порядок предметов и петля у каждого (plate 03); щитков и часов НЕТ.",
    "v18: фляга LC-2 — уши и карман по кривизне чехла, кант посажен на поверхность; нож — рукоять 46 колец, заподлицо заклёпки, кольцо гарды внатяг; рация v17 без изменений; пояс — порядок предметов и петля у каждого (plate 03); щитков и часов НЕТ.")

pathlib.Path('scripts/build_training_gear_v18.py').write_text(src)
print('v18 builder written')

q = pathlib.Path('scripts/showcase_v17.py')
ssrc = q.read_text()
assert "Path('training_gear_v17')" in ssrc
ssrc = ssrc.replace('v17', 'v18')
assert 'compile/v18/' not in ssrc
pathlib.Path('scripts/showcase_v18.py').write_text(ssrc)
print('v18 showcase written')
