"""Visual & numerical study of the best real SMD models on GitHub in GroennerlandBackUpRepo.

Extracts and measures:
- All elite gear/armor/headwear/accessory SMDs in root + origin/main (USS_Elite_*) + decompiled/male04_dec + compile/v16 + user_holster.
- Computes exact physical dimensions (1 SU = 2.54 cm = 1 inch Source standard), surface area,
  triangle density (mm^2/tri), orientation/viewing angles (front vs back centroid, tilt degrees),
  bone binding, UV atlas style, signed volume, and renders multi-view comparison plates!
"""
from pathlib import Path
import sys, math, json, subprocess
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import smd_io_v26 as S
from study_all_smd_models import fk_world, safe_read_smd

ROOT = Path('.')
OUT = Path('smd_knowledge_v1')
GAL = OUT / 'github_gallery'
GAL.mkdir(parents=True, exist_ok=True)
SU_CM = 2.54  # Verified Source Engine Hammer Unit = 1 inch = 2.54 cm


def load_tris(path_or_dict):
    if isinstance(path_or_dict, dict):
        d = path_or_dict
    else:
        d = safe_read_smd(path_or_dict)
    mats, pos, nrm, uvs, tmat = [], [], [], [], []
    for m, vs in d['triangles']:
        if m not in mats:
            mats.append(m)
        tmat.append(mats.index(m))
        p_tri, n_tri, uv_tri = [], [], []
        for v in vs:
            p_tri.append([float(v[1]), float(v[2]), float(v[3])])
            if len(v) >= 9:
                n_tri.append([float(v[4]), float(v[5]), float(v[6])])
                uv_tri.append([float(v[7]), float(v[8])])
            else:
                n_tri.append([0.0, 0.0, 1.0])
                uv_tri.append([0.0, 0.0])
        pos.append(p_tri); nrm.append(n_tri); uvs.append(uv_tri)
    return {
        'd': d,
        'mats': mats,
        'tmat': np.array(tmat, dtype=np.int32),
        'pos': np.array(pos, dtype=np.float64),
        'nrm': np.array(nrm, dtype=np.float64),
        'uvs': np.array(uvs, dtype=np.float64),
    }


