"""Practice etudes v1 (user 2026-12-30): 'train creating items — study deformations,
curvature, folds; study fabrics, materials, letters, rivets, snap clasps, loops'.
Standalone form studies (no body fit):
  E1 cloth fold panel (waves + diagonal crease/valley + corner curl) + perimeter stitch
  E2 snap press-stud logic on a lifted flap corner (socket under flap / stud on base)
  E3 webbing strap over a half-round with mid twist + ladder buckle + edge stitching
  E4 leather belt on a bend: frame buckle, eyelets+holes, keepers, edge stitch
  E5 rivet row (washer+dome) + through-sandwich rivets with peened backs + box-X stitch
  E6 keeper-loop deformation: single layer vs doubled (folded-back tip) thickness
  E7 materials sampler: identical S-strap in cordura / leather / nylon / steel
Outputs: etudes/models/*.smd + etudes/plates/{A_cloth,B_curvature,C_hardware}.jpg
"""
import sys, math, shutil
sys.path.insert(0, 'scripts')
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import smd_geomlib as G
import build_training_gear_v3 as B
import smd_io_v26 as S

OUT = Path('etudes'); (OUT / 'models').mkdir(parents=True, exist_ok=True); (OUT / 'plates').mkdir(parents=True, exist_ok=True)
bod = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/office/body.smd')
REF = bod.smd
BONE = 'ValveBiped.Bip01_Pelvis'

# textures copied to /tmp so make_special_textures does not dirty the repo materials folder
TM = Path('/tmp/etude_materials'); TM.mkdir(exist_ok=True)
for png in Path('training_gear_v16/materials').glob('*.png'):
    dst = TM / png.name
    if not dst.exists(): shutil.copyfile(png, dst)
tex = B.load_tex_images(B.make_special_textures(TM))
for png in sorted(TM.glob('*.png')):
    if png.name.endswith('_normal.png'): continue
    tex[png.stem] = np.array(Image.open(png).convert('RGB').resize((256, 256), Image.Resampling.LANCZOS), dtype=np.float64)


def finish(name, parts):
    by = {}
    for mat, sub, P, U in parts:
        bb = by.setdefault(mat, G.MeshBuilder(f'{name}_{mat}', mat))
        # primitives emit UV in [0,1]; add_solid clips to [0.002,0.998] which collapses
        # micro-tris at UV-island borders (raw uv spans <0.002) -> remap inside clip band
        U2 = 0.004 + 0.992 * np.clip(np.asarray(U, float), 0.0, 1.0)
        bb.add_solid(P, U2, bone=BONE, sub_name=sub)
    smd = B.combine_with_ref(REF, list(by.values()))
    qa = G.run_strict_qa(smd, check_clearance=False)
    print(f"{name}: PASS={qa['passed']} tris={qa['tris']} nm={qa['non_manifold_edges']} bnd={qa['boundary_edges']} deg={qa['degenerate_tris']} uvdeg={qa.get('uv_degenerate_tris')}")
    S.write_smd(OUT / 'models' / f'{name}.smd', smd)
    return smd


def render(smd, az, el, size=(1100, 850)):
    arr = B.smd_dict_to_arrays(smd, tex, (92, 102, 118))
    return B.render_scene_ortho([arr], az, el, size, ss=2, bg=(24, 29, 38), pad_frac=0.9)


def _nrm(v):
    v = np.asarray(v, float); n = np.linalg.norm(v); return v / n if n > 1e-12 else v


def dashes_on_path(pts, normals, mats_parts, mat, sub, dash=0.34, gap=0.30, w=0.075, th=0.05, lift=0.012):
    """Stitch dashes (micro boxes) along a 3D polyline; appends (mat,sub,P,U) merged part."""
    pts = [np.asarray(p, float) for p in pts]; normals = [_nrm(n) for n in normals]
    seg = [float(np.linalg.norm(pts[i + 1] - pts[i])) for i in range(len(pts) - 1)]
    total = sum(seg)
    def at(s):
        acc = 0.0
        for i, ln in enumerate(seg):
            if acc + ln >= s:
                f = 0.0 if ln < 1e-9 else (s - acc) / ln
                return pts[i] * (1 - f) + pts[i + 1] * f, _nrm(normals[i] * (1 - f) + normals[i + 1] * f), i
            acc += ln
        return pts[-1], normals[-1], len(seg) - 1
    Ps, Us = [], []
    s0 = 0.0
    while s0 < total - 0.05:
        s1 = min(s0 + dash, total)
        if s1 - s0 >= 0.16:
            pm, nm, ii = at((s0 + s1) / 2)
            tan = _nrm(at(s1)[0] - at(s0)[0])
            bit = _nrm(np.cross(nm, tan))
            P, U = G.micro_box(pm + nm * lift, [s1 - s0, w, th], [tan, bit, nm])
            Ps.append(P); Us.append(U)
        s0 += dash + gap
    if Ps:
        mats_parts.append((mat, sub, np.concatenate(Ps, axis=0), np.concatenate(Us, axis=0)))


