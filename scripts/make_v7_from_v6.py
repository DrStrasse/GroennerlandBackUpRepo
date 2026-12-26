"""One-shot: derive scripts/build_training_gear_v7.py from the v6 script."""
import pathlib

src = pathlib.Path('scripts/build_training_gear_v6.py').read_text()
i1 = src.index('"""') + 3
i2 = src.index('"""', i1)
doc = '''Build training_gear_v7/ — elbow pads REWORKED from scratch (user rejected v6 elbows).

User QA (2026-12-25, on v6 plate 02): "Налокотники я всё таки бракую. Перерабатывай,
тренируйся, делай по новой. Ужасно." Knee pads v6 accepted (unchanged in v7 except
triangle tabs seated 0.12cm deeper into straps).

Elbow study (reference_study/STUDY_ELBOW_RU.md): real elbow pads differ from knee pads.
Cap is a WIDE OVAL (wider around arm than along it), moulded curved around the arm,
pocket-STITCHED to the body (Alta360 / US issue) — no steel grommet dots. Body is
SHORT (~11cm total) with narrow margins above/below cap. Straps are wide elastic
rings at the body edges (hook&loop), not knee AltaLok triangles, not 6cm away.

v7 elbow (alta_style + elbow params in sculpted_limb_pad):
- oval cap 11.4 x 8.8cm, depth 1.5, WRAPPED around arm (alta_cup_wrap_cm=6.5),
  rim bead + pocket stitch dashes on cap face (alta_grommet_spec='none').
- shorter body: sections dist 3.1 / width 4.6, sleeve width 3.6 gap 0.48,
  sector arc +-106deg, NO side gussets (they spiked out on the small arm).
- straps: full elastic rings at body edges (alta_strap_full_ring), 3.4/2.8cm,
  slices t=0.87/0.13 close to the joint; front segment tucks under foam sections.
Bug found+fixed en route: wrapped backing layers clamped to one plane gave 18
non-manifold edges (per-layer epsilon in clamp). Knee alta unchanged (10048 tris).
'''
src = src[:i1] + doc + src[i2:]

def rep(o, n, c=None):
    global src
    assert src.count(o) >= 1, o[:80]
    if c is not None:
        assert src.count(o) == c, (src.count(o), o[:80])
    src = src.replace(o, n)

rep("Path('training_gear_v6')", "Path('training_gear_v7')", 1)
rep('_v6', '_v7')
rep('[v6]', '[v7]')
rep(' v6 ', ' v7 ')
rep(' v6:', ' v7:')
rep('Модель v6', 'Модель v7')
rep("Низ: левый налокотник v7 (Alta-стиль)", "Низ: левый налокотник v7 (новая конструкция)", 1)
rep("Верх: правый наколенник v7 (Alta-стиль)", "Верх: правый наколенник v7 (как в v6)", 1)
rep("Спереди строп нет: треугольные проушины только по бокам корпуса. Сзади: широкие задние дуги строп через подколенную сторону",
    "Колено: плоская чашка+люверсы, стропы сзади с треугольными проушинами. Локоть: овальная чашка строчкой в карман, стропы-кольца по краям корпуса", 1)
rep("Нижний ряд: левый налокотник v7 Alta (0° / 45° / 90°)", "Нижний ряд: левый налокотник v7 новый (0° / 45° / 90°)", 1)
rep("Верхний ряд: правый наколенник v7 Alta (0° / 45° / 90°)", "Верхний ряд: правый наколенник v7 (0° / 45° / 90°)", 1)
rep("'base': 'v5 items unchanged; pads alta_style (flat grommet cap, 3-section foam body, back-arc straps, triangle tabs)'",
    "'base': 'v6 unchanged except elbow pads reworked (wide oval wrapped stitched cap, short body, edge ring straps)'", 1)
rep("Build all models on male_04/army/office (v6: alta pads, rest = v5)",
    "Build all models on male_04/army/office (v7: knee v6, elbow reworked, rest = v5)")

pathlib.Path('scripts/build_training_gear_v7.py').write_text(src)
print('v7 script written')
