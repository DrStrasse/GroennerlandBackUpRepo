"""One-shot: derive scripts/build_training_gear_v6.py from the v5 script."""
import pathlib

src = pathlib.Path('scripts/build_training_gear_v5.py').read_text()
orig = src

# docstring: replace whole first docstring block
i1 = src.index('"""') + 3
i2 = src.index('"""', i1)
doc = '''Build training_gear_v6/ — pads rebuilt on REAL AltaCONTOUR/Viper construction.

User QA (2026-12-25, on v5): watch and bayonet-knife turned out better than the
elbow/knee pads; pads v5 = working version, not reference. User then directed:
keep learning, study soldier/equipment photos from several sides (incl. Pinterest).

Study findings (reference_study/STUDY_RU.md): real hard pads are NOT sleeve+hinge
garments. Front = flat oval cap with rolled rim bead + 6 grommet eyelets (knee) /
4 (elbow), sitting in a pocket on a 3-section articulated foam body (upper/middle/
lower sections joined only by fabric intervals at the joint). Straps do NOT cross
the front: wide back-arc straps run behind the limb, each ending in ONE triangular
AltaLok tab with a single round post just outside the foam edge.

v6 changes ONLY the pads (alta_style=True in sculpted_limb_pad, gated in geomlib):
flat cap (exponent 0.92, horizontal ribs, rim bead piping, 6 steel grommets),
front foam sections wrapping +-115deg (upper/lower bone) + recessed fabric interval
band at the axis, back-arc straps (upper 4.2cm / lower 3.2cm) with triangular side
tabs, no hinge plates / cup tabs / front patches / sleeve binding. All other items
(belt, pouches, canteen, radio, knife, watch, armband) = v5 unchanged.
'''
src = src[:i1] + doc + src[i2:]

def rep(old, new, n=None):
    global src
    c = src.count(old)
    assert c >= 1, f'not found: {old[:80]!r}'
    if n is not None:
        assert c == n, f'count {c} != {n}: {old[:80]!r}'
    src = src.replace(old, new)

rep("Path('training_gear_v5')", "Path('training_gear_v6')", 1)
rep('training_gear_v4/github_adapted', 'training_gear_v5/github_adapted')
rep('_v5', '_v6')
rep('[v5]', '[v6]')
rep(' v5 ', ' v6 ')
rep(' v5:', ' v6:')

# pads: alta style
rep("B.build_knee_pad_v3(body_off, side=side, detail=True)",
    "B.build_knee_pad_v3(body_off, side=side, detail=True, alta_style=True)", 1)
rep("B.build_elbow_pad_v3(body_off, side=side, detail=True)",
    "B.build_elbow_pad_v3(body_off, side=side, detail=True, alta_style=True)", 1)
rep("B.build_knee_pad_v3(b_other, side='R', detail=True)",
    "B.build_knee_pad_v3(b_other, side='R', detail=True, alta_style=True)", 1)

# plate02 captions
rep("02. АНАТОМИЯ СОЕДИНЕНИЙ ЩИТКОВ v6 — рукав + язычки + заклёпки + шарнирные планки + стропы на рукаве",
    "02. ЩИТКИ v6 ПО РЕАЛЬНОЙ КОНСТРУКЦИИ AltaCONTOUR — плоская чашка с валиком и люверсами, 3 секции корпуса, стропы ЗА ногой", 1)
rep("Изоляция (front/back) | На теле крупно: тёмный рукав + окантовка кромок, заклёпки заплаты стропы, штифт шарнира, пряжки",
    "Спереди строп нет: треугольные проушины только по бокам корпуса. Сзади: широкие задние дуги строп через подколенную сторону", 1)
rep("ИЗОЛЯЦИЯ BACK (рукава+шарниры)", "ИЗОЛЯЦИЯ BACK (стропы-дуги сзади)", 1)
rep("Верх: правый наколенник v5", "Верх: правый наколенник v6 (Alta-стиль)", 1)
rep("Низ: левый налокотник v5", "Низ: левый налокотник v6 (Alta-стиль)", 1)

# plate05 captions
rep("05. АРТИКУЛЯЦИЯ ЩИТКОВ v6 0°/45°/90° — чашка на верхней кости, рукава по костям, шарниры у оси сустава",
    "05. АРТИКУЛЯЦИЯ ЩИТКОВ v6 0°/45°/90° — секции корпуса по костям, тканая перемычка у оси, стропы сзади", 1)
rep("R Knee: купол+верхний рукав+верхняя стропа = R_Thigh; нижний рукав/стропа/шарниры = R_Calf",
    "R Knee: чашка+верхняя секция+тканая перемычка = R_Thigh; нижняя секция = R_Calf (как секции Alta)", 1)
rep("Верхний ряд: правый наколенник v6 (0° / 45° / 90°)", "Верхний ряд: правый наколенник v6 Alta (0° / 45° / 90°)", 1)
rep("Нижний ряд: левый налокотник v6 (0° / 45° / 90°)", "Нижний ряд: левый налокотник v6 Alta (0° / 45° / 90°)", 1)
rep("Микродетали v6: ножны/часы — plate 04, щитки — plate 02.",
    "v6: щитки Alta (plate 02/05), микродетали ножа/часов — как в v5 (plate 04).")

# qa base string
rep("'base': 'training_gear_v3 geometry + v6 connection systems (sleeves/tabs/hinge straps/rivets/bridges)'",
    "'base': 'v5 items unchanged; pads alta_style (flat grommet cap, 3-section foam body, back-arc straps, triangle tabs)'", 1)
rep("Build all models on male_04/army/office with v6 connections",
    "Build all models on male_04/army/office (v6: alta pads, rest = v5)")

assert src != orig
p = pathlib.Path('scripts/build_training_gear_v6.py')
p.write_text(src)
print('v6 script written', len(src.splitlines()), 'lines')