def grid_panel(nx, ny, x0, x1, y0, y1, zfun, thick, mat, sub):
    """Top/bottom grid solid with perimeter walls; UV planar inset from clip band."""
    xs = np.linspace(x0, x1, nx); ys = np.linspace(y0, y1, ny)
    top = np.zeros((ny, nx, 3)); bot = np.zeros((ny, nx, 3))
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            z = zfun(x, y); top[j, i] = (x, y, z); bot[j, i] = (x, y, z - thick)
    def uv(x, y):
        return [0.03 + 0.94 * (x - x0) / (x1 - x0), 0.03 + 0.94 * (y - y0) / (y1 - y0)]
    tris, uvs = [], []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b, c, d = top[j, i], top[j, i + 1], top[j + 1, i + 1], top[j + 1, i]
            tris.append([a, b, c]); tris.append([a, c, d])
            uvs.append([uv(xs[i], ys[j]), uv(xs[i + 1], ys[j]), uv(xs[i + 1], ys[j + 1])])
            uvs.append([uv(xs[i], ys[j]), uv(xs[i + 1], ys[j + 1]), uv(xs[i], ys[j + 1])])
            a, b, c, d = bot[j, i], bot[j, i + 1], bot[j + 1, i + 1], bot[j + 1, i]
            tris.append([a, c, b]); tris.append([a, d, c])
            uvs.append([uv(xs[i], ys[j]), uv(xs[i + 1], ys[j + 1]), uv(xs[i + 1], ys[j])])
            uvs.append([uv(xs[i], ys[j]), uv(xs[i], ys[j + 1]), uv(xs[i + 1], ys[j + 1])])
    loops = []
    loops.append([(top[0, i], bot[0, i]) for i in range(nx)])
    loops.append([(top[j, nx - 1], bot[j, nx - 1]) for j in range(1, ny)])
    loops.append([(top[ny - 1, i], bot[ny - 1, i]) for i in range(nx - 2, -1, -1)])
    loops.append([(top[j, 0], bot[j, 0]) for j in range(ny - 2, 0, -1)])
    ring = [p for lp in loops for p in lp]
    for k in range(len(ring)):
        (t0, b0) = ring[k]; (t1, b1) = ring[(k + 1) % len(ring)]
        tris.append([b0, t1, b1]); tris.append([b0, t0, t1])
        uvs.append([[0.05, 0.05], [0.06, 0.05], [0.05, 0.06]]); uvs.append([[0.05, 0.05], [0.06, 0.06], [0.06, 0.05]])
    return (mat, sub, np.array(tris), np.array(uvs))


def surf_normal(zfun, x, y, e=0.05):
    dzx = (zfun(x + e, y) - zfun(x - e, y)) / (2 * e)
    dzy = (zfun(x, y + e) - zfun(x, y - e)) / (2 * e)
    return _nrm(np.array([-dzx, -dzy, 1.0]))


def rect_path_points(zfun, x0, x1, y0, y1, inset, step=0.4, zoff=0.0):
    pts, nrms = [], []
    def add(x, y):
        pts.append((x, y, zfun(x, y) + zoff)); nrms.append(surf_normal(zfun, x, y))
    xa, xb, ya, yb = x0 + inset, x1 - inset, y0 + inset, y1 - inset
    n = max(2, int((xb - xa) / step))
    for i in range(n): add(xa + (xb - xa) * i / n, ya)
    n = max(2, int((yb - ya) / step))
    for i in range(n): add(xb, ya + (yb - ya) * i / n)
    n = max(2, int((xb - xa) / step))
    for i in range(n): add(xb - (xb - xa) * i / n, yb)
    n = max(2, int((yb - ya) / step))
    for i in range(n): add(xa, yb - (yb - ya) * i / n)
    pts.append(pts[0]); nrms.append(nrms[0])
    return pts, nrms


