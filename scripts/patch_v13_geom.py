"""Insert LC-2 suspenders geometry into smd_geomlib.py, extracted from scripts/study_v13.py
(prototyped + clearance-verified there: signed clearance 'all' +0.238)."""
import pathlib, re

study = pathlib.Path('scripts/study_v13.py').read_text()
def block(start_marker, end_marker):
    i = study.index(start_marker); j = study.index(end_marker, i)
    return study[i:j].rstrip() + '\n'

b_closest = block("def closest_on_mesh", "\ndef catmull")
b_catmull = block("def catmull", "\nTRIS = REF.tris_all")
b_ring = block("def ring_pt", "\ndef ribbon_var")
b_ribbon = block("def ribbon_var", "\ndef smoothstep")
b_smooth = block("def smoothstep(u):", "\ndef strap_parts")
b_strap = block("def strap_parts", "\nsusp_parts = strap_parts")

b_closest = b_closest.replace("def closest_on_mesh(", "def mesh_closest_point(", 1)
b_catmull = b_catmull.replace("def catmull(", "def _catmull_rom(", 1)
b_ring = b_ring.replace("def ring_pt(", "def _susp_ring_pt(", 1)
b_smooth = b_smooth.replace("def smoothstep(u):", "def _smoothstep01(u):", 1)
b_ribbon = b_ribbon.replace("def ribbon_var(", "def _susp_ribbon_var(", 1)
b_ribbon = b_ribbon.replace("closest_on_mesh(", "mesh_closest_point(")
b_ribbon = b_ribbon.replace("G._round_rect_2d(", "_round_rect_2d(")
b_strap = b_strap.replace("def strap_parts(", "def _susp_strap_parts(", 1)
b_strap = b_strap.replace("ring_pt(", "_susp_ring_pt(")
b_strap = b_strap.replace("catmull(", "_catmull_rom(")
b_strap = b_strap.replace("closest_on_mesh(", "mesh_closest_point(")
b_strap = b_strap.replace("ribbon_var(", "_susp_ribbon_var(")
b_strap = b_strap.replace("smoothstep(", "_smoothstep01(")
b_strap = b_strap.replace("G.micro_box(", "micro_box(")
b_strap = b_strap.replace("G.disc_part(", "disc_part(")
# drop the study print line
b_strap = re.sub(r"\n    print\(f'  strap \{side_name\}:.*\n", "\n", b_strap)
assert "print(" not in b_strap

wrapper = '''

def lc2_suspenders_v13(bod, belt_gap=0.88, detail=True):
    """LC-2 suspenders (v13): two shoulder straps following torso slices + mesh projection over
    the shoulder ridge; front ends hook the belt front (az ~-54/-126), back tails CROSS (X) and
    hook belt back opposite sides (az ~+130/+50). Padded shoulder sections (width/thickness swell +
    conforming underside snapped to the body mesh), edge stitching, slide buckles front+back,
    hook plates/pins/tips over the belt band. belt_gap = belt builder gap for this body
    (office 0.88 / field 1.03 / cross 0.80). Returns [(name, P, U)] in world cm on `bod`."""
    return (_susp_strap_parts(bod, +1, 'L', belt_gap, False)
            + _susp_strap_parts(bod, -1, 'R', belt_gap, True))

'''

P = pathlib.Path('scripts/smd_geomlib.py'); s = P.read_text()
anchor = "def make_band_material"
assert s.count(anchor) == 1
insert = b_closest + "\n" + b_catmull + "\n" + b_ring + "\n" + b_smooth + "\n" + b_ribbon + "\n" + b_strap + wrapper
s = s.replace(anchor, insert + anchor, 1)
P.write_text(s)
print('geomlib: suspenders inserted, bytes:', len(insert))
