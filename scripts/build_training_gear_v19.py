"""Build training_gear_v19/ — v19 web-belt/pouch detail pass (round punched eyelets, separated twin buckle prongs, tongue-clear keeper; pouch flap lofted on the pouch wall curvature with X-bartacks) + NEW ALICE medium pack (study §3: sack/lid/3 pockets/compression straps/H-frame, torso-following shoulder straps with pseudonormal push-out, kidney pad + waist belt) on top of v18 LC-2 canteen cover + field knife + v17 PRC-148 radio face + v16 letter-precision armbands + v14 small-elements cleanup + belt placement logic.

User (2026-12-25, on v9): "Повязки всё ещё не соответствуют реальности. Плохо. Очень плохо.
Некоторые предметы на поясе по высоте и прилеганию к ремню не соответствуют логике размещения."

ARMbands v19 (geomlib.cloth_armband_parts_v10 + band_profile_stations):
- per-station contours along the arm: the band TAPERS with the arm (v9 = rigid cylinder
  of the max envelope, standing off the arm); flattened front panel, side fold dents,
  bottom-edge flare + edge waviness, armpit scallop of the top edge;
- symbol sizes are TOTAL incl. stroke (v9 centreline+stroke overshot every spec):
  MP letters 6.35cm total, medic cross 6.4cm (~63% band, worn photos), GUIDE 2.9cm;
- felt applique with rounded corners + dashed perimeter stitch tubes;
- USMC peak = smooth hill profile (photos), not a triangle;
- placements: A/B bottom edge 5.08cm above elbow (AR 670-1), C 4.8cm, D 8.0cm.

BELT v19 placement logic (audit: scripts/audit_belt_placement.py):
- NEW waist order: pouches FRONT L(-38)/R(-142), knife LEFT hip(-6, opposite the
  holster side), radio back-left(78), canteen back-right(126). v9 had pouch_R on the
  back-left and the knife on the holster side — illogical.
- every item hangs BY ITS LOOP on the belt band: loop centres placed exactly on the
  belt centreline (channel = belt section 4.8x0.58 + clearance); canteen two-loop
  chord placement on the curved belt; pouch loop channel centred (lift removed).
- geomlib loops rebuilt: canteen (2 closed ellipses at pouch top-back), radio (closed
  ellipse + backplate), knife (ONE ellipse loop; twin arcs could never both engage).
Audit v9 -> v14 minDist item-to-belt: pouch_L 0.06->0.08, pouch_R 0.02->0.04,
canteen 0.50(float)->0.07, radio 0.27->0.17, knife 0.69->0.05. Pads/watch removed.
Prototype: scripts/study_v10.py (/tmp/study10).
"""
import math, json, hashlib, shutil
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import smd_io_v26 as S
import smd_geomlib as G
import build_training_gear_v3 as B

ROOT = Path('.')
OUT = Path('training_gear_v19')
PREV = OUT / 'previews'
TEX = OUT / 'materials'
MODELS = OUT / 'models'
LODS = OUT / 'models' / 'lods'
ADAPT = OUT / 'github_adapted'
TRAIN = OUT / 'armband_training'
for d in (OUT, PREV, TEX, MODELS, LODS, ADAPT, TRAIN):
    d.mkdir(parents=True, exist_ok=True)

SU_CM = 2.54
USER_HOLSTER_PATH = Path('source_assets/user_holster/holster.smd')


def focus_bounds(pts_cm, az_deg, el_deg, pad_cm):
    """Orthographic bounds (u_min,u_max,v_min,v_max) around pts for given camera (v3 convention)."""
    a, e = math.radians(az_deg), math.radians(el_deg)
    cam = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    fwd = -cam
    right = np.cross(fwd, [0.0, 0.0, 1.0])
    n = np.linalg.norm(right)
    right = right / n if n > 1e-9 else np.array([1.0, 0.0, 0.0])
    up = np.cross(right, fwd); up /= max(np.linalg.norm(up), 1e-9)
    P = np.asarray(pts_cm, dtype=np.float64).reshape(-1, 3)
    u, v = P @ right, P @ up
    return (float(u.min()) - pad_cm, float(u.max()) + pad_cm, float(v.min()) - pad_cm, float(v.max()) + pad_cm)


def pts_of_smd(smd_d):
    return np.array([[[float(v[1]), float(v[2]), float(v[3])] for v in t[1]] for t in smd_d['triangles']], dtype=np.float64) * SU_CM


def get_font(size=14, bold=False):
    paths = ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
             '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf']
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()



# ---------- v19 pouch builder (LC-2 exact core; extracted from v3 builder, stitch routing) ----------
def build_pouch_attachment_pts(sl_belt, ang, yaw, c_placed_init, r_offset=1.52):
    """v10: CENTRE-RELATIVE attachment vertices (back strips + their stitch micro-detail)
    as a function of pouch centre — so place_with_clearance covers core + strips/stitches.
    Belt-anchored loops/bridges are NOT included (fixed to belt; see note below)."""
    pts = []
    # NOTE: belt-anchored loops/bridges are NOT searched here — they are fixed to the
    # belt; moving the pouch centre cannot change their clearance (v10 bug: pushed pouch 8cm out).
    R_pouch = G.rot_z(yaw)
    for sx_l in (-3.0, 3.0):
        P_ws, U_ws = G.beveled_box([0.0, 0.0, 0.0], [2.6, 0.34, 12.6 - 1.8], bevel=0.08, rot_R=None, n_corner=2)
        c_ws = c_placed_init + R_pouch @ np.array([sx_l, -0.5 * 5.4 - 0.10, 0.8])
        pts.append(P_ws @ R_pouch.T + c_ws[None, None, :])
        _AXp = [R_pouch @ np.array([1.0, 0.0, 0.0]), R_pouch @ np.array([0.0, 1.0, 0.0]), R_pouch @ np.array([0.0, 0.0, 1.0])]
        for zz_ in np.arange(-3.2, 4.41, 1.55):
            P_ba, _ = G.micro_box(c_placed_init + R_pouch @ np.array([sx_l, -0.5 * 5.4 - 0.24, 0.8 + float(zz_)]), [2.2, 0.14, 0.30], _AXp)
            pts.append(P_ba)
    return pts