# ---------------- E1: cloth fold panel ----------------
def zfun1(x, y):
    z = 0.50 * math.sin(x * 0.50) * math.cos(y * 0.45)
    d = x + 0.6 * y
    z += 0.85 * math.exp(-(d / 1.0) ** 2) * (0.5 + 0.5 * math.cos(math.pi * x / 9.5))
    d2 = x + 0.6 * y - 4.5
    z -= 0.50 * math.exp(-(d2 / 0.8) ** 2) * (0.5 + 0.5 * math.cos(math.pi * x / 9.5))
    cx = min(max((x - 3.5) / 5.5, 0.0), 1.0); cy = min(max((y - 0.5) / 5.5, 0.0), 1.0)
    z += 2.3 * (cx ** 2) * (cy ** 1.5)
    z -= 0.55 * math.exp(-((y + 6.0) / 1.3) ** 2) * (0.5 + 0.5 * math.cos(x * 0.8))
    return z

parts1 = [grid_panel(27, 19, -9, 9, -6, 6, zfun1, 0.18, 'cordura_olive', 'fold_panel')]
pp, nn = rect_path_points(zfun1, -9, 9, -6, 6, 0.55, zoff=0.02)
dashes_on_path(pp, nn, parts1, 'stitch_cream', 'panel_stitch')
smd1 = finish('etude1_fold_panel', parts1)

# ---------------- E2: snap press-stud on lifted flap corner ----------------
def zfun2(x, y):
    cx = min(max((x - 0.5) / 4.0, 0.0), 1.0); cy = min(max((y - 0.0) / 3.5, 0.0), 1.0)
    return 2.7 * (cx ** 2) * (cy ** 2) + 0.15 * math.sin(x * 0.7) * math.cos(y * 0.6)

parts2 = [grid_panel(20, 15, -4.5, 4.5, -3.5, 3.5, zfun2, 0.18, 'cordura_tan', 'flap')]
parts2.append(grid_panel(20, 15, -4.5, 4.5, -3.5, 3.5, lambda x, y: -0.62, 0.18, 'cordura_tan', 'base_panel'))
sx, sy = 3.3, 2.3
n_s = surf_normal(zfun2, sx, sy)
z_top = zfun2(sx, sy)
# socket half on flap underside: flattened torus ring + inner dome disc, axis along flap normal (pointing down)
ring_c = np.array([sx, sy, z_top - 0.18]) - n_s * 0.02
P, U = G.torus_part(ring_c, -n_s, (1, 0, 0), 0.40, 0.13, n=22, m=10, axis_scale=0.55)
parts2.append(('gunmetal_steel', 'snap_socket_ring', P, U))
P, U = G.disc_part(ring_c + n_s * 0.10, -n_s, (1, 0, 0), 0.30, 0.10, n=18, r_end_frac=0.55)
parts2.append(('gunmetal_steel', 'snap_socket_dome', P, U))
# stud half on base panel top (z=-0.62+0.18=-0.44 surface): post + domed cap, aligned under socket
post_c = np.array([sx, sy, -0.44 + 0.16])
P, U = G.disc_part(post_c, (0, 0, 1), (1, 0, 0), 0.15, 0.34, n=14, r_end_frac=0.9)
parts2.append(('gunmetal_steel', 'snap_stud_post', P, U))
P, U = G.superellipsoid_solid(np.array([sx, sy, -0.44 + 0.34]), (0.36, 0.36, 0.20), e_xy=0.6, e_z=0.6, nu=20, nv=10)
parts2.append(('gunmetal_steel', 'snap_stud_cap', P, U))
smd2 = finish('etude2_snap_flap', parts2)

# ---------------- E3: webbing strap over half-round with twist ----------------
def strap_path_E3():
    pts = []
    for x in np.linspace(-11, -4, 9)[:-1]: pts.append((x, 0.0, 0.0))
    for k in range(15):
        phi = math.pi * (1 - k / 14)
        pts.append((4 * math.cos(phi), 0.0, 4 * math.sin(phi)))
    for x in np.linspace(4, 11, 9)[1:]: pts.append((x, 0.0, 0.0))
    C = np.array(pts)
    T = np.gradient(C, axis=0); T = np.array([_nrm(t) for t in T])
    W0 = np.array([0.0, 1.0, 0.0])
    frames = []
    svals = np.linspace(0, 1, len(C))
    for i in range(len(C)):
        w = _nrm(W0 - T[i] * np.dot(W0, T[i]))
        n = _nrm(np.cross(w, T[i]))
        psi = math.radians(32) * math.sin(math.pi * min(max((svals[i] - 0.30) / 0.40, 0.0), 1.0))
        w2 = _nrm(w * math.cos(psi) + n * math.sin(psi))
        n2 = _nrm(-w * math.sin(psi) + n * math.cos(psi))
        frames.append((w2, n2))
    return C, T, frames