def analyze_orientation_and_detail(mesh):
    P = mesh['pos']  # (T,3,3) in SU
    N = mesh['nrm']
    U = mesh['uvs']
    V = P.reshape(-1, 3)
    mn, mx = V.min(0), V.max(0)
    ext_su = mx - mn
    ctr_su = 0.5 * (mn + mx)

    # Tri geometry
    e1 = P[:, 1] - P[:, 0]
    e2 = P[:, 2] - P[:, 0]
    cr = np.cross(e1, e2)
    a2 = np.linalg.norm(cr, axis=1)
    area_su2 = 0.5 * a2.sum()
    area_cm2 = area_su2 * (SU_CM ** 2)
    vol_su3 = np.sum(np.einsum('ij,ij->i', P[:, 0], np.cross(P[:, 1], P[:, 2]))) / 6.0
    vol_cm3 = vol_su3 * (SU_CM ** 3)

    # Orientation / "viewing angle / facing direction":
    # Where does the most projected surface area face? (Normal area-weighted histogram in XY plane)
    fn = cr / np.maximum(a2[:, None], 1e-12)
    w = 0.5 * a2  # area weights
    # In Source SMD, forward is -Y, left is +X, up is +Z.
    # Compute normal vector projections onto -Y (front), +Y (back), +X (left), -X (right), +Z (up)
    front_area = float(w[fn[:, 1] < -0.5].sum())
    back_area  = float(w[fn[:, 1] >  0.5].sum())
    left_area  = float(w[fn[:, 0] >  0.5].sum())
    right_area = float(w[fn[:, 0] < -0.5].sum())
    up_area    = float(w[fn[:, 2] >  0.5].sum())
    down_area  = float(w[fn[:, 2] < -0.5].sum())

    # Weighted mean facing direction in XY (if asymmetric front/back)
    # Also measure principal axes via PCA on unique vertices to find exact tilt angles!
    uniq = np.unique(np.round(V, 4), axis=0)
    centered = uniq - uniq.mean(0)
    cov = (centered.T @ centered) / max(len(uniq), 1)
    eigvals, eigvecs = np.linalg.eigh(cov)
    # Principal axis (longest dimension)
    p1 = eigvecs[:, 2]
    p2 = eigvecs[:, 1]
    p3 = eigvecs[:, 0]
    # Angle of longest principal axis relative to +Z, +X, +Y (in degrees)
    tilt_from_z_deg = round(math.degrees(math.acos(min(1.0, abs(p1[2])))), 1)
    yaw_xy_deg = round(math.degrees(math.atan2(p1[1], p1[0])), 1)

    # Vertex-count & density
    n_tris = len(P)
    n_uniq = len(uniq)
    tri_density_mm2 = round((area_cm2 * 100.0) / max(n_tris, 1), 2)  # mm^2 per tri
    tri_per_cm2 = round(n_tris / max(area_cm2, 1e-3), 3)
    verts_per_tri = round(n_uniq / max(n_tris, 1), 3)

    # UV analysis
    u_flat = U.reshape(-1, 2)
    uv_mn, uv_mx = u_flat.min(0), u_flat.max(0)
    uv_in_01 = bool(uv_mn.min() >= -1e-3 and uv_mx.max() <= 1.001)
    # Check if UV is packed 16x16 swatch (collapsed/tiny triangles in UV) vs real unwrapped atlas
    uv_e1 = U[:, 1] - U[:, 0]
    uv_e2 = U[:, 2] - U[:, 0]
    uv_area = 0.5 * np.abs(uv_e1[:, 0] * uv_e2[:, 1] - uv_e1[:, 1] * uv_e2[:, 0])
    uv_zero_frac = float((uv_area < 1e-9).mean())
    uv_mode = 'palette_16x16' if (uv_zero_frac > 0.7 and uv_in_01) else ('atlas_0_1' if uv_in_01 else 'atlas_tiled')

    # Bone binding
    nodes = mesh['d']['nodes']
    bw = {}
    for _, vs in mesh['d']['triangles']:
        for v in vs:
            for bid, wt in S.weights(v):
                bn = nodes[bid][0]
                bw[bn] = bw.get(bn, 0.0) + wt
    tot_bw = sum(bw.values()) or 1.0
    top_bones = sorted([(b, round(v / tot_bw, 3)) for b, v in bw.items()], key=lambda x: -x[1])[:4]

    # Facing balance (forward -Y vs back +Y area ratio)
    facing_xy_deg = round(math.degrees(math.atan2((front_area - back_area), (left_area - right_area))), 1)
    dominant_face = max([
        ('FRONT(-Y)', front_area), ('BACK(+Y)', back_area),
        ('LEFT(+X)', left_area), ('RIGHT(-X)', right_area),
        ('UP(+Z)', up_area), ('DOWN(-Z)', down_area),
    ], key=lambda x: x[1])[0]

    return {
        'tris': n_tris,
        'uniq_verts': n_uniq,
        'verts_per_tri': verts_per_tri,
        'mats': mesh['mats'],
        'bbox_su_min': [round(float(x), 3) for x in mn],
        'bbox_su_max': [round(float(x), 3) for x in mx],
        'bbox_su_ext': [round(float(x), 3) for x in ext_su],
        'ctr_su': [round(float(x), 3) for x in ctr_su],
        'bbox_cm_ext': [round(float(x * SU_CM), 2) for x in ext_su],
        'ctr_cm': [round(float(x * SU_CM), 2) for x in ctr_su],
        'area_cm2': round(area_cm2, 2),
        'vol_cm3': round(vol_cm3, 2),
        'normals_outward': bool(vol_cm3 > 0),
        'tri_density_mm2': tri_density_mm2,
        'tris_per_cm2': tri_per_cm2,
        'dominant_face': dominant_face,
        'area_sides_frac': {
            'front_-Y': round(front_area / max(area_su2, 1e-9), 3),
            'back_+Y': round(back_area / max(area_su2, 1e-9), 3),
            'left_+X': round(left_area / max(area_su2, 1e-9), 3),
            'right_-X': round(right_area / max(area_su2, 1e-9), 3),
            'up_+Z': round(up_area / max(area_su2, 1e-9), 3),
        },
        'pca_tilt_from_Z_deg': tilt_from_z_deg,
        'pca_yaw_XY_deg': yaw_xy_deg,
        'uv_mode': uv_mode,
        'uv_zero_area_frac': round(uv_zero_frac, 3),
        'top_bones': top_bones,
    }