def build_pouch_v19(body: G.BodySurface, sl_belt, ang_deg, z_cm=101.2, size_wdh=(10.2, 5.4, 12.6), min_clr=0.50, detail=False, belt_ctr_off=0.99):
    """Curved bellows tactical utility pouch with overhanging flap, piping, closure tab, snap, and 2 closed belt loops."""
    ang = math.radians(ang_deg)
    yaw = ang - 0.5 * math.pi  # local +Y faces radially outward!
    idx = int(round((ang % (2 * math.pi)) / (2 * math.pi) * len(sl_belt['r']))) % len(sl_belt['r'])
    r_init = float(sl_belt['r'][idx]) + 3.8
    c_init = np.array([sl_belt['ctr_xy'][0] + r_init * math.cos(ang), sl_belt['ctr_xy'][1] + r_init * math.sin(ang), z_cm])
    out_dir = np.array([math.cos(ang), math.sin(ang), 0.0])
    # v10: pouch placement clearance covers CORE + the whole loop/bridge/stitch attachment system
    #      (previously only the core was searched — stitches ended up 0.145cm from the hip surface).
    _att = build_pouch_attachment_pts(sl_belt, ang, yaw, c_placed_init=c_init, r_offset=1.52)
    c_placed = body.place_with_clearance(lambda c: [P for _, P, _ in G.alice_mag_pouch_v11(c, size_wdh, yaw_rad=yaw, tilt_rad=0.0, side_bellows=True)] + build_pouch_attachment_pts(sl_belt, ang, yaw, c_placed_init=c, r_offset=1.52),
                                         c_init, out_dir, min_clr=min_clr, region='torso')
    # rebuild parts0-consistent core (kept for parity; c_placed now clearance-safe incl. attachments)

    parts0 = G.alice_mag_pouch_v11(c_init, size_wdh, yaw_rad=yaw, tilt_rad=0.0, side_bellows=True)
    parts = G.alice_mag_pouch_v11(c_placed, size_wdh, yaw_rad=yaw, tilt_rad=0.0, side_bellows=True)
    b_cord = G.MeshBuilder('utility_pouch_v19', 'cordura_olive')
    b_hw = G.MeshBuilder('utility_pouch_v19_hw', 'gunmetal_steel')
    b_st = G.MeshBuilder('utility_pouch_v19_st', 'stitch_cream')
    for sn, P, U in parts:
        if sn == 'snap_button' or 'snap' in sn or 'clasp' in sn:
            b_hw.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
        elif 'stitch' in sn:
            b_st.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
        else:
            b_cord.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
    # 2 CLOSED belt-encircling keeper loops: elliptical path in (radial, Z) plane centred
    # EXACTLY on the belt centreline (belt gap + half-thick = belt_ctr_off) from the band envelope.
    # Old free-hanging rear loops extended 2.9cm behind the pouch back wall INTO the hips (clr -1.7/-2.1!).
    W, D, H = size_wdh
    semi_rad, semi_z = 0.47, 2.64  # v10: channel = belt section (0.29/2.40) + 0.18/0.24 clearance + strap half 0.12
    r_belt_ctr0 = float(sl_belt['r'][idx]) + belt_ctr_off  # belt centreline radius at pouch angle
    bridge_list = []
    for li, sx in enumerate((-3.0, 3.0)):
        # Each loop centred on belt centreline at ITS OWN angle (tangent offset rotates the frame!)
        # +0.42cm radial lift absorbs per-height torso-centre drift in the exact QA radial test!
        ang_c = ang + math.atan2(sx, r_belt_ctr0)
        idx_c = int(round((ang_c % (2 * math.pi)) / (2 * math.pi) * len(sl_belt['r']))) % len(sl_belt['r'])
        u_r = np.array([math.cos(ang_c), math.sin(ang_c), 0.0])
        u_t = np.array([-math.sin(ang_c), math.cos(ang_c), 0.0])
        r_belt_ctr = float(sl_belt['r'][idx_c]) + belt_ctr_off + 0.18  # v10: small lift so loop inner strap clears the hip surface (belt still in channel)
        C0 = np.array([sl_belt['ctr_xy'][0], sl_belt['ctr_xy'][1], 104.0]) + r_belt_ctr * u_r
        lp_c, lp_n = [], []
        for a_l in np.linspace(0, 2 * math.pi, 20, endpoint=False):
            lp_c.append(C0 + (semi_rad * math.sin(a_l)) * u_r + (semi_z * math.cos(a_l)) * np.array([0.0, 0.0, 1.0]))
            n_l = (math.sin(a_l) / semi_rad) * u_r + (math.cos(a_l) / semi_z) * np.array([0.0, 0.0, 1.0])
            lp_n.append(n_l / np.linalg.norm(n_l))
        lp_c.append(lp_c[0]); lp_n.append(lp_n[0])
        lp_u = np.tile(u_t, (len(lp_c), 1))
        P_lp, U_lp = G.swept_closed_strap(np.array(lp_c), lp_u, np.array(lp_n), width_cm=2.6, thick_cm=0.24, n_sec=8)
        b_cord.add_solid(P_lp, U_lp, bone='ValveBiped.Bip01_Pelvis', sub_name=f'pouch_belt_loop_{li}')
        # BRIDGE plates (v4): webbing connectors from loop top/bottom segments INTO the pouch back
        # wall above/below the belt — the keeper loop + bridges + back strips form ONE stitched
        # attachment system instead of two floating rings behind the pouch (user QA!).
        ctr_belt = np.array([sl_belt['ctr_xy'][0], sl_belt['ctr_xy'][1], 104.0])
        r_wall = float(sl_belt['r'][idx_c]) + belt_ctr_off + 0.53  # pouch back-wall radial dist. (belt outer face + 0.24)
        for bi, sz in enumerate((1.0, -1.0)):
            b_ctr = ctr_belt + (r_wall + 0.28) * u_r + sz * (semi_z + 0.45) * np.array([0.0, 0.0, 1.0])  # v10: longer bridge reach
            # NOTE: belt centre z=104 is loop centre; bridges sit just beyond loop top/bottom arcs
            P_br, U_br = G.beveled_box([0.0, 0.0, 0.0], [2.4, 1.5, 1.5], bevel=0.12, rot_R=None, n_corner=2)
            R_br = np.column_stack([u_t, u_r, np.array([0.0, 0.0, 1.0])])
            b_cord.add_solid(P_br @ R_br.T + b_ctr[None, None, :], U_br, bone='ValveBiped.Bip01_Pelvis', sub_name=f'pouch_loop_bridge_{li}_{bi}')
            bridge_list.append((b_ctr.copy(), u_r.copy(), u_t.copy()))
    # Vertical webbing strips flush on pouch back wall (pouch-local frame, stitched look, tie loops to pouch!)
    R_pouch = G.rot_z(yaw)
    for si, sx_l in enumerate((-3.0, 3.0)):
        P_ws, U_ws = G.beveled_box([0.0, 0.0, 0.0], [2.6, 0.34, size_wdh[2] - 1.8], bevel=0.08, rot_R=None, n_corner=2)
        c_ws = c_placed + R_pouch @ np.array([sx_l, -0.5 * size_wdh[1] - 0.10, 0.8])
        b_cord.add_solid(P_ws @ R_pouch.T + c_ws[None, None, :], U_ws, bone='ValveBiped.Bip01_Pelvis', sub_name=f'pouch_back_strip_{si}')
    if detail:
        # MICRO-DETAIL (v5): stitch bars + centre rivet on every bridge face, stitch bars on back strips, drain eyelet
        for bi_, (b_ctr, u_r, u_t) in enumerate(bridge_list):
            for sj_, zo_ in enumerate((-0.38, 0.38)):
                P_ba, U_ba = G.micro_box(b_ctr + u_r * 0.78 + np.array([0.0, 0.0, zo_]), [2.0, 0.16, 0.30], [u_t, u_r, np.array([0.0, 0.0, 1.0])])
                b_st.add_solid(P_ba, U_ba, bone='ValveBiped.Bip01_Pelvis', sub_name=f'pouch_bridge_stitch_{bi_}_{sj_}')
            P_rv3, U_rv3 = G.disc_part(b_ctr + u_r * 0.80, u_r, u_t, 0.28, 0.30, n=14)
            b_hw.add_solid(P_rv3, U_rv3, bone='ValveBiped.Bip01_Pelvis', sub_name=f'pouch_bridge_rivet_{bi_}')
        _AXp = [R_pouch @ np.array([1.0, 0.0, 0.0]), R_pouch @ np.array([0.0, 1.0, 0.0]), R_pouch @ np.array([0.0, 0.0, 1.0])]
        for si_, sx_l in enumerate((-3.0, 3.0)):
            for zi_, zz_ in enumerate(np.arange(-3.2, 4.41, 1.55)):
                c_ba = c_placed + R_pouch @ np.array([sx_l, -0.5 * size_wdh[1] - 0.24, 0.8 + float(zz_)])  # v10: stitches embedded (clearance limiter fix)
                P_ba, U_ba = G.micro_box(c_ba, [2.2, 0.14, 0.30], _AXp)
                b_st.add_solid(P_ba, U_ba, bone='ValveBiped.Bip01_Pelvis', sub_name=f'pouch_strip_stitch_{si_}_{zi_}')
        P_eye, U_eye = G.disc_part(c_placed + np.array([0.0, 0.0, -0.5 * size_wdh[2] - 0.02]), [0.0, 0.0, -1.0], [1.0, 0.0, 0.0], 0.34, 0.34, n=14)
        b_hw.add_solid(P_eye, U_eye, bone='ValveBiped.Bip01_Pelvis', sub_name='pouch_drain_eyelet')
    return b_cord, b_hw, b_st, c_placed