C3, T3, F3 = strap_path_E3()
P, U = G.swept_closed_strap(C3, [f[0] for f in F3], [f[1] for f in F3], 3.8, 0.28, n_sec=10)
parts3 = [('cordura_olive', 'strap', P, U)]
for sgn in (-1, 1):
    sp = [C3[i] + F3[i][0] * sgn * 1.52 + F3[i][1] * 0.16 for i in range(len(C3))]
    dashes_on_path(sp, [F3[i][1] for i in range(len(C3))], parts3, 'stitch_cream', f'strap_stitch_{sgn}')
# ladder buckle on flat left run (i=3): frame around strap
i_b = 3
Rb = np.column_stack([F3[i_b][0], F3[i_b][1], T3[i_b]])  # local X=width, Y=normal, Z=tangent
for sn, Pb, Ub in G.military_frame_buckle(C3[i_b], width_cm=4.5, height_cm=5.2, thick_cm=0.66, rot_R=Rb):
    parts3.append(('gunmetal_steel', sn, Pb, Ub))
smd3 = finish('etude3_twist_strap', parts3)

# ---------------- E4: leather belt on a bend ----------------
R4 = 13.0
ths4 = np.radians(np.linspace(-55, 55, 29))
C4 = np.array([[R4 * math.sin(t), 0.0, R4 * (1 - math.cos(t))] for t in ths4])
W4 = [np.array([0.0, 1.0, 0.0])] * len(C4)
N4 = [np.array([-math.sin(t), 0.0, math.cos(t)]) for t in ths4]
T4 = [np.array([math.cos(t), 0.0, math.sin(t)]) for t in ths4]
P, U = G.swept_closed_strap(C4, W4, N4, 4.8, 0.42, n_sec=10)
parts4 = [('belt_leather', 'belt', P, U)]
def idx_at_deg(d): return int(round((d + 55) / 110 * (len(C4) - 1)))
for sgn in (-1, 1):
    sp = [C4[i] + W4[i] * sgn * 2.02 + N4[i] * 0.24 for i in range(len(C4))]
    dashes_on_path(sp, [N4[i] for i in range(len(C4))], parts4, 'stitch_cream', f'belt_stitch_{sgn}')
# eyelets + holes near tongue end
for d in (37, 43, 49):
    i = idx_at_deg(d)
    cen = C4[i] + N4[i] * 0.21
    P, U = G.torus_part(cen, N4[i], (0, 1, 0), 0.30, 0.085, n=20, m=8, axis_scale=0.6)
    parts4.append(('gunmetal_steel', f'eyelet_{d}', P, U))
    P, U = G.disc_part(cen - N4[i] * 0.05, N4[i], (0, 1, 0), 0.235, 0.08, n=16, r_end_frac=0.85)
    parts4.append(('thread_grey', f'hole_{d}', P, U))
# buckle beyond free end
i0 = idx_at_deg(-55)
Rb = np.column_stack([W4[i0], N4[i0], T4[i0]])
bcen = C4[i0] - T4[i0] * 2.4
for sn, Pb, Ub in G.military_frame_buckle(bcen, width_cm=5.5, height_cm=6.6, thick_cm=0.7, rot_R=Rb):
    parts4.append(('gunmetal_steel', sn, Pb, Ub))
# keepers near buckle end
def keeper(i, mat='belt_leather'):
    out = []
    C, W, N, T = C4[i], W4[i], N4[i], T4[i]
    axes = [T, W, N]
    for sgn in (-1, 1):
        P, U = G.placed_box(C + N * sgn * (0.21 + 0.12), [0.95, 5.36, 0.24], axes, bevel=0.06, n_corner=2)
        out.append((mat, f'keeper_{i}_{sgn}', P, U))
        P, U = G.placed_box(C + W * sgn * (2.52 + 0.12), [0.95, 0.24, 0.90], axes, bevel=0.06, n_corner=2)
        out.append((mat, f'keeper_{i}_side{sgn}', P, U))
    return out
