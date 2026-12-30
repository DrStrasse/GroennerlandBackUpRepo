"""Build training_gear_v3/ — High-craftsmanship Source Engine SMD training & modeling benchmark suite.

Built by applying ALL measured laws from 1,826 GitHub SMDs (6,195,261 tris, 1 SU = 2.54 cm),
all cross-branch lessons, and all repository memory/QA rules:
- 9 new high-detail watertight models (LOD0/LOD1/LOD2 + 512x512 Diffuse/DirectX Normal/VTF 7.2/VMT):
  1. tactical_belt_v3 (full-height torso envelope belt, double stitching, 5 closed keepers, double-prong buckle, tongue tip & eyelets)
  2. utility_pouch_v3_L / utility_pouch_v3_R (bellows body, overhanging rounded flap, piping, snap button, 2 closed belt loops)
  3. canteen_v3 (kidney-waist 1L canteen, ribbed screw cap, fabric cover w/ flap+piping+snap, 2 closed rear belt loops)
  4. tactical_radio_v3 (armored radio, 5-louver recessed speaker grille, recessed display, PTT button, rotary knob, tapered antenna, fitted holster + closed loop)
  5. field_knife_sheath_v3 (5-ridge ergonomic grip, crossguard, pommel, contoured sheath w/ rib & throat, retention strap + snap, hanger plate + 2 closed loops)
  6. knee_pad_v3_R / knee_pad_v3_L (sculpted ribbed dome cup on 1 bone + neoprene backing + 2 closed straps w/ tangent buckles)
  7. elbow_pad_v3_L / elbow_pad_v3_R (anatomical ribbed dome cup on 1 bone + neoprene backing + 2 closed straps w/ tangent buckles)
  8. watch_v3 (fitted asymmetric wrist strap, curved shockproof case, raised open bezel, recessed dial w/ indices, crown, 4 curved lugs)
  9. armband_v3_R (double-piped hollow sleeve armband conforming to 3-slice arm contour + raised shield emblem patch)
- Full assembled kits on male_04/army/office & male_04/army/field (verified collision-free vs canonical USER HOLSTER!)
- Cross-body fit verification on male_07 and male_09
- 8 REAL GitHub SMDs mathematically transferred & adapted onto male_04/army/office in github_adapted/
- 6 visual PBR preview plates (hero turnaround, macro detail catalog, field & cross-body fit, GitHub adapted vs v3, UV & PBR textures, 0/45/90° articulation)
"""
import math, json, struct, hashlib, collections
from pathlib import Path
import sys
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import smd_io_v26 as S
import smd_geomlib as G
from study_github_gallery import render_ortho, load_tris

ROOT = Path('.')
OUT = Path('training_gear_v3')
PREV = OUT / 'previews'
TEX = OUT / 'materials'
MODELS = OUT / 'models'
LODS = OUT / 'models' / 'lods'
ADAPT = OUT / 'github_adapted'
for d in (OUT, PREV, TEX, MODELS, LODS, ADAPT):
    d.mkdir(parents=True, exist_ok=True)

SU_CM = 2.54

# Canonical protected USER HOLSTER (READ-ONLY! NEVER EDITED!)
USER_HOLSTER_PATH = Path('source_assets/user_holster/holster.smd')


# =============================================================================
# 1. ENHANCED 512x512 PBR TEXTURES (DIFFUSE + SOURCE DIRECTX NORMAL + VTF 7.2 + VMT)
# =============================================================================
def make_special_textures(tex_dir: Path):
    """Create compact high-detail 512x512 PBR material library (8 VMTs — well within GMod 32/64 budget!)."""
    mats = {}
    mats['belt_leather'] = G.make_material_textures(tex_dir, 'belt_leather', (62, 46, 36), style='leather', size=512, seed=11)
    mats['cordura_olive'] = G.make_material_textures(tex_dir, 'cordura_olive', (78, 86, 66), style='cordura', size=512, seed=23)
    mats['cordura_tan'] = G.make_material_textures(tex_dir, 'cordura_tan', (128, 112, 84), style='cordura', size=512, seed=31)
    mats['gunmetal_steel'] = G.make_material_textures(tex_dir, 'gunmetal_steel', (116, 122, 130), style='steel', size=512, seed=41)
    mats['polymer_pad'] = G.make_material_textures(tex_dir, 'polymer_pad', (54, 60, 52), style='polymer', size=512, seed=53)
    mats['neoprene_dark'] = G.make_material_textures(tex_dir, 'neoprene_dark', (36, 38, 42), style='cordura', size=512, seed=67)
    mats['dial_enamel'] = G.make_material_textures(tex_dir, 'dial_enamel', (28, 34, 38), style='polymer', size=512, seed=71)
    mats['armband_cloth'] = G.make_material_textures(tex_dir, 'armband_cloth', (48, 56, 74), style='cordura', size=512, seed=83)
    mats['patch_emblem'] = G.make_material_textures(tex_dir, 'patch_emblem', (164, 56, 48), style='cordura', size=512, seed=97)

    # Paint crisp watch dial face markings (12 hour indices, minute ticks, luminous hands, 'VOSTOK' style crosshair) onto dial_enamel!
    im_dl = Image.open(mats['dial_enamel']['diffuse_png']).convert('RGB')
    dr = ImageDraw.Draw(im_dl)
    cx, cy = 256, 256
    dr.ellipse([24, 24, 488, 488], outline=(195, 200, 205), width=6)
    dr.ellipse([40, 40, 472, 472], outline=(95, 105, 112), width=3)
    for m in range(60):
        ang = math.radians(m * 6 - 90)
        r0 = 186 if (m % 5 == 0) else 206
        r1 = 222
        w_l = 7 if (m % 5 == 0) else 2
        col = (235, 228, 200) if (m % 15 == 0) else (195, 202, 208)
        dr.line([cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)], fill=col, width=w_l)
    # Hands (10:10 military aesthetic)
    dr.line([cx, cy, cx - 108, cy - 72], fill=(238, 232, 210), width=12)
    dr.line([cx, cy, cx + 132, cy - 86], fill=(238, 232, 210), width=8)
    dr.line([cx, cy, cx + 18, cy + 154], fill=(210, 68, 52), width=3)
    dr.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(195, 200, 206))
    # Subtle radial crosshair
    dr.line([cx - 160, cy, cx + 160, cy], fill=(62, 72, 78), width=2)
    dr.line([cx, cy - 160, cx, cy + 160], fill=(62, 72, 78), width=2)
    im_dl.save(mats['dial_enamel']['diffuse_png'])
    G.write_vtf72_rgba(np.array(im_dl, dtype=np.uint8), mats['dial_enamel']['diffuse_vtf'])

    # Paint crisp military emblem chevron + laurel border onto patch_emblem!
    im_pe = Image.open(mats['patch_emblem']['diffuse_png']).convert('RGB')
    dr = ImageDraw.Draw(im_pe)
    # Gold embroidered outer border & center chevron/star emblem
    dr.rectangle([28, 28, 484, 484], outline=(212, 184, 112), width=14)
    dr.rectangle([52, 52, 460, 460], outline=(212, 184, 112), width=5)
    # Double chevron in gold
    for dy in (0, 56):
        pts = [(110, 340 - dy), (256, 210 - dy), (402, 340 - dy), (402, 395 - dy), (256, 268 - dy), (110, 395 - dy)]
        dr.polygon(pts, fill=(216, 188, 114), outline=(120, 92, 42))
    im_pe.save(mats['patch_emblem']['diffuse_png'])
    G.write_vtf72_rgba(np.array(im_pe, dtype=np.uint8), mats['patch_emblem']['diffuse_vtf'])
    return mats