def main():
    print("=== Building training_gear_v19/ (connection-logic refinement, 1 SU = 2.54 cm) ===")
    mats_meta = B.make_special_textures(TEX)
    mats_meta['armband_wool_navy'] = G.make_band_material(TEX, 'armband_wool_navy', (35, 44, 74), stitch_rgb=(196, 190, 174), seed=201)
    mats_meta['armband_cotton_white'] = G.make_band_material(TEX, 'armband_cotton_white', (233, 227, 211), stitch_rgb=(154, 148, 132), seed=211, weave_y=16.0)
    mats_meta['armband_nylon_crimson'] = G.make_band_material(TEX, 'armband_nylon_crimson', (142, 26, 44), stitch_rgb=(112, 42, 54), seed=219, weave_x=3.0, weave_y=11.0)
    mats_meta['armband_elastic_olive'] = G.make_band_material(TEX, 'armband_elastic_olive', (74, 78, 58), stitch_rgb=(58, 61, 44), seed=223, weave_y=9.0)
    mats_meta['applique_white'] = G.make_band_material(TEX, 'applique_white', (230, 222, 202), stitch_strength=0.0, seed=229)
    mats_meta['felt_red'] = G.make_band_material(TEX, 'felt_red', (152, 34, 29), stitch_strength=0.0, seed=227, phong_exp=7)
    mats_meta['embroidery_gold'] = G.make_band_material(TEX, 'embroidery_gold', (201, 162, 39), stitch_strength=0.0, seed=233, phong_exp=34, phong_boost=0.8)
    mats_meta['reflective_grey'] = G.make_material_textures(TEX, 'reflective_grey', (158, 164, 170), style='polymer', size=512, seed=127)
    mats_meta['thread_grey'] = G.make_material_textures(TEX, 'thread_grey', (150, 150, 148), style='cordura', size=512, seed=113)
    mats_meta['stitch_cream'] = G.make_material_textures(TEX, 'stitch_cream', (214, 202, 175), style='cordura', size=256, seed=97)
    mats_meta['stitch_darkred'] = G.make_material_textures(TEX, 'stitch_darkred', (118, 26, 22), style='cordura', size=256, seed=101)
    # watches removed entirely (user): delete dial texture files, drop from library
    for _f in mats_meta.pop('dial_enamel', {}).values():
        try:
            Path(_f).unlink()
        except OSError:
            pass
    tex_imgs = B.load_tex_images(mats_meta)
    print(f"Materials: {len(mats_meta)} PBR sets.")

    body_off = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/office/body.smd')
    body_fld = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/field/body.smd')
    body_m07 = G.BodySurface('compile/v16/modelsrc/humans/male_07/fg/parade/body.smd')
    body_m09 = G.BodySurface('compile/v16/modelsrc/humans/male_09/fg/parade/body.smd')
    holster_smd = S.read_smd(USER_HOLSTER_PATH)
    holster_cm = pts_of_smd(holster_smd)
    print("Bodies loaded. USER HOLSTER read-only for collision distance.")

    qa_report = {'scale': '1 SU = 2.54 cm',
                 'base': 'v19: belt/pouch detail pass + ALICE pack (new). Belt: eyelets are round punched discs seated proud of the strap face (was square boxes), buckle centre-bar prongs narrowed and offset off the bar face so the twin prongs read separately, front-right keeper moved out of the tongue arc. Pouch: flap rebuilt as a curved loft following the pouch superellipse wall (pillowed centre, minimum 0.07 cm wall at the lower edge), flap stitch rows follow the curved face, lower-corner X-bartacks added front and back. ALICE medium pack (refs_logic/backpack_alice, study §3): stuffed superellipse sack with front pillow and drain grommet; lid + carry handle + drawstring collar/cord/toggle; three front cargo pockets (curved flaps, centre straps, frame buckles, snap studs, side stitch columns); two compression straps over lid and pockets with D-rings; aluminium H-frame (uprights, top/mid/bottom bars) with sack hangers; torso-following padded shoulder straps with load lifters (centreline densified x2 and pushed off the body along closest-point directions until full-section probes reach 0.62 cm); sternum strap + buckle; kidney pad; waist belt with fastex and ladder adjusters. v18 canteen cover / field knife / v17 radio face / v16 armbands retained; placement geometry (loop channels, envelopes) unchanged',
                 'protected_user_holster': {'sha256': hashlib.sha256(USER_HOLSTER_PATH.read_bytes()).hexdigest(),
                                            'tris': len(holster_smd['triangles']), 'policy': 'READ-ONLY canonical'},
                 'models_v19': {}, 'assembled_kits': {}, 'cross_body_fit': {}, 'github_adapted': {}, 'armband_training_variants': {}}
    ref = body_off.smd
    built = {}

    def register_v19(name, builders, region, check_holster=False, ref_smd=None, body=None):
        ref_s = ref_smd or ref
        bod = body or body_off
        smd_d = B.combine_with_ref(ref_s, builders)
        out_smd = MODELS / f'{name}.smd'
        S.write_smd(out_smd, smd_d)
        qa = G.run_strict_qa(smd_d, body_surface=bod, check_clearance=True,
                             ref_tris_cm=(holster_cm if check_holster else None), clearance_region=region)
        qa['file'] = str(out_smd)
        lod_info = {}
        for lod_k, frac in [('lod1', 0.45), ('lod2', 0.20)]:
            if len(builders) == 1:
                ld = builders[0].make_lod(max(120, int(qa['tris'] * frac)), ref_s)
            else:
                ld_tris = []
                for b in builders:
                    ld_b = b.make_lod(max(60, int(len(b.array_p()) * frac)), ref_s)
                    ld_tris.extend(ld_b['triangles'])
                ld = {'nodes': dict(ref_s['nodes']), 'frames': dict(ref_s['frames']), 'triangles': ld_tris}
            lp = LODS / f'{name}_{lod_k}.smd'
            S.write_smd(lp, ld)
            lod_info[lod_k] = {'file': str(lp), 'tris': len(ld['triangles'])}
        qa['lods'] = lod_info
        qa_report['models_v19'][name] = qa
        built[name] = {'smd': smd_d, 'builders': builders, 'qa': qa}
        h = f" d_hol={qa['min_dist_to_user_holster_cm']:.2f}" if qa['min_dist_to_user_holster_cm'] is not None else ""
        print(f"  [v19] {name:24s} PASS={str(qa['passed']):5s} tris={qa['tris']:4d} nm={qa['non_manifold_edges']} bnd={qa['boundary_edges']} deg={qa['degenerate_tris']} vol={qa['volume_cm3']:+7.1f} clr={qa['clearance_min_cm']:+.3f}{h}")
        return smd_d, qa

    # ---------- Build all models on male_04/army/office (v19: knee v6, elbow reworked, rest = v5) ----------
    belt_l, belt_hw, sl_belt = B.build_tactical_belt_v3(body_off, z_center=104.0, gap_cm=0.88, belt_w_cm=4.8, detail=True)  # v19: gap+0.18 (loop hip clearance)
    register_v19('tactical_belt_v19', [belt_l, belt_hw], 'torso', check_holster=True)

    # ---- v19 belt-interface placement helpers (loop centres ON belt centreline) ----
    def _belt_pt(sl_, ang_deg_, belt_off_):
        ang_ = math.radians(ang_deg_)
        idx_ = int(round((ang_ % (2 * math.pi)) / (2 * math.pi) * len(sl_['r']))) % len(sl_['r'])
        Rb_ = float(sl_['r'][idx_]) + belt_off_
        return np.array([sl_['ctr_xy'][0] + Rb_ * math.cos(ang_), sl_['ctr_xy'][1] + Rb_ * math.sin(ang_), 104.0])

    def _place_by_loop(body_, sl_, belt_off_, ang_deg_, make_parts_, Rfull_fn_, loop_local_, guard_clr_=0.35, max_steps_=4):
        yaw_ = math.radians(ang_deg_) - 0.5 * math.pi
        bp_ = _belt_pt(sl_, ang_deg_, belt_off_)
        centre_ = bp_ - Rfull_fn_(yaw_) @ np.asarray(loop_local_, float)
        ang_ = math.radians(ang_deg_)
        u_r_ = np.array([math.cos(ang_), math.sin(ang_), 0.0])
        parts_ = make_parts_(centre_, yaw_)
        clr_ = B._parts_clearance(body_, [(s__, P_, U_) for s__, P_, U_ in parts_], 'torso')
        steps_ = 0
        while clr_ < guard_clr_ and steps_ < max_steps_:
            centre_ = centre_ + u_r_ * 0.12
            parts_ = make_parts_(centre_, yaw_)
            clr_ = B._parts_clearance(body_, [(s__, P_, U_) for s__, P_, U_ in parts_], 'torso')
            steps_ += 1
        print(f"    beltloop placement ang={ang_deg_}: clr={clr_:+.3f} shifts={steps_}")
        return parts_, centre_

    def _place_canteen(body_, sl_, belt_off_, ang_deg_=126.0, tilt_=0.06):
        # two loops at local x=+-3.51 sit on the belt centreline at THEIR OWN azimuths;
        # yaw from the chord between those belt points (rigid pouch on a curved belt)
        ang_c_ = math.radians(ang_deg_)
        idx_c_ = int(round((ang_c_ % (2 * math.pi)) / (2 * math.pi) * len(sl_['r']))) % len(sl_['r'])
        Rb_c_ = float(sl_['r'][idx_c_]) + belt_off_
        dth_ = math.atan2(3.51, Rb_c_)
        Bp_ = _belt_pt(sl_, ang_deg_ + math.degrees(dth_), belt_off_)
        Bm_ = _belt_pt(sl_, ang_deg_ - math.degrees(dth_), belt_off_)
        chord_ = Bp_ - Bm_
        Xdir_ = -chord_ / np.linalg.norm(chord_)
        yaw_ = math.atan2(Xdir_[1], Xdir_[0])
        Rfull_ = G.rot_z(yaw_) @ G.rot_x(tilt_)
        centre_ = 0.5 * (Bp_ + Bm_) - Rfull_ @ np.array([0.0, -4.67, 5.5])
        parts_ = G.lc2_canteen_cover_v11(centre_, yaw_rad=yaw_, tilt_rad=tilt_, detail=True)
        clr_ = B._parts_clearance(body_, [(s__, P_, U_) for s__, P_, U_ in parts_], 'torso')
        u_r_ = np.array([math.cos(ang_c_), math.sin(ang_c_), 0.0])
        steps_ = 0
        while clr_ < 0.30 and steps_ < 3:
            centre_ = centre_ + u_r_ * 0.12
            parts_ = G.lc2_canteen_cover_v11(centre_, yaw_rad=yaw_, tilt_rad=tilt_, detail=True)
            clr_ = B._parts_clearance(body_, [(s__, P_, U_) for s__, P_, U_ in parts_], 'torso')
            steps_ += 1
        print(f"    canteen belted placement: clr={clr_:+.3f} shifts={steps_}")
        return parts_, centre_

    def _builders_from_named(parts_, prefix_, mat_fn_):
        by_ = {}
        for sn_, P_, U_ in parts_:
            mat_ = mat_fn_(sn_)
            bb_ = by_.setdefault(mat_, G.MeshBuilder(f'{prefix_}_{mat_}', mat_))
            bb_.add_solid(P_, U_, bone='ValveBiped.Bip01_Pelvis', sub_name=sn_)
        return list(by_.values())

    def _can_mat(sn_):
        if 'stitch' in sn_: return 'stitch_cream'
        if 'snap' in sn_ or 'grommet' in sn_: return 'gunmetal_steel'
        if 'knurl' in sn_ or 'cap' in sn_ or sn_ == 'canteen_body': return 'polymer_pad'
        return 'cordura_tan'

    def _rad_mat(sn_):
        if 'stitch' in sn_ or 'indicator' in sn_ or 'label' in sn_ or 'legend' in sn_:
            return 'stitch_cream'
        if 'lcd_pixel' in sn_ or 'speaker_slot' in sn_:
            return 'neoprene_dark'
        if 'lcd_screen' in sn_:
            return 'stitch_cream'
        if 'rivet' in sn_ or 'snap' in sn_ or 'screw' in sn_ or 'screen' in sn_ or 'nameplate' in sn_:
            return 'gunmetal_steel'
        if 'holster' in sn_ or 'loop' in sn_ or 'sleeve' in sn_ or 'backplate' in sn_:
            return 'cordura_olive'
        return 'polymer_pad'

    def _knf_mat(sn_):
        if 'stitch' in sn_:
            return 'stitch_cream'
        if 'rivet' in sn_ or 'guard' in sn_ or 'pommel' in sn_ or 'snap' in sn_:
            return 'gunmetal_steel'
        if 'handle' in sn_ or 'retention' in sn_ or 'loop' in sn_ or 'hanger' in sn_:
            return 'belt_leather'
        if 'sheath' in sn_ or 'pocket' in sn_:
            return 'cordura_olive'
        return 'polymer_pad'

    # v19 waist ORDER (logic): pouches front L/R, knife left hip, radio back-left, canteen back-right
    pl_c, pl_hw, pl_st, c_pl = build_pouch_v19(body_off, sl_belt, ang_deg=-38.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.62, detail=True, belt_ctr_off=1.17)
    register_v19('utility_pouch_v19_L', [pl_c, pl_hw, pl_st], 'torso', check_holster=True)
    pr_c, pr_hw, pr_st, c_pr = build_pouch_v19(body_off, sl_belt, ang_deg=-136.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.62, detail=True, belt_ctr_off=1.17)
    register_v19('utility_pouch_v19_R', [pr_c, pr_hw, pr_st], 'torso', check_holster=True)
    _parts_can, c_can = _place_canteen(body_off, sl_belt, 1.17)
    register_v19('canteen_v19', _builders_from_named(_parts_can, 'canteen_v19x', _can_mat), 'torso', check_holster=True)
    _parts_rad, c_rad = _place_by_loop(body_off, sl_belt, 1.17, 78.0,
        lambda c_, yw_: G.prc148_radio_v11(c_, yaw_rad=yw_, detail=True), lambda yw_: G.rot_z(yw_), (0, -3.35, 0.4))
    register_v19('tactical_radio_v19', _builders_from_named(_parts_rad, 'radio_v19x', _rad_mat), 'torso', check_holster=True)
    _parts_knf, c_knf = _place_by_loop(body_off, sl_belt, 1.17, -6.0,
        lambda c_, yw_: G.field_knife_in_sheath_v11(c_, yaw_rad=yw_, cant_rad=0.12, detail=True),
        lambda yw_: G.rot_z(yw_) @ G.rot_x(0.12), (0, -2.26, -0.2))
    register_v19('field_knife_sheath_v19', _builders_from_named(_parts_knf, 'knife_v19x', _knf_mat), 'torso', check_holster=True)

    def _sus_mat(sn_):
        if 'stitch' in sn_: return 'stitch_cream'
        if 'buckle' in sn_: return 'polymer_pad'
        if 'hook' in sn_ or 'pin' in sn_: return 'gunmetal_steel'
        return 'cordura_olive'

    _parts_sus = G.lc2_suspenders_v13(body_off, belt_gap=0.88, detail=True)
    register_v19('lc2_suspenders_v13', _builders_from_named(_parts_sus, 'susp_v19x', _sus_mat), 'all', check_holster=True)

    # ---- v19 ALICE medium pack: torso-following, built per body from its own slices ----
    def _alice_mat(sn_):
        s_ = sn_.lower()
        if any(k_ in s_ for k_ in ('buckle', 'dring', 'frame_', 'grommet')):
            return 'gunmetal_steel'
        if 'stitch' in s_ or 'drawstring' in s_ or 'toggle' in s_ or 'stud' in s_:
            return 'stitch_cream'
        return 'cordura_olive'

    def _alice_pack_builders(bod):
        _pel = bod.joints_cm['ValveBiped.Bip01_Pelvis']
        _cen = np.array([_pel[0], _pel[1], _pel[2] + 18.0])
        _tor = G.torso_profile_local(bod, _cen, yaw_rad=0.0, z_lo=float(_pel[2] - 6.0), z_hi=float(_pel[2] + 56.0), step=4.0, n_ang=96)
        _bymat = {}
        for _sn, _P, _U in G.alice_pack(_cen, torso=_tor, detail=True):
            _bymat.setdefault(_alice_mat(_sn), G.MeshBuilder('alice_pack_v19', _alice_mat(_sn))).add_solid(_P, _U, sub_name=_sn)
        return list(_bymat.values())

    register_v19('alice_pack_v19', _alice_pack_builders(body_off), 'torso', check_holster=True)

    # ---------- Armband variants v19 (tapered cloth, exact TOTAL sizes, perimeter stitch) ----------
    def build_armband_variant(bod, kw):
        label_ = kw.pop('_label', 'armband')
        bottom_ = kw.pop('_bottom', 5.08)
        r_ua_, r_fa_ = bod.joint('R_UpperArm'), bod.joint('R_Forearm')
        tc_ = G.armband_t_center(r_ua_, r_fa_, bottom_, kw['width_cm'])
        best_ = None
        for gap_ in (0.65, 0.80, 0.95, 1.10):
            parts_ = G.cloth_armband_parts_v10(bod, r_ua_, r_fa_, tc_, gap_cm=gap_, **kw)
            clr_ = B._parts_clearance(bod, [(s_, P_, U_) for _m, s_, P_, U_ in parts_], 'R_arm')
            best_ = (parts_, clr_, gap_)
            if clr_ >= 0.32:
                break
        parts_, clr_, gap_used_ = best_
        print(f"    armband {label_}: t={tc_:.3f} gap={gap_used_:.2f} clr={clr_:+.3f}")
        by_mat_ = {}
        for mat_, sub_, P_, U_ in parts_:
            bb_ = by_mat_.setdefault(mat_, G.MeshBuilder(f"{label_}_{mat_}", mat_))
            bb_.add_solid(P_, U_, bone='ValveBiped.Bip01_R_UpperArm', sub_name=sub_)
        return list(by_mat_.values())

    ARM_VARIANTS = [
        ('A_mp_regulation', dict(width_cm=10.16, thick_cm=0.16, band_mat='armband_wool_navy',
                                 symbol='MP', symbol_mat='applique_white', stitch_mat='stitch_cream', closure='snaps',
                                 _bottom=5.08)),
        ('B_medic_wwii', dict(width_cm=10.2, thick_cm=0.18, band_mat='armband_cotton_white',
                             symbol='cross', symbol_mat='felt_red', stitch_mat='stitch_darkred',
                             closure='pins', seam_back=True, safety_pins=2, _bottom=5.08)),
        ('C_usmc_duty', dict(width_cm=12.7, peak_cm=10.2, thick_cm=0.14, band_mat='armband_nylon_crimson',
                             symbol='diamond', symbol_mat='embroidery_gold', symbol2_mat='embroidery_gold',
                             closure='velcro2', _bottom=4.8)),
        ('D_tactical_id', dict(width_cm=6.35, thick_cm=0.14, band_mat='armband_elastic_olive',
                               symbol='MP', symbol_mat='reflective_grey',
                               closure='velcro', panel_mat='neoprene_dark', _bottom=8.0)),
    ]
    variant_smds = {}
    for vlabel_, kw_ in ARM_VARIANTS:
        kw2_ = dict(kw_); kw2_['_label'] = vlabel_
        blds_ = build_armband_variant(body_off, kw2_)
        if vlabel_ == 'A_mp_regulation':
            register_v19('armband_v19_R', blds_, 'R_arm')
        else:
            smd_v_ = B.combine_with_ref(ref, blds_)
            variant_smds[vlabel_] = smd_v_
            out_v_ = TRAIN / f'armband_{vlabel_}.smd'
            S.write_smd(out_v_, smd_v_)
            qa_v_ = G.run_strict_qa(smd_v_, body_surface=body_off, check_clearance=True, clearance_region='R_arm')
            qa_v_['file'] = str(out_v_)
            qa_report['armband_training_variants'][f'armband_{vlabel_}'] = qa_v_
            print(f"  [v19] armband_{vlabel_} (training) PASS={qa_v_['passed']} tris={qa_v_['tris']} nm={qa_v_['non_manifold_edges']} clr={qa_v_['clearance_min_cm']:+.3f}")

    # ---------- Assembled kits ----------
    print("\n=== Assembled kits (office / field-parametric) ===")
    all_b = []
    for v in built.values():
        all_b.extend(v['builders'])
    smd_off_kit = B.combine_with_ref(ref, all_b)
    S.write_smd(MODELS / 'assembled_male04_office_full_kit_v19.smd', smd_off_kit)
    qa_ok = G.run_strict_qa(smd_off_kit, body_surface=body_off, check_clearance=False, ref_tris_cm=holster_cm)
    qa_report['assembled_kits']['male04_office_full_kit_v19'] = qa_ok
    print(f"  [KIT-office] tris={qa_ok['tris']} nm={qa_ok['non_manifold_edges']} deg={qa_ok['degenerate_tris']} d_hol={qa_ok['min_dist_to_user_holster_cm']:.2f}")

    # Field kit: rebuild belt-gear parametrically on the field body (fuller tunic), pads/watch/armband same skeleton
    bf_l, bf_hw, sl_belt_f = B.build_tactical_belt_v3(body_fld, z_center=104.0, gap_cm=1.03, belt_w_cm=4.8, detail=True)
    fp_c, fp_hw, fp_st, _ = build_pouch_v19(body_fld, sl_belt_f, ang_deg=-38.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.77, detail=True, belt_ctr_off=1.32)
    fpr_c, fpr_hw, fpr_st, _ = build_pouch_v19(body_fld, sl_belt_f, ang_deg=-136.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.77, detail=True, belt_ctr_off=1.32)
    _fparts_can, _fc = _place_canteen(body_fld, sl_belt_f, 1.32)
    _fparts_rad, _fr = _place_by_loop(body_fld, sl_belt_f, 1.32, 78.0,
        lambda c_, yw_: G.prc148_radio_v11(c_, yaw_rad=yw_, detail=True), lambda yw_: G.rot_z(yw_), (0, -3.35, 0.4))
    _fparts_knf, _fk = _place_by_loop(body_fld, sl_belt_f, 1.32, -6.0,
        lambda c_, yw_: G.field_knife_in_sheath_v11(c_, yaw_rad=yw_, cant_rad=0.12, detail=True),
        lambda yw_: G.rot_z(yw_) @ G.rot_x(0.12), (0, -2.26, -0.2))
    fld_builders = ([bf_l, bf_hw, fp_c, fp_hw, fp_st, fpr_c, fpr_hw, fpr_st]
                    + _builders_from_named(_fparts_can, 'canteen_fld', _can_mat)
                    + _builders_from_named(_fparts_rad, 'radio_fld', _rad_mat)
                    + _builders_from_named(_fparts_knf, 'knife_fld', _knf_mat))
    _fparts_sus = G.lc2_suspenders_v13(body_fld, belt_gap=1.03, detail=True)
    fld_builders.extend(_builders_from_named(_fparts_sus, 'susp_fld', _sus_mat))
    fld_builders.extend(_alice_pack_builders(body_fld))
    for k in ['armband_v19_R']:
        fld_builders.extend(built[k]['builders'])
    smd_fld_kit = B.combine_with_ref(body_fld.smd, fld_builders)
    S.write_smd(MODELS / 'assembled_male04_field_full_kit_v19.smd', smd_fld_kit)
    qa_fk = G.run_strict_qa(smd_fld_kit, body_surface=body_fld, check_clearance=False, ref_tris_cm=holster_cm)
    qa_report['assembled_kits']['male04_field_full_kit_v19'] = qa_fk
    print(f"  [KIT-field ] tris={qa_fk['tris']} nm={qa_fk['non_manifold_edges']} deg={qa_fk['degenerate_tris']} d_hol={qa_fk['min_dist_to_user_holster_cm']:.2f}")

    # ---------- Cross-body fit male_07/09: FULL kit rebuilt parametrically on each body (v19) ----------
    print("\n=== Cross-body fit male_07 / male_09 (full kit) ===")
    for tag, b_other in [('male_07_fg_parade', body_m07), ('male_09_fg_parade', body_m09)]:
        bl_o, bhw_o, sl_o = B.build_tactical_belt_v3(b_other, z_center=104.0, gap_cm=0.80, belt_w_cm=4.8, detail=True)
        bo_x = 1.09  # belt centreline offset for cross bodies (gap 0.80 + half-thick 0.29)
        xp_c, xp_hw, xp_st, _xc = build_pouch_v19(b_other, sl_o, ang_deg=-38.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.62, detail=True, belt_ctr_off=bo_x)
        xpr_c, xpr_hw, xpr_st, _xc2 = build_pouch_v19(b_other, sl_o, ang_deg=-136.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.62, detail=True, belt_ctr_off=bo_x)
        _xp_can, _xc3 = _place_canteen(b_other, sl_o, bo_x)
        _xp_rad, _xc4 = _place_by_loop(b_other, sl_o, bo_x, 78.0,
            lambda c_, yw_: G.prc148_radio_v11(c_, yaw_rad=yw_, detail=True), lambda yw_: G.rot_z(yw_), (0, -3.35, 0.4))
        _xp_knf, _xc5 = _place_by_loop(b_other, sl_o, bo_x, -6.0,
            lambda c_, yw_: G.field_knife_in_sheath_v11(c_, yaw_rad=yw_, cant_rad=0.12, detail=True),
            lambda yw_: G.rot_z(yw_) @ G.rot_x(0.12), (0, -2.26, -0.2))
        _xp_sus = G.lc2_suspenders_v13(b_other, belt_gap=0.80, detail=True)
        x_pack_b = _alice_pack_builders(b_other)
        ab_o = build_armband_variant(b_other, dict(ARM_VARIANTS[0][1], _label='A_mp_regulation_x'))
        x_can_b = _builders_from_named(_xp_can, 'canteen_x', _can_mat)
        x_rad_b = _builders_from_named(_xp_rad, 'radio_x', _rad_mat)
        x_knf_b = _builders_from_named(_xp_knf, 'knife_x', _knf_mat)
        x_sus_b = _builders_from_named(_xp_sus, 'susp_x', _sus_mat)
        x_builders = [bl_o, bhw_o, xp_c, xp_hw, xp_st, xpr_c, xpr_hw, xpr_st] + x_can_b + x_rad_b + x_knf_b + x_sus_b + x_pack_b + ab_o
        smd_o = B.combine_with_ref(b_other.smd, x_builders)
        S.write_smd(MODELS / f'adapted_kit_{tag}_v19.smd', smd_o)
        def _xqa(builders_, region_):
            q_ = G.run_strict_qa(B.combine_with_ref(b_other.smd, builders_), body_surface=b_other, check_clearance=True, clearance_region=region_)
            return {'passed': q_['passed'], 'tris': q_['tris'], 'clr_min_cm': q_['clearance_min_cm'], 'nm': q_['non_manifold_edges']}
        xq = {
            'belt': _xqa([bl_o, bhw_o], 'torso'),
            'pouch_L': _xqa([xp_c, xp_hw, xp_st], 'torso'),
            'pouch_R': _xqa([xpr_c, xpr_hw, xpr_st], 'torso'),
            'canteen': _xqa(x_can_b, 'torso'),
            'radio': _xqa(x_rad_b, 'torso'),
            'knife': _xqa(x_knf_b, 'torso'),
            'suspenders': _xqa(x_sus_b, 'all'),
            'alice_pack': _xqa(x_pack_b, 'torso'),
            'armband': _xqa(ab_o, 'R_arm'),
        }
        qa_report['cross_body_fit'][tag] = dict(xq, adapted_smd=f'models/adapted_kit_{tag}_v19.smd')
        _allpass = all(v_['passed'] for v_ in xq.values())
        _minclr = min(v_['clr_min_cm'] for v_ in xq.values())
        print(f"  [X] {tag}: full-kit PASS={_allpass} min_clr={_minclr:+.3f} (belt={xq['belt']['clr_min_cm']:+.3f} pouchL={xq['pouch_L']['clr_min_cm']:+.3f} pouchR={xq['pouch_R']['clr_min_cm']:+.3f} can={xq['canteen']['clr_min_cm']:+.3f} rad={xq['radio']['clr_min_cm']:+.3f} knf={xq['knife']['clr_min_cm']:+.3f} susp={xq['suspenders']['clr_min_cm']:+.3f} arm={xq['armband']['clr_min_cm']:+.3f} pack={xq['alice_pack']['clr_min_cm']:+.3f})")

    # ---------- GitHub adapted: carry over v3 transfers (geometry unchanged), re-QA ----------
    print("\n=== GitHub adapted (carried from v4, re-QA) ===")
    gh_regions = {'gh_officer_gear_on_male04': 'torso', 'gh_mp_armband_on_male04': 'R_arm',
                  'gh_vostok_watch_on_male04': 'L_arm', 'gh_eq_radio_6b5_on_male04': 'torso',
                  'gh_uss_magazines_on_male04': 'torso', 'gh_ammo_pouch_on_male04': 'torso',
                  'gh_bms_gasmask_on_male04': 'all', 'gh_cap_black_on_male04': 'all'}
    gh_render = []
    for src_p in sorted(Path('training_gear_v5/github_adapted').glob('*.smd')):
        name = src_p.stem
        if name == 'gh_vostok_watch_on_male04':
            print('  [GH] gh_vostok_watch_on_male04 SKIPPED (user: watches removed entirely)')
            continue
        dst = ADAPT / src_p.name
        shutil.copyfile(src_p, dst)
        d = S.read_smd(dst)
        q = G.run_strict_qa(d, body_surface=body_off, check_clearance=True, clearance_region=gh_regions.get(name, 'all'))
        if name in ('gh_bms_gasmask_on_male04', 'gh_cap_black_on_male04'):
            P = pts_of_smd(d).reshape(-1, 3)
            ud = G.point_to_mesh_unsigned_dist(np.unique(np.round(P, 3), axis=0), body_off.tris_all)
            q['clearance_signed_cm'] = q['clearance_min_cm']
            q['clearance_min_cm'] = round(float(ud.min()), 3)
            q['clearance_metric'] = 'unsigned surface distance (signed unreliable near head)'
        q['file'] = str(dst)
        qa_report['github_adapted'][name] = q
        gh_render.append((name, d, q))
        print(f"  [GH] {name:28s} tris={q['tris']:5d} nm={q['non_manifold_edges']:4d} clr={q['clearance_min_cm']:+.3f}")

    (OUT / 'qa_and_calculations.json').write_text(json.dumps(qa_report, indent=2, ensure_ascii=False))
    print("\nSaved training_gear_v19/qa_and_calculations.json")

    # ================= RENDER PLATES =================
    print("\n=== Rendering v19 plates ===")
    f_title, f_sub, f_lbl, f_sm = get_font(18, True), get_font(13), get_font(12, True), get_font(11)
    body_col = {'_default': (92, 102, 118), 'tex_00': (92, 102, 118), 'tex_01': (176, 146, 124)}
    body_col_f = {'_default': (104, 116, 92), 'tex_00': (104, 116, 92), 'tex_01': (176, 146, 124)}
    arr_body = B.smd_dict_to_arrays(body_off.smd, {}, body_col)
    arr_head = B.smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_04/army/office/head.smd'), {}, (172, 144, 122))
    arr_hol = B.smd_dict_to_arrays(holster_smd, {}, (62, 52, 44))
    arr_kit = B.smd_dict_to_arrays(smd_off_kit, tex_imgs)
    arr = {k: B.smd_dict_to_arrays(v['smd'], tex_imgs) for k, v in built.items()}

    # --- Plate 1: hero turnaround office ---
    pw, ph = 380, 560
    im1 = Image.new('RGB', (pw * 4 + 30, ph + 84), (22, 26, 33))
    dr1 = ImageDraw.Draw(im1)
    dr1.text((16, 12), "01. HERO TURNAROUND v19 — male_04/army/office + training_gear_v19 + каноническая USER HOLSTER", fill=(238, 242, 248), font=f_title)
    for vi, (cap, az, el) in enumerate([("FRONT (az=0°, el=4°)", 0, 4), ("3/4 FRONT (az=+38°, el=14°)", 38, 14),
                                        ("RIGHT SIDE (az=-90°, USER HOLSTER)", -90, 4), ("3/4 BACK (az=+148°, el=10°)", 148, 10)]):
        tile = B.render_scene_ortho([arr_body, arr_head, arr_hol, arr_kit], az, el, (pw - 10, ph - 30), ss=2, bg=(26, 31, 39), pad_frac=0.92)
        im1.paste(tile, (10 + vi * pw, 48))
        dr1.text((14 + vi * pw, ph + 26), cap, fill=(198, 208, 222), font=f_sub)
    im1.save(PREV / '01_hero_turnaround_male04_office_v19.jpg', quality=94)
    print("  Saved 01")

    # --- Plate 2: ARMBAND TRAINING VARIANTS (4 real types) ---
    cw, ch = 315, 300
    im2 = Image.new('RGB', (cw * 3 + 24, 96 + 4 * (ch + 28)), (22, 26, 33))
    dr2 = ImageDraw.Draw(im2)
    dr2.text((14, 10), "02. НАРУКАВНЫЕ ПОВЯЗКИ v19 ПО ТОЧНЫМ ТТХ — размеры/материалы/параметры реальных изделий (AR 670-1, 200D, фетр)", fill=(240, 244, 250), font=f_title)
    dr2.text((14, 38), "A в комплекте; B/C/D — тренировочные. Конусная лента по руке; A/B нижний край — в 2in над локтем (AR 670-1)", fill=(168, 188, 210), font=f_sub)
    for ci, cap in enumerate(["ИЗОЛЯЦИЯ СНАРУЖИ (знак)", "ИЗОЛЯЦИЯ ИЗНУТРИ (застёжка)", "НА ТЕЛЕ СБОКУ (-90°)"]):
        dr2.text((14 + ci * cw, 64), cap, fill=(208, 222, 240), font=f_lbl)
    var_caps = [
        ('A_mp_regulation', "A: MP regulation — сукно 10.16см (4in), фетр MP итого 6.35см со строчкой по периметру, кнопки (В КОМПЛЕКТЕ)"),
        ('B_medic_wwii', "B: медик WWII — хлопок 10.2см, фетровый крест 6.4см со строчкой, шов + 2 булавки 5см"),
        ('C_usmc_duty', "C: USMC duty — нейлон 200D, гладкий пик до 22.9см, эмблема 5.08см + GUIDE, 2 липучки"),
        ('D_tactical_id', "D: tactical ID — эластик 6.35см, панель 8.2x4.8см, MP 3.33см светоотражатель"),
    ]
    var_smds = {'A_mp_regulation': built['armband_v19_R']['smd']}
    var_smds.update(variant_smds)
    for ri, (vlab_, vcap_) in enumerate(var_caps):
        y0 = 92 + ri * (ch + 28)
        a_var = B.smd_dict_to_arrays(var_smds[vlab_], tex_imgs)
        P_var = pts_of_smd(var_smds[vlab_])
        t_iso_f = B.render_scene_ortho([a_var], -90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), pad_frac=0.90)
        t_iso_b = B.render_scene_ortho([a_var], 135, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), pad_frac=0.90)
        b_s = focus_bounds(P_var, -90, 6, 6.0)
        t_on_s = B.render_scene_ortho([arr_body, a_var], -90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), bounds_override=b_s)
        im2.paste(t_iso_f, (10, y0)); im2.paste(t_iso_b, (10 + cw, y0)); im2.paste(t_on_s, (10 + 2 * cw, y0))
        dr2.text((12, y0 + ch + 4), vcap_, fill=(190, 206, 224), font=f_sm)
    im2.save(PREV / '02_armband_variants_v19.jpg', quality=94)
    print("  Saved 02")

    # --- Plate 3: POUCH/CANTEEN BACK CONNECTION on torso (belt through loops!) ---
    cw3, ch3 = 340, 380
    im3 = Image.new('RGB', (cw3 * 4 + 24, 100 + ch3 + 30), (22, 26, 33))
    dr3 = ImageDraw.Draw(im3)
    dr3.text((14, 10), "03. ПОЯС v19 — ЛОГИКА РАЗМЕЩЕНИЯ: порядок вокруг пояса + петля каждого предмета на полосе ремня", fill=(240, 244, 250), font=f_title)
    dr3.text((14, 38), "Подсумки спереди L/R · нож слева · рация сзади-слева · фляга сзади-справа — сзади-сбоку на торсе", fill=(168, 188, 210), font=f_sub)
    # Per-item rear-oblique azimuth (az = item_theta + 90 + 118): camera behind-side of the item
    # so the back straps/bridges and the belt threading through the loops are actually visible!
    items3 = [('utility_pouch_v19_L', c_pl, "utility_pouch_v19_L (спереди-сбоку)", 55),
              ('canteen_v19', c_can, "canteen_v19 (сзади-сбоку)", -149),
              ('tactical_radio_v19', c_rad, "tactical_radio_v19 (сзади)", 168),
              ('field_knife_sheath_v19', c_knf, "field_knife_sheath_v19 (сбоку слева)", 87)]
    arr_belt = B.smd_dict_to_arrays(built['tactical_belt_v19']['smd'], tex_imgs)
    for ci, (key, c_placed, cap, az_i) in enumerate(items3):
        P_i = pts_of_smd(built[key]['smd'])
        bnd = focus_bounds(P_i, az_i, 12, 13.0)
        tile = B.render_scene_ortho([arr_body, arr_belt, arr[key]], az_i, 12, (cw3 - 10, ch3 - 8), ss=2, bg=(28, 33, 42), bounds_override=bnd)
        im3.paste(tile, (10 + ci * cw3, 66))
        dr3.text((12 + ci * cw3, 66 + ch3 + 2), cap, fill=(208, 222, 240), font=f_lbl)
    im3.save(PREV / '03_belt_connection_back_v19.jpg', quality=94)
    print("  Saved 03")

    # --- Plate 4: MICRO-DETAIL MACRO — bayonet-knife assembly (watch removed per user) ---
    cw4, ch4 = 330, 420
    im4 = Image.new('RGB', (cw4 * 4 + 24, 92 + ch4 + 30), (22, 26, 33))
    dr4 = ImageDraw.Draw(im4)
    dr4.text((14, 10), "04. МИКРОДЕТАЛИ НОЖА v19 — штык-нож в ножнах крупным планом (часы убраны по заданию пользователя)", fill=(240, 244, 250), font=f_title)
    dr4.text((14, 38), "FRONT / 3-4 / BACK изоляция + на теле у ремня: строчки, заклёпки, оковка устья, штифты рукояти, защёлка", fill=(168, 188, 210), font=f_sub)
    knife_tiles = [("FRONT: строчки по ребру/кромкам, заклёпки, оковка", -42, 10),
                   ("3/4: оковка устья, кольцо гарды, штифты, кнопка", 13, 18),
                   ("BACK: заклёпки подвеса, шлёвки, кольцо гарды", 138, 10)]
    P_kPts = pts_of_smd(built['field_knife_sheath_v19']['smd'])
    for ci_, (cap_, az_, el_) in enumerate(knife_tiles):
        _b = focus_bounds(P_kPts, az_, el_, 2.0)
        _uc = 0.5 * (_b[0] + _b[1]); _vs = _b[3] - _b[2]
        _hu = 0.5 * _vs * ((cw4 - 10) / (ch4 - 24))
        bnd_ = (_uc - _hu, _uc + _hu, _b[2], _b[3])
        tile_ = B.render_scene_ortho([arr['field_knife_sheath_v19']], az_, el_, (cw4 - 10, ch4 - 24), ss=2, bg=(28, 33, 42), pad_frac=0.90, bounds_override=bnd_)
        im4.paste(tile_, (10 + ci_ * cw4, 64))
        dr4.text((12 + ci_ * cw4, 64 + ch4 + 2), cap_, fill=(208, 222, 240), font=f_sm)
    _b4 = focus_bounds(P_kPts, 76, 12, 12.0)
    tile_on = B.render_scene_ortho([arr_body, arr['tactical_belt_v19'], arr['field_knife_sheath_v19']], 76, 12, (cw4 - 10, ch4 - 24), ss=2, bg=(28, 33, 42), bounds_override=_b4)
    im4.paste(tile_on, (10 + 3 * cw4, 64))
    dr4.text((12 + 3 * cw4, 64 + ch4 + 2), "НА ТЕЛЕ: ножна на ремне сбоку-сзади", fill=(208, 222, 240), font=f_sm)
    im4.save(PREV / '04_knife_microdetail_v19.jpg', quality=94)
    print("  Saved 04")

    # --- Plate 5: chosen armband (A) on body from all sides + closure ---
    cw6, ch6 = 330, 380
    im6 = Image.new('RGB', (cw6 * 4 + 24, 92 + ch6 + 30), (22, 26, 33))
    dr6 = ImageDraw.Draw(im6)
    dr6.text((14, 10), "05. ПОВЯЗКА v19 (A MP) НА ТЕЛЕ — знак наружу, застёжка-кнопки сзади-внутри, посадка по руке", fill=(240, 244, 250), font=f_title)
    dr6.text((14, 38), "Конусная суконная лента по руке (нижний край в 2in над локтем), фетр MP 2.5in со строчкой по периметру", fill=(168, 188, 210), font=f_sub)
    a_ab = arr['armband_v19_R']
    P_ab = pts_of_smd(built['armband_v19_R']['smd'])
    for ci, (cap5_, az5_, el5_) in enumerate([
            ("СБОКУ СНАРУЖИ (-90°): MP читается", -90, 6),
            ("3/4 СПЕРЕДИ (+38°)", 38, 10),
            ("СЗАДИ (180°): застёжка и кнопки", 180, 6),
            ("СПЕРЕДИ (0°)", 0, 6)]):
        bnd5_ = focus_bounds(P_ab, az5_, el5_, 7.0)
        tile5_ = B.render_scene_ortho([arr_body, a_ab], az5_, el5_, (cw6 - 10, ch6 - 8), ss=2, bg=(28, 33, 42), bounds_override=bnd5_)
        im6.paste(tile5_, (10 + ci * cw6, 64))
        dr6.text((12 + ci * cw6, 64 + ch6 + 2), cap5_, fill=(208, 222, 240), font=f_sm)
    im6.save(PREV / '05_armband_onbody_v19.jpg', quality=94)
    print("  Saved 05")

    # --- Plate 6: field kit + cross-body + QA table ---
    tw, th6 = 340, 460
    im5 = Image.new('RGB', (tw * 4 + 30, th6 + 120 + 330), (22, 26, 33))
    dr5 = ImageDraw.Draw(im5)
    dr5.text((14, 10), "06. ПОЛЕВОЙ КОМПЛЕКТ v19 (male_04/army/field) + КРОСС-ПОСАДКА male_07/09 + СВОДКА QA", fill=(240, 244, 250), font=f_title)
    arr_body_f = B.smd_dict_to_arrays(body_fld.smd, {}, body_col_f)
    arr_head_f = B.smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_04/army/field/head.smd'), {}, (172, 144, 122))
    arr_fld_kit = B.smd_dict_to_arrays(smd_fld_kit, tex_imgs)
    arr_b7 = B.smd_dict_to_arrays(body_m07.smd, {}, body_col)
    arr_h7 = B.smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_07/fg/parade/head.smd'), {}, (172, 144, 122))
    arr_k7 = B.smd_dict_to_arrays(S.read_smd(MODELS / 'adapted_kit_male_07_fg_parade_v19.smd'), tex_imgs)
    arr_b9 = B.smd_dict_to_arrays(body_m09.smd, {}, body_col)
    arr_h9 = B.smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_09/fg/parade/head.smd'), {}, (172, 144, 122))
    arr_k9 = B.smd_dict_to_arrays(S.read_smd(MODELS / 'adapted_kit_male_09_fg_parade_v19.smd'), tex_imgs)
    for vi, (cap, mlist, az, el) in enumerate([
        ("male_04 FIELD 3/4 (+38°)", [arr_body_f, arr_head_f, arr_hol, arr_fld_kit], 38, 12),
        ("male_04 FIELD RIGHT (-90°)", [arr_body_f, arr_head_f, arr_hol, arr_fld_kit], -90, 4),
        ("male_07 FG PARADE 3/4 (+38°)", [arr_b7, arr_h7, arr_k7], 38, 12),
        ("male_09 FG PARADE 3/4 (+38°)", [arr_b9, arr_h9, arr_k9], 38, 12)]):
        tile = B.render_scene_ortho(mlist, az, el, (tw - 10, th6 - 26), ss=2, bg=(26, 31, 39), pad_frac=0.92)
        im5.paste(tile, (10 + vi * tw, 46))
        dr5.text((12 + vi * tw, th6 + 24), cap, fill=(208, 218, 232), font=f_lbl)
    ty = th6 + 56
    dr5.text((16, ty), "СТРОГИЙ QA v19 (15 пунктов, male_04/army/office, 1 SU = 2.54 см):", fill=(182, 214, 248), font=f_lbl)
    ty += 24
    dr5.text((16, ty), f"{'Модель v19':24s} | {'PASS':5s} | {'Tris':5s} | {'NM':2s} | {'Bnd':3s} | {'Deg':3s} | {'UV0-1':5s} | {'Vol(см³)':9s} | {'ClrMin':7s} | {'LOD1/2'}", fill=(228, 234, 242), font=f_sm)
    ty += 18
    dr5.line([16, ty, 1240, ty], fill=(80, 96, 118), width=1); ty += 6
    for mname, q in qa_report['models_v19'].items():
        l_s = f"{q['lods']['lod1']['tris']}/{q['lods']['lod2']['tris']}"
        row_s = f"{mname:24s} | {'PASS' if q['passed'] else 'FAIL':5s} | {q['tris']:5d} | {q['non_manifold_edges']:2d} | {q['boundary_edges']:3d} | {q['degenerate_tris']:3d} | {str(q['uv_in_0_1']):5s} | {q['volume_cm3']:+9.1f} | {q['clearance_min_cm']:+6.2f} | {l_s}"
        dr5.text((16, ty), row_s, fill=(158, 228, 168) if q['passed'] else (240, 160, 140), font=f_sm)
        ty += 19
    dr5.text((16, ty + 6), "Комплекты: office/field nm=0 (см. qa_and_calculations.json). GitHub-адаптации: см. github_adapted/ (без часов). v19: фляга и нож v18 без изменений; подсумок — клапан по кривизне корпуса + X-бартаки по углам; пояс — круглые люверсы, разделённые шпеньки пряжки, петля вне дуги языка; НОВОЕ: рюкзак ALICE (мешок, крышка, 3 кармана, стропы, H-рама, лямки по торсу с push-out); щитков и часов НЕТ.", fill=(176, 196, 218), font=f_sm)
    im5.save(PREV / '06_field_crossfit_and_qa_v19.jpg', quality=94)
    print("  Saved 06")
    print("\nALL DONE! Output in training_gear_v19/")


if __name__ == '__main__':
    main()