parts4 += keeper(idx_at_deg(-40)) + keeper(idx_at_deg(-33))
smd4 = finish('etude4_belt_bend', parts4)

# ---------------- E5: rivets + sandwich + box-X ----------------
parts5 = []
P, U = G.beveled_box([0, 0, 0.18], [19.0, 3.8, 0.36], bevel=0.08, n_corner=2)
parts5.append(('cordura_tan', 'base_strap', P, U))
def rivet(x, zbase, sub):
    out = []
    P, U = G.disc_part([x, 0, zbase + 0.04], (0, 0, 1), (1, 0, 0), 0.55, 0.08, n=20, r_end_frac=0.92)
    out.append(('gunmetal_steel', sub + '_washer', P, U))
    P, U = G.superellipsoid_solid([x, 0, zbase + 0.10], (0.44, 0.44, 0.24), e_xy=0.6, e_z=0.6, nu=20, nv=10)
    out.append(('gunmetal_steel', sub + '_dome', P, U))
    return out
for k, x in enumerate((-4.5, -2.3, -0.1, 2.1, 4.3)):
    parts5 += rivet(x, 0.36, f'rivet{k}')
P, U = G.beveled_box([7.35, 0, 0.36 + 0.035 + 0.18], [4.3, 3.8, 0.36], bevel=0.08, n_corner=2)
parts5.append(('cordura_olive', 'top_layer', P, U))
for k, x in enumerate((6.2, 8.4)):
    parts5 += rivet(x, 0.755, f'rpay{k}')
    P, U = G.disc_part([x, 0, -0.03], (0, 0, 1), (1, 0, 0), 0.40, 0.08, n=18, r_end_frac=0.8)
    parts5.append(('gunmetal_steel', f'rpay{k}_peen', P, U))
# box-X at left end: rectangle y=+-1.45, x -9..-6.2 + diagonals
def flat_path(pts2):
    return [(x, y, 0.38) for x, y in pts2], [(0, 0, 1)] * len(pts2)
rect = [(-9.0, -1.45), (-6.2, -1.45), (-6.2, 1.45), (-9.0, 1.45), (-9.0, -1.45)]
pp, nn = flat_path(rect); dashes_on_path(pp, nn, parts5, 'stitch_cream', 'boxx_rect')
for (a, b, nm_) in (((-9.0, -1.45), (-6.2, 1.45), 'boxx_diag1'), ((-9.0, 1.45), (-6.2, -1.45), 'boxx_diag2')):
    pp, nn = flat_path([a, b]); dashes_on_path(pp, nn, parts5, 'stitch_cream', nm_)
smd5 = finish('etude5_rivets_boxx', parts5)

# ---------------- E6: keeper loop deformation (single vs doubled) ----------------
parts6 = []
P, U = G.beveled_box([-0.5, 0, 0.21], [15.0, 4.8, 0.42], bevel=0.08, n_corner=2)
parts6.append(('belt_leather', 'belt_main', P, U))
P, U = G.beveled_box([3.763, 0, -0.24], [6.5, 4.8, 0.42], bevel=0.08, n_corner=2)
parts6.append(('belt_leather', 'belt_tip_folded', P, U))
def keeper6(x, inner_t, zc, sub):
    out = []
    Wd, Td = 4.8 + 0.22, inner_t + 0.22
    for sgn in (-1, 1):
        P, U = G.placed_box([x, 0, zc + sgn * (Td / 2 + 0.11)], [0.95, Wd + 0.32, 0.22], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], bevel=0.06, n_corner=2)
        out.append(('belt_leather', f'{sub}_tb{sgn}', P, U))
        P, U = G.placed_box([x, sgn * (Wd / 2 + 0.11), zc], [0.95, 0.22, Td + 0.44], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], bevel=0.06, n_corner=2)
        out.append(('belt_leather', f'{sub}_side{sgn}', P, U))
    return out
parts6 += keeper6(-4.5, 0.66, 0.21, 'keeper_single')   # stack 0.42 thick, centre z=0.21
parts6 += keeper6(4.5, 1.11, -0.015, 'keeper_double')  # doubled stack 0.87, centre z~-0.015
smd6 = finish('etude6_keeper_deform', parts6)