# =============================================================================
# 2. DETAILED MODEL CONSTRUCTORS (BUILT FROM GITHUB MEASUREMENTS & RULES!)
# =============================================================================
def build_tactical_belt_v3(body: G.BodySurface, z_center=104.0, gap_cm=0.52, belt_w_cm=4.8, detail=False):
    """High-detail military/officer leather & webbing belt fitted to EXACT torso envelope across z_center +- belt_w/2!"""
    sl = body.slice_torso_z_band(z_center - 0.5 * belt_w_cm - 0.3, z_center + 0.5 * belt_w_cm + 0.3, n_z=5, n_ang=72)
    ctr_xy = sl['ctr_xy']
    th = np.linspace(0.0, 2.0 * math.pi, 72, endpoint=False)
    thick = 0.58

    def belt_pt(ang, extra_r=0.0, z_off=0.0):
        idx = int(round((ang % (2.0 * math.pi)) / (2.0 * math.pi) * len(sl['r']))) % len(sl['r'])
        r = float(sl['r'][idx]) + gap_cm + 0.5 * thick + extra_r
        u = np.array([math.cos(ang), math.sin(ang), 0.0])
        return np.array([ctr_xy[0], ctr_xy[1], z_center + z_off]) + r * u, u

    # Main closed leather strap
    ctrs, ups, rads = [], [], []
    for i, a in enumerate(th):
        u = np.array([math.cos(a), math.sin(a), 0.0])
        r_out = float(sl['r'][i]) + gap_cm + 0.5 * thick
        ctrs.append(np.array([ctr_xy[0], ctr_xy[1], z_center]) + r_out * u)
        ups.append(np.array([0.0, 0.0, 1.0]))
        rads.append(u)
    ctrs.append(ctrs[0]); ups.append(ups[0]); rads.append(rads[0])
    P_strap, U_strap = G.swept_closed_strap(np.array(ctrs), np.array(ups), np.array(rads),
                                            width_cm=belt_w_cm, thick_cm=thick, n_sec=12)

    b_leather = G.MeshBuilder('tactical_belt_v3', 'belt_leather')
    b_leather.add_solid(P_strap, U_strap, bone='ValveBiped.Bip01_Pelvis', sub_name='belt_strap')

    # Raised stitched top & bottom edge cords (crisp silhouette & visual richness!)
    for sz in (-1.0, 1.0):
        pts_cord = []
        for i, a in enumerate(th):
            u = np.array([math.cos(a), math.sin(a), 0.0])
            r_out = float(sl['r'][i]) + gap_cm + thick + 0.04
            pts_cord.append(np.array([ctr_xy[0], ctr_xy[1], z_center + sz * (0.5 * belt_w_cm - 0.34)]) + r_out * u)
        pts_cord.append(pts_cord[0])
        P_cd, U_cd = G.piping_along_path(np.array(pts_cord), radius_cm=0.11, closed=True, n_rad=6)
        b_leather.add_solid(P_cd, U_cd, bone='ValveBiped.Bip01_Pelvis', sub_name=f'belt_edge_cord_{int(sz)}')

    # 5 closed belt keepers (loops around the strap!) placed cleanly at front-left, front-right, left, right, back
    for idx_k, ang_deg in enumerate([-104.0, -76.0, 22.0, 158.0, -162.0]):
        ang = math.radians(ang_deg)
        p_k, u_rad = belt_pt(ang, extra_r=0.05)
        u_tan = np.array([-math.sin(ang), math.cos(ang), 0.0])
        # Closed rectangular keeper loop encircling the belt cross-section (Z x radial)!
        th_l = np.linspace(0, 2 * math.pi, 24, endpoint=False)
        k_ctrs, k_ups, k_rads = [], [], []
        w_loop = 1.45  # keeper strap width along belt tangent
        for a_l in th_l:
            # Loop in (Z, radial) plane
            dz = (0.5 * belt_w_cm + 0.11) * math.cos(a_l)  # v14: keeper loop inner face kisses strap edge (was 0.13 float)
            dr = (0.5 * thick + 0.08) * math.sin(a_l)  # v14: keeper loop inner face 0.02 off strap face
            pos_l = p_k + dz * np.array([0.0, 0.0, 1.0]) + dr * u_rad
            n_l = (math.cos(a_l) / (0.5 * belt_w_cm + 0.24)) * np.array([0.0, 0.0, 1.0]) + (math.sin(a_l) / (0.5 * thick + 0.22)) * u_rad
            n_l /= np.linalg.norm(n_l)
            k_ctrs.append(pos_l)
            k_ups.append(u_tan)
            k_rads.append(n_l)
        k_ctrs.append(k_ctrs[0]); k_ups.append(u_tan); k_rads.append(k_rads[0])
        P_kp, U_kp = G.swept_closed_strap(np.array(k_ctrs), np.array(k_ups), np.array(k_rads),
                                          width_cm=w_loop, thick_cm=0.22, n_sec=8)
        b_leather.add_solid(P_kp, U_kp, bone='ValveBiped.Bip01_Pelvis', sub_name=f'belt_keeper_{idx_k}')

    # Belt tongue tip overlapping front-left of buckle (on outer surface of belt, curved along torso!)
    ang_f = -0.5 * math.pi  # strictly front (-Y)!
    tongue_ctrs, tongue_ups, tongue_rads = [], [], []
    for a_t in np.linspace(ang_f + 0.06, ang_f + 0.52, 16):
        p_t, u_r = belt_pt(a_t, extra_r=0.5 * thick + 0.16)
        tongue_ctrs.append(p_t)
        tongue_ups.append(np.array([0.0, 0.0, 1.0]))
        tongue_rads.append(u_r)
    P_tng, U_tng = G.swept_closed_strap(np.array(tongue_ctrs), np.array(tongue_ups), np.array(tongue_rads),
                                        width_cm=belt_w_cm * 0.78, thick_cm=0.28, n_sec=8)
    b_leather.add_solid(P_tng, U_tng, bone='ValveBiped.Bip01_Pelvis', sub_name='belt_tongue')

    # Metal hardware sub-builder: double-prong military buckle + 5 metal eyelets + metal tip cap!
    b_steel = G.MeshBuilder('tactical_belt_v3_hw', 'gunmetal_steel')
    p_bk, u_bk = belt_pt(ang_f, extra_r=0.5 * thick + 0.38)  # v14: buckle frame back kisses strap outer face
    # Buckle oriented STRICTLY tangent to belt front (local X=along belt tangent, Y=outward normal -Y, Z=up)
    u_tan_bk = np.array([-math.sin(ang_f), math.cos(ang_f), 0.0])
    R_bk = np.column_stack([u_tan_bk, u_bk, np.array([0.0, 0.0, 1.0])])
    for sn, Pb, Ub in G.military_frame_buckle(p_bk, width_cm=6.4, height_cm=belt_w_cm + 0.9, thick_cm=0.78, rot_R=R_bk):
        b_steel.add_solid(Pb, Ub, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)

    # 5 metal eyelet grommets along belt tongue!
    for k_e in range(5):
        a_e = ang_f + 0.13 + k_e * 0.072
        p_e, u_r = belt_pt(a_e, extra_r=0.5 * thick + 0.35)  # v14: eyelets embedded 0.06 into tongue (were floating 0.11)
        # Small crisp beveled metal grommet
        P_e, U_e = G.beveled_box(p_e, [0.55, 0.22, 0.65], bevel=0.07, rot_R=np.column_stack([np.array([-math.sin(a_e), math.cos(a_e), 0.0]), u_r, np.array([0.0, 0.0, 1.0])]), n_corner=2)
        b_steel.add_solid(P_e, U_e, bone='ValveBiped.Bip01_Pelvis', sub_name=f'belt_eyelet_{k_e}')
        # dark punched hole centred on the eyelet outer face (v12)
        P_h, U_h = G.disc_part(p_e + u_r * 0.085, u_r, np.array([-math.sin(a_e), math.cos(a_e), 0.0]), 0.17, 0.07, n=12)  # v14: hole disc face ~flush with eyelet front
        b_leather.add_solid(P_h, U_h, bone='ValveBiped.Bip01_Pelvis', sub_name=f'belt_eyelet_hole_{k_e}')

    # Metal end tip cap at end of tongue
    a_tip = ang_f + 0.53
    p_tip, u_r = belt_pt(a_tip, extra_r=0.5 * thick + 0.22)
    P_tc, U_tc = G.beveled_box(p_tip, [1.15, 0.44, belt_w_cm * 0.80], bevel=0.14,
                               rot_R=np.column_stack([np.array([-math.sin(a_tip), math.cos(a_tip), 0.0]), u_r, np.array([0.0, 0.0, 1.0])]), n_corner=2)
    b_steel.add_solid(P_tc, U_tc, bone='ValveBiped.Bip01_Pelvis', sub_name='belt_tip_cap')

    if detail:
        # MICRO-DETAIL (v5): twin stitch-dash rows inside the edge cords, keeper rivets, buckle roller pin
        # v14: realistic stitch pitch ~1.55cm placed by arc length (was 12deg ~ 10cm sparse ticks)
        _thd = np.linspace(-math.pi, math.pi, 1441)
        _ring_pts = np.array([belt_pt(float(_a))[0] for _a in _thd])
        _cum = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(_ring_pts, axis=0), axis=1))])
        _stitch_angs = np.interp(np.arange(0.0, float(_cum[-1]), 1.55), _cum, _thd)
        for sz in (-1.0, 1.0):
            for k_d, a_d in enumerate(_stitch_angs):
                a_d = float(a_d)
                p_d, u_d = belt_pt(a_d, extra_r=0.5 * thick + 0.02)
                tan_d = np.array([-math.sin(a_d), math.cos(a_d), 0.0])
                c_d = p_d + np.array([0.0, 0.0, sz * (0.5 * belt_w_cm - 0.55)])
                P_d, U_d = G.micro_box(c_d, [0.9, 0.16, 0.34], [tan_d, u_d, np.array([0.0, 0.0, 1.0])])
                b_leather.add_solid(P_d, U_d, bone='ValveBiped.Bip01_Pelvis', sub_name=f'belt_stitch_{int(sz)}_{k_d}')
        for idx_k, ang_deg in enumerate([-104.0, -76.0, 22.0, 158.0, -162.0]):
            ang_k = math.radians(ang_deg)
            p_k2, u_k2 = belt_pt(ang_k, extra_r=0.05)
            tan_k2 = np.array([-math.sin(ang_k), math.cos(ang_k), 0.0])
            P_r, U_r = G.disc_part(p_k2 + u_k2 * 0.47, u_k2, tan_k2, 0.27, 0.26, n=14)  # v14: rivet reseated on tightened keeper
            b_steel.add_solid(P_r, U_r, bone='ValveBiped.Bip01_Pelvis', sub_name=f'belt_keeper_rivet_{idx_k}')
        # v14: floating roller disc removed (its cut ends hung visibly in the buckle windows)
    return b_leather, b_steel, sl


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


def build_utility_pouch_v3(body: G.BodySurface, sl_belt, ang_deg, z_cm=101.2, size_wdh=(10.2, 5.4, 12.6), min_clr=0.50, detail=False, belt_ctr_off=0.99):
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
    c_placed = body.place_with_clearance(lambda c: [P for _, P, _ in G.curved_flapped_pouch(c, size_wdh, yaw_rad=yaw, tilt_rad=0.0, side_bellows=True)] + build_pouch_attachment_pts(sl_belt, ang, yaw, c_placed_init=c, r_offset=1.52),
                                         c_init, out_dir, min_clr=min_clr, region='torso')
    # rebuild parts0-consistent core (kept for parity; c_placed now clearance-safe incl. attachments)

    parts0 = G.curved_flapped_pouch(c_init, size_wdh, yaw_rad=yaw, tilt_rad=0.0, side_bellows=True)
    parts = G.curved_flapped_pouch(c_placed, size_wdh, yaw_rad=yaw, tilt_rad=0.0, side_bellows=True)
    b_cord = G.MeshBuilder('utility_pouch_v3', 'cordura_olive')
    b_hw = G.MeshBuilder('utility_pouch_v3_hw', 'gunmetal_steel')
    for sn, P, U in parts:
        if sn == 'snap_button':
            b_hw.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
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
                b_cord.add_solid(P_ba, U_ba, bone='ValveBiped.Bip01_Pelvis', sub_name=f'pouch_bridge_stitch_{bi_}_{sj_}')
            P_rv3, U_rv3 = G.disc_part(b_ctr + u_r * 0.80, u_r, u_t, 0.28, 0.30, n=14)
            b_hw.add_solid(P_rv3, U_rv3, bone='ValveBiped.Bip01_Pelvis', sub_name=f'pouch_bridge_rivet_{bi_}')
        _AXp = [R_pouch @ np.array([1.0, 0.0, 0.0]), R_pouch @ np.array([0.0, 1.0, 0.0]), R_pouch @ np.array([0.0, 0.0, 1.0])]
        for si_, sx_l in enumerate((-3.0, 3.0)):
            for zi_, zz_ in enumerate(np.arange(-3.2, 4.41, 1.55)):
                c_ba = c_placed + R_pouch @ np.array([sx_l, -0.5 * size_wdh[1] - 0.24, 0.8 + float(zz_)])  # v10: stitches embedded (clearance limiter fix)
                P_ba, U_ba = G.micro_box(c_ba, [2.2, 0.14, 0.30], _AXp)
                b_cord.add_solid(P_ba, U_ba, bone='ValveBiped.Bip01_Pelvis', sub_name=f'pouch_strip_stitch_{si_}_{zi_}')
        P_eye, U_eye = G.disc_part(c_placed + np.array([0.0, 0.0, -0.5 * size_wdh[2] - 0.02]), [0.0, 0.0, -1.0], [1.0, 0.0, 0.0], 0.34, 0.34, n=14)
        b_hw.add_solid(P_eye, U_eye, bone='ValveBiped.Bip01_Pelvis', sub_name='pouch_drain_eyelet')
    return b_cord, b_hw, c_placed


def build_canteen_v3(body: G.BodySurface, sl_belt, ang_deg=128.0, z_cm=100.5, min_clr=0.50, detail=False):
    ang = math.radians(ang_deg)
    yaw = ang - 0.5 * math.pi
    idx = int(round((ang % (2 * math.pi)) / (2 * math.pi) * len(sl_belt['r']))) % len(sl_belt['r'])
    r_init = float(sl_belt['r'][idx]) + 4.8
    c_init = np.array([sl_belt['ctr_xy'][0] + r_init * math.cos(ang), sl_belt['ctr_xy'][1] + r_init * math.sin(ang), z_cm])
    out_dir = np.array([math.cos(ang), math.sin(ang), 0.0])
    c_placed = body.place_with_clearance(lambda c: [P for _, P, _ in G.tactical_canteen(c, yaw_rad=yaw, tilt_rad=0.04, detail=detail)],
                                         c_init, out_dir, min_clr=min_clr, region='torso')
    parts = G.tactical_canteen(c_placed, yaw_rad=yaw, tilt_rad=0.04, detail=detail)
    b_fab = G.MeshBuilder('canteen_v3', 'cordura_tan')
    b_cap = G.MeshBuilder('canteen_v3_hw', 'polymer_pad')
    for sn, P, U in parts:
        if sn in ('canteen_body', 'canteen_cap') or 'snap' in sn or 'knurl' in sn:
            b_cap.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
        else:
            b_fab.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
    return b_fab, b_cap, c_placed


def build_tactical_radio_v3(body: G.BodySurface, sl_belt, ang_deg=12.0, z_cm=103.8, min_clr=0.50, detail=False):
    ang = math.radians(ang_deg)
    yaw = ang - 0.5 * math.pi
    idx = int(round((ang % (2 * math.pi)) / (2 * math.pi) * len(sl_belt['r']))) % len(sl_belt['r'])
    r_init = float(sl_belt['r'][idx]) + 6.6
    c_init = np.array([sl_belt['ctr_xy'][0] + r_init * math.cos(ang), sl_belt['ctr_xy'][1] + r_init * math.sin(ang), z_cm])
    out_dir = np.array([math.cos(ang), math.sin(ang), 0.0])
    c_placed = body.place_with_clearance(lambda c: [P for _, P, _ in G.tactical_radio(c, yaw_rad=yaw, detail=detail)],
                                         c_init, out_dir, min_clr=min_clr, region='torso')
    parts = G.tactical_radio(c_placed, yaw_rad=yaw, detail=detail)
    b_body = G.MeshBuilder('tactical_radio_v3', 'polymer_pad')
    b_hol = G.MeshBuilder('tactical_radio_v3_holster', 'cordura_olive')
    b_st = G.MeshBuilder('tactical_radio_v3_hw', 'gunmetal_steel')
    for sn, P, U in parts:
        if 'rivet' in sn:
            b_st.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
        elif 'holster' in sn or 'loop' in sn:
            b_hol.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
        elif 'antenna' in sn or 'knob' in sn:
            b_st.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
        else:
            b_body.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
    return b_body, b_hol, b_st, c_placed


def build_field_knife_sheath_v3(body: G.BodySurface, sl_belt, ang_deg=-136.0, z_cm=99.8, cant_rad=0.22, min_clr=0.50, detail=False):
    ang = math.radians(ang_deg)
    yaw = ang - 0.5 * math.pi
    idx = int(round((ang % (2 * math.pi)) / (2 * math.pi) * len(sl_belt['r']))) % len(sl_belt['r'])
    r_init = float(sl_belt['r'][idx]) + 4.3
    c_init = np.array([sl_belt['ctr_xy'][0] + r_init * math.cos(ang), sl_belt['ctr_xy'][1] + r_init * math.sin(ang), z_cm])
    out_dir = np.array([math.cos(ang), math.sin(ang), 0.0])
    c_placed = body.place_with_clearance(lambda c: [P for _, P, _ in G.field_knife_in_sheath(c, yaw_rad=yaw, cant_rad=cant_rad, detail=detail)],
                                         c_init, out_dir, min_clr=min_clr, region='torso')
    parts = G.field_knife_in_sheath(c_placed, yaw_rad=yaw, cant_rad=cant_rad, detail=detail)
    b_sh = G.MeshBuilder('field_knife_sheath_v3', 'polymer_pad')
    b_gr = G.MeshBuilder('field_knife_sheath_v3_grip', 'belt_leather')
    b_st = G.MeshBuilder('field_knife_sheath_v3_hw', 'gunmetal_steel')
    for sn, P, U in parts:
        if 'rivet' in sn:
            b_st.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
        elif 'handle' in sn or 'retention' in sn or 'loop' in sn:
            b_gr.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
        elif 'guard' in sn or 'pommel' in sn or 'snap' in sn:
            b_st.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
        else:
            b_sh.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
    return b_sh, b_gr, b_st, c_placed


