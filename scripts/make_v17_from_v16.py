"""One-shot: derive scripts/build_training_gear_v17.py (+ showcase_v17.py) from the v16 pair.
v17 changes live in geomlib (patch_v17_geom.py): PRC-148 face rebuilt from photo anatomy
(refs_logic/radio_prc148) — horizontal speaker-slot band, framed control sub-panel with LCD,
MENU/SCAN/LOCK labels, 3x2 oval keys with legends, ALT, LAMP, THALES plate, cross screws;
antenna collar to the front-left top corner; envelope/placement/loops unchanged. This
generator only bumps the version stamp, updates the radio material map (_rad_mat: labels and
legends -> stitch_cream, LCD screen -> stitch_cream, speaker slots/LCD pixels -> neoprene_dark)
and the doc/base strings.
Inputs carry no 'v16': build_training_gear_v3 module, training_gear_v5/github_adapted
source, lc2_suspenders_v13, cloth_armband_parts_v10, prc148_radio_v11.
"""
import pathlib

p = pathlib.Path('scripts/build_training_gear_v16.py')
src = p.read_text()
assert src.count('lc2_suspenders_v13') >= 3, src.count('lc2_suspenders_v13')
assert "Path('training_gear_v5/github_adapted')" in src
assert 'training_gear_v16' in src
src = src.replace('v16', 'v17')
# INPUT corpus paths must stay on the v16 compile tree (only outputs move to v17)
assert src.count('compile/v17/') >= 4, src.count('compile/v17/')
src = src.replace('compile/v17/', 'compile/v16/')

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old[:90])
    src = src.replace(old, new)

rep('"""Build training_gear_v17/ — v17 letter-precision pass (full-ellipse P bowl, concentric counter arcs, connected G; earcut collinear fix; dense panel loft) on top of v15 glyphs + v14 small-elements cleanup + belt placement logic.',
    '"""Build training_gear_v17/ — v17 radio face rebuilt from PRC-148 photo anatomy (speaker-slot band across the top, framed control sub-panel: LCD + MENU/SCAN/LOCK labels + 3x2 oval keys with legends + ALT + LAMP + THALES plate, cross screws; antenna collar at the front-left top corner) on top of v16 letter-precision armbands + v14 small-elements cleanup + belt placement logic.')

rep("""        if 'stitch' in sn_ or 'indicator' in sn_:
            return 'stitch_cream'
        if 'rivet' in sn_ or 'snap' in sn_ or 'screw' in sn_ or 'screen' in sn_ or 'nameplate' in sn_:
            return 'gunmetal_steel'""",
    """        if 'stitch' in sn_ or 'indicator' in sn_ or 'label' in sn_ or 'legend' in sn_:
            return 'stitch_cream'
        if 'lcd_pixel' in sn_ or 'speaker_slot' in sn_:
            return 'neoprene_dark'
        if 'lcd_screen' in sn_:
            return 'stitch_cream'
        if 'rivet' in sn_ or 'snap' in sn_ or 'screw' in sn_ or 'screen' in sn_ or 'nameplate' in sn_:
            return 'gunmetal_steel'""")

import re
m = re.search(r"'base': 'v17: letter/symbol precision pass.*?retained',", src, re.S)
assert m, 'base string not found'
src = src[:m.start()] + ("'base': 'v17: radio face rebuilt from PRC-148 photos (horizontal speaker-slot band across the top;"
    " framed control sub-panel with recessed-bezel LCD + pale screen with pixel bars, MENU/SCAN/LOCK printed labels above a"
    " 3x2 oval key pad with white key legends MODE/GR/ESC/triangles/ENT, round ALT key bottom-left, LAMP label, horizontal"
    " THALES brand plate, cross-slot screws; antenna collar moved to the front-left top-deck corner, VOL/CH knobs shifted back;"
    " text as flat prism geometry (block glyphs mirrored to read head-on from +Y); envelope, holster sleeve, belt loop, PTT side"
    " and rear battery seam/latch unchanged so placement/clearance audits carry over; v16 armband letterform precision and v14"
    " small-elements cleanup retained',") + src[m.end():]

rep("v17: повязки — буквы точными типографскими контурами единым мешем (войлок 0.10 см, строчка по периметру); пояс — порядок предметов и петля у каждого (plate 03); щитков и часов НЕТ.",
    "v17: рация — лицо по фото PRC-148 (планка динамика сверху, панель LCD+клавиши с подписями MENU/SCAN/LOCK/MODE/GR/ESC/ALT/LAMP/THALES); повязки v16 без изменений; пояс — порядок предметов и петля у каждого (plate 03); щитков и часов НЕТ.")

pathlib.Path('scripts/build_training_gear_v17.py').write_text(src)
print('v17 builder written')

q = pathlib.Path('scripts/showcase_v16.py')
ssrc = q.read_text()
assert "Path('training_gear_v16')" in ssrc
ssrc = ssrc.replace('v16', 'v17')
ssrc = ssrc.replace('compile/v17/', 'compile/v16/')  # input corpus paths stay on the v16 tree
pathlib.Path('scripts/showcase_v17.py').write_text(ssrc)
print('v17 showcase written')