# ---------------- E7: materials sampler ----------------
parts7 = []
xs7 = np.linspace(-11, 11, 31)
C7 = np.array([[x, 0.0, 1.2 * math.sin(x * 0.28)] for x in xs7])
T7 = np.array([_nrm(t) for t in np.gradient(C7, axis=0)])
W7 = [_nrm(np.array([0.0, 1.0, 0.0]) - t * t[1]) for t in T7]
N7 = [_nrm(np.cross(W7[i], T7[i])) for i in range(len(C7))]
for k, mat in enumerate(('cordura_olive', 'belt_leather', 'armband_nylon_crimson', 'gunmetal_steel')):
    off = np.array([0.0, (k - 1.5) * 7.5, 0.0])
    P, U = G.swept_closed_strap(C7 + off, W7, N7, 5.5, 0.35, n_sec=10)
    parts7.append((mat, f'sampler_{k}', P, U))
smd7 = finish('etude7_materials', parts7)

# ---------------- renders + plates ----------------
imgs = {}
def R(name, smd, az, el):
    im = render(smd, az, el); im.save(OUT / 'plates' / f'{name}.png'); imgs[name] = im; print('rendered', name)
R('E1_iso', smd1, -35, 30); R('E1_front', smd1, -90, 12)
R('E2_iso', smd2, -35, 28); R('E2_under', smd2, 32, -10)
R('E3_iso', smd3, -35, 25); R('E3_front', smd3, -90, 15)
R('E4_iso', smd4, -35, 28); R('E4_front', smd4, -90, 18)
R('E5_iso', smd5, -35, 35)
R('E6_iso', smd6, -35, 30)
R('E7_iso', smd7, -35, 30)

try:
    FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
except Exception:
    FT = FS = ImageFont.load_default()

def plate(fname, title, subtitle, cells, W=1800, H=1200):
    """cells: list of (img_key, x, y, w, h, caption)"""
    cv = Image.new('RGB', (W, H), (18, 22, 29))
    dr = ImageDraw.Draw(cv)
    dr.text((28, 18), title, fill=(232, 238, 245), font=FT)
    dr.text((28, 58), subtitle, fill=(150, 165, 185), font=FS)
    for key, x, y, w, h, cap in cells:
        im = imgs[key].copy()
        im.thumbnail((w, h), Image.LANCZOS)
        cv.paste(im, (x + (w - im.width) // 2, y + (h - im.height) // 2))
        dr.text((x + 8, y + h - 30), cap, fill=(200, 212, 228), font=FS)
    cv.save(OUT / 'plates' / fname, quality=92)
    print('plate', fname)

plate('A_cloth_folds.jpg', 'ЭТЮДЫ A — ткань и сгибы', 'E1: панель с волнами, диагональной складкой/впадиной и загнутым углом + строчка по периметру\nE2: пресс-кнопка на поднятом углу клапана — штифт на основании, гнездо под клапаном',
      [('E1_iso', 20, 140, 1080, 690, 'E1 — сгибы ткани: волна, складка, впадина, отворот угла'),
       ('E1_front', 20, 850, 1080, 320, 'E1 — вид спереди: рельеф складок'),
       ('E2_iso', 1130, 140, 650, 500, 'E2 — клапан поднят, кнопка под углом'),
       ('E2_under', 1130, 660, 650, 510, 'E2 — снизу: штифт и головка гнезда')])
plate('B_curvature.jpg', 'ЭТЮДЫ B — кривизна и ремни', 'E3: тесьма через полукруг с перекрутом посередине + лестничная пряжка\nE4: кожаный ремень на изгибе: пряжка, люверсы, держатели, строчка',
      [('E3_iso', 20, 140, 1080, 690, 'E3 — перекруг тесьмы на дуге + пряжка'),
       ('E3_front', 20, 850, 1080, 320, 'E3 — спереди: перекруг виден по кромкам'),
       ('E4_iso', 1130, 140, 650, 1030, 'E4 — ремень на изгибе: рамка, люверсы, шлейки')])
plate('C_hardware.jpg', 'ЭТЮДЫ C — фурнитура и материалы', 'E5: заклёпки с шайбами, заклёпки сквозь два слоя, box-X закрепка · E6: шлейка на одном слое vs удвоенной толщине\nE7: один и тот же ремень в 4 материалах',
      [('E5_iso', 20, 140, 1080, 500, 'E5 — заклёпки, сэндвич-слои, box-X'),
       ('E6_iso', 20, 660, 1080, 510, 'E6 — деформация шлейки: 1 слой vs 2 слоя'),
       ('E7_iso', 1130, 140, 650, 1030, 'E7 — кордура / кожа / нейлон / сталь')])
print('ETUDES DONE')