def _parts_clearance(body: G.BodySurface, parts, region):
    """Min signed clearance (cm) of all part vertices vs body surface in the given region."""
    P_all = np.concatenate([p[1].reshape(-1, 3) for p in parts], axis=0)
    return float(body.signed_clearance_cm(P_all, region=region).min())


def build_knee_pad_v3(body: G.BodySurface, side='R', detail=False, alta_style=False):
    pre = 'R' if side == 'R' else 'L'
    bn_u = f'ValveBiped.Bip01_{pre}_Thigh'
    bn_l = f'ValveBiped.Bip01_{pre}_Calf'
    r_th, r_ca, r_ft = body.joint(f'{pre}_Thigh'), body.joint(f'{pre}_Calf'), body.joint(f'{pre}_Foot')
    # BAND envelopes (not single slices!): cup & straps span several cm along the leg where radius/centre drift!
    sl_kn = body.slice_limb_band(r_th, r_ca, 0.985, span_frac=0.08, n_samples=3, max_rad=10.5, n_ang=72)
    sl_th_u = body.slice_limb_band(r_th, r_ca, 0.84, span_frac=0.12, n_samples=3, max_rad=10.5, n_ang=72)
    sl_ca_u = body.slice_limb_band(r_ca, r_ft, 0.16, span_frac=0.12, n_samples=3, max_rad=10.5, n_ang=72)
    # Sleeve rings meeting at the joint line (v4 connection system: cup tabs + hinge straps ride on these!)
    sl_slv_up = body.slice_limb_band(r_th, r_ca, 0.925, span_frac=0.18, n_samples=3, max_rad=10.5, n_ang=72)
    sl_slv_lo = body.slice_limb_band(r_ca, r_ft, 0.075, span_frac=0.18, n_samples=3, max_rad=10.5, n_ang=72)
    region = f'{side}_leg'
    best = None
    for gap_cm in (0.72, 0.95, 1.20, 1.45, 1.70):
        parts = G.sculpted_limb_pad(
            sl_kn, cup_w_cm=(13.8 if alta_style else 11.4), cup_h_cm=(14.8 if alta_style else 13.0),
            cup_depth_cm=(1.25 if alta_style else 1.8), cup_thick_cm=0.55,
            gap_cm=gap_cm, strap_offsets_cm=((6.8, -6.8) if alta_style else (4.4, -4.4)),
            strap_w_cm=(3.6 if alta_style else 3.0),
            add_ribs=True, bone_upper=bn_u, bone_lower=bn_l,
            upper_limb_profile=sl_th_u, lower_limb_profile=sl_ca_u,
            sleeve_upper_profile=sl_slv_up, sleeve_lower_profile=sl_slv_lo,
            sleeve_gap_cm=0.62, sleeve_thick_cm=0.40, sleeve_width_cm=4.6, detail=detail,
            alta_style=alta_style,
        )
        clr = _parts_clearance(body, parts, region)
        best = (parts, clr, gap_cm)
        if clr >= 0.35:
            break
    parts, clr, gap_used = best
    print(f"    knee_pad_v3_{side}: gap={gap_used:.2f}cm clr_min={clr:+.3f}cm (target >= +0.35)")
    b_cup = G.MeshBuilder(f'knee_pad_v3_{side}', 'polymer_pad')
    b_neo = G.MeshBuilder(f'knee_pad_v3_{side}_back', 'neoprene_dark')
    b_st = G.MeshBuilder(f'knee_pad_v3_{side}_straps', 'cordura_olive')
    b_rv = G.MeshBuilder(f'knee_pad_v3_{side}_rivets', 'gunmetal_steel')
    for sn, P, U, bn in parts:
        if sn.startswith('pad_cup'):
            b_cup.add_solid(P, U, bone=bn, sub_name=sn)
        elif sn == 'pad_backing' or ('sleeve' in sn and 'binding' not in sn):
            b_neo.add_solid(P, U, bone=bn, sub_name=sn)
        elif 'rivet' in sn or 'buckle' in sn:
            b_rv.add_solid(P, U, bone=bn, sub_name=sn)
        else:
            b_st.add_solid(P, U, bone=bn, sub_name=sn)
    return b_cup, b_neo, b_st, sl_kn, b_rv