@njit(cache=False)
def _raster(sx, sy, depth, shade, img, zb):
    h, w = zb.shape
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
                    for k in range(3):
                        img[y, x, k] = a * shade[t, 0, k] + b * shade[t, 1, k] + c * shade[t, 2, k]


def render_ortho(P, N, C, az_deg, el_deg, size, ss=2, bg=(234, 236, 240)):
    a, e = math.radians(az_deg), math.radians(el_deg)
    fwd = np.array([-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e)])
    right = np.cross(fwd, [0.0, 0.0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)

    W, H = size[0] * ss, size[1] * ss
    u, v, d = P @ right, P @ up, P @ fwd
    cu, cv = 0.5 * (u.min() + u.max()), 0.5 * (v.min() + v.max())
    span_u, span_v = max(np.ptp(u), 1e-4), max(np.ptp(v), 1e-4)
    scale = 0.86 * min(W / span_u, H / span_v)

    nl = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    # Double-sided lighting with crisp studio rim + key + fill + subtle specular
    flip = (nl @ fwd) > 0
    nl = np.where(flip[..., None], -nl, nl)
    key = -fwd * 0.65 + up * 0.58 - right * 0.48
    key /= np.linalg.norm(key)
    fill = -fwd * 0.45 + right * 0.85 + up * 0.15
    fill /= np.linalg.norm(fill)
    hvec = key - fwd
    hvec /= np.linalg.norm(hvec)

    ndk = np.clip(nl @ key, 0.0, 1.0)
    ndf = np.clip(nl @ fill, 0.0, 1.0)
    spec = np.clip(nl @ hvec, 0.0, 1.0) ** 20 * 0.22
    lum = 0.30 + 0.66 * ndk + 0.26 * ndf + spec

    # Add subtle depth/AO-like shading & wireframe hint on creases
    shade = np.clip(C[:, None, :] * lum[..., None], 0.0, 255.0)
    img = np.empty((H, W, 3), dtype=np.float64)
    img[:] = bg
    zb = np.full((H, W), np.inf)
    _raster((u - cu) * scale + W * 0.5, H * 0.5 - (v - cv) * scale, d, shade, img, zb)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize(size, Image.Resampling.LANCZOS)


def build_asset_plate(items, out_path, title):
    """Render each asset in 3 views: Front(0°), 3/4(38°), Side(90°) -> rows of 3."""
    cell_w, cell_h = 260, 220
    header_h = 44
    cap_h = 24
    n = len(items)
    im = Image.new('RGB', (cell_w * 3 + 20, header_h + n * (cell_h + cap_h) + 16), (245, 246, 249))
    dr = ImageDraw.Draw(im)
    try:
        f_big = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
        f_sm = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
    except Exception:
        f_big = f_sm = ImageFont.load_default()
    dr.text((12, 12), title, fill=(25, 32, 42), font=f_big)
    dr.text((14, header_h - 8), "FRONT (0°, смотрит на -Y)", fill=(70, 80, 95), font=f_sm)
    dr.text((cell_w + 14, header_h - 8), "3/4 (+38°, +16° сверху)", fill=(70, 80, 95), font=f_sm)
    dr.text((cell_w * 2 + 14, header_h - 8), "SIDE (+90°, левый профиль)", fill=(70, 80, 95), font=f_sm)

    for idx, (label, mesh, color_rgb) in enumerate(items):
        y0 = header_h + 16 + idx * (cell_h + cap_h)
        P, N = mesh['pos'], mesh['nrm']
        C = np.tile(np.array(color_rgb, dtype=np.float64), (len(P), 1))
        for vi, (az, el) in enumerate([(0, 4), (38, 16), (90, 4)]):
            tile = render_ortho(P, N, C, az, el, (cell_w - 8, cell_h - 6))
            im.paste(tile, (8 + vi * cell_w, y0))
        dr.text((10, y0 + cell_h), label, fill=(25, 30, 38), font=f_sm)
    im.save(out_path, quality=93)


def main():
    # Extract USS_Elite_* from origin/main into /tmp/github_extra/
    extra_dir = Path('/tmp/github_extra')
    extra_dir.mkdir(exist_ok=True)
    extra_names = [
        'USS_Elite_Body.smd',
        'USS_Elite_Body_Carrier.smd',
        'USS_Elite_Body_Magazines.smd',
        'USS_Elite_Body_Phone.smd',
        'USS_Elite_Body_Pouches.smd',
        'USS_Elite_Body_Radio.smd',
    ]
    for nm in extra_names:
        p = extra_dir / nm
        if not p.exists():
            res = subprocess.run(['git', 'show', f'origin/main:{nm}'], capture_output=True)
            if res.returncode == 0:
                p.write_bytes(res.stdout)

    # Curated set of representative real SMD models across the whole repository!
    specs = [
        ('male_04_field_body', 'compile/v16/modelsrc/humans/male_04/army/field/body.smd', (126, 138, 114)),
        ('male_04_office_body', 'compile/v16/modelsrc/humans/male_04/army/office/body.smd', (88, 96, 108)),
        ('male_04_parade_body', 'compile/v16/modelsrc/humans/male_04/army/parade/body.smd', (76, 84, 98)),
        ('cyborg_parade_body', 'compile/v16/modelsrc/cyborgs/core/parade/body.smd', (110, 118, 128)),
        ('TORSO_6B5_01', 'TORSO_6B5_01.smd', (108, 118, 92)),
        ('EQ_BUTTPAD_01', 'EQ_BUTTPAD_01.smd', (98, 106, 84)),
        ('EQ_RADIO_01_6B5', 'EQ_RADIO_01_6B5.smd', (66, 78, 62)),
        ('EQ_GASBAG_01_6B5', 'EQ_GASBAG_01_6B5.smd', (102, 108, 88)),
        ('EQ_VOG25BAG_01_6B5', 'EQ_VOG25BAG_01_6B5.smd', (96, 104, 82)),
        ('Ammo_Pouch', 'Ammo_Pouch.smd', (112, 102, 82)),
        ('USS_Commander_Magazines', 'USS_Commander_Body_Magazines.smd', (84, 88, 94)),
        ('USS_Commander_Phone', 'USS_Commander_Body_Phone.smd', (64, 72, 78)),
        ('USS_Commander_Radio', 'USS_Commander_Body_Radio.smd', (74, 82, 88)),
        ('USS_Elite_Carrier', '/tmp/github_extra/USS_Elite_Body_Carrier.smd', (82, 92, 78)),
        ('USS_Elite_Pouches', '/tmp/github_extra/USS_Elite_Body_Pouches.smd', (90, 96, 84)),
        ('USS_Elite_Radio', '/tmp/github_extra/USS_Elite_Body_Radio.smd', (68, 76, 82)),
        ('USS_Elite_Magazines', '/tmp/github_extra/USS_Elite_Body_Magazines.smd', (78, 84, 90)),
        ('ITEM_WATCH_VOSTOK_01', 'ITEM_WATCH_VOSTOK_01.smd', (146, 136, 108)),
        ('HE_HEADSET_01_MA', 'HE_HEADSET_01_MA.smd', (64, 68, 74)),
        ('cap_black_male04', 'decompiled/male04_dec/cap_black_male04.smd', (56, 64, 76)),
        ('officer_gear', 'decompiled/male04_dec/officer_gear.smd', (68, 54, 42)),
        ('officer_pistol', 'decompiled/male04_dec/officer_pistol.smd', (52, 54, 60)),
        ('user_holster', 'source_assets/user_holster/holster.smd', (56, 46, 40)),
        ('MP_Armband', 'decompiled/male04_dec/MP_Armband.smd', (156, 72, 68)),
        ('LEGS_M88PANTS_02', 'LEGS_M88PANTS_02.smd', (86, 94, 82)),
        ('Military_Gasmask_BMS', 'Military_access_Gasmask_BMS.smd', (72, 82, 68)),
        ('gestapo_armor', 'decompiled/male04_dec/gestapo_armor.smd', (62, 66, 74)),
        ('male04_hands_glove', 'decompiled/male04_dec/hands_glove.smd', (48, 46, 46)),
        ('groenner_shirt_db', 'groenner_source/Groenner/groenner_dec/shirt_db_white.smd', (212, 214, 216)),
        ('groenner_cap', 'groenner_source/Groenner/groenner_dec/03_AGroennerS_cap.smd', (74, 86, 74)),
    ]

    results = {}
    loaded = []
    for name, rel, col in specs:
        p = Path(rel)
        if not p.exists():
            print(f"SKIP missing: {rel}")
            continue
        m = load_tris(p)
        st = analyze_orientation_and_detail(m)
        st['source_path'] = rel
        results[name] = st
        loaded.append((name, m, col))
        print(f"  {name:25s} tris={st['tris']:5d} v/t={st['verts_per_tri']:.2f} ext_cm=({st['bbox_cm_ext'][0]:5.1f},{st['bbox_cm_ext'][1]:5.1f},{st['bbox_cm_ext'][2]:5.1f}) "
              f"ctr_cm=({st['ctr_cm'][0]:5.1f},{st['ctr_cm'][1]:5.1f},{st['ctr_cm'][2]:5.1f}) "
              f"dens={st['tri_density_mm2']:5.1f}mm2/t vol={st['vol_cm3']:8.1f}({ '+' if st['normals_outward'] else '-' }) "
              f"face={st['dominant_face']:9s} tiltZ={st['pca_tilt_from_Z_deg']:4.1f}° uv={st['uv_mode']}")

    # Save 3 crisp visual study plates
    build_asset_plate(loaded[4:14], GAL / 'plate1_tactical_gear_6b5_uss.jpg', 'GitHub SMD Study Plate 1: 6B5 & USS Tactical Gear (Source Scale 1 SU = 2.54 cm)')
    build_asset_plate(loaded[14:24], GAL / 'plate2_elite_watch_headgear_holster.jpg', 'GitHub SMD Study Plate 2: Elite Gear, Watch, Headgear, Holsters (Front / 3-4 / Side)')
    build_asset_plate([loaded[0], loaded[1], loaded[2], loaded[3], loaded[24], loaded[25], loaded[26], loaded[27], loaded[28], loaded[29]],
                      GAL / 'plate3_bodies_uniforms_gasmask.jpg', 'GitHub SMD Study Plate 3: Bodies (male_04, Cyborg, Groenner) & Uniform Elements')

    (OUT / 'elite_smd_measurements.json').write_text(json.dumps(results, indent=2, ensure_ascii=False))
    print("\nSaved smd_knowledge_v1/elite_smd_measurements.json and 3 gallery plates.")


if __name__ == '__main__':
    main()