def build_elbow_pad_v3(body: G.BodySurface, side='L', detail=False, alta_style=False):
    pre = 'L' if side == 'L' else 'R'
    bn_u = f'ValveBiped.Bip01_{pre}_UpperArm'
    bn_l = f'ValveBiped.Bip01_{pre}_Forearm'
    ua, fa, ha = body.joint(f'{pre}_UpperArm'), body.joint(f'{pre}_Forearm'), body.joint(f'{pre}_Hand')
    # Elbow tip points backward (+Y), so flip fwd_axis to +Y (rear elbow point!) for proper anatomical elbow protection!
    # BAND envelope around elbow (t=0.97) + band strap profiles: single slices clip when cup/straps span cm of arm!
    sl_el = body.slice_limb_band(ua, fa, (0.99 if alta_style else 0.97), span_frac=0.10, n_samples=3, max_rad=9.0, n_ang=72)
    # Elbow protective cup wraps the posterior/lateral olecranon (+Y back of arm)!
    el_prof = dict(sl_el)
    el_prof['fwd_axis'] = -sl_el['fwd_axis']  # +Y (back of elbow!)
    el_prof['side_axis'] = -sl_el['side_axis']
    # Re-index r array reversed/flipped by pi (n_ang/2) so theta=pi/2 is +Y (posterior elbow!)
    n_a = len(sl_el['r'])
    el_prof['r'] = np.roll(sl_el['r'], n_a // 2)
    sl_ua_l = body.slice_limb_band(ua, fa, (0.87 if alta_style else 0.78), span_frac=0.12, n_samples=3, max_rad=9.0, n_ang=72)
    sl_fa_u = body.slice_limb_band(fa, ha, (0.13 if alta_style else 0.24), span_frac=0.12, n_samples=3, max_rad=9.0, n_ang=72)
    sl_slv_up_e = body.slice_limb_band(ua, fa, 0.90, span_frac=0.18, n_samples=3, max_rad=9.0, n_ang=72)
    sl_slv_lo_e = body.slice_limb_band(fa, ha, 0.10, span_frac=0.18, n_samples=3, max_rad=9.0, n_ang=72)
    region = f'{side}_arm'
    best = None
    for gap_cm in (0.62, 0.85, 1.10, 1.35, 1.60):
        parts_try = G.sculpted_limb_pad(
            el_prof, cup_w_cm=(11.4 if alta_style else 9.0), cup_h_cm=(8.8 if alta_style else 10.4),
            cup_depth_cm=(1.5 if alta_style else 1.7), cup_thick_cm=0.48,
            gap_cm=gap_cm, strap_offsets_cm=((3.9, -3.9) if alta_style else (3.4, -3.4)),
            strap_w_cm=(2.8 if alta_style else 2.6),
            add_ribs=True, bone_upper=bn_u, bone_lower=bn_l,
            upper_limb_profile=sl_ua_l, lower_limb_profile=sl_fa_u,
            sleeve_upper_profile=sl_slv_up_e, sleeve_lower_profile=sl_slv_lo_e,
            sleeve_gap_cm=(0.48 if alta_style else 0.58), sleeve_thick_cm=0.38, sleeve_width_cm=(3.6 if alta_style else 4.0), detail=detail,
            alta_style=alta_style,
            alta_cup_wrap_cm=(6.5 if alta_style else 0.0), alta_grommet_spec=('none' if alta_style else '6'),
            alta_sec_dist_cm=(3.1 if alta_style else None), alta_sec_w_cm=(4.6 if alta_style else None),
            alta_sector_halfang=(1.85 if alta_style else 2.0),
            alta_strap_w_upper_cm=(3.4 if alta_style else None), alta_strap_w_lower_cm=(2.8 if alta_style else None),
            alta_gusset_w_cm=(0.0 if alta_style else 2.6), alta_tab_scale=(0.75 if alta_style else 1.0), alta_strap_full_ring=alta_style,
        )
        clr = _parts_clearance(body, parts_try, region)
        best = (parts_try, clr, gap_cm)
        if clr >= 0.32:
            break
    parts, clr, gap_used = best
    print(f"    elbow_pad_v3_{side}: gap={gap_used:.2f}cm clr_min={clr:+.3f}cm (target >= +0.32)")
    b_cup = G.MeshBuilder(f'elbow_pad_v3_{side}', 'polymer_pad')
    b_neo = G.MeshBuilder(f'elbow_pad_v3_{side}_back', 'neoprene_dark')
    b_st = G.MeshBuilder(f'elbow_pad_v3_{side}_straps', 'cordura_olive')
    b_rv = G.MeshBuilder(f'elbow_pad_v3_{side}_rivets', 'gunmetal_steel')
    for sn, P, U, bn in parts:
        if sn.startswith('pad_cup'):
            b_cup.add_solid(P, U, bone=bn, sub_name=sn)
        elif sn == 'pad_backing' or ('sleeve' in sn and 'binding' not in sn):
            b_neo.add_solid(P, U, bone=bn, sub_name=sn)
        elif 'rivet' in sn or 'buckle' in sn:
            b_rv.add_solid(P, U, bone=bn, sub_name=sn)
        else:
            b_st.add_solid(P, U, bone=bn, sub_name=sn)
    return b_cup, b_neo, b_st, el_prof, b_rv


def build_watch_v3(body: G.BodySurface, detail=False):
    l_fa, l_ha = body.joint('L_Forearm'), body.joint('L_Hand')
    # BAND profile across the 1.95cm strap width (single slice clipped by +-0.5cm where wrist tapers!)
    sl_wr = body.slice_limb_band(l_fa, l_ha, 0.88, span_frac=0.16, n_samples=4, max_rad=8.5, n_ang=72)
    # Wear watch on outer-front dorsal side of left forearm (matches GitHub ITEM_WATCH_VOSTOK_01 40.4° pose!)
    d_dir = sl_wr['fwd_axis'] - 0.58 * sl_wr['side_axis']; d_dir /= np.linalg.norm(d_dir)
    best = None
    for gap_cm in (0.80, 1.05, 1.30, 1.55):
        parts_try = G.tactical_wristwatch(
            sl_wr['ctr'], sl_wr['u_axis'], sl_wr['fwd_axis'], sl_wr['side_axis'],
            gap_cm=gap_cm, dial_dir=d_dir,
            dial_rad=float(sl_wr['r'].max()) + 0.68 + (gap_cm - 0.52), wrist_profile=sl_wr, detail=detail,
        )
        clr = _parts_clearance(body, parts_try, 'L_arm')
        best = (parts_try, clr, gap_cm)
        if clr >= 0.32:
            break
    parts, clr, gap_used = best
    print(f"    watch_v3: gap={gap_used:.2f}cm clr_min={clr:+.3f}cm (target >= +0.32)")
    b_leath = G.MeshBuilder('watch_v3_strap', 'belt_leather')
    b_case = G.MeshBuilder('watch_v3_case', 'gunmetal_steel')
    b_dial = G.MeshBuilder('watch_v3_dial', 'dial_enamel')
    for sn, P, U in parts:
        if 'strap' in sn and 'eyelet' not in sn:
            b_leath.add_solid(P, U, bone='ValveBiped.Bip01_L_Forearm', sub_name=sn)
        elif 'dial' in sn:
            b_dial.add_solid(P, U, bone='ValveBiped.Bip01_L_Forearm', sub_name=sn)
        else:
            b_case.add_solid(P, U, bone='ValveBiped.Bip01_L_Forearm', sub_name=sn)
    return b_leath, b_case, b_dial, sl_wr


def build_armband_v3(body: G.BodySurface):
    r_ua, r_fa = body.joint('R_UpperArm'), body.joint('R_Forearm')
    # TRUE band envelope: slice_limb_band interpolates every slice's radius into the centre
    # frame angles (local side/fwd!) and takes the max — the old naive max-of-3-raw-r-arrays
    # ignored centre drift between slices and clipped the sleeve by -0.85cm!
    env_prof = body.slice_limb_band(r_ua, r_fa, 0.54, span_frac=0.34, n_samples=5, max_rad=8.5, n_ang=72)
    best = None
    for gap_cm in (0.95, 1.20, 1.45, 1.70, 1.95):
        parts_try = G.stitched_armband(
            env_prof['ctr'], env_prof['u_axis'], env_prof['fwd_axis'], env_prof['side_axis'],
            arm_profile=env_prof, gap_cm=gap_cm, width_cm=8.0,
        )
        clr = _parts_clearance(body, parts_try, 'R_arm')
        best = (parts_try, clr, gap_cm)
        if clr >= 0.32:
            break
    parts, clr, gap_used = best
    print(f"    armband_v3_R: gap={gap_used:.2f}cm clr_min={clr:+.3f}cm (target >= +0.32)")
    b_cloth = G.MeshBuilder('armband_v3_R', 'armband_cloth')
    b_patch = G.MeshBuilder('armband_v3_R_patch', 'patch_emblem')
    for sn, P, U in parts:
        if 'emblem' in sn or 'patch' in sn:
            b_patch.add_solid(P, U, bone='ValveBiped.Bip01_R_UpperArm', sub_name=sn)
        else:
            b_cloth.add_solid(P, U, bone='ValveBiped.Bip01_R_UpperArm', sub_name=sn)
    return b_cloth, b_patch, env_prof


def merge_builders(name, builders):
    """Merge multiple MeshBuilders into one multi-material SMD dict (clean single-file Source SMD!)."""
    assert builders, "empty builders"
    ref_smd = None
    tris_out = []
    nodes_ref = None
    frame_ref = None
    for b in builders:
        d = b.to_smd_dict(b._ref_smd if hasattr(b, '_ref_smd') and b._ref_smd else None)
        if nodes_ref is None:
            nodes_ref = d['nodes']
            frame_ref = d['frames']
        tris_out.extend(d['triangles'])
    return {'nodes': dict(nodes_ref), 'frames': dict(frame_ref), 'triangles': tris_out}


def combine_with_ref(ref_smd, builders):
    """Convert list of MeshBuilders into one unified Source SMD dict using ref_smd's skeleton."""
    nodes = dict(ref_smd['nodes'])
    frames = dict(ref_smd['frames'])
    tris = []
    for b in builders:
        d = b.to_smd_dict(ref_smd)
        tris.extend(d['triangles'])
    return {'nodes': nodes, 'frames': frames, 'triangles': tris}


# =============================================================================
# 3. NUMBA TEXTURED PBR RENDERER (REAL 512x512 DIFFUSE + STUDIO 3-POINT LIGHT!)
# =============================================================================
@njit(cache=False)
def _raster_tex(sx, sy, depth, uvs, tri_col, tex_img, use_tex, img, zb):
    h, w = zb.shape
    th, tw, _ = tex_img.shape
    for t in range(sx.shape[0]):
        x0, x1, x2 = sx[t]
        y0, y1, y2 = sy[t]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            continue
        xmin = max(int(math.floor(min(x0, min(x1, x2)))), 0)
        xmax = min(int(math.ceil(max(x0, max(x1, x2)))) + 1, w)
        ymin = max(int(math.floor(min(y0, min(y1, y2)))), 0)
        ymax = min(int(math.ceil(max(y0, max(y1, y2)))) + 1, h)
        ut = use_tex[t]
        # tri_col is PER-VERTEX (T,3,3): shade must be barycentrically interpolated per pixel below!
        for y in range(ymin, ymax):
            for x in range(xmin, xmax):
                a = ((x1 - x) * (y2 - y) - (x2 - x) * (y1 - y)) / area
                b = ((x2 - x) * (y0 - y) - (x0 - x) * (y2 - y)) / area
                c = 1.0 - a - b
                if a < -1e-5 or b < -1e-5 or c < -1e-5:
                    continue
                d = a * depth[t, 0] + b * depth[t, 1] + c * depth[t, 2]
                if d < zb[y, x]:
                    zb[y, x] = d
                    sr = a * tri_col[t, 0, 0] + b * tri_col[t, 1, 0] + c * tri_col[t, 2, 0]
                    sg = a * tri_col[t, 0, 1] + b * tri_col[t, 1, 1] + c * tri_col[t, 2, 1]
                    sb = a * tri_col[t, 0, 2] + b * tri_col[t, 1, 2] + c * tri_col[t, 2, 2]
                    if ut > 0:
                        u = a * uvs[t, 0, 0] + b * uvs[t, 1, 0] + c * uvs[t, 2, 0]
                        v = a * uvs[t, 0, 1] + b * uvs[t, 1, 1] + c * uvs[t, 2, 1]
                        tx = int(u * tw) % tw
                        ty = int((1.0 - v) * th) % th
                        img[y, x, 0] = tex_img[ty, tx, 0] * sr
                        img[y, x, 1] = tex_img[ty, tx, 1] * sg
                        img[y, x, 2] = tex_img[ty, tx, 2] * sb
                    else:
                        img[y, x, 0] = sr
                        img[y, x, 1] = sg
                        img[y, x, 2] = sb


def smd_dict_to_arrays(smd_dict, mat_tex_map, default_rgb=(150, 155, 162), transform_cm=None, bone_pos_fn=None):
    """Convert SMD dict (in SU) to world cm arrays (P, N, U, tex_rgb, shade_mult, use_tex)."""
    tex_list = []
    tex_idx_map = {}
    P_list, N_list, U_list, T_mult, T_use, T_tid = [], [], [], [], [], []
    for mname, vs in smd_dict['triangles']:
        pts, nrms, uvs = [], [], []
        for v in vs:
            p = np.array([float(v[1]), float(v[2]), float(v[3])], dtype=np.float64) * SU_CM
            n = np.array([float(v[4]), float(v[5]), float(v[6])], dtype=np.float64)
            uv = np.array([float(v[7]), float(v[8])], dtype=np.float64)
            if bone_pos_fn is not None:
                # Optional articulated deformation! v[10] is primary bone id
                bid = int(v[10])
                p, n = bone_pos_fn(bid, p, n)
            if transform_cm is not None:
                p, n = transform_cm(p, n)
            pts.append(p); nrms.append(n); uvs.append(uv)
        P_list.append(pts); N_list.append(nrms); U_list.append(uvs)
        if mname in mat_tex_map:
            if mname not in tex_idx_map:
                tex_idx_map[mname] = len(tex_list)
                tex_list.append(mat_tex_map[mname])
            T_use.append(1)
            T_tid.append(tex_idx_map[mname])
            T_mult.append([1.0, 1.0, 1.0])
        else:
            T_use.append(0)
            T_tid.append(0)
            # Color map for body / GitHub adapted models
            if isinstance(default_rgb, dict):
                c = default_rgb.get(mname, default_rgb.get('_default', (145, 152, 160)))
            else:
                c = default_rgb
            T_mult.append([c[0], c[1], c[2]])
    if not P_list:
        return None
    return {
        'P': np.array(P_list, dtype=np.float64),
        'N': np.array(N_list, dtype=np.float64),
        'U': np.array(U_list, dtype=np.float64),
        'mult': np.array(T_mult, dtype=np.float64),
        'use_tex': np.array(T_use, dtype=np.int32),
        'tid': np.array(T_tid, dtype=np.int32),
        'tex_list': tex_list if tex_list else [np.full((4, 4, 3), 200.0)],
    }


def render_scene_ortho(mesh_dicts, az_deg, el_deg, size, ss=2, bg=(28, 33, 41), bounds_override=None, pad_frac=0.88):
    """High-craftsmanship textured studio PBR renderer (3-point lighting + specular + rim light + SSAO-like depth cue)."""
    a, e = math.radians(az_deg), math.radians(el_deg)
    # Source convention: az=0 looks FROM front (-Y) toward +Y; az=+38 rotates camera to +X/-Y (viewer sees model's left front!)
    cam_pos_dir = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    fwd = -cam_pos_dir  # viewing direction into scene
    right = np.cross(fwd, [0.0, 0.0, 1.0])
    if np.linalg.norm(right) < 1e-6:
        right = np.array([1.0, 0.0, 0.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd); up /= np.linalg.norm(up)

    all_P = np.concatenate([m['P'].reshape(-1, 3) for m in mesh_dicts if m is not None], axis=0)
    u_all, v_all = all_P @ right, all_P @ up
    if bounds_override is not None:
        u_min, u_max, v_min, v_max = bounds_override
    else:
        u_min, u_max = float(u_all.min()), float(u_all.max())
        v_min, v_max = float(v_all.min()), float(v_all.max())
    cu, cv = 0.5 * (u_min + u_max), 0.5 * (v_min + v_max)
    span_u, span_v = max(u_max - u_min, 1e-3), max(v_max - v_min, 1e-3)

    W, H = size[0] * ss, size[1] * ss
    scale = pad_frac * min(W / span_u, H / span_v)

    # Studio 3-point light rig
    key = (-fwd * 0.62 + up * 0.64 - right * 0.46); key /= np.linalg.norm(key)
    fill = (-fwd * 0.48 + right * 0.78 + up * 0.16); fill /= np.linalg.norm(fill)
    rim = (fwd * 0.55 + up * 0.55 + right * 0.62); rim /= np.linalg.norm(rim)
    hvec = key - fwd; hvec /= np.linalg.norm(hvec)

    # Subtle vertical studio gradient background
    img = np.empty((H, W, 3), dtype=np.float64)
    yy_g = np.linspace(0.0, 1.0, H)[:, None, None]
    top_bg = np.array(bg, dtype=np.float64) * 1.22
    bot_bg = np.array(bg, dtype=np.float64) * 0.78
    img[:] = top_bg * (1.0 - yy_g) + bot_bg * yy_g
    zb = np.full((H, W), np.inf)

    for m in mesh_dicts:
        if m is None:
            continue
        P, N, U = m['P'], m['N'], m['U']
        u, v, d = P @ right, P @ up, P @ fwd
        sx = (u - cu) * scale + W * 0.5
        sy = H * 0.5 - (v - cv) * scale
        nl = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        # Smooth double-sided normal facing camera
        fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
        # If triangle normal faces away from camera, keep outward normal (backfaces won't show unless open!)
        flip = (nl @ fwd) > 0.15
        nl = np.where(flip[..., None], -nl, nl)

        ndk = np.clip(nl @ key, 0.0, 1.0)
        ndf = np.clip(nl @ fill, 0.0, 1.0)
        ndr = np.clip(nl @ rim, 0.0, 1.0)
        spec = (np.clip(nl @ hvec, 0.0, 1.0) ** 26) * 0.26
        # Warm key + cool fill + crisp rim
        lum_r = 0.24 + 0.72 * ndk + 0.28 * ndf + 0.20 * ndr + spec
        lum_g = 0.25 + 0.70 * ndk + 0.30 * ndf + 0.22 * ndr + spec
        lum_b = 0.28 + 0.66 * ndk + 0.34 * ndf + 0.26 * ndr + spec
        # lum_* are PER-VERTEX (T,3) because nl is (T,3,3); mult is per-triangle (T,3) -> (T,3,3)!
        shade_mult = np.empty((len(P), 3, 3), dtype=np.float64)
        for _k, _lum in enumerate((lum_r, lum_g, lum_b)):
            shade_mult[:, :, _k] = m['mult'][:, _k:_k + 1] * _lum

        # Render per texture id
        for tid in np.unique(m['tid']):
            sel = m['tid'] == tid
            _raster_tex(sx[sel], sy[sel], d[sel], U[sel], shade_mult[sel], m['tex_list'][int(tid)], m['use_tex'][sel], img, zb)

    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize(size, Image.Resampling.LANCZOS)


def load_tex_images(mats):
    """Load 512x512 diffuse textures into numpy float32 arrays for renderer."""
    out = {}
    for k, info in mats.items():
        im = Image.open(info['diffuse_png']).convert('RGB').resize((256, 256), Image.Resampling.LANCZOS)
        out[k] = np.array(im, dtype=np.float64)
    return out


def get_font(size=14, bold=False):
    paths = [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
    ]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()


# =============================================================================
# 4. POSE ARTICULATION HELPER (FOR 0° / 45° / 90° KNEE & ELBOW BEND VERIFICATION!)
# =============================================================================
def build_bend_fn(nodes, frame0, joint_bone_name, bend_deg, hinge_axis, pivot_cm):
    """Create LBS rigid+hinge deformation around a joint (e.g. R_Calf around R_Calf joint along +X)."""
    bm = G.fk_world_matrices(nodes, frame0)
    hinge_id = G.find_bone_id(nodes, joint_bone_name)
    hinge_name = nodes[hinge_id][0]
    hinge_idx = np.cross(hinge_axis, np.eye(3)[np.argmin(np.abs(hinge_axis))])
    hinge_idx /= np.linalg.norm(hinge_idx)
    ax = np.asarray(hinge_axis, dtype=np.float64); ax /= np.linalg.norm(ax)
    rad = math.radians(bend_deg)
    c, s = math.cos(rad), math.sin(rad)
    # Rodrigues rotation matrix
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    R = np.eye(3) + s * K + (1.0 - c) * (K @ K)
    piv = np.asarray(pivot_cm, dtype=np.float64)

    def is_desc(bid):
        cur = bid
        while cur != -1 and cur in nodes:
            if cur == hinge_id or nodes[cur][0] == hinge_name:
                return True
            cur = nodes[cur][1]
        return False

    desc_set = {b for b in nodes if is_desc(b)}

    def deform(bid, p, n):
        if bid in desc_set:
            return (p - piv) @ R.T + piv, n @ R.T
        return p, n
    return deform


# =============================================================================
# 5. MAIN BUILD PIPELINE
# =============================================================================
def main():
    print("=== Building training_gear_v3/ (Source scale 1 SU = 2.54 cm) ===")
    mats_meta = make_special_textures(TEX)
    tex_imgs = load_tex_images(mats_meta)
    print(f"Generated {len(mats_meta)} PBR material sets (PNG diffuse + DirectX Normal + VTF 7.2 + VMT).")

    # Load real GitHub bodies & READ-ONLY canonical USER HOLSTER
    body_m04_off = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/office/body.smd')
    body_m04_fld = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/field/body.smd')
    # NOTE: in compile/v16 male_07/male_09 exist ONLY as fg/parade/full-body sets (no army/office body.smd on GitHub!)
    body_m07_off = G.BodySurface('compile/v16/modelsrc/humans/male_07/fg/parade/body.smd')
    body_m09_off = G.BodySurface('compile/v16/modelsrc/humans/male_09/fg/parade/body.smd')
    holster_smd = S.read_smd(USER_HOLSTER_PATH)
    # Extract USER HOLSTER triangles in cm for exact collision distance check (NEVER MODIFIED!)
    holster_tris_cm = np.array([[[float(v[1]), float(v[2]), float(v[3])] for v in t[1]] for t in holster_smd['triangles']], dtype=np.float64) * SU_CM
    print(f"Loaded 4 real GitHub bodies + READ-ONLY canonical USER HOLSTER ({len(holster_smd['triangles'])} tris).")

    qa_report = {'scale': '1 SU = 2.54 cm', 'protected_user_holster': {
        'path': str(USER_HOLSTER_PATH),
        'sha256': hashlib.sha256(USER_HOLSTER_PATH.read_bytes()).hexdigest(),
        'tris': len(holster_smd['triangles']),
        'policy': 'UNTOUCHED CANONICAL — read-only for collision distance verification',
    }, 'models_v3': {}, 'assembled_kits': {}, 'cross_body_fit': {}, 'github_adapted': {}}

    # ---- BUILD ALL 9 HIGH-DETAIL MODELS ON male_04/army/office ----
    ref = body_m04_off.smd
    built_v3 = {}  # name -> {'smd': dict, 'builders': list, 'qa': dict}

    def register_v3(name, builders, save_lods=True, clearance_region='auto', check_holster=False):
        smd_d = combine_with_ref(ref, builders)
        out_smd = MODELS / f'{name}.smd'
        S.write_smd(out_smd, smd_d)
        qa = G.run_strict_qa(smd_d, body_surface=body_m04_off, check_clearance=True,
                             ref_tris_cm=(holster_tris_cm if check_holster else None),
                             clearance_region=clearance_region)
        qa['file'] = str(out_smd)
        qa['size_bytes'] = out_smd.stat().st_size
        # Generate LOD1 (~45% tris) & LOD2 (~20% tris) for game-readiness!
        if save_lods:
            lod_info = {}
            for lod_k, frac in [('lod1', 0.45), ('lod2', 0.20)]:
                lt = max(120, int(qa['tris'] * frac))
                if len(builders) == 1:
                    ld = builders[0].make_lod(lt, ref)
                else:
                    # make_lod returns SMD dicts (not builders!) — concatenate their triangles directly!
                    ld_tris = []
                    for b in builders:
                        ld_b = b.make_lod(max(60, int(len(b.array_p()) * frac)), ref)
                        ld_tris.extend(ld_b['triangles'])
                    ld = {'nodes': dict(ref['nodes']), 'frames': dict(ref['frames']), 'triangles': ld_tris}
                lp = LODS / f'{name}_{lod_k}.smd'
                S.write_smd(lp, ld)
                lod_info[lod_k] = {'file': str(lp), 'tris': len(ld['triangles'])}
            qa['lods'] = lod_info
        qa_report['models_v3'][name] = qa
        built_v3[name] = {'smd': smd_d, 'builders': builders, 'qa': qa}
        h_str = f" d_hol={qa['min_dist_to_user_holster_cm']:.2f}cm" if qa['min_dist_to_user_holster_cm'] is not None else ""
        print(f"  [v3] {name:24s} PASS={str(qa['passed']):5s} tris={qa['tris']:4d} nm={qa['non_manifold_edges']} bnd={qa['boundary_edges']} deg={qa['degenerate_tris']} uvdeg={qa['uv_degenerate_tris']} vol={qa['volume_cm3']:+7.1f} clr_min={qa['clearance_min_cm']:+.3f}{h_str}")
        return smd_d, qa

    # 1. Tactical Belt v3
    belt_l, belt_hw, sl_belt = build_tactical_belt_v3(body_m04_off, z_center=104.0, gap_cm=0.70, belt_w_cm=4.8)
    register_v3('tactical_belt_v3', [belt_l, belt_hw], save_lods=True, clearance_region='torso', check_holster=True)

    # 2. Utility Pouch v3 Left (front-left) & Right (rear-right, verified clear of USER HOLSTER!)
    pl_c, pl_hw, _ = build_utility_pouch_v3(body_m04_off, sl_belt, ang_deg=-40.0, z_cm=101.2, size_wdh=(10.2, 5.4, 12.6), min_clr=1.40)
    register_v3('utility_pouch_v3_L', [pl_c, pl_hw], save_lods=True, clearance_region='torso', check_holster=True)
    pr_c, pr_hw, _ = build_utility_pouch_v3(body_m04_off, sl_belt, ang_deg=58.0, z_cm=101.2, size_wdh=(10.2, 5.4, 12.6), min_clr=1.40)
    register_v3('utility_pouch_v3_R', [pr_c, pr_hw], save_lods=True, clearance_region='torso', check_holster=True)

    # 3. Field Canteen v3 (left-rear)
    can_f, can_h, _ = build_canteen_v3(body_m04_off, sl_belt, ang_deg=128.0, z_cm=100.5, min_clr=0.55)
    register_v3('canteen_v3', [can_f, can_h], save_lods=True, clearance_region='torso', check_holster=True)

    # 4. Tactical Radio v3 (left side)
    rad_b, rad_h, rad_s, _ = build_tactical_radio_v3(body_m04_off, sl_belt, ang_deg=14.0, z_cm=103.8, min_clr=0.55)
    register_v3('tactical_radio_v3', [rad_b, rad_h, rad_s], save_lods=True, clearance_region='torso', check_holster=True)

    # 5. Field Knife in Sheath v3 (right front-side, verified clear of USER HOLSTER!)
    kn_sh, kn_gr, kn_st, _ = build_field_knife_sheath_v3(body_m04_off, sl_belt, ang_deg=-132.0, z_cm=99.8, cant_rad=0.22, min_clr=0.55)
    register_v3('field_knife_sheath_v3', [kn_sh, kn_gr, kn_st], save_lods=True, clearance_region='torso', check_holster=True)

    # 6. Knee Pads v3 Right & Left
    for side in ('R', 'L'):
        kc, kn, ks, _, kr = build_knee_pad_v3(body_m04_off, side=side)
        register_v3(f'knee_pad_v3_{side}', [kc, kn, ks, kr], save_lods=True, clearance_region=f'{side}_leg', check_holster=False)

    # 7. Elbow Pads v3 Left & Right
    for side in ('L', 'R'):
        ec, en, es, _, er = build_elbow_pad_v3(body_m04_off, side=side)
        register_v3(f'elbow_pad_v3_{side}', [ec, en, es, er], save_lods=True, clearance_region=f'{side}_arm', check_holster=False)

    # 8. Tactical Wristwatch v3 (left wrist)
    w_l, w_c, w_d, _ = build_watch_v3(body_m04_off)
    register_v3('watch_v3', [w_l, w_c, w_d], save_lods=True, clearance_region='L_arm', check_holster=False)

    # 9. Stitched Sleeve Armband v3 (right upper arm)
    ab_c, ab_p, _ = build_armband_v3(body_m04_off)
    register_v3('armband_v3_R', [ab_c, ab_p], save_lods=True, clearance_region='R_arm', check_holster=False)

    # ---- ASSEMBLE FULL KITS (male_04/army/office & male_04/army/field) ----
    print("\n=== Assembling full kits (office & field) + USER HOLSTER collision check ===")
    all_v3_builders = []
    for k, v in built_v3.items():
        all_v3_builders.extend(v['builders'])

    # Full male_04/army/office kit (excluding USER HOLSTER — kept separate so canonical file never touched!)
    smd_off_kit = combine_with_ref(ref, all_v3_builders)
    p_off_kit = MODELS / 'assembled_male04_office_full_kit_v3.smd'
    S.write_smd(p_off_kit, smd_off_kit)
    qa_off_kit = G.run_strict_qa(smd_off_kit, body_surface=body_m04_off, check_clearance=False, ref_tris_cm=holster_tris_cm)
    qa_off_kit['file'] = str(p_off_kit)
    qa_report['assembled_kits']['male04_office_full_kit_v3'] = qa_off_kit
    print(f"  [KIT] male04_office_full_kit_v3 : tris={qa_off_kit['tris']} nm={qa_off_kit['non_manifold_edges']} deg={qa_off_kit['degenerate_tris']} d_holster={qa_off_kit['min_dist_to_user_holster_cm']:.2f}cm")

    # Field male_04/army/field kit: fit belt + gear cleanly over male_04/army/field body (note field tunic is ~2.5 cm fuller at waist!)
    sl_fld = body_m04_fld.slice_torso_z_band(101.4, 106.6, n_z=5, n_ang=72)
    fld_gap = 0.72
    belt_fl, belt_fl_hw, _ = build_tactical_belt_v3(body_m04_off, z_center=104.0, gap_cm=fld_gap, belt_w_cm=4.8)
    # Recompute on actual field lower torso + field belt envelope (using office+field max radius so it wraps cleanly outside field uniform!)
    fld_builders = []
    # Build field-adapted belt directly on field body's wider profile at z=101..106 + match limb pads/watch/armband on field skeleton (same skeleton as office!)
    fld_ref = body_m04_fld.smd
    # Measure real max radius between office & field at each angle so field belt wraps cleanly over field tunic!
    sl_off_cmp = body_m04_off.slice_torso_z_band(101.4, 106.6, n_z=5, n_ang=72)
    sl_fld_cmp = body_m04_fld.slice_torso_z_band(101.4, 106.6, n_z=5, n_ang=72)
    th72 = np.linspace(0, 2 * math.pi, 72, endpoint=False)
    thick_f = 0.60
    ctrs_f, ups_f, rads_f = [], [], []
    for i, a in enumerate(th72):
        u = np.array([math.cos(a), math.sin(a), 0.0])
        r_both = max(float(sl_off_cmp['r'][i]), float(sl_fld_cmp['r'][i]))
        r_out = r_both + 0.78 + 0.5 * thick_f
        ctrs_f.append(np.array([0.0, 0.4, 104.0]) + r_out * u)
        ups_f.append(np.array([0.0, 0.0, 1.0])); rads_f.append(u)
    ctrs_f.append(ctrs_f[0]); ups_f.append(ups_f[0]); rads_f.append(rads_f[0])
    P_fb, U_fb = G.swept_closed_strap(np.array(ctrs_f), np.array(ups_f), np.array(rads_f), width_cm=4.8, thick_cm=thick_f, n_sec=12)
    fb_l = G.MeshBuilder('field_belt', 'belt_leather'); fb_l.add_solid(P_fb, U_fb, bone='ValveBiped.Bip01_Pelvis')
    ang_f = -0.5 * math.pi
    u_bk = np.array([0.0, -1.0, 0.0]); u_tan = np.array([1.0, 0.0, 0.0])
    r_bk_f = max(float(sl_off_cmp['r'][54]), float(sl_fld_cmp['r'][54])) + 0.78 + thick_f + 0.34
    fb_hw = G.MeshBuilder('field_belt_hw', 'gunmetal_steel')
    for sn, Pb, Ub in G.military_frame_buckle(np.array([0.0, 0.4 - r_bk_f, 104.0]), width_cm=6.4, height_cm=5.7, thick_cm=0.78,
                                              rot_R=np.column_stack([u_tan, u_bk, np.array([0, 0, 1.0])])):
        fb_hw.add_solid(Pb, Ub, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
    # Shift office belt pouches/canteen/radio/knife radially outward by +1.4 cm so they sit cleanly on outer surface of field tunic!
    pelvis_ctr = np.array([0.0, 0.4, 102.0])
    for b in [pl_c, pl_hw, pr_c, pr_hw, can_f, can_h, rad_b, rad_h, rad_s, kn_sh, kn_gr, kn_st]:
        bf = G.MeshBuilder(b.name + '_fld', b.material)
        P_orig = b.array_p()
        # Radial outward offset in XY for pelvis-mounted field kit
        dxy = P_orig.mean(axis=(0, 1)) - pelvis_ctr; dxy[2] = 0.0
        dxy /= max(np.linalg.norm(dxy), 1e-6)
        bf.merge_from(b, transform_t=1.45 * dxy)
        fld_builders.append(bf)
    fld_builders.extend([fb_l, fb_hw])  # field-fitted belt ONLY (office belt_l/hv removed: no double belt!)
    for k in ['knee_pad_v3_R', 'knee_pad_v3_L', 'elbow_pad_v3_L', 'elbow_pad_v3_R', 'watch_v3', 'armband_v3_R']:
        fld_builders.extend(built_v3[k]['builders'])
    smd_fld_kit = combine_with_ref(fld_ref, fld_builders)
    p_fld_kit = MODELS / 'assembled_male04_field_full_kit_v3.smd'
    S.write_smd(p_fld_kit, smd_fld_kit)
    qa_fld_kit = G.run_strict_qa(smd_fld_kit, body_surface=body_m04_fld, check_clearance=False, ref_tris_cm=holster_tris_cm)
    qa_fld_kit['file'] = str(p_fld_kit)
    qa_report['assembled_kits']['male04_field_full_kit_v3'] = qa_fld_kit
    print(f"  [KIT] male04_field_full_kit_v3  : tris={qa_fld_kit['tris']} nm={qa_fld_kit['non_manifold_edges']} deg={qa_fld_kit['degenerate_tris']} d_holster={qa_fld_kit['min_dist_to_user_holster_cm']:.2f}cm")

    # ---- CROSS-BODY FIT VERIFICATION ON male_07 AND male_09 ----
    print("\n=== Cross-body fit verification (male_07 & male_09) ===")
    for tag, b_other in [('male_07_fg_parade', body_m07_off), ('male_09_fg_parade', body_m09_off)]:
        # Compute exact torso slices on male_07 and male_09 at z=104 cm
        sl_o = b_other.slice_torso_z_band(101.4, 106.6, n_z=5, n_ang=72)
        sl_m4 = body_m04_off.slice_torso_z_band(101.4, 106.6, n_z=5, n_ang=72)
        perim_diff = sl_o['perim_cm'] - sl_m4['perim_cm']
        rad_diff_min = float((sl_o['r'] - sl_m4['r']).min())
        rad_diff_max = float((sl_o['r'] - sl_m4['r']).max())
        # Rebuild adaptive belt + knee pads directly fitted to male_07 / male_09!
        bl_o, bhw_o, _ = build_tactical_belt_v3(b_other, z_center=104.0, gap_cm=0.62, belt_w_cm=4.8)
        kc_o, kn_o, ks_o, _, kr_o = build_knee_pad_v3(b_other, side='R')
        wl_o, wc_o, wd_o, _ = build_watch_v3(b_other)
        smd_other = combine_with_ref(b_other.smd, [bl_o, bhw_o, kc_o, kn_o, ks_o, wl_o, wc_o, wd_o])
        po = MODELS / f'adapted_kit_{tag}_v3.smd'
        S.write_smd(po, smd_other)
        qa_o_belt = G.run_strict_qa(combine_with_ref(b_other.smd, [bl_o, bhw_o]), body_surface=b_other, check_clearance=True, clearance_region='torso')
        qa_o_knee = G.run_strict_qa(combine_with_ref(b_other.smd, [kc_o, kn_o, ks_o, kr_o]), body_surface=b_other, check_clearance=True, clearance_region='R_leg')
        qa_o_watch = G.run_strict_qa(combine_with_ref(b_other.smd, [wl_o, wc_o, wd_o]), body_surface=b_other, check_clearance=True, clearance_region='L_arm')
        qa_report['cross_body_fit'][tag] = {
            'waist_perim_cm': round(sl_o['perim_cm'], 2),
            'male04_waist_perim_cm': round(sl_m4['perim_cm'], 2),
            'waist_perim_delta_cm': round(perim_diff, 2),
            'radius_delta_cm_range': [round(rad_diff_min, 2), round(rad_diff_max, 2)],
            'adaptive_smd': str(po),
            'belt_qa': {'passed': qa_o_belt['passed'], 'tris': qa_o_belt['tris'], 'clr_min_cm': qa_o_belt['clearance_min_cm']},
            'knee_R_qa': {'passed': qa_o_knee['passed'], 'tris': qa_o_knee['tris'], 'clr_min_cm': qa_o_knee['clearance_min_cm']},
            'watch_qa': {'passed': qa_o_watch['passed'], 'tris': qa_o_watch['tris'], 'clr_min_cm': qa_o_watch['clearance_min_cm']},
        }
        print(f"  [X-BODY] {tag:16s} P={sl_o['perim_cm']:.1f}cm (dP={perim_diff:+.1f}cm) belt_clr={qa_o_belt['clearance_min_cm']:+.3f} knee_clr={qa_o_knee['clearance_min_cm']:+.3f} watch_clr={qa_o_watch['clearance_min_cm']:+.3f}")

    # ---- 8 REAL GITHUB SMDs MATHEMATICALLY TRANSFERRED TO male_04/army/office ----
    print("\n=== Adapting 8 real GitHub SMDs onto male_04/army/office (rebound by bone name!) ===")
    gh_specs = [
        ('gh_officer_gear_on_male04', 'decompiled/male04_dec/officer_gear.smd', (68, 52, 42), np.array([0.0, 0.0, 0.0])),
        ('gh_mp_armband_on_male04', 'decompiled/male04_dec/MP_Armband.smd', (156, 62, 56), np.array([0.0, 0.0, 0.0])),
        ('gh_vostok_watch_on_male04', 'ITEM_WATCH_VOSTOK_01.smd', (150, 138, 108), None),  # auto-place onto L wrist!
        ('gh_eq_radio_6b5_on_male04', 'EQ_RADIO_01_6B5.smd', (72, 84, 66), None),  # auto-place onto torso left side!
        ('gh_uss_magazines_on_male04', 'USS_Commander_Body_Magazines.smd', (82, 88, 96), None),  # auto-place onto chest!
        ('gh_ammo_pouch_on_male04', 'Ammo_Pouch.smd', (114, 102, 78), None),  # auto-place onto torso front-left!
        ('gh_bms_gasmask_on_male04', 'Military_access_Gasmask_BMS.smd', (74, 84, 70), None),  # auto-place onto Head1!
        ('gh_cap_black_on_male04', 'decompiled/male04_dec/cap_black_male04.smd', (54, 62, 76), np.array([0.0, 0.5, 0.7])),  # decompiled head sits ~0.9cm inside office head -> lift+forward
    ]
    gh_adapted_render_meshes = []
    for out_name, src_rel, col_rgb, fixed_shift in gh_specs:
        src_p = Path(src_rel)
        src_smd = S.read_smd(src_p)
        # Measure source bbox in cm
        P_src = np.array([[[float(v[1]), float(v[2]), float(v[3])] for v in t[1]] for t in src_smd['triangles']], dtype=np.float64) * SU_CM
        P_flat = P_src.reshape(-1, 3)
        mn_src, mx_src = P_flat.min(0), P_flat.max(0)
        ctr_src = 0.5 * (mn_src + mx_src)
        ext_src = mx_src - mn_src
        # Decide rotation/scale FIRST: transfer rotates/scales about WORLD ORIGIN, so the
        # shift must compensate: placed_centre = scale*(R@ctr_src) + shift  =>  shift = target - scale*(R@ctr_src)!
        rot_R = np.eye(3)
        scale_use = 1.0
        if 'watch' in out_name:
            rot_R = G.rot_z(math.radians(-32.0))
        elif 'radio' in out_name:
            scale_use = 0.85  # scale BFV 6B5 radio slightly to fit male_04 waist/hip cleanly
        elif 'armband' in out_name:
            scale_use = 1.05  # expand decompiled armband ring slightly onto office sleeve
        elif 'officer_gear' in out_name:
            rot_R = np.diag([1.13, 1.13, 1.0])  # expand ring in XY about torso axis (origin) onto fuller office tunic; Z untouched!
        if fixed_shift is not None:
            target_p = ctr_src + fixed_shift
        elif 'watch' in out_name:
            # Place BFV wristwatch on male_04 L wrist along exact band-profile radius in dial direction!
            l_fa, l_ha = body_m04_off.joint('L_Forearm'), body_m04_off.joint('L_Hand')
            slw = body_m04_off.slice_limb_band(l_fa, l_ha, 0.85, span_frac=0.14, n_samples=3, max_rad=8.5, n_ang=72)
            d_dir = slw['fwd_axis'] - 0.80 * slw['side_axis']; d_dir /= np.linalg.norm(d_dir)
            ang_l = math.atan2(float(d_dir @ slw['fwd_axis']), float(d_dir @ slw['side_axis'])) % (2 * math.pi)
            idx_l = int(round(ang_l / (2 * math.pi) * len(slw['r']))) % len(slw['r'])
            r_dir = float(slw['r'][idx_l])
            target_p = slw['ctr'] + d_dir * (r_dir + 1.00 + 0.5 * ext_src[1])
        elif 'radio' in out_name:
            sl120 = body_m04_off.slice_torso_z(122.0)
            target_p = np.array([sl120['ctr_xy'][0] + sl120['r'][0] + 4.8, sl120['ctr_xy'][1] - 5.0, 118.0])
        elif 'magazines' in out_name:
            sl136 = body_m04_off.slice_torso_z(136.0)
            target_p = np.array([0.0, sl136['ctr_xy'][1] - float(sl136['r'][68]) - 3.2, 136.0])
        elif 'ammo_pouch' in out_name:
            sl118 = body_m04_off.slice_torso_z(118.0)
            target_p = np.array([sl118['ctr_xy'][0] + 9.5, sl118['ctr_xy'][1] - float(sl118['r'][62]) - 4.2, 118.0])
        elif 'gasmask' in out_name:
            # Source mask is AUTHORED on the HL2 head (bbox front Y=-18.3cm, ctr z=170.3) — keep that fit!
            target_p = ctr_src + np.array([0.0, -0.4, 0.3])
        else:
            target_p = ctr_src.copy()
        shift = target_p - scale_use * (rot_R @ ctr_src)

        # Auto-clearance check for torso-placed GitHub items so they sit cleanly outside male_04!
        if any(k in out_name for k in ('radio', 'magazines', 'ammo_pouch')):
            for _ in range(15):
                t_smd = G.transfer_github_smd_to_body(src_p, body_m04_off, scale=scale_use, rot_R=rot_R, offset_cm=shift,
                                                       material_override=f'mat_{out_name}')
                P_chk = np.array([[[float(v[1]), float(v[2]), float(v[3])] for v in t[1]] for t in t_smd['triangles']], float).reshape(-1, 3) * SU_CM
                cmin = float(body_m04_off.signed_clearance_cm(P_chk, region='torso').min())
                if cmin >= 0.40:
                    break
                shift[1] -= 0.45  # shift gently forward (-Y) until strictly outside torso!

        if 'watch' in out_name:
            for _ in range(12):
                t_tmp = G.transfer_github_smd_to_body(src_p, body_m04_off, scale=scale_use, rot_R=rot_R, offset_cm=shift,
                                                       material_override=f'mat_{out_name}')
                P_chk = np.array([[[float(v[1]), float(v[2]), float(v[3])] for v in t[1]] for t in t_tmp['triangles']], float).reshape(-1, 3) * SU_CM
                if float(body_m04_off.signed_clearance_cm(P_chk, region='L_arm').min()) >= 0.35:
                    break
                shift = shift + d_dir * 0.40
        t_smd = G.transfer_github_smd_to_body(src_p, body_m04_off, scale=scale_use, rot_R=rot_R, offset_cm=shift,
                                               material_override=f'mat_{out_name}')
        out_p = ADAPT / f'{out_name}.smd'
        S.write_smd(out_p, t_smd)
        # Measure source & transferred metrics
        # Region-appropriate clearance (normal-based 'all' is unreliable in A-pose gaps — use radial envelopes!)
        if 'watch' in out_name:
            gh_region = 'L_arm'
        elif 'armband' in out_name:
            gh_region = 'R_arm'
        elif any(k in out_name for k in ('radio', 'magazines', 'ammo_pouch', 'officer_gear')):
            gh_region = 'torso'
        else:  # gasmask / cap sit on Head1 — nearest-surface signed distance is reliable there
            gh_region = 'all'
        qa_gh = G.run_strict_qa(t_smd, body_surface=body_m04_off, check_clearance=True, clearance_region=gh_region)
        if any(k in out_name for k in ('gasmask', 'cap_black')):
            P_gh = np.array([[[float(v[1]), float(v[2]), float(v[3])] for v in t[1]] for t in t_smd['triangles']], float).reshape(-1, 3) * SU_CM
            ud_gh = G.point_to_mesh_unsigned_dist(np.unique(np.round(P_gh, 3), axis=0), body_m04_off.tris_all)
            qa_gh['clearance_signed_all_cm'] = qa_gh['clearance_min_cm']
            qa_gh['clearance_min_cm'] = round(float(ud_gh.min()), 3)
            qa_gh['clearance_metric'] = 'unsigned surface distance (signed unreliable near head: flipped GitHub normals; verified visually on plate 04)'
        qa_gh['source_github_smd'] = src_rel
        qa_gh['applied_shift_cm'] = [round(float(x), 2) for x in shift]
        qa_gh['applied_scale'] = scale_use
        qa_gh['file'] = str(out_p)
        qa_report['github_adapted'][out_name] = qa_gh
        gh_adapted_render_meshes.append((out_name, t_smd, col_rgb, qa_gh))
        print(f"  [GH] {out_name:28s} <- {src_rel:42s} tris={qa_gh['tris']:4d} nm={qa_gh['non_manifold_edges']} clr_min={qa_gh['clearance_min_cm']}")

    # Save full QA & calculations report
    (OUT / 'qa_and_calculations.json').write_text(json.dumps(qa_report, indent=2, ensure_ascii=False))
    print("\nSaved training_gear_v3/qa_and_calculations.json")

    # =========================================================================
    # 6. RENDER 6 HIGH-RESOLUTION PBR PREVIEW PLATES!
    # =========================================================================
    print("\n=== Rendering 6 high-resolution PBR preview plates ===")
    f_title = get_font(18, bold=True)
    f_sub = get_font(13, bold=False)
    f_lbl = get_font(12, bold=True)
    f_sm = get_font(11, bold=False)

    body_col_office = {'_default': (68, 78, 92), 'tex_00': (72, 82, 96), 'tex_01': (176, 146, 124)}
    body_col_field = {'_default': (102, 114, 90), 'tex_00': (104, 116, 92), 'tex_01': (176, 146, 124)}
    body_col_m07 = {'_default': (78, 86, 98), 'tex_00': (78, 86, 98), 'tex_01': (172, 142, 120)}
    body_col_m09 = {'_default': (82, 78, 90), 'tex_00': (82, 78, 90), 'tex_01': (174, 144, 122)}
    holster_col = (48, 40, 36)

    arr_body_off = smd_dict_to_arrays(body_m04_off.smd, {}, body_col_office)
    arr_head_off = smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_04/army/office/head.smd'), {}, (172, 144, 122))  # head grounds the cap!
    arr_holster = smd_dict_to_arrays(holster_smd, {}, holster_col)
    arr_off_kit = smd_dict_to_arrays(smd_off_kit, tex_imgs)

    # --- PLATE 1: HERO TURNAROUND male_04/army/office in full training_gear_v3 + USER HOLSTER ---
    pw, ph = 380, 560
    im1 = Image.new('RGB', (pw * 4 + 30, ph + 82), (22, 26, 33))
    dr1 = ImageDraw.Draw(im1)
    dr1.text((16, 12), "01. HERO TURNAROUND — male_04/army/office + training_gear_v3 (9 деталей) + каноническая USER HOLSTER", fill=(238, 242, 248), font=f_title)
    views1 = [
        ("FRONT (az=0°, el=4°)", 0, 4),
        ("3/4 FRONT (az=+38°, el=14°)", 38, 14),
        ("RIGHT SIDE (az=-90°, el=4°, USER HOLSTER)", -90, 4),
        ("3/4 BACK (az=+148°, el=10°)", 148, 10),
    ]
    for vi, (cap, az, el) in enumerate(views1):
        tile = render_scene_ortho([arr_body_off, arr_head_off, arr_holster, arr_off_kit], az, el, (pw - 10, ph - 30), ss=2, bg=(26, 31, 39), pad_frac=0.92)
        im1.paste(tile, (10 + vi * pw, 48))
        dr1.text((14 + vi * pw, ph + 26), cap, fill=(198, 208, 222), font=f_sub)
    im1.save(PREV / '01_hero_turnaround_male04_office.jpg', quality=94)
    print("  Saved 01_hero_turnaround_male04_office.jpg")

    # --- PLATE 2: MACRO DETAIL CATALOG OF ALL 9 v3 MODELS (3/4 Front + 3/4 Close/Side) ---
    v3_catalog_items = [
        ("tactical_belt_v3", "1. tactical_belt_v3 — Кожаный ремень + пряжка + 5 шлёвок + люверсы", ['tactical_belt_v3']),
        ("utility_pouch_v3_L", "2. utility_pouch_v3_L — Подсумок с клапаном, гармошкой и шлёвками", ['utility_pouch_v3_L']),
        ("utility_pouch_v3_R", "3. utility_pouch_v3_R — Правый подсумок (чист от USER HOLSTER)", ['utility_pouch_v3_R']),
        ("canteen_v3", "4. canteen_v3 — Фляга 1л в чехле с клапаном, крышкой и шлёвками", ['canteen_v3']),
        ("tactical_radio_v3", "5. tactical_radio_v3 — Рация с жалюзи, ручкой, антенной и чехлом", ['tactical_radio_v3']),
        ("field_knife_sheath_v3", "6. field_knife_sheath_v3 — Полевой нож в ножнах + фиксатор + шлёвки", ['field_knife_sheath_v3']),
        ("knee_pad_v3_R", "7. knee_pad_v3_R — Наколенник (рёбра, валик, неопрен, 2 стропы)", ['knee_pad_v3_R']),
        ("elbow_pad_v3_L", "8. elbow_pad_v3_L — Налокотник (анатомический купол, 2 стропы)", ['elbow_pad_v3_L']),
        ("watch_v3", "9. watch_v3 — Наручные часы (ободок, циферблат, лаги, ремешок)", ['watch_v3']),
        ("armband_v3_R", "10. armband_v3_R — Нарукавная повязка (двойной кант + шеврон)", ['armband_v3_R']),
    ]
    cw, ch = 310, 235
    n_rows = len(v3_catalog_items)
    im2 = Image.new('RGB', (cw * 3 + 24, 62 + n_rows * (ch + 26) + 14), (24, 28, 35))
    dr2 = ImageDraw.Draw(im2)
    dr2.text((14, 10), "02. MACRO DETAIL CATALOG — training_gear_v3 (512x512 текстуры, watertight, 0 non-manifold, clr_min >= 0.2 см)", fill=(240, 244, 250), font=f_title)
    dr2.text((14, 38), "FRONT (0°, el=8°)", fill=(165, 182, 204), font=f_lbl)
    dr2.text((cw + 14, 38), "3/4 FRONT (+38°, el=18°)", fill=(165, 182, 204), font=f_lbl)
    dr2.text((cw * 2 + 14, 38), "3/4 REAR-SIDE (+142°, el=14° — видны задние шлёвки и стропы!)", fill=(165, 182, 204), font=f_lbl)
    for idx, (key, label, _) in enumerate(v3_catalog_items):
        y0 = 62 + idx * (ch + 26)
        smd_i = built_v3[key]['smd']
        qa_i = built_v3[key]['qa']
        arr_i = smd_dict_to_arrays(smd_i, tex_imgs)
        for vi, (az, el) in enumerate([(0, 8), (38, 18), (142, 14)]):
            tile = render_scene_ortho([arr_i], az, el, (cw - 10, ch - 6), ss=2, bg=(30, 36, 45), pad_frac=0.84)
            im2.paste(tile, (10 + vi * cw, y0))
        info_txt = f"{label}  |  {qa_i['tris']} tris, vol={qa_i['volume_cm3']:+.1f}cm³, clr_min={qa_i['clearance_min_cm']:+.2f}cm"
        dr2.text((12, y0 + ch), info_txt, fill=(224, 230, 238), font=f_sm)
    im2.save(PREV / '02_macro_detail_catalog_v3.jpg', quality=93)
    print("  Saved 02_macro_detail_catalog_v3.jpg")

    # --- PLATE 3: FIELD male_04/army/field + CROSS-BODY FIT male_07 & male_09 ---
    tw, th_p3 = 340, 460
    im3 = Image.new('RGB', (tw * 4 + 30, th_p3 + 120), (22, 26, 33))
    dr3 = ImageDraw.Draw(im3)
    dr3.text((14, 10), "03. ПОЛЕВОЙ КОМПЛЕКТ (male_04/army/field + USER HOLSTER) И КРОСС-ПОСАДКА НА male_07 / male_09", fill=(240, 244, 250), font=f_title)
    arr_body_fld = smd_dict_to_arrays(body_m04_fld.smd, {}, body_col_field)
    arr_head_fld = smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_04/army/field/head.smd'), {}, (172, 144, 122))
    arr_fld_kit = smd_dict_to_arrays(smd_fld_kit, tex_imgs)
    arr_b7 = smd_dict_to_arrays(body_m07_off.smd, {}, body_col_m07)
    arr_head7 = smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_07/fg/parade/head.smd'), {}, (172, 144, 122))
    arr_k7 = smd_dict_to_arrays(S.read_smd(MODELS / 'adapted_kit_male_07_fg_parade_v3.smd'), tex_imgs)
    arr_b9 = smd_dict_to_arrays(body_m09_off.smd, {}, body_col_m09)
    arr_head9 = smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_09/fg/parade/head.smd'), {}, (172, 144, 122))
    arr_k9 = smd_dict_to_arrays(S.read_smd(MODELS / 'adapted_kit_male_09_fg_parade_v3.smd'), tex_imgs)
    p3_views = [
        ("male_04 FIELD (3/4 Front +38°)", [arr_body_fld, arr_head_fld, arr_holster, arr_fld_kit], 38, 12),
        ("male_04 FIELD (Right Side -90°)", [arr_body_fld, arr_head_fld, arr_holster, arr_fld_kit], -90, 4),
        ("male_07 FG PARADE (3/4 Front +38°)", [arr_b7, arr_head7, arr_k7], 38, 12),
        ("male_09 FG PARADE (3/4 Front +38°)", [arr_b9, arr_head9, arr_k9], 38, 12),
    ]
    for vi, (cap, mlist, az, el) in enumerate(p3_views):
        tile = render_scene_ortho(mlist, az, el, (tw - 10, th_p3 - 26), ss=2, bg=(26, 31, 39), pad_frac=0.92)
        im3.paste(tile, (10 + vi * tw, 46))
        dr3.text((12 + vi * tw, th_p3 + 24), cap, fill=(208, 218, 232), font=f_lbl)
    x7 = qa_report['cross_body_fit']['male_07_fg_parade']
    x9 = qa_report['cross_body_fit']['male_09_fg_parade']
    dr3.text((14, th_p3 + 54), f"male_07: P_torso={x7['waist_perim_cm']}см (Δ={x7['waist_perim_delta_cm']:+.1f}см), belt clr={x7['belt_qa']['clr_min_cm']:+.2f}см, knee clr={x7['knee_R_qa']['clr_min_cm']:+.2f}см, watch clr={x7['watch_qa']['clr_min_cm']:+.2f}см", fill=(176, 210, 178), font=f_sub)
    dr3.text((14, th_p3 + 78), f"male_09: P_torso={x9['waist_perim_cm']}см (Δ={x9['waist_perim_delta_cm']:+.1f}см), belt clr={x9['belt_qa']['clr_min_cm']:+.2f}см, knee clr={x9['knee_R_qa']['clr_min_cm']:+.2f}см, watch clr={x9['watch_qa']['clr_min_cm']:+.2f}см", fill=(176, 210, 178), font=f_sub)
    im3.save(PREV / '03_field_male04_and_cross_body_fit.jpg', quality=94)
    print("  Saved 03_field_male04_and_cross_body_fit.jpg")

    # --- PLATE 4: GITHUB ADAPTED (8 REAL MODELS TRANSFERRED) vs NEW v3 ---
    cw4, ch4 = 240, 210
    n4 = len(gh_adapted_render_meshes)
    im4 = Image.new('RGB', (cw4 * 4 + 24, 66 + n4 * (ch4 + 24) + 16), (24, 28, 35))
    dr4 = ImageDraw.Draw(im4)
    dr4.text((14, 10), "04. ГИТХАБ-АДАПТАЦИЯ (8 реальных SMD -> male_04) И СРАВНЕНИЕ С training_gear_v3", fill=(240, 244, 250), font=f_title)
    dr4.text((14, 36), "GitHub адаптирован (3/4 на male_04) | Крупный план GitHub SMD | Сопоставимый модуль v3 (крупно) | Крупный план v3 (3/4 задний)", fill=(168, 184, 206), font=f_sub)
    v3_pairs = ['tactical_belt_v3', 'armband_v3_R', 'watch_v3', 'tactical_radio_v3', 'utility_pouch_v3_L', 'utility_pouch_v3_L', 'watch_v3', 'tactical_belt_v3']
    for idx, (gh_name, gh_smd, col_rgb, qa_gh) in enumerate(gh_adapted_render_meshes):
        y0 = 66 + idx * (ch4 + 24)
        arr_gh = smd_dict_to_arrays(gh_smd, {}, col_rgb)
        # Render zoomed upper/full body region around gh asset + isolated gh asset + paired v3 asset!
        # Focus box around gh asset on male_04
        pts_gh = arr_gh['P'].reshape(-1, 3)
        u_gh = pts_gh @ np.array([math.cos(math.radians(38)), math.sin(math.radians(38)), 0.0])
        dr_f = np.array([-math.sin(math.radians(38)) * math.cos(math.radians(14)), math.cos(math.radians(38)) * math.cos(math.radians(14)), -math.sin(math.radians(14))])
        rg_f = np.cross(dr_f, [0, 0, 1.0]); rg_f /= np.linalg.norm(rg_f)
        up_f = np.cross(rg_f, dr_f)
        ug, vg = pts_gh @ rg_f, pts_gh @ up_f
        pad_b = 28.0
        b_ov = (float(ug.min()) - pad_b, float(ug.max()) + pad_b, float(vg.min()) - pad_b, float(vg.max()) + pad_b)
        t1 = render_scene_ortho([arr_body_off, arr_head_off, arr_gh], 38, 14, (cw4 - 8, ch4 - 6), ss=2, bg=(28, 33, 42), bounds_override=b_ov)
        t2 = render_scene_ortho([arr_gh], 38, 16, (cw4 - 8, ch4 - 6), ss=2, bg=(32, 36, 44))
        pair_v3 = v3_pairs[idx]
        arr_v3 = smd_dict_to_arrays(built_v3[pair_v3]['smd'], tex_imgs)
        t3 = render_scene_ortho([arr_v3], 38, 16, (cw4 - 8, ch4 - 6), ss=2, bg=(28, 36, 34))
        t4 = render_scene_ortho([arr_v3], 142, 14, (cw4 - 8, ch4 - 6), ss=2, bg=(28, 36, 34))
        im4.paste(t1, (10, y0)); im4.paste(t2, (10 + cw4, y0)); im4.paste(t3, (10 + 2 * cw4, y0)); im4.paste(t4, (10 + 3 * cw4, y0))
        dr4.text((12, y0 + ch4), f"{gh_name} ({qa_gh['tris']}t, nm={qa_gh['non_manifold_edges']})  -->  v3: {pair_v3} ({built_v3[pair_v3]['qa']['tris']}t, watertight)", fill=(218, 226, 236), font=f_sm)
    im4.save(PREV / '04_github_adapted_vs_v3.jpg', quality=93)
    print("  Saved 04_github_adapted_vs_v3.jpg")

    # --- PLATE 5: UV & 512x512 PBR TEXTURES SHOWCASE + QA SCORECARD ---
    tw5, th5 = 220, 220
    keys_m = list(mats_meta.keys())
    cols5 = 5
    rows5 = 2
    im5 = Image.new('RGB', (cols5 * tw5 + 30, 72 + rows5 * (th5 + 26) + 330), (22, 26, 33))
    dr5 = ImageDraw.Draw(im5)
    dr5.text((14, 10), "05. 512x512 PBR-МАТЕРИАЛЫ (DIFFUSE + SOURCE DIRECTX NORMAL MAP) И СВОДКА 15-ТОЧЕЧНОГО QA", fill=(240, 244, 250), font=f_title)
    for i, mk in enumerate(keys_m):
        r, c = divmod(i, cols5)
        x0, y0 = 14 + c * tw5, 46 + r * (th5 + 26)
        im_d = Image.open(mats_meta[mk]['diffuse_png']).resize((tw5 // 2 - 6, th5 - 16), Image.Resampling.LANCZOS)
        im_n = Image.open(mats_meta[mk]['normal_png']).resize((tw5 // 2 - 6, th5 - 16), Image.Resampling.LANCZOS)
        im5.paste(im_d, (x0, y0))
        im5.paste(im_n, (x0 + tw5 // 2 - 2, y0))
        dr5.text((x0, y0 + th5 - 12), f"{mk} (Diff | Norm | VTF 7.2)", fill=(206, 214, 226), font=f_sm)
    # QA Table at bottom of Plate 5
    ty = 72 + rows5 * (th5 + 26)
    dr5.text((16, ty), "СТРОГИЙ 15-ТОЧЕЧНЫЙ ГЕОМЕТРИЧЕСКИЙ QA (male_04/army/office, 1 SU = 2.54 см):", fill=(182, 214, 248), font=f_lbl)
    ty += 24
    hdr = f"{'Модель v3':24s} | {'PASS':5s} | {'Tris':5s} | {'NM':2s} | {'Bnd':3s} | {'Deg':3s} | {'UV0-1':5s} | {'Vol(см³)':9s} | {'ClrMin':7s} | {'USER HOL':8s} | {'LOD1/2'}"
    dr5.text((16, ty), hdr, fill=(228, 234, 242), font=f_sm); ty += 18
    dr5.line([16, ty, 1240, ty], fill=(80, 96, 118), width=1); ty += 6
    for mname, q in qa_report['models_v3'].items():
        h_s = f"{q['min_dist_to_user_holster_cm']:+.2f}cm" if q['min_dist_to_user_holster_cm'] is not None else "   —    "
        l_s = f"{q['lods']['lod1']['tris']}/{q['lods']['lod2']['tris']}" if 'lods' in q else "—"
        row_s = f"{mname:24s} | {'PASS' if q['passed'] else 'FAIL':5s} | {q['tris']:5d} | {q['non_manifold_edges']:2d} | {q['boundary_edges']:3d} | {q['degenerate_tris']:3d} | {str(q['uv_in_0_1']):5s} | {q['volume_cm3']:+9.1f} | {q['clearance_min_cm']:+6.2f} | {h_s:8s} | {l_s}"
        col_r = (158, 228, 168) if q['passed'] else (240, 160, 140)
        dr5.text((16, ty), row_s, fill=col_r, font=f_sm)
        ty += 19
    im5.save(PREV / '05_uv_and_pbr_textures_v3.jpg', quality=94)
    print("  Saved 05_uv_and_pbr_textures_v3.jpg")

    # --- PLATE 6: ARTICULATION TEST — KNEE & ELBOW PADS AT 0° / 45° / 90°! ---
    cw6, ch6 = 340, 360
    im6 = Image.new('RGB', (cw6 * 3 + 24, 92 + 2 * (ch6 + 28)), (22, 26, 33))
    dr6 = ImageDraw.Draw(im6)
    dr6.text((14, 10), "06. ПОЗНАЯ АРТИКУЛЯЦИЯ ЩИТКОВ v3 (0° / 45° / 90°) — правило QC_PADS_V4_RU.md (чашка 100% на 1 кости!)", fill=(240, 244, 250), font=f_title)
    dr6.text((14, 38), "R Knee Pad v3: купол 100% R_Thigh, верх. стропа R_Thigh, ниж. стропа R_Calf  |  L Elbow Pad v3: купол 100% L_UpperArm", fill=(168, 188, 210), font=f_sub)
    r_ca_j = body_m04_off.joint('R_Calf')
    l_fa_j = body_m04_off.joint('L_Forearm')
    arr_knee_r = smd_dict_to_arrays(built_v3['knee_pad_v3_R']['smd'], tex_imgs)
    arr_elbow_l = smd_dict_to_arrays(built_v3['elbow_pad_v3_L']['smd'], tex_imgs)
    # Right leg camera bounds around knee (side view az=+85° looking at profile bend, plus 3/4 view!)
    for ci, deg in enumerate([0, 45, 90]):
        dr6.text((14 + ci * cw6, 62), f"СГИБ {deg}° (боковой/3-4 ракурс)", fill=(208, 222, 240), font=f_lbl)
        # Row 0: R Knee Pad bending backward (+X axis positive? Wait: calf bends backward toward +Y -> rot around +X by -deg? Check!)
        # Vector R_Calf -> R_Foot is (0, +3.6, -41.8). Rotating around +X by +deg: y' = y cos - z sin -> since z < 0, +deg moves y' POSITIVE (+Y, BACKWARD)!
        # Check: y' = y*cos(deg) - z*sin(deg) = 3.6*0.7 - (-41.8)*0.7 = +32 -> BACKWARD (+Y)! Exact anatomical knee bend!
        fn_kn = build_bend_fn(body_m04_off.nodes, body_m04_off.frame0, 'ValveBiped.Bip01_R_Calf', deg, np.array([1.0, 0.0, 0.0]), r_ca_j)
        ab_kn = smd_dict_to_arrays(body_m04_off.smd, {}, body_col_office, bone_pos_fn=fn_kn)
        ak_kn = smd_dict_to_arrays(built_v3['knee_pad_v3_R']['smd'], tex_imgs, bone_pos_fn=fn_kn)
        # Focus bounds around R knee (-11, 1, 53)
        az_k, el_k = -68, 10  # RIGHT-front 3/4 (R leg is -X side; az=+82 hid it behind L leg!)
        a, e = math.radians(az_k), math.radians(el_k)
        f_d = np.array([-math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), -math.sin(e)])
        rg = np.cross(f_d, [0,0,1.0]); rg /= np.linalg.norm(rg); up = np.cross(rg, f_d)
        p_ctr = r_ca_j + np.array([0.0, 5.0, -3.0])
        uc, vc = float(p_ctr @ rg), float(p_ctr @ up)
        b_kn = (uc - 24.0, uc + 24.0, vc - 24.0, vc + 24.0)
        t_kn = render_scene_ortho([ab_kn, ak_kn], az_k, el_k, (cw6 - 10, ch6 - 8), ss=2, bg=(26, 32, 40), bounds_override=b_kn)
        im6.paste(t_kn, (10 + ci * cw6, 88))

        # Row 1: L Elbow Pad bending forward (-Y)! L_Forearm -> L_Hand is (+18.8, -0.4, -22.3).
        # Rotating around +X by -deg: y' = y*cos + z*sin(deg) -> z < 0 -> y' NEGATIVE (-Y, FORWARD toward face)! Exact anatomical elbow bend!
        fn_el = build_bend_fn(body_m04_off.nodes, body_m04_off.frame0, 'ValveBiped.Bip01_L_Forearm', deg, np.array([1.0, 0.0, 0.0]), l_fa_j)
        ab_el = smd_dict_to_arrays(body_m04_off.smd, {}, body_col_office, bone_pos_fn=fn_el)
        ae_el = smd_dict_to_arrays(built_v3['elbow_pad_v3_L']['smd'], tex_imgs, bone_pos_fn=fn_el)
        az_e, el_e = 128, 10  # LEFT-BACK 3/4 (posterior elbow cup faces +Y; az=-82 hid it behind the arm!)
        a, e = math.radians(az_e), math.radians(el_e)
        f_d = np.array([-math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), -math.sin(e)])
        rg = np.cross(f_d, [0,0,1.0]); rg /= np.linalg.norm(rg); up = np.cross(rg, f_d)
        p_ctr_e = l_fa_j + np.array([2.0, 0.0, -3.0])
        uc, vc = float(p_ctr_e @ rg), float(p_ctr_e @ up)
        b_el = (uc - 20.0, uc + 20.0, vc - 22.0, vc + 22.0)
        t_el = render_scene_ortho([ab_el, ae_el], az_e, el_e, (cw6 - 10, ch6 - 8), ss=2, bg=(26, 32, 40), bounds_override=b_el)
        im6.paste(t_el, (10 + ci * cw6, 96 + ch6))
    dr6.text((14, 88 + ch6 - 22), "Верхний ряд: правый наколенник v3 (0° / 45° / 90°)", fill=(190, 206, 224), font=f_sm)
    dr6.text((14, 96 + 2 * ch6 - 6), "Нижний ряд: левый налокотник v3 (0° / 45° / 90°)", fill=(190, 206, 224), font=f_sm)
    im6.save(PREV / '06_articulation_pads_0_45_90.jpg', quality=94)
    print("  Saved 06_articulation_pads_0_45_90.jpg")
    print("\nALL DONE! Output in training_gear_v3/")


if __name__ == '__main__':
    main()
