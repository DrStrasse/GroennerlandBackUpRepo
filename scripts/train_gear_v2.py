#!/usr/bin/env python3
"""Game-ready training gear v2 (belt, knee_pad, elbow_pad, holster) fitted on real male_04 body.smd.

Generates self-contained Source/GMod-ready assets in training_v2/ WITHOUT modifying compile/v16/
or source_assets/user_holster/holster.smd.

Key guarantees verified on every LOD (LOD0, LOD1, LOD2) of every part:
- Fitted externally on real compile/v16/modelsrc/humans/male_04/army/field/body.smd via 3D ray-casting:
    r(theta) = profile(theta) + gap, gap in 3..10 mm, clearance_min >= 0 against real body.smd.
- Every strap / belt / loop is strictly CLOSED (closed ring or swept closed rounded profile / arc with closed end-caps).
- non_manifold_edges == 0, degenerate_tris == 0, volume_cm3 > 0 (normals outward).
- Real 58-bone ValveBiped.* skeleton & bind pose from male_04/body.smd, normalized bone weights (sum=1).
- Clean per-subpart UVs in [0, 1] (cylindrical on belts/straps, clean planar/dome on cups/hardware)
  with procedural 512x512 PNG (alpha=255) + VTF 7.2 (full 10-level mip chain) + VMT.
- Strict standalone QC templates (USER_QC_RULES.md compliant).
"""
import argparse
import collections
import hashlib
import json
import math
import os
import shutil
import struct
import sys
import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_split_parts as R
import smdkit_v16 as S

CM = 1.905  # 1 Source unit = 1.905 cm
TAU = 2.0 * math.pi


# ==============================================================================
# 1. SMD Reading / Writing & Exact Body Geometry
# ==============================================================================
def read_body_smd(path):
    """Read male_04/body.smd preserving exact nodes, bind pose, triangles, weights, UVs."""
    d = S.read_smd(path)
    mats = S.matrices(d)
    name2id = {n: i for i, (n, _) in d["nodes"].items()}
    tris_pos, tris_nrm, tris_bone = [], [], []
    for _, vs in d["triangles"]:
        ps = np.array([[float(x) for x in v[1:4]] for v in vs], float) * CM
        ns = np.array([[float(x) for x in v[4:7]] for v in vs], float)
        bw = collections.defaultdict(float)
        for v in vs:
            for bid, w in S.weights(v):
                bw[d["nodes"][bid][0]] += w / 3.0
        tris_pos.append(ps)
        tris_nrm.append(ns)
        tris_bone.append(dict(bw))
    return {
        "smd": d,
        "mats": mats,
        "name2id": name2id,
        "tris_cm": np.array(tris_pos, float),
        "tris_nrm": np.array(tris_nrm, float),
        "tris_bone": tris_bone,
    }


def joint_pos_cm(body, short_name):
    full = short_name if short_name.startswith("ValveBiped.") else f"ValveBiped.Bip01_{short_name}"
    return (body["mats"][body["name2id"][full]] @ np.array([0.0, 0.0, 0.0, 1.0]))[:3] * CM


def write_smd_real(path, verts_cm, faces, face_mats, nodes_dict, frame0, vnorms, uvs, vweights):
    """Write SMD in Source units (cm / 1.905) with exact nodes, bind pose, smooth normals, UVs, weights."""
    id_by_name = {n: i for i, (n, _) in nodes_dict.items()}
    lines = ["version 1", "nodes"]
    for i in sorted(nodes_dict):
        n, p = nodes_dict[i]
        lines.append(f'{i} "{n}" {p}')
    lines.append("end")
    lines.append("skeleton")
    lines.append("time 0")
    for i in sorted(nodes_dict):
        v = frame0[i]
        lines.append(f"{i} " + " ".join(f"{x:.9f}" for x in v))
    lines.append("end")
    lines.append("triangles")
    for f, mat in zip(faces, face_mats):
        lines.append(mat)
        for k in f:
            p = verts_cm[k] / CM
            n = vnorms[k]
            nl = np.linalg.norm(n)
            n = n / nl if nl > 1e-12 else np.array([0.0, 0.0, 1.0])
            uv = uvs[k]
            ww = vweights[k]
            ws = sorted(
                ((b, float(w)) for b, w in ww.items() if b in id_by_name and w > 1e-6),
                key=lambda t: -t[1],
            )[:3]
            if not ws:
                ws = [("ValveBiped.Bip01_Pelvis", 1.0)]
            tot = sum(w for _, w in ws)
            ws = [(b, w / tot) for b, w in ws]
            b0 = id_by_name[ws[0][0]]
            wstr = " ".join(f"{id_by_name[b]} {w:.6f}" for b, w in ws)
            lines.append(
                f"{b0} {p[0]:.6f} {p[1]:.6f} {p[2]:.6f} "
                f"{n[0]:.6f} {n[1]:.6f} {n[2]:.6f} "
                f"{uv[0]:.6f} {uv[1]:.6f} {len(ws)} {wstr}"
            )
    lines.append("end")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


# ==============================================================================
# 2. Exact 3D Ray-Casting & Signed Distance Clearance to Real Body.smd
# ==============================================================================
def filter_body_tris(body, pred_bone, pred_bbox=None):
    idx = []
    for ti, (pts, bw) in enumerate(zip(body["tris_cm"], body["tris_bone"])):
        c = pts.mean(0)
        if pred_bbox is not None and not pred_bbox(c):
            continue
        if pred_bone(bw, c):
            idx.append(ti)
    return body["tris_cm"][idx]


def raycast_plane(tris, origin, e1, e2, nb=96, max_r=22.0):
    """Exact 2D Möller-Trumbore raycast in plane (origin, e1, e2) against 3D triangles."""
    if len(tris) == 0:
        return np.full(nb, np.nan)
    V0, V1, V2 = tris[:, 0, :], tris[:, 1, :], tris[:, 2, :]
    E1, E2 = V1 - V0, V2 - V0
    dists = np.full(nb, np.nan)
    for k in range(nb):
        th = TAU * k / nb
        d = math.cos(th) * e1 + math.sin(th) * e2
        h = np.cross(d, E2)
        a = np.einsum("ij,ij->i", E1, h)
        mask = np.abs(a) > 1e-8
        f = np.zeros_like(a)
        f[mask] = 1.0 / a[mask]
        s = origin - V0
        u = f * np.einsum("ij,ij->i", s, h)
        mask &= (u >= -1e-6) & (u <= 1.0 + 1e-6)
        q = np.cross(s, E1)
        v = f * np.einsum("ij,ij->i", d[None, :], q)
        mask &= (v >= -1e-6) & (u + v <= 1.0 + 1e-6)
        t = f * np.einsum("ij,ij->i", E2, q)
        mask &= (t > 0.0) & (t < max_r)
        if mask.any():
            dists[k] = float(t[mask].max())
    return dists


def smooth_and_fill_profile(raw, min_floor=None, passes=2, pad=3):
    nb = len(raw)
    idx = np.arange(nb)
    have = ~np.isnan(raw)
    assert have.sum() >= nb * 0.8, f"Insufficient ray hits: {have.sum()}/{nb}"
    filled = np.interp(idx, idx[have], raw[have], period=nb)
    if min_floor is not None:
        filled = np.maximum(filled, min_floor)
    sm = filled.copy()
    for _ in range(passes):
        sm = np.convolve(np.r_[sm[-pad:], sm, sm[:pad]], np.ones(2 * pad + 1) / (2 * pad + 1), "same")[pad:-pad]
    return np.maximum(sm, filled - 0.04)


def slice_centroid(tris, p0, axis):
    n = axis / np.linalg.norm(axis)
    pts = []
    for tri in tris:
        sd = (tri - p0) @ n
        if sd.min() > 0 or sd.max() < 0:
            continue
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if sd[a] == sd[b]:
                continue
            if (sd[a] <= 0 <= sd[b]) or (sd[b] <= 0 <= sd[a]):
                t = sd[a] / (sd[a] - sd[b])
                pts.append(tri[a] + t * (tri[b] - tri[a]))
    pts = np.array(pts, float)
    assert len(pts) >= 3, "Could not slice limb plane"
    m = pts.mean(0)
    return p0 + (m - p0) - n * ((m - p0) @ n)


def _sample_triangles_dense(tris_cm, n_sub=3):
    pts_list, nrm_list = [], []
    n = n_sub + 1
    weights = [(i / n, j / n) for i in range(n + 1) for j in range(n + 1 - i)]
    for tri in tris_cm:
        v0, v1, v2 = tri[0], tri[1], tri[2]
        fn = np.cross(v1 - v0, v2 - v0)
        fl = np.linalg.norm(fn)
        if fl < 1e-10:
            continue
        fn /= fl
        for u, v in weights:
            pts_list.append((1.0 - u - v) * v0 + u * v1 + v * v2)
            nrm_list.append(fn)
    return np.array(pts_list, float), np.array(nrm_list, float)


def _point_to_tri_dist(p, a, b, c):
    ab = b - a
    ac = c - a
    ap = p - a
    d1 = ab @ ap
    d2 = ac @ ap
    if d1 <= 0.0 and d2 <= 0.0:
        return float(np.linalg.norm(p - a)), a
    bp = p - b
    d3 = ab @ bp
    d4 = ac @ bp
    if d3 >= 0.0 and d4 <= d3:
        return float(np.linalg.norm(p - b)), b
    vc = d1 * d4 - d3 * d2
    if vc <= 0.0 and d1 >= 0.0 and d3 <= 0.0:
        v = d1 / (d1 - d3)
        q = a + v * ab
        return float(np.linalg.norm(p - q)), q
    cp = p - c
    d5 = ab @ cp
    d6 = ac @ cp
    if d6 >= 0.0 and d5 <= d6:
        return float(np.linalg.norm(p - c)), c
    vb = d5 * d2 - d1 * d6
    if vb <= 0.0 and d2 >= 0.0 and d6 <= 0.0:
        w = d2 / (d2 - d6)
        q = a + w * ac
        return float(np.linalg.norm(p - q)), q
    va = d3 * d6 - d5 * d4
    if va <= 0.0 and (d4 - d3) >= 0.0 and (d5 - d6) >= 0.0:
        w = (d4 - d3) / ((d4 - d3) + (d5 - d6))
        q = b + w * (c - b)
        return float(np.linalg.norm(p - q)), q
    denom = 1.0 / (va + vb + vc)
    v = vb * denom
    w = vc * denom
    q = a + ab * v + ac * w
    return float(np.linalg.norm(p - q)), q


def filter_exterior_body_tris(tris_cm):
    """Keep outward-facing exterior body triangles, dropping double-sided inward skirt-hem lining faces."""
    keep = []
    for tri in tris_cm:
        c = tri.mean(0)
        fn = np.cross(tri[1] - tri[0], tri[2] - tri[0])
        n = np.linalg.norm(fn)
        if n < 1e-10:
            continue
        fn /= n
        if 60.0 <= c[2] <= 76.0 and abs(c[0]) < 19.0 and -15.0 <= c[1] <= 16.0:
            rad = np.array([c[0], c[1] - 0.7, 0.0])
            rl = np.linalg.norm(rad)
            if rl > 3.0:
                rad /= rl
                if float(fn @ rad) < -0.25:
                    continue
        keep.append(tri)
    return np.array(keep, float)


class BodyClearanceChecker:
    """Exact signed 3D clearance from any point cloud to real body.smd exterior triangles."""

    def __init__(self, tris_cm):
        self.tris = filter_exterior_body_tris(np.asarray(tris_cm, float))
        self.centroids = self.tris.mean(1)
        from scipy.spatial import cKDTree
        self._cKDTree = cKDTree
        self.tree_c = cKDTree(self.centroids)
        pts_d, nrm_d = _sample_triangles_dense(self.tris, n_sub=3)
        self.tree_d = cKDTree(pts_d)
        self.pts_d = pts_d
        self.nrm_d = nrm_d

    def signed_clearances_cm(self, verts_cm):
        out = np.empty(len(verts_cm), float)
        for i, p in enumerate(verts_cm):
            _, j = self.tree_d.query(p)
            q0 = self.pts_d[j]
            n0 = self.nrm_d[j]
            cands = self.tree_c.query_ball_point(p, r=5.0)
            if not cands:
                d = float(np.linalg.norm(p - q0))
                sgn = 1.0 if float((p - q0) @ n0) >= 0.0 else -1.0
                out[i] = sgn * d
                continue
            best_d = 1e9
            best_q = q0
            best_fn = n0
            for ti in cands:
                tri = self.tris[ti]
                d, q = _point_to_tri_dist(p, tri[0], tri[1], tri[2])
                if d < best_d:
                    best_d = d
                    best_q = q
                    fn = np.cross(tri[1] - tri[0], tri[2] - tri[0])
                    fl = np.linalg.norm(fn)
                    best_fn = fn / fl if fl > 1e-12 else n0
            sgn = 1.0 if float((p - best_q) @ best_fn) >= -1e-4 else -1.0
            out[i] = sgn * best_d
        return out


# ==============================================================================
# 3. Watertight Manifold Geometry Primitives + Clean Non-Overlapping UVs
# ==============================================================================
def volume_cc(v, f):
    vol = 0.0
    for t in f:
        a, b, c = v[t[0]], v[t[1]], v[t[2]]
        vol += float(a @ np.cross(b, c)) / 6.0
    return vol


def orient_outward(v, f):
    if volume_cc(v, f) < 0:
        f = [[t[0], t[2], t[1]] for t in f]
    return v, f


def rounded_section_pts(along_len, rad_len, r_corner, n_corner=3):
    """2D rounded rectangle CCW in (a, b) where a = along axis, b = radial thickness."""
    ha, hb = along_len / 2.0, rad_len / 2.0
    if n_corner <= 0:
        return [(ha, hb), (-ha, hb), (-ha, -hb), (ha, -hb)]
    r = min(r_corner, ha * 0.9, hb * 0.9)
    pts = []
    corners = [
        (ha - r, hb - r, 0.0),
        (-ha + r, hb - r, math.pi / 2),
        (-ha + r, -hb + r, math.pi),
        (ha - r, -hb + r, 1.5 * math.pi),
    ]
    for ca, cb, a0 in corners:
        for k in range(n_corner + 1):
            ang = a0 + (math.pi / 2.0) * k / n_corner
            pts.append((ca + r * math.cos(ang), cb + r * math.sin(ang)))
    return pts


def closed_band_loop(centers, axis, radials, width_cm, thick_cm, r_corner=0.14, n_corner=1):
    """Closed watertight belt/strap loop around 3D centerline.

    Returns (verts, faces, uv_cyl (N, 2)) where u wraps cleanly along loop length and v along width!
    """
    N = len(centers)
    sec = rounded_section_pts(width_cm, thick_cm, r_corner, n_corner=n_corner)
    K = len(sec)
    verts = []
    u_ax = axis / np.linalg.norm(axis)
    for i in range(N):
        v_rad = radials[i]
        v_rad = v_rad - u_ax * float(v_rad @ u_ax)
        v_rad = v_rad / np.linalg.norm(v_rad)
        for a, b in sec:
            verts.append(centers[i] + u_ax * a + v_rad * b)
    verts = np.array(verts, float)
    faces = []
    for i in range(N):
        j = (i + 1) % N
        for k in range(K):
            k2 = (k + 1) % K
            faces.append([i * K + k, j * K + k, j * K + k2])
            faces.append([i * K + k, j * K + k2, i * K + k2])
    # Clean cylindrical UVs: u = i/N along centerline, v = normalized perimeter around cross-section!
    uv_local = np.zeros((len(verts), 2), float)
    sec_arr = np.array(sec, float)
    seg_l = np.linalg.norm(np.roll(sec_arr, -1, axis=0) - sec_arr, axis=1)
    perim = np.r_[0.0, np.cumsum(seg_l[:-1])]
    perim /= max(float(seg_l.sum()), 1e-6)
    for i in range(N):
        for k in range(K):
            uv_local[i * K + k] = (i / float(N), perim[k])
    verts, faces = orient_outward(verts, faces)
    return verts, faces, uv_local


def closed_arc_strap(centers, axis, radials, width_cm, thick_cm, r_corner=0.14, n_corner=1):
    """Watertight arc strap along open 3D curve with SOLID CLOSED END-CAPS on both ends (0 non-manifold edges)."""
    N = len(centers)
    sec = rounded_section_pts(width_cm, thick_cm, r_corner, n_corner=n_corner)
    K = len(sec)
    verts = []
    u_ax = axis / np.linalg.norm(axis)
    for i in range(N):
        v_rad = radials[i]
        v_rad = v_rad - u_ax * float(v_rad @ u_ax)
        v_rad = v_rad / np.linalg.norm(v_rad)
        for a, b in sec:
            verts.append(centers[i] + u_ax * a + v_rad * b)
    verts = np.array(verts, float)
    faces = []
    for i in range(N - 1):
        ni = i + 1
        for k in range(K):
            k2 = (k + 1) % K
            faces.append([i * K + k, ni * K + k, ni * K + k2])
            faces.append([i * K + k, ni * K + k2, i * K + k2])
    c0 = len(verts)
    verts = np.vstack([verts, verts[:K].mean(0)])
    c1 = len(verts)
    verts = np.vstack([verts, verts[(N - 1) * K:N * K].mean(0)])
    for k in range(K):
        k2 = (k + 1) % K
        faces.append([c0, k2, k])
        faces.append([c1, (N - 1) * K + k, (N - 1) * K + k2])
    uv_local = np.zeros((len(verts), 2), float)
    sec_arr = np.array(sec, float)
    seg_l = np.linalg.norm(np.roll(sec_arr, -1, axis=0) - sec_arr, axis=1)
    perim = np.r_[0.0, np.cumsum(seg_l[:-1])]
    perim /= max(float(seg_l.sum()), 1e-6)
    a_vals = [s[0] for s in sec]
    b_vals = [s[1] for s in sec]
    a_min, a_max = min(a_vals), max(a_vals)
    b_min, b_max = min(b_vals), max(b_vals)
    a_span = max(a_max - a_min, 1e-6)
    b_span = max(b_max - b_min, 1e-6)
    for i in range(N):
        for k in range(K):
            uv_local[i * K + k] = (i / float(max(N - 1, 1)), 0.08 + 0.84 * perim[k])
    for k in range(K):
        ang_k = TAU * k / float(K)
        uv_local[k] = (0.02 + 0.015 * math.cos(ang_k), 0.50 + 0.44 * perim[k])
        uv_local[(N - 1) * K + k] = (0.98 + 0.015 * math.cos(ang_k), 0.50 + 0.44 * perim[k])
    uv_local[c0] = (0.02, 0.50)
    uv_local[c1] = (0.98, 0.50)
    verts, faces = orient_outward(verts, faces)
    return verts, faces, uv_local


def closed_hollow_frame(center, out_dir, side_dir, up_dir, size_out, size_side, size_up,
                        bar_rad=0.32, n_corner=1):
    """Closed hollow rectangular ring (e.g. belt buckle frame) with rounded cross-section."""
    c = np.asarray(center, float)
    o = out_dir / np.linalg.norm(out_dir)
    s = side_dir / np.linalg.norm(side_dir)
    u = up_dir / np.linalg.norm(up_dir)
    hs, hu = size_side / 2.0 - bar_rad, size_up / 2.0 - bar_rad
    rc = min(0.45, hs * 0.4, hu * 0.4)
    n_arc = max(1, n_corner + 1)
    loop_2d = []
    segs = [
        ((hs - rc, hu - rc), 0.0, math.pi / 2.0),
        ((-hs + rc, hu - rc), math.pi / 2.0, math.pi),
        ((-hs + rc, -hu + rc), math.pi, 1.5 * math.pi),
        ((hs - rc, -hu + rc), 1.5 * math.pi, TAU),
    ]
    for (cs, cu), a0, a1 in segs:
        for k in range(n_arc + 1):
            ang = a0 + (a1 - a0) * k / n_arc
            loop_2d.append((cs + rc * math.cos(ang), cu + rc * math.sin(ang)))
    dense_2d = []
    M = len(loop_2d)
    for i in range(M):
        p0 = np.array(loop_2d[i])
        p1 = np.array(loop_2d[(i + 1) % M])
        L = np.linalg.norm(p1 - p0)
        ns = max(1, int(round(L / 1.8)))
        for j in range(ns):
            t = j / ns
            dense_2d.append(p0 * (1 - t) + p1 * t)
    N = len(dense_2d)
    centers = [c + s * p[0] + u * p[1] for p in dense_2d]
    radials = []
    for p in dense_2d:
        d = s * p[0] + u * p[1]
        dn = np.linalg.norm(d)
        radials.append(d / dn if dn > 1e-8 else s)
    return closed_band_loop(
        np.array(centers), o, np.array(radials),
        width_cm=size_out, thick_cm=2.0 * bar_rad, r_corner=min(0.12, bar_rad * 0.45), n_corner=n_corner
    )


def closed_belt_loop_on_waist(cx, cy, z0, r_belt_in, r_belt_out, belt_h,
                              theta_rad, width_tang_cm, thick_rad_cm,
                              gap_around_belt_cm=0.06, n_loop=16, n_corner=0):
    """True CLOSED watertight rectangular-rounded belt loop encircling belt cross-section at angle theta_rad."""
    out = np.array([math.cos(theta_rad), math.sin(theta_rad), 0.0])
    tang = np.array([-math.sin(theta_rad), math.cos(theta_rad), 0.0])
    up = np.array([0.0, 0.0, 1.0])
    ctr = np.array([cx, cy, z0]) + out * ((r_belt_in + r_belt_out) / 2.0)

    r_span = (r_belt_out - r_belt_in) / 2.0 + gap_around_belt_cm + thick_rad_cm / 2.0
    z_span = belt_h / 2.0 + gap_around_belt_cm + thick_rad_cm / 2.0
    rc = min(0.35, r_span * 0.45, z_span * 0.35)

    if n_corner <= 0:
        # 4 clean corner-cut chamfered points in (dr, dz)
        pts_2d = np.array([
            [r_span, z_span - rc],
            [r_span - rc, z_span],
            [-r_span + rc, z_span],
            [-r_span, z_span - rc],
            [-r_span, -z_span + rc],
            [-r_span + rc, -z_span],
            [r_span - rc, -z_span],
            [r_span, -z_span + rc],
        ], float)
    else:
        n_arc = n_corner + 1
        segs = [
            ((r_span - rc, z_span - rc), 0.0, math.pi / 2.0),
            ((-r_span + rc, z_span - rc), math.pi / 2.0, math.pi),
            ((-r_span + rc, -z_span + rc), math.pi, 1.5 * math.pi),
            ((r_span - rc, -z_span + rc), 1.5 * math.pi, TAU),
        ]
        pts_2d = []
        for (cr, cz), a0, a1 in segs:
            for k in range(n_arc + 1):
                ang = a0 + (a1 - a0) * k / n_arc
                pts_2d.append((cr + rc * math.cos(ang), cz + rc * math.sin(ang)))
        pts_2d = np.array(pts_2d, float)
        keep = [pts_2d[0]]
        for p in pts_2d[1:]:
            if np.linalg.norm(p - keep[-1]) > 1e-4:
                keep.append(p)
        if np.linalg.norm(keep[-1] - keep[0]) < 1e-4:
            keep.pop()
        pts_2d = np.array(keep, float)

    seg_lens = np.linalg.norm(np.roll(pts_2d, -1, axis=0) - pts_2d, axis=1)
    cum = np.r_[0.0, np.cumsum(seg_lens)]
    tot = cum[-1]
    samples = []
    for i in range(n_loop):
        d = tot * i / n_loop
        idx = min(max(int(np.searchsorted(cum, d, side="right")) - 1, 0), len(pts_2d) - 1)
        nxt = (idx + 1) % len(pts_2d)
        t = (d - cum[idx]) / max(seg_lens[idx], 1e-9)
        samples.append(pts_2d[idx] * (1 - t) + pts_2d[nxt] * t)
    samples = np.array(samples, float)

    sec = rounded_section_pts(width_tang_cm, thick_rad_cm, min(0.10, thick_rad_cm * 0.4), n_corner=n_corner)
    K = len(sec)
    N = len(samples)
    verts = []
    uv_local = np.zeros((N * K, 2), float)
    for i in range(N):
        p = samples[i]
        p_prev = samples[(i - 1) % N]
        p_next = samples[(i + 1) % N]
        t2 = p_next - p_prev
        t2 /= np.linalg.norm(t2)
        n2 = np.array([t2[1], -t2[0]])
        if n2 @ p < 0:
            n2 = -n2
        c3 = ctr + out * p[0] + up * p[1]
        r3 = out * n2[0] + up * n2[1]
        for k, (a, b) in enumerate(sec):
            verts.append(c3 + tang * a + r3 * b)
            uv_local[i * K + k] = (i / float(N), k / float(K))
    verts = np.array(verts, float)
    faces = []
    for i in range(N):
        j = (i + 1) % N
        for k in range(K):
            k2 = (k + 1) % K
            faces.append([i * K + k, j * K + k, j * K + k2])
            faces.append([i * K + k, j * K + k2, i * K + k2])
    verts, faces = orient_outward(verts, faces)
    return verts, faces, uv_local


def dome_cup(center, axis, e_vert, R_cm, H_cm, thick_cm, nu=24, nv=8):
    """Closed spherical-segment cup: outer dome + inner dome + closed rim, normals outward."""
    axis = np.asarray(axis, float)
    axis /= np.linalg.norm(axis)
    e1 = np.asarray(e_vert, float)
    e1 -= axis * float(e1 @ axis)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(axis, e1)
    alpha = math.atan2(R_cm, H_cm)
    verts, faces = [], []

    def P(a, th, off):
        return center + axis * (H_cm * math.cos(a) + off) + (e1 * math.cos(th) + e2 * math.sin(th)) * (R_cm * math.sin(a))

    o0 = len(verts)
    verts.append(P(0.0, 0.0, 0.0))
    for i in range(1, nv + 1):
        a = alpha * i / nv
        for j in range(nu):
            verts.append(P(a, TAU * j / nu, 0.0))
    o_ring = lambda i, j: o0 + 1 + (i - 1) * nu + (j % nu)
    for j in range(nu):
        faces.append([o0, o_ring(1, j), o_ring(1, j + 1)])
    for i in range(1, nv):
        for j in range(nu):
            faces.append([o_ring(i, j), o_ring(i + 1, j), o_ring(i + 1, j + 1)])
            faces.append([o_ring(i, j), o_ring(i + 1, j + 1), o_ring(i, j + 1)])
    i0 = len(verts)
    verts.append(P(0.0, 0.0, -thick_cm))
    for i in range(1, nv + 1):
        a = alpha * i / nv
        for j in range(nu):
            verts.append(P(a, TAU * j / nu, -thick_cm))
    i_ring = lambda i, j: i0 + 1 + (i - 1) * nu + (j % nu)
    for j in range(nu):
        faces.append([i0, i_ring(1, j + 1), i_ring(1, j)])
    for i in range(1, nv):
        for j in range(nu):
            faces.append([i_ring(i, j), i_ring(i + 1, j + 1), i_ring(i + 1, j)])
            faces.append([i_ring(i, j), i_ring(i, j + 1), i_ring(i + 1, j + 1)])
    for j in range(nu):
        faces.append([o_ring(nv, j), i_ring(nv, j), i_ring(nv, j + 1)])
        faces.append([o_ring(nv, j), i_ring(nv, j + 1), o_ring(nv, j + 1)])
    v_arr, f_out = orient_outward(np.array(verts, float), faces)
    # Clean planar UV with outer/inner domes separated into left/right halves without clipping!
    d = v_arr - center
    u_loc = (d @ e2) / (4.6 * R_cm) + 0.25
    v_loc = (d @ e1) / (2.2 * R_cm) + 0.50
    uv_local = np.stack([u_loc, v_loc], 1)
    uv_local[i0:, 0] = (d[i0:] @ e2) / (4.6 * R_cm) + 0.75
    uv_local[i0:, 1] = (d[i0:] @ e1) / (2.2 * R_cm) + 0.50
    return v_arr, f_out, uv_local


def superellipsoid(center, size_cm, e=0.35, nu=14, nv=8, basis=None):
    """Rounded box with SINGLE south/north pole vertices (0 degenerate tris, watertight)."""
    cx = np.asarray(center, float)
    hs = np.asarray(size_cm, float) / 2.0
    verts, faces = [], []

    def fpow(x, p):
        return math.copysign(abs(x) ** p, x)

    def pt(v, u):
        p = np.array([
            fpow(math.cos(v), e) * fpow(math.cos(u), e),
            fpow(math.cos(v), e) * fpow(math.sin(u), e),
            fpow(math.sin(v), e),
        ])
        if basis is not None:
            p = basis @ p
        return cx + p * hs

    for i in range(1, nv):
        v = -math.pi / 2.0 + math.pi * i / nv
        for j in range(nu):
            verts.append(pt(v, TAU * j / nu))
    south = len(verts)
    verts.append(pt(-math.pi / 2.0, 0.0))
    north = len(verts)
    verts.append(pt(math.pi / 2.0, 0.0))
    Rng = lambda i, j: (i - 1) * nu + (j % nu)
    for j in range(nu):
        faces.append([south, Rng(1, j + 1), Rng(1, j)])
        faces.append([north, Rng(nv - 1, j), Rng(nv - 1, j + 1)])
    for i in range(1, nv - 1):
        for j in range(nu):
            faces.append([Rng(i, j), Rng(i + 1, j), Rng(i + 1, j + 1)])
            faces.append([Rng(i, j), Rng(i + 1, j + 1), Rng(i, j + 1)])
    v_arr, f_out = orient_outward(np.array(verts, float), faces)
    # Clean spherical-projected UV (0 degenerate UV tris on poles AND equator!)
    d = v_arr - cx
    loc = (d @ basis) if basis is not None else d
    ang = np.arctan2(loc[:, 1], loc[:, 0])
    rr = np.sqrt((loc[:, 0] / max(hs[0], 1e-6)) ** 2 + (loc[:, 1] / max(hs[1], 1e-6)) ** 2)
    zz = loc[:, 2] / max(hs[2], 1e-6)
    # Upper hemisphere (zz >= 0) maps to [0.05..0.95, 0.52..0.98], lower to [0.05..0.95, 0.02..0.48]
    # Or simpler: clean two-diamond / radial disk split -> every triangle has strict positive UV area!
    # Actually: map upper half to left-top disk, lower half to left-bottom disk, equator ring shared with distinct radii!
    u_loc = np.zeros(len(v_arr), float)
    v_loc = np.zeros(len(v_arr), float)
    for idx in range(len(v_arr)):
        if idx == south:
            u_loc[idx], v_loc[idx] = 0.50, 0.02
        elif idx == north:
            u_loc[idx], v_loc[idx] = 0.50, 0.98
        else:
            ring_i = (idx // nu) + 1  # 1 .. nv-1
            ai = ang[idx]
            # Linear in ring_i/nv so poles ALWAYS have wide, non-degenerate UV area regardless of exponent e!
            zn = -1.0 + 2.0 * ring_i / float(nv)  # in (-1, 1)
            if zn >= 0.0:
                u_loc[idx] = 0.50 + 0.44 * (1.0 - zn) * math.cos(ai)
                v_loc[idx] = 0.98 - 0.46 * (1.0 - zn) * (0.5 + 0.5 * math.sin(ai))
            else:
                u_loc[idx] = 0.50 + 0.44 * (1.0 + zn) * math.cos(ai)
                v_loc[idx] = 0.02 + 0.46 * (1.0 + zn) * (0.5 + 0.5 * math.sin(ai))
    return v_arr, f_out, np.stack([u_loc, v_loc], 1)


def conformed_limb_backing(center_cm, axis, out_dir, side_dir, r_surf_fn,
                           width_side_cm, height_axis_cm, gap_cm=0.50, thick_cm=0.65,
                           nu=14, nv=8):
    """Closed watertight curved backing pad following true limb surface curvature externally (clearance >= gap_cm)."""
    axis = axis / np.linalg.norm(axis)
    out_dir = out_dir / np.linalg.norm(out_dir)
    side_dir = side_dir / np.linalg.norm(side_dir)
    n_ang = nu
    n_rad = max(2, nv // 2)
    e = 0.36
    verts, faces = [], []

    def ring_pts(is_outer):
        base_idx = len(verts)
        r0 = r_surf_fn(0.0, 0.0) + (gap_cm + thick_cm if is_outer else gap_cm)
        verts.append(center_cm + out_dir * r0)
        rings = []
        for ri in range(1, n_rad + 1):
            fr = ri / float(n_rad)
            ring = []
            for ai in range(n_ang):
                th = TAU * ai / n_ang
                cs = math.copysign(abs(math.cos(th)) ** e, math.cos(th))
                sn = math.copysign(abs(math.sin(th)) ** e, math.sin(th))
                s = cs * (width_side_cm / 2.0) * fr
                t = sn * (height_axis_cm / 2.0) * fr
                rad_pos = r_surf_fn(s, t) + (gap_cm + thick_cm if is_outer else gap_cm)
                ring.append(len(verts))
                verts.append(center_cm + side_dir * s + axis * t + out_dir * rad_pos)
            rings.append(ring)
        return base_idx, rings

    o_ctr, o_rings = ring_pts(is_outer=True)
    i_ctr, i_rings = ring_pts(is_outer=False)
    for ai in range(n_ang):
        a1 = (ai + 1) % n_ang
        faces.append([o_ctr, o_rings[0][ai], o_rings[0][a1]])
    for ri in range(n_rad - 1):
        for ai in range(n_ang):
            a1 = (ai + 1) % n_ang
            faces.append([o_rings[ri][ai], o_rings[ri + 1][ai], o_rings[ri + 1][a1]])
            faces.append([o_rings[ri][ai], o_rings[ri + 1][a1], o_rings[ri][a1]])
    for ai in range(n_ang):
        a1 = (ai + 1) % n_ang
        faces.append([i_ctr, i_rings[0][a1], i_rings[0][ai]])
    for ri in range(n_rad - 1):
        for ai in range(n_ang):
            a1 = (ai + 1) % n_ang
            faces.append([i_rings[ri][ai], i_rings[ri + 1][a1], i_rings[ri + 1][ai]])
            faces.append([i_rings[ri][ai], i_rings[ri][a1], i_rings[ri + 1][a1]])
    for ai in range(n_ang):
        a1 = (ai + 1) % n_ang
        faces.append([o_rings[-1][ai], i_rings[-1][ai], i_rings[-1][a1]])
        faces.append([o_rings[-1][ai], i_rings[-1][a1], o_rings[-1][a1]])
    v_arr, f_out = orient_outward(np.array(verts, float), faces)
    d = v_arr - center_cm
    o_cnt = 1 + n_rad * n_ang
    u_loc = (d @ side_dir) / max(4.4 * width_side_cm, 1e-6) + 0.25
    v_loc = (d @ axis) / max(2.2 * height_axis_cm, 1e-6) + 0.50
    u_loc[o_cnt:] = (d[o_cnt:] @ side_dir) / max(4.4 * width_side_cm, 1e-6) + 0.75
    v_loc[o_cnt:] = (d[o_cnt:] @ axis) / max(2.3 * height_axis_cm, 1e-6) + 0.50
    return v_arr, f_out, np.stack([u_loc, v_loc], 1)


def composite_mesh(subparts):
    """Combine list of (tag, (verts, faces, uv_local), uv_rect, weight_fn) with clean non-overlapping UVs."""
    V, F, uvs, sub_tags = [], [], [], []
    off = 0
    for tag, (v, f, uv_loc), uv_rect, weight_fn in subparts:
        v, f = orient_outward(v, f)
        u0, v0, u1, v1 = uv_rect
        uv_sub = np.zeros_like(uv_loc)
        uv_sub[:, 0] = u0 + (u1 - u0) * np.clip(uv_loc[:, 0], 0.0, 1.0)
        uv_sub[:, 1] = v0 + (v1 - v0) * np.clip(uv_loc[:, 1], 0.0, 1.0)
        V.append(v)
        F += [[i + off for i in t] for t in f]
        uvs.append(uv_sub)
        sub_tags.append((tag, off, off + len(v), weight_fn))
        off += len(v)
    return np.vstack(V), F, np.vstack(uvs), sub_tags


def compute_smooth_normals(verts, faces):
    acc = np.zeros_like(verts)
    for t in faces:
        a, b, c = verts[t[0]], verts[t[1]], verts[t[2]]
        fn = np.cross(b - a, c - a)
        acc[t[0]] += fn
        acc[t[1]] += fn
        acc[t[2]] += fn
    lens = np.linalg.norm(acc, axis=1, keepdims=True)
    return np.where(lens > 1e-12, acc / np.maximum(lens, 1e-12), np.array([0.0, 0.0, 1.0]))


def eval_weights(verts_cm, sub_tags):
    weights = []
    for p in verts_cm:
        w = None
        for _, i0, i1, wfn in sub_tags:
            if i0 <= len(weights) < i1:
                w = wfn(p)
                break
        tot = sum(w.values()) or 1.0
        weights.append({k: v / tot for k, v in w.items() if v > 1e-6})
    return weights


def strict_mesh_qa(verts_cm, faces, uvs, weights, checker, body_nodes):
    ec = collections.Counter()
    degen = 0
    uv_degen = 0
    vol = 0.0
    min_area = 1e9
    min_uv_area = 1e9
    for t in faces:
        a, b, c = verts_cm[t[0]], verts_cm[t[1]], verts_cm[t[2]]
        ar = 0.5 * float(np.linalg.norm(np.cross(b - a, c - a)))
        min_area = min(min_area, ar)
        if ar < 1e-8:
            degen += 1
        vol += float(a @ np.cross(b, c)) / 6.0
        ua, ub, uc = uvs[t[0]], uvs[t[1]], uvs[t[2]]
        uar = 0.5 * abs((ub[0] - ua[0]) * (uc[1] - ua[1]) - (uc[0] - ua[0]) * (ub[1] - ua[1]))
        min_uv_area = min(min_uv_area, uar)
        if uar < 1e-12:
            uv_degen += 1
        for i, j in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            ec[(min(i, j), max(i, j))] += 1
    non_manifold = sum(1 for c in ec.values() if c != 2)
    valid_bones = {n for n, _ in body_nodes.values()}
    max_w_err = 0.0
    bad_bones = 0
    max_inf = 0
    for w in weights:
        max_inf = max(max_inf, len(w))
        max_w_err = max(max_w_err, abs(sum(w.values()) - 1.0))
        for bn in w:
            if bn not in valid_bones:
                bad_bones += 1
    uv_min = uvs.min(0).tolist()
    uv_max = uvs.max(0).tolist()
    uv_in_range = bool(np.isfinite(uvs).all() and (uvs >= -1e-5).all() and (uvs <= 1.0 + 1e-5).all())
    clr = checker.signed_clearances_cm(verts_cm)
    return {
        "tris": len(faces),
        "verts": len(verts_cm),
        "non_manifold_edges": int(non_manifold),
        "degenerate_tris": int(degen),
        "min_tri_area_cm2": round(float(min_area), 6),
        "volume_cm3": round(float(vol), 2),
        "normals_outward": bool(vol > 0),
        "uv_in_0_1": uv_in_range,
        "uv_min": [round(x, 4) for x in uv_min],
        "uv_max": [round(x, 4) for x in uv_max],
        "uv_degenerate_tris": int(uv_degen),
        "weights_max_sum_err": round(float(max_w_err), 6),
        "weights_bad_bones": int(bad_bones),
        "weights_max_influences": int(max_inf),
        "clearance_min_cm": round(float(clr.min()), 3),
        "clearance_median_cm": round(float(np.median(clr)), 3),
        "clearance_max_cm": round(float(clr.max()), 3),
        "bbox_cm": {
            "x": [round(float(verts_cm[:, 0].min()), 2), round(float(verts_cm[:, 0].max()), 2)],
            "y": [round(float(verts_cm[:, 1].min()), 2), round(float(verts_cm[:, 1].max()), 2)],
            "z": [round(float(verts_cm[:, 2].min()), 2), round(float(verts_cm[:, 2].max()), 2)],
        },
    }


# ==============================================================================
# 4. VTF 7.2 (Full Mip Chain, Opaque Alpha=255) + VMT + 512x512 PNG
# ==============================================================================
def write_vtf72(path, img_rgba, is_normal=False):
    img = img_rgba.convert("RGBA")
    w, h = img.size
    assert (w & (w - 1)) == 0 and (h & (h - 1)) == 0 and w >= 4 and h >= 4
    levels = []
    cur = img
    while True:
        levels.append(cur.tobytes())
        if cur.size == (1, 1):
            break
        cur = cur.resize((max(1, cur.width // 2), max(1, cur.height // 2)), Image.Resampling.LANCZOS)
    arr = np.asarray(img, float) / 255.0
    rgb_mask = arr[:, :, 3] > 0.5
    refl = arr[rgb_mask, :3].mean(0) if rgb_mask.any() else np.array([0.3, 0.3, 0.3])
    flags = 0x0080 if is_normal else 0x0000
    head = bytearray(80)
    head[:4] = b"VTF\0"
    struct.pack_into("<IIIHHIHH", head, 4, 7, 2, 80, w, h, flags, 1, 0)
    struct.pack_into("<fff", head, 32, float(refl[0]), float(refl[1]), float(refl[2]))
    struct.pack_into("<fI", head, 48, 1.0, 0)
    head[56] = len(levels)
    struct.pack_into("<I", head, 57, 0xFFFFFFFF)
    struct.pack_into("<H", head, 63, 1)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(bytes(head) + b"".join(reversed(levels)))
    return {"file": os.path.basename(path), "w": w, "h": h, "mip_levels": len(levels), "flags": hex(flags)}


def generate_gear_textures(mat_dir, mat_name, style):
    """Generate 512x512 diffuse & normal PNG (opaque alpha=255!) + VTF 7.2 + VertexLitGeneric VMT.

    UV atlas zones match our clean per-subpart UV rectangles:
      - Main surface (left half):   u in [0.00, 0.62], v in [0.00, 1.00]
        (for belt: full-width horizontal topstitching lines at v=0.12 and v=0.88 -> seamless cylindrical!)
      - Hardware zone (top-right):  u in [0.64, 0.98], v in [0.52, 0.98]
      - Secondary strap/loops (bot-right): u in [0.64, 0.98], v in [0.02, 0.48]
    """
    os.makedirs(mat_dir, exist_ok=True)
    N = 512
    rng = np.random.default_rng({"belt": 101, "knee_pad": 202, "elbow_pad": 303, "holster": 404}[style])
    yy, xx = np.mgrid[:N, :N]

    albedo = np.zeros((N, N, 3), float)
    height = np.zeros((N, N), float)

    u = xx / float(N)
    v = 1.0 - yy / float(N)

    in_main = u < 0.63
    in_hw = (u >= 0.63) & (v >= 0.50)
    in_sec = (u >= 0.63) & (v < 0.50)

    if style == "belt":
        grain = rng.normal(0.0, 1.0, (N, N))
        pebble = 0.5 + 0.5 * np.sin(xx * 0.45) * np.sin(yy * 0.45)
        # Horizontal double topstitching running cleanly along top (v=0.12, 0.88) of cylindrical belt!
        stitch_y = (np.abs(v - 0.13) < 0.014) | (np.abs(v - 0.87) < 0.014)
        stitch = stitch_y & (((xx // 10) % 2) == 0) & in_main
        leather = np.array([98.0, 68.0, 44.0])
        albedo[in_main] = leather + (grain[in_main, None] * 4.5 + (pebble[in_main, None] - 0.5) * 7.0)
        albedo[stitch] = np.array([176.0, 150.0, 114.0])
        height[in_main] = 0.5 + 0.07 * pebble[in_main] + 0.03 * grain[in_main]
        height[stitch] += 0.20
        trim = in_main & ((v < 0.05) | (v > 0.95))
        albedo[trim] *= 0.76
        # Brushed steel buckle & rivets
        brushed = (rng.normal(0.0, 1.0, (N, 1)) * 2.5) + rng.normal(0.0, 1.0, (N, N)) * 1.5
        albedo[in_hw] = np.array([156.0, 154.0, 146.0]) + brushed[in_hw, None]
        height[in_hw] = 0.55 + 0.02 * brushed[in_hw]
        # Darker burnished leather for belt loops (шлёвки)
        albedo[in_sec] = np.array([74.0, 50.0, 32.0]) + grain[in_sec, None] * 4.0 + (pebble[in_sec, None] - 0.5) * 6.0
        height[in_sec] = 0.52 + 0.05 * pebble[in_sec]
    elif style in ("knee_pad", "elbow_pad"):
        if style == "knee_pad":
            cup_col = np.array([72.0, 82.0, 64.0])   # olive-drab ranger green
            ridge_col = np.array([52.0, 60.0, 46.0])
        else:
            cup_col = np.array([62.0, 67.0, 72.0])   # tactical dark slate polymer
            ridge_col = np.array([45.0, 49.0, 54.0])
        grain = rng.normal(0.0, 1.0, (N, N))
        micro = 0.5 + 0.5 * np.cos(xx * 0.65) * np.cos(yy * 0.65)
        ribs = (np.sin(v * 12.0 * math.pi) > 0.45) & in_main
        albedo[in_main] = cup_col + (grain[in_main, None] * 3.0 + (micro[in_main, None] - 0.5) * 4.5)
        albedo[ribs] = ridge_col + grain[ribs, None] * 2.5
        height[in_main] = 0.5 + 0.04 * micro[in_main] + 0.02 * grain[in_main]
        height[ribs] += 0.22
        # Woven black nylon webbing (secondary zone)
        warp = 0.5 + 0.5 * np.cos(TAU * xx / 4.0)
        weft = 0.5 + 0.5 * np.cos(TAU * yy / 4.0)
        weave = 0.65 * warp + 0.35 * weft
        albedo[in_sec] = np.array([44.0, 45.0, 44.0]) + (weave[in_sec, None] - 0.5) * 14.0
        height[in_sec] = 0.42 + 0.32 * weave[in_sec]
        # Matte gunmetal buckles
        brushed = (rng.normal(0.0, 1.0, (N, 1)) * 2.0) + rng.normal(0.0, 1.0, (N, N)) * 1.5
        albedo[in_hw] = np.array([140.0, 143.0, 146.0]) + brushed[in_hw, None]
        height[in_hw] = 0.55 + 0.02 * grain[in_hw]
    else:  # holster
        grain = rng.normal(0.0, 1.0, (N, N))
        pebble = 0.5 + 0.5 * np.sin(xx * 0.5) * np.cos(yy * 0.5)
        stitch_y = (np.abs(v - 0.10) < 0.012) | (np.abs(v - 0.90) < 0.012)
        stitch = stitch_y & (((xx // 9) % 2) == 0) & in_main
        shell_col = np.array([68.0, 50.0, 38.0])
        albedo[in_main] = shell_col + grain[in_main, None] * 4.0 + (pebble[in_main, None] - 0.5) * 6.5
        albedo[stitch] = np.array([148.0, 126.0, 98.0])
        height[in_main] = 0.5 + 0.08 * pebble[in_main] + 0.03 * grain[in_main]
        height[stitch] += 0.20
        # Gunmetal snaps
        albedo[in_hw] = np.array([154.0, 152.0, 148.0]) + grain[in_hw, None] * 3.0
        height[in_hw] = 0.60 + 0.02 * grain[in_hw]
        # Dark brown-black stitched tactical straps & belt loops
        warp = 0.5 + 0.5 * np.cos(TAU * xx / 5.0)
        weft = 0.5 + 0.5 * np.cos(TAU * yy / 5.0)
        weave = 0.6 * warp + 0.4 * weft
        albedo[in_sec] = np.array([52.0, 42.0, 35.0]) + (weave[in_sec, None] - 0.5) * 12.0
        height[in_sec] = 0.46 + 0.26 * weave[in_sec]

    rgba = np.ones((N, N, 4), np.uint8)  # ALPHA = 255 (fully opaque!)
    rgba[:, :, :3] = np.clip(albedo, 0, 255).astype(np.uint8)
    img_dif = Image.fromarray(rgba, "RGBA")

    dy, dx = np.gradient(height)
    strength = 1.6
    nx = -dx * strength
    ny = dy * strength
    nz = np.ones_like(nx)
    nlen = np.sqrt(nx * nx + ny * ny + nz * nz)
    nrgba = np.ones((N, N, 4), np.uint8)  # ALPHA = 255!
    nrgba[:, :, 0] = np.clip((nx / nlen * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    nrgba[:, :, 1] = np.clip((ny / nlen * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    nrgba[:, :, 2] = np.clip((nz / nlen * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    img_nrm = Image.fromarray(nrgba, "RGBA")

    dif_png = os.path.join(mat_dir, f"{mat_name}.png")
    nrm_png = os.path.join(mat_dir, f"{mat_name}_normal.png")
    img_dif.save(dif_png)
    img_nrm.save(nrm_png)
    dif_vtf = write_vtf72(os.path.join(mat_dir, f"{mat_name}.vtf"), img_dif, is_normal=False)
    nrm_vtf = write_vtf72(os.path.join(mat_dir, f"{mat_name}_normal.vtf"), img_nrm, is_normal=True)

    vmt_path = os.path.join(mat_dir, f"{mat_name}.vmt")
    vmt_text = "\n".join([
        '"VertexLitGeneric"',
        "{",
        f'    "$basetexture" "models/groennerland/training_gear_v2/{mat_name}"',
        f'    "$bumpmap" "models/groennerland/training_gear_v2/{mat_name}_normal"',
        '    "$model" "1"',
        '    "$phong" "0"',
        "}",
        "",
    ])
    with open(vmt_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(vmt_text)
    return {
        "material": f"models/groennerland/training_gear_v2/{mat_name}",
        "vmt": os.path.basename(vmt_path),
        "diffuse_png": os.path.basename(dif_png),
        "diffuse_vtf": dif_vtf,
        "normal_png": os.path.basename(nrm_png),
        "normal_vtf": nrm_vtf,
    }


# ==============================================================================
# 5. Anatomical External-Wrap Part Builders (LOD0, LOD1, LOD2)
# ==============================================================================
LOD_SPECS = [
    {"name": "lod0", "belt_n": 96, "sec_n": 1, "box_u": 14, "box_v": 8, "dome_u": 24, "dome_v": 8, "loop_n": 16, "strap_n": 56, "rivet_u": 8, "rivet_v": 4},
    {"name": "lod1", "belt_n": 56, "sec_n": 0, "box_u": 10, "box_v": 6, "dome_u": 16, "dome_v": 6, "loop_n": 12, "strap_n": 36, "rivet_u": 6, "rivet_v": 4},
    {"name": "lod2", "belt_n": 32, "sec_n": 0, "box_u": 6,  "box_v": 4, "dome_u": 10, "dome_v": 4, "loop_n": 8,  "strap_n": 24, "rivet_u": 4, "rivet_v": 3},
]

# Clean UV zones in [0..1] matching texture layout:
UV_MAIN  = (0.02, 0.04, 0.60, 0.96)
UV_HW_A  = (0.65, 0.54, 0.97, 0.96)
UV_HW_B  = (0.67, 0.58, 0.95, 0.92)
UV_SEC_A = (0.65, 0.04, 0.97, 0.46)
UV_SEC_B = (0.68, 0.08, 0.94, 0.42)


def measure_waist_envelope(body, z_mid=90.25, height_cm=5.0, nb=96):
    torso_tris = filter_body_tris(
        body,
        lambda bw, c: (
            sum(w for b, w in bw.items() if any(k in b for k in ("Pelvis", "Spine", "Thigh", "Hip"))) >
            sum(w for b, w in bw.items() if any(k in b for k in ("UpperArm", "Forearm", "Hand", "Ulna", "Wrist", "Finger")))
            and sum(w for b, w in bw.items() if any(k in b for k in ("Pelvis", "Spine", "Thigh", "Hip"))) > 0.25
        ),
        pred_bbox=lambda c: 82.0 <= c[2] <= 100.0,
    )
    cx, cy = -0.35, 0.70
    e1 = np.array([1.0, 0.0, 0.0])
    e2 = np.array([0.0, 1.0, 0.0])
    slices = np.linspace(z_mid - height_cm / 2.0, z_mid + height_cm / 2.0, 5)
    raws = [raycast_plane(torso_tris, np.array([cx, cy, z]), e1, e2, nb=nb, max_r=20.0) for z in slices]
    raw_max = np.nanmax(np.vstack(raws), axis=0)
    prof = smooth_and_fill_profile(raw_max, passes=2, pad=3)
    return cx, cy, prof, raw_max


def eval_circ_prof(prof, ang):
    nb = len(prof)
    a = np.mod(ang, TAU) / TAU * nb
    i0 = np.floor(a).astype(int) % nb
    i1 = (i0 + 1) % nb
    t = a - np.floor(a)
    return prof[i0] * (1.0 - t) + prof[i1] * t


def build_training_belt(body, waist, lod, gap_cm=0.78, height_cm=5.0, thick_cm=1.0):
    """Closed external-wrap training belt with hollow buckle frame, prong, 5 closed loops (шлёвки) & rivets."""
    cx, cy, prof, _ = waist
    z0 = 90.25
    n = lod["belt_n"]
    ang = TAU * np.arange(n) / n
    r_body = eval_circ_prof(prof, ang)
    r_in = r_body + gap_cm
    r_mid = r_in + thick_cm / 2.0
    centers = np.stack([cx + np.cos(ang) * r_mid, cy + np.sin(ang) * r_mid, np.full(n, z0)], 1)
    radials = np.stack([np.cos(ang), np.sin(ang), np.zeros(n)], 1)
    belt_band = closed_band_loop(centers, np.array([0.0, 0.0, 1.0]), radials,
                                 width_cm=height_cm, thick_cm=thick_cm,
                                 r_corner=0.18, n_corner=lod["sec_n"])

    bz_span = belt_band[0][:, 2].max() - belt_band[0][:, 2].min()
    assert abs(bz_span - height_cm) < 0.25, f"Belt Z span mismatch: {bz_span} vs {height_cm}"

    th_f = -math.pi / 2.0  # front = -Y
    r_f_out = float(eval_circ_prof(prof, th_f)) + gap_cm + thick_cm
    out_f = np.array([math.cos(th_f), math.sin(th_f), 0.0])
    side_f = np.array([-math.sin(th_f), math.cos(th_f), 0.0])
    up = np.array([0.0, 0.0, 1.0])

    w_belt = lambda p: {"ValveBiped.Bip01_Spine2": 0.70, "ValveBiped.Bip01_Spine1": 0.30}
    parts = [("strap", belt_band, UV_MAIN, w_belt)]

    bk_ctr = np.array([cx, cy, z0]) + out_f * (r_f_out + 0.45)
    buckle_frame = closed_hollow_frame(
        bk_ctr, out_f, side_f, up,
        size_out=0.85, size_side=5.2, size_up=5.8, bar_rad=0.36, n_corner=lod["sec_n"]
    )
    rot_bk = np.stack([out_f, side_f, up], 1)
    prong = superellipsoid(
        bk_ctr + out_f * 0.12 + side_f * 0.55,
        (0.45, 3.8, 0.75), e=0.32, nu=lod["box_u"], nv=lod["box_v"], basis=rot_bk
    )
    parts.append(("buckle_frame", buckle_frame, UV_HW_A, w_belt))
    parts.append(("buckle_prong", prong, UV_HW_B, w_belt))

    # 5 CLOSED belt loops / шлёвки encircling the belt (proud on outer face by +0.16 cm so clearly visible!)
    loop_angles_deg = [-90.0 - 28.0, -90.0 + 28.0, 25.0, 155.0, 90.0]
    for li, deg in enumerate(loop_angles_deg):
        th = math.radians(deg)
        rb = float(eval_circ_prof(prof, th))
        r_bi = rb + gap_cm
        r_bo = r_bi + thick_cm + 0.16
        lp = closed_belt_loop_on_waist(
            cx, cy, z0, r_bi, r_bo, height_cm + 0.30,
            theta_rad=th, width_tang_cm=1.35, thick_rad_cm=0.32,
            gap_around_belt_cm=0.06, n_loop=lod["loop_n"], n_corner=0
        )
        parts.append((f"loop_{li}", lp, UV_SEC_A if li % 2 == 0 else UV_SEC_B, w_belt))

    if lod["name"] != "lod2":
        for ri, ddeg in enumerate((8.5, 13.0, 17.5, 22.0)):
            th = th_f + math.radians(ddeg)
            r_ro = float(eval_circ_prof(prof, th)) + gap_cm + thick_cm
            o = np.array([math.cos(th), math.sin(th), 0.0])
            sd = np.array([-math.sin(th), math.cos(th), 0.0])
            rot_r = np.stack([o, sd, up], 1)
            pos_r = np.array([cx, cy, z0]) + o * (r_ro + 0.22)
            riv = superellipsoid(pos_r, (0.32, 0.72, 0.72), e=0.45, nu=lod["rivet_u"], nv=lod["rivet_v"], basis=rot_r)
            parts.append((f"rivet_{ri}", riv, UV_HW_B, w_belt))

    return composite_mesh(parts)


def build_training_knee_pad(body, checker, lod, gap_cm=0.55):
    """Right knee pad fitted externally on male_04 right knee: dome cup + conformed backing + 2 closed straps."""
    rleg_tris = filter_body_tris(
        body,
        lambda bw, c: sum(w for b, w in bw.items() if any(k in b for k in ("R_Thigh", "R_Calf", "R_Foot"))) > 0.25,
        pred_bbox=lambda c: (c[0] < -1.0) and (15.0 <= c[2] <= 70.0),
    )
    p_thigh = joint_pos_cm(body, "R_Thigh")
    p_knee_fk = joint_pos_cm(body, "R_Calf")
    p_foot = joint_pos_cm(body, "R_Foot")
    leg_axis = p_thigh - p_foot
    leg_axis /= np.linalg.norm(leg_axis)
    leg_fwd = np.array([0.0, -1.0, 0.0])
    leg_fwd -= leg_axis * float(leg_fwd @ leg_axis)
    leg_fwd /= np.linalg.norm(leg_fwd)
    leg_side = np.cross(leg_axis, leg_fwd)

    knee_c = slice_centroid(rleg_tris, p_knee_fk, leg_axis)
    dz_strap = 4.1  # straps cleanly connect to upper & lower edges of conformed backing!

    def make_strap_at(dz):
        c_s = slice_centroid(rleg_tris, knee_c + leg_axis * dz, leg_axis)
        strap_w = 2.8
        rmax = None
        for off in np.linspace(-strap_w / 2.0, strap_w / 2.0, 5):
            raw = raycast_plane(rleg_tris, c_s + leg_axis * off, leg_fwd, leg_side, nb=72, max_r=13.0)
            rmax = raw if rmax is None else np.fmax(rmax, np.where(np.isnan(raw), 0.0, raw))
        prof = smooth_and_fill_profile(rmax, passes=2, pad=2)
        n_s = lod["strap_n"]
        ang = TAU * np.arange(n_s) / n_s
        r_b = eval_circ_prof(prof, ang)
        r_in = r_b + gap_cm
        r_mid = r_in + 0.24
        radials = np.cos(ang)[:, None] * leg_fwd[None, :] + np.sin(ang)[:, None] * leg_side[None, :]
        centers = c_s[None, :] + radials * r_mid[:, None]
        return c_s, prof, closed_band_loop(centers, leg_axis, radials,
                                           width_cm=strap_w, thick_cm=0.45,
                                           r_corner=0.14, n_corner=lod["sec_n"])

    c_up, prof_up, strap_up = make_strap_at(+dz_strap)
    c_lo, prof_lo, strap_lo = make_strap_at(-dz_strap)

    def knee_surf_r(s_side, t_axis):
        orig = knee_c + leg_side * s_side + leg_axis * t_axis
        d = raycast_plane(rleg_tris, orig, leg_fwd, leg_axis, nb=1, max_r=13.0)
        val = float(d[0])
        if np.isnan(val):
            orig2 = knee_c + leg_side * (s_side * 0.5) + leg_axis * t_axis
            d2 = raycast_plane(rleg_tris, orig2, leg_fwd, leg_axis, nb=1, max_r=13.0)
            val = float(d2[0]) if not np.isnan(d2[0]) else 8.0
        return val

    # Conformed curved backing pad spanning right into both upper & lower closed straps (height 10.2 cm -> connects cup & straps!)
    back_w, back_h, back_gap, back_thick = 7.4, 10.2, 0.55, 0.62
    backing = conformed_limb_backing(
        knee_c, leg_axis, leg_fwd, leg_side, knee_surf_r,
        width_side_cm=back_w, height_axis_cm=back_h, gap_cm=back_gap, thick_cm=back_thick,
        nu=lod["box_u"], nv=lod["box_v"]
    )
    r_max_footprint = max(knee_surf_r(s, t) for s in (-3.6, -1.8, 0.0, 1.8, 3.6) for t in (-4.0, 0.0, 4.0))
    r_patella = knee_surf_r(0.0, 0.0)
    cup_base = knee_c + leg_fwd * (max(r_patella, r_max_footprint) + back_gap + back_thick - 0.06)
    cup = dome_cup(cup_base, leg_fwd, leg_axis, R_cm=4.7, H_cm=2.8, thick_cm=0.45,
                   nu=lod["dome_u"], nv=lod["dome_v"])

    wfn = lambda p: _knee_weights(p, p_knee_fk, leg_axis)
    parts = [
        ("cup", cup, UV_MAIN, wfn),
        ("backing", backing, UV_SEC_A, wfn),
        ("strap_upper", strap_up, UV_SEC_B, wfn),
        ("strap_lower", strap_lo, UV_SEC_A, wfn),
    ]
    for bi, (c_s, prof_s) in enumerate(((c_up, prof_up), (c_lo, prof_lo))):
        th_out = -math.pi / 2.0  # outer right side (-X)
        r_out_s = float(eval_circ_prof(prof_s, th_out)) + gap_cm + 0.45
        rad_o = math.cos(th_out) * leg_fwd + math.sin(th_out) * leg_side
        tan_o = np.cross(leg_axis, rad_o)
        # Flat keeper buckle lying FLUSH against outer strap face (thin along rad_o, hugging strap width along leg_axis & tan_o!)
        rot_o = np.stack([rad_o, tan_o, leg_axis], 1)
        bk = superellipsoid(c_s + rad_o * (r_out_s + 0.20), (0.40, 1.25, 2.35), e=0.30,
                            nu=lod["box_u"], nv=lod["box_v"], basis=rot_o)
        parts.append((f"strap_buckle_{bi}", bk, UV_HW_A, wfn))
    return composite_mesh(parts), {"knee_center_cm": [round(float(x), 2) for x in knee_c],
                                    "patella_r_cm": round(r_patella, 2), "strap_gap_cm": gap_cm}


def _knee_weights(p_cm, p_knee_fk, leg_axis):
    dz = float((p_cm - p_knee_fk) @ leg_axis)
    t = float(np.clip(0.5 + dz / 7.5, 0.0, 1.0))
    t = t * t * (3.0 - 2.0 * t)
    return {"ValveBiped.Bip01_R_Thigh": max(t, 1e-5), "ValveBiped.Bip01_R_Calf": max(1.0 - t, 1e-5)}


def build_training_elbow_pad(body, checker, lod, gap_cm=0.50):
    """Left elbow pad fitted externally on male_04 left elbow (true 45-deg A-pose arm axis)."""
    larm_tris = filter_body_tris(
        body,
        lambda bw, c: sum(w for b, w in bw.items() if any(k in b for k in ("L_UpperArm", "L_Forearm", "L_Hand"))) > 0.25,
        pred_bbox=lambda c: c[0] > 14.0,
    )
    p_lua = joint_pos_cm(body, "L_UpperArm")
    p_lel_fk = joint_pos_cm(body, "L_Forearm")
    p_lha = joint_pos_cm(body, "L_Hand")
    arm_axis = p_lha - p_lua
    arm_axis /= np.linalg.norm(arm_axis)

    arm_post = np.array([0.0, 1.0, 0.0])
    arm_post -= arm_axis * float(arm_post @ arm_axis)
    arm_post /= np.linalg.norm(arm_post)
    arm_out = np.cross(arm_axis, arm_post)
    arm_out /= np.linalg.norm(arm_out)

    cup_dir = math.cos(math.radians(22.0)) * arm_post + math.sin(math.radians(22.0)) * arm_out
    cup_dir /= np.linalg.norm(cup_dir)
    cup_side = np.cross(arm_axis, cup_dir)
    cup_side /= np.linalg.norm(cup_side)

    elb_c = slice_centroid(larm_tris, p_lel_fk, arm_axis)
    ds_strap = 3.2

    def make_arm_strap(ds):
        c_s = slice_centroid(larm_tris, elb_c + arm_axis * ds, arm_axis)
        strap_w = 2.4
        rmax = None
        for off in np.linspace(-strap_w / 2.0, strap_w / 2.0, 5):
            raw = raycast_plane(larm_tris, c_s + arm_axis * off, cup_dir, cup_side, nb=72, max_r=10.0)
            rmax = raw if rmax is None else np.fmax(rmax, np.where(np.isnan(raw), 0.0, raw))
        prof = smooth_and_fill_profile(rmax, passes=2, pad=2)
        n_s = lod["strap_n"]
        ang = TAU * np.arange(n_s) / n_s
        r_b = eval_circ_prof(prof, ang)
        r_in = r_b + gap_cm
        r_mid = r_in + 0.22
        radials = np.cos(ang)[:, None] * cup_dir[None, :] + np.sin(ang)[:, None] * cup_side[None, :]
        centers = c_s[None, :] + radials * r_mid[:, None]
        return c_s, prof, closed_band_loop(centers, arm_axis, radials,
                                           width_cm=strap_w, thick_cm=0.44,
                                           r_corner=0.13, n_corner=lod["sec_n"])

    c_up, prof_up, strap_up = make_arm_strap(-ds_strap)
    c_lo, prof_lo, strap_lo = make_arm_strap(+ds_strap)

    def elbow_surf_r(s_side, t_axis):
        orig = elb_c + cup_side * s_side + arm_axis * t_axis
        d = raycast_plane(larm_tris, orig, cup_dir, arm_axis, nb=1, max_r=10.0)
        val = float(d[0])
        if np.isnan(val):
            orig2 = elb_c + cup_side * (s_side * 0.5) + arm_axis * t_axis
            d2 = raycast_plane(larm_tris, orig2, cup_dir, arm_axis, nb=1, max_r=10.0)
            val = float(d2[0]) if not np.isnan(d2[0]) else 5.2
        return val

    back_w, back_h, back_gap, back_thick = 6.2, 8.4, 0.45, 0.54
    backing = conformed_limb_backing(
        elb_c, arm_axis, cup_dir, cup_side, elbow_surf_r,
        width_side_cm=back_w, height_axis_cm=back_h, gap_cm=back_gap, thick_cm=back_thick,
        nu=lod["box_u"], nv=lod["box_v"]
    )
    r_max_elb = max(elbow_surf_r(s, t) for s in (-3.0, -1.5, 0.0, 1.5, 3.0) for t in (-3.5, 0.0, 3.5))
    r_olecr = elbow_surf_r(0.0, 0.0)
    cup_base = elb_c + cup_dir * (max(r_olecr, r_max_elb) + back_gap + back_thick - 0.05)
    cup = dome_cup(cup_base, cup_dir, arm_axis, R_cm=3.6, H_cm=2.3, thick_cm=0.40,
                   nu=lod["dome_u"], nv=lod["dome_v"])
    wfn = lambda p: _elbow_weights(p, elb_c, arm_axis)
    parts = [
        ("cup", cup, UV_MAIN, wfn),
        ("backing", backing, UV_SEC_A, wfn),
        ("strap_upper", strap_up, UV_SEC_B, wfn),
        ("strap_lower", strap_lo, UV_SEC_A, wfn),
    ]
    for bi, (c_s, prof_s) in enumerate(((c_up, prof_up), (c_lo, prof_lo))):
        th_o = math.pi / 2.0
        r_os = float(eval_circ_prof(prof_s, th_o)) + gap_cm + 0.42
        rad_o = math.cos(th_o) * cup_dir + math.sin(th_o) * cup_side
        tan_o = np.cross(arm_axis, rad_o)
        # Flat keeper buckle lying FLUSH against outer strap face
        rot_o = np.stack([rad_o, tan_o, arm_axis], 1)
        bk = superellipsoid(c_s + rad_o * (r_os + 0.20), (0.38, 1.15, 2.10), e=0.30,
                            nu=lod["box_u"], nv=lod["box_v"], basis=rot_o)
        parts.append((f"strap_buckle_{bi}", bk, UV_HW_A, wfn))
    return composite_mesh(parts), {"elbow_center_cm": [round(float(x), 2) for x in elb_c],
                                    "olecranon_r_cm": round(r_olecr, 2), "strap_gap_cm": gap_cm}


def _elbow_weights(p_cm, elb_c, arm_axis):
    ds = float((p_cm - elb_c) @ arm_axis)
    t_fore = float(np.clip(0.5 + ds / 6.5, 0.0, 1.0))
    t_fore = t_fore * t_fore * (3.0 - 2.0 * t_fore)
    return {"ValveBiped.Bip01_L_UpperArm": max(1.0 - t_fore, 1e-5), "ValveBiped.Bip01_L_Forearm": max(t_fore, 1e-5)}


def build_training_holster(body, waist, belt_gap_cm, belt_thick_cm, lod, drop_cm=17.0):
    """Training drop holster on right hip: 2 CLOSED belt loops around belt + 17.0 cm drop (in 10..18 cm)
    + sculpted contoured shell + flap + snap + closed-endcap external thigh tie-down strap at z=62 cm."""
    cx, cy, prof, _ = waist
    z0 = 90.25
    belt_h = 5.0
    th_h = math.radians(-164.0)  # 16 deg forward of pure right -X toward -Y
    dth = math.radians(12.5)

    z_th = 62.0
    rleg_tris = filter_body_tris(
        body,
        lambda bw, c: sum(w for b, w in bw.items() if any(k in b for k in ("R_Thigh", "R_Calf"))) > 0.5,
        pred_bbox=lambda c: (-16.0 <= c[0] <= 0.2) and (45.0 <= c[2] <= 68.0),
    )
    m_sl = (rleg_tris[:, :, 2].min(1) <= z_th + 1.3) & (rleg_tris[:, :, 2].max(1) >= z_th - 1.3)
    p_sl = rleg_tris[m_sl].reshape(-1, 3)
    th_cx = float(0.5 * (p_sl[:, 0].min() + p_sl[:, 0].max()))
    th_cy = float(0.5 * (p_sl[:, 1].min() + p_sl[:, 1].max()))
    e_out = np.array([-1.0, 0.0, 0.0])  # outward right (-X)
    e_fwd = np.array([0.0, -1.0, 0.0])  # forward (-Y)
    up = np.array([0.0, 0.0, 1.0])

    r_b_body = float(eval_circ_prof(prof, th_h))
    r_b_in = r_b_body + belt_gap_cm
    r_b_out = r_b_in + belt_thick_cm
    out_h = np.array([math.cos(th_h), math.sin(th_h), 0.0])
    side_h = np.cross(up, out_h)  # points FORWARD (-Y) at th_h=-164 deg
    rot_h = np.stack([out_h, side_h, up], 1)  # X_loc=out, Y_loc=fwd, Z_loc=up
    base_outer = np.array([cx, cy, z0]) + out_h * r_b_out

    def holster_weights(p):
        t_low = float(np.clip((87.5 - p[2]) / 9.5, 0.0, 1.0))
        t_low = t_low * t_low * (3.0 - 2.0 * t_low)
        w = {"ValveBiped.Bip01_Spine2": (1.0 - t_low) * 0.65,
             "ValveBiped.Bip01_Spine": (1.0 - t_low) * 0.35,
             "ValveBiped.Bip01_R_Thigh": t_low}
        return {k: v for k, v in w.items() if v > 1e-5}

    parts = []
    # 1) Two CLOSED belt loops encircling the belt completely
    for li, th_l in enumerate((th_h - dth, th_h + dth)):
        rb = float(eval_circ_prof(prof, th_l))
        lp = closed_belt_loop_on_waist(
            cx, cy, z0, rb + belt_gap_cm, rb + belt_gap_cm + belt_thick_cm + 0.10, belt_h + 0.20,
            theta_rad=th_l, width_tang_cm=2.4, thick_rad_cm=0.36,
            gap_around_belt_cm=0.06, n_loop=lod["loop_n"], n_corner=0
        )
        parts.append((f"belt_loop_{li}", lp, UV_SEC_A if li == 0 else UV_SEC_B, holster_weights))

    # 2) Contoured tactical drop-leg hanger shroud connecting the two closed belt loops down to the holster
    plate_ctr = base_outer + out_h * 0.55 - up * 3.2
    plate = superellipsoid(
        plate_ctr, (0.95, 6.8, 7.8), e=0.32, nu=lod["box_u"], nv=lod["box_v"], basis=rot_h
    )
    parts.append(("mount_plate", plate, UV_SEC_A, holster_weights))

    # 3) Sculpted holster shell (17.0 cm drop from z=88.05 -> bottom at z=71.05 cm, broad pistol profile!)
    shell_out_offset = 2.05
    hol_top_z = z0 - 2.2  # 88.05 cm
    hol_z_center = hol_top_z - drop_cm / 2.0  # 79.55 cm; bottom at 71.05 cm
    hol_ctr = np.array([cx, cy, hol_z_center]) + out_h * (r_b_out + shell_out_offset)
    # Slight forward cant (10 deg pitch around out_h) like a real military drop-leg holster
    cant = math.radians(-10.0)
    side_c = math.cos(cant) * side_h + math.sin(cant) * up
    up_c = -math.sin(cant) * side_h + math.cos(cant) * up
    rot_cant = np.stack([out_h, side_c, up_c], 1)
    # Broad realistic holster profile: 3.2 cm thick x 6.6 cm long front-to-back x 17.0 cm tall!
    hol_body = superellipsoid(
        hol_ctr, (3.2, 6.6, drop_cm), e=0.38, nu=lod["box_u"], nv=lod["box_v"], basis=rot_cant
    )
    parts.append(("holster_body", hol_body, UV_MAIN, holster_weights))

    # Upper molded flap covering holster throat
    flap_ctr = hol_ctr + up_c * (drop_cm / 2.0 - 1.0) + out_h * 1.10 + side_c * 0.35
    hol_flap = superellipsoid(
        flap_ctr, (1.25, 6.4, 4.8), e=0.30, nu=lod["box_u"], nv=lod["box_v"], basis=rot_cant
    )
    parts.append(("holster_flap", hol_flap, UV_MAIN, holster_weights))

    # Retention strap & snap stud on outer face
    ret_ctr = flap_ctr + out_h * 0.78 + side_c * 0.45 - up_c * 0.35
    ret_strap = superellipsoid(
        ret_ctr, (0.45, 2.0, 3.0), e=0.30, nu=lod["box_u"], nv=lod["box_v"], basis=rot_cant
    )
    parts.append(("retaining_strap", ret_strap, UV_SEC_B, holster_weights))
    if lod["name"] != "lod2":
        snap_stud = superellipsoid(
            ret_ctr + out_h * 0.32 - up_c * 0.65, (0.35, 1.15, 1.15), e=0.45,
            nu=lod["rivet_u"], nv=lod["rivet_v"], basis=rot_cant
        )
        parts.append(("snap_stud", snap_stud, UV_HW_A, holster_weights))

    # 4) External-wrap thigh tie-down arc strap WITH SOLID CLOSED END-CAPS at z = 62.0 cm
    hull = ConvexHull(p_sl[:, :2])
    hp = p_sl[hull.vertices, :2]
    n_full = 72
    k_arc = np.arange(-20, 21)
    ang_arc = TAU * k_arc / n_full
    rad_arc = np.cos(ang_arc)[:, None] * e_out[None, :] + np.sin(ang_arc)[:, None] * e_fwd[None, :]
    r_hull = np.array([float(np.max((hp - np.array([th_cx, th_cy])) @ rad_arc[i, :2])) for i in range(len(k_arc))])
    strap_w_th = 2.3
    gap_th = 0.72
    thick_th = 0.44
    n_arc = max(10, lod["strap_n"] // 2)
    idx_samp = np.linspace(0, len(k_arc) - 1, n_arc).astype(int)
    rad_s = rad_arc[idx_samp]
    r_in_s = r_hull[idx_samp] + gap_th
    ctr_s = np.array([th_cx, th_cy, z_th])[None, :] + rad_s * (r_in_s + thick_th / 2.0)[:, None]
    thigh_strap = closed_arc_strap(ctr_s, up, rad_s, width_cm=strap_w_th, thick_cm=thick_th,
                                   r_corner=0.13, n_corner=lod["sec_n"])

    # Integrated lower drop-shroud & thigh lug linking holster body cleanly to the thigh strap at z=62 cm
    hol_r_out_at_z = float((hol_ctr - np.array([th_cx, th_cy, z_th])) @ out_h)
    r_strap_outer_here = float(r_hull[int(round(math.atan2(out_h @ e_fwd, out_h @ e_out) % TAU / TAU * n_full)) % n_full]) + gap_th + thick_th
    r_bridge_pos = max(hol_r_out_at_z - 1.05, r_strap_outer_here + 0.85)
    # Broad contoured backing platform behind holster & lug (width 5.4 cm along side_h, height from holster down to thigh strap!)
    lug_bot = z_th - 0.6
    lug_top = hol_z_center - drop_cm / 2.0 + 2.2
    lug_h = lug_top - lug_bot
    lug_ctr = np.array([th_cx, th_cy, 0.5 * (lug_bot + lug_top)]) + out_h * r_bridge_pos + side_h * 0.35
    bridge = superellipsoid(lug_ctr, (1.65, 4.8, lug_h), e=0.32, nu=lod["box_u"], nv=lod["box_v"], basis=rot_h)
    # Compact horizontal strap connector tab at z=z_th linking bridge firmly into thigh strap
    tab_ctr = np.array([th_cx, th_cy, z_th]) + out_h * (r_bridge_pos - 0.35) + side_h * 0.20
    tie_tab = superellipsoid(tab_ctr, (2.3, 5.0, 2.1), e=0.30, nu=lod["box_u"], nv=lod["box_v"], basis=rot_h)

    parts.append(("thigh_strap", thigh_strap, UV_SEC_A, holster_weights))
    parts.append(("thigh_lug", bridge, UV_SEC_B, holster_weights))
    parts.append(("thigh_bridge", tie_tab, UV_SEC_B, holster_weights))

    return composite_mesh(parts), {
        "angle_deg": -164.0,
        "drop_cm": drop_cm,
        "belt_loop_angles_deg": [round(math.degrees(th_h - dth), 1), round(math.degrees(th_h + dth), 1)],
        "belt_r_out_cm": round(r_b_out, 2),
        "thigh_center_cm": [round(th_cx, 2), round(th_cy, 2), z_th],
        "thigh_strap_z_cm": z_th,
        "thigh_strap_arc_deg": [-100.0, 100.0],
        "thigh_strap_closed_endcaps": True,
        "thigh_strap_gap_cm": gap_th,
    }


# ==============================================================================
# 6. Strict Standalone QC Generator (USER_QC_RULES.md)
# ==============================================================================
def write_strict_qc(qc_dir, part_names):
    os.makedirs(qc_dir, exist_ok=True)
    lines = [
        "// Standalone Training Gear v2 (belt, knee_pad, elbow_pad, holster) fitted on male_04/body.smd",
        "// Strict USER_QC_RULES.md syntax; StudioMDL compilation to be run by user.",
        '$modelname "groennerland/training_gear_v2/training_gear_v2.mdl"',
        '$surfaceprop "cloth"',
        '$contents "solid"',
        '$cdmaterials ""',
        '$cdmaterials "models/groennerland/training_gear_v2/"',
        '$body "base_frame" "idle.smd"',
    ]
    for pname in part_names:
        lines += [
            f'$bodygroup "{pname}"',
            "{",
            "",
            f'studio "../parts/{pname}.smd"',
            "blank",
            "",
            "}",
        ]
    lines += [
        '$sequence "idle" "idle.smd" fps 1',
        "$illumposition 0 0 48",
        "$eyeposition 0 0 70",
        "",
        "$lod 25",
        "{",
        "",
    ]
    for pname in part_names:
        lines.append(f'replacemodel "../parts/{pname}.smd" "../parts/lod1/{pname}_lod1.smd"')
    lines += ["", "}", "", "$lod 55", "{", ""]
    for pname in part_names:
        lines.append(f'replacemodel "../parts/{pname}.smd" "../parts/lod2/{pname}_lod2.smd"')
    lines += ["", "}", ""]
    with open(os.path.join(qc_dir, "training_gear_v2.qc"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))

    for pname in part_names:
        plines = [
            f"// Standalone game-ready training gear part: {pname} (male_04 ValveBiped rig)",
            "// Strict USER_QC_RULES.md syntax; StudioMDL compilation to be run by user.",
            f'$modelname "groennerland/training_gear_v2/{pname}.mdl"',
            '$surfaceprop "cloth"',
            '$contents "solid"',
            '$cdmaterials ""',
            '$cdmaterials "models/groennerland/training_gear_v2/"',
            f'$body "{pname}" "../parts/{pname}.smd"',
            '$sequence "idle" "idle.smd" fps 1',
            "$illumposition 0 0 50",
            "$eyeposition 0 0 70",
            "",
            "$lod 25",
            "{",
            "",
            f'replacemodel "../parts/{pname}.smd" "../parts/lod1/{pname}_lod1.smd"',
            "",
            "}",
            "",
            "$lod 55",
            "{",
            "",
            f'replacemodel "../parts/{pname}.smd" "../parts/lod2/{pname}_lod2.smd"',
            "",
            "}",
            "",
        ]
        with open(os.path.join(qc_dir, f"{pname}.qc"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(plines))

    snip = ["// Strict USER_QC_RULES.md bodygroup snippet for male_04/army/field/model.qc (do NOT auto-apply)", ""]
    for pname in part_names:
        snip += [
            f'$bodygroup "training_{pname}"',
            "{",
            "",
            f'studio "{pname}.smd"',
            "blank",
            "",
            "}",
        ]
    snip.append("")
    with open(os.path.join(qc_dir, "male_04_dropin_bodygroups.qc.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(snip))


# ==============================================================================
# 7. Textured Software Renderer
# ==============================================================================
@njit(cache=False)
def raster_textured(sx, sy, depth, shade, uvs_tri, tex, img, zb):
    h, w = zb.shape
    th, tw, _ = tex.shape
    for t in range(sx.shape[0]):
        x0, x1, x2 = sx[t]
        y0, y1, y2 = sy[t]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            continue
        for y in range(max(int(np.floor(min(y0, y1, y2))), 0), min(int(np.ceil(max(y0, y1, y2))) + 1, h)):
            for x in range(max(int(np.floor(min(x0, x1, x2))), 0), min(int(np.ceil(max(x0, x1, x2))) + 1, w)):
                a = ((x1 - x) * (y2 - y) - (x2 - x) * (y1 - y)) / area
                b = ((x2 - x) * (y0 - y) - (x0 - x) * (y2 - y)) / area
                c = 1.0 - a - b
                if a < -1e-6 or b < -1e-6 or c < -1e-6:
                    continue
                d = a * depth[t, 0] + b * depth[t, 1] + c * depth[t, 2]
                if d < zb[y, x]:
                    zb[y, x] = d
                    uu = a * uvs_tri[t, 0, 0] + b * uvs_tri[t, 1, 0] + c * uvs_tri[t, 2, 0]
                    vv = a * uvs_tri[t, 0, 1] + b * uvs_tri[t, 1, 1] + c * uvs_tri[t, 2, 1]
                    txf = uu * (tw - 1)
                    tyf = (1.0 - vv) * (th - 1)
                    tx = int(txf) if txf >= 0.0 else 0
                    if tx >= tw:
                        tx = tw - 1
                    ty = int(tyf) if tyf >= 0.0 else 0
                    if ty >= th:
                        ty = th - 1
                    for k in range(3):
                        lit = a * shade[t, 0, k] + b * shade[t, 1, k] + c * shade[t, 2, k]
                        val = tex[ty, tx, k] * lit
                        img[y, x, k] = 255.0 if val > 255.0 else val


def render_textured(meshes, az, size, box=None, el=6.0, ss=2):
    P = np.concatenate([m[0] for m in meshes])
    N = np.concatenate([m[1] for m in meshes])
    a, e = np.radians(az), np.radians(el)
    fwd = np.array([-np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e)])
    right = np.cross(fwd, [0, 0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    W_, H_ = size[0] * ss, size[1] * ss
    u, v, d = P @ right, P @ up, P @ fwd
    if box is None:
        cu, cv = (u.min() + u.max()) / 2.0, (v.min() + v.max()) / 2.0
        scale = 0.88 * min(W_ / max(np.ptp(u), 1e-3), H_ / max(np.ptp(v), 1e-3))
    else:
        c = np.array(box[0], float)
        cu, cv, scale = c @ right, c @ up, H_ / box[1]
    nl = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    nl = np.where((nl @ fwd > 0)[..., None], -nl, nl)
    key = -fwd * 0.7 + up * 0.55 - right * 0.45
    key /= np.linalg.norm(key)
    fill = -fwd * 0.4 + right * 0.9
    fill /= np.linalg.norm(fill)
    lum = 0.42 + 0.62 * np.clip(nl @ key, 0, 1) + 0.22 * np.clip(nl @ fill, 0, 1)

    img = np.empty((H_, W_, 3))
    img[:] = R.BG
    zb = np.full((H_, W_), np.inf)

    off = 0
    for m in meshes:
        nm = len(m[0])
        u_t = u[off:off + nm]
        v_t = v[off:off + nm]
        d_t = d[off:off + nm]
        lum_t = lum[off:off + nm]
        sx = (u_t - cu) * scale + W_ / 2.0
        sy = H_ / 2.0 - (v_t - cv) * scale
        if m[4] is not None and m[3] is not None:
            shade = np.repeat(lum_t[..., None], 3, axis=2)
            raster_textured(sx, sy, d_t, shade, m[3], m[4], img, zb)
        else:
            C_t = m[2]
            shade = np.clip(C_t[:, None, :] * lum_t[..., None], 0, 255)
            R.raster(sx, sy, d_t, shade, img, zb)
        off += nm
    return Image.fromarray(img.astype(np.uint8)).resize(size, Image.LANCZOS)


def smd_to_textured_mesh(smd_path, tex_img=None, fallback_col=(80, 80, 80)):
    d = S.read_smd(smd_path)
    P, N, UV = [], [], []
    for _, vs in d["triangles"]:
        P.append([[float(x) for x in v[1:4]] for v in vs])
        N.append([[float(x) for x in v[4:7]] for v in vs])
        UV.append([[float(x) for x in v[7:9]] for v in vs])
    P = np.array(P, float)
    N = np.array(N, float)
    nl = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    UV = np.array(UV, float)
    C = np.tile(np.array(fallback_col, float), (len(P), 1))
    tex = np.asarray(tex_img.convert("RGB"), float) if tex_img is not None else None
    return (P, nl, C, UV, tex)


def draw_uv_sheet(parts_uv_info, tex_imgs, out_path):
    tile = 420
    rows = []
    for pname in ("belt", "knee_pad", "elbow_pad", "holster"):
        uv_list = parts_uv_info[pname]
        im_uv = Image.new("RGB", (tile, tile), (242, 243, 245))
        dr = ImageDraw.Draw(im_uv)
        for g in range(5):
            x = int(g * (tile - 40) / 4) + 20
            y = int(g * (tile - 40) / 4) + 20
            dr.line([(x, 20), (x, tile - 20)], fill=(215, 218, 222), width=1)
            dr.line([(20, y), (tile - 20, y)], fill=(215, 218, 222), width=1)
        for f, uv in uv_list:
            for tri in f:
                pts = [(20 + uv[k, 0] * (tile - 40), tile - 20 - uv[k, 1] * (tile - 40)) for k in tri]
                dr.polygon(pts, outline=(40, 90, 150))
        dr.text((10, 8), f"{pname} UV layout [0..1]", fill=(20, 20, 20), font=R.font(14))
        im_dif = tex_imgs[pname].convert("RGB").resize((tile, tile), Image.Resampling.LANCZOS)
        ImageDraw.Draw(im_dif).text((10, 8), f"{pname}.png (512x512 diffuse)", fill=(255, 255, 255), font=R.font(14))
        im_nrm = Image.open(tex_imgs[pname + "_normal"]).convert("RGB").resize((tile, tile), Image.Resampling.LANCZOS)
        ImageDraw.Draw(im_nrm).text((10, 8), f"{pname}_normal.png (512x512 normal)", fill=(20, 20, 20), font=R.font(14))
        rows.append([(f"{pname} UV", im_uv), (f"{pname} diffuse", im_dif), (f"{pname} normal", im_nrm)])
    R.sheet("training_v2 — UV atlases & procedural 512x512 textures (VMT + VTF 7.2)", rows, out_path)


def render_previews(body_smd_path, head_smd_path, out_dir, mat_dir, parts_info):
    os.makedirs(out_dir, exist_ok=True)
    body_m = R.mesh(body_smd_path, "body")
    head_m = R.mesh(head_smd_path, "head")
    body_tex = (body_m[0], body_m[1], body_m[2], None, None)
    head_tex = (head_m[0], head_m[1], head_m[2], None, None)
    base = [body_tex, head_tex]

    tex_map = {}
    lod0_m, lod1_m, lod2_m = {}, {}, {}
    for pname in ("belt", "knee_pad", "elbow_pad", "holster"):
        tex_map[pname] = Image.open(os.path.join(mat_dir, f"{pname}.png"))
        lod0_m[pname] = smd_to_textured_mesh(os.path.join(parts_info["parts_dir"], f"{pname}.smd"), tex_map[pname])
        lod1_m[pname] = smd_to_textured_mesh(os.path.join(parts_info["parts_dir"], "lod1", f"{pname}_lod1.smd"), tex_map[pname])
        lod2_m[pname] = smd_to_textured_mesh(os.path.join(parts_info["parts_dir"], "lod2", f"{pname}_lod2.smd"), tex_map[pname])

    full_set = base + [lod0_m["belt"], lod0_m["knee_pad"], lod0_m["elbow_pad"], lod0_m["holster"]]
    waist_box = (np.array([0.0, 0.0, 88.0 / CM]), 46.0)
    knee_box = (np.array([-9.1 / CM, 1.5 / CM, 39.6 / CM]), 30.0)
    elbow_box = (np.array([28.0 / CM, 5.5 / CM, 92.5 / CM]), 28.0)
    hol_box = (np.array([-11.0 / CM, 0.0, 79.0 / CM]), 48.0)
    rows_fit = [
        [("full fit male_04 az%d" % az, render_textured(full_set, az, (400, 440), (np.array([0, 0, 68.0 / CM]), 138.0), el=6))
         for az in (0, 45, 90, 180, 270, 315)],
        [("belt fit az%d" % az, render_textured(base + [lod0_m["belt"]], az, (400, 400), waist_box, el=8))
         for az in (0, 45, 90, 180, 270, 315)],
        [("knee_pad fit az%d" % az, render_textured(base + [lod0_m["knee_pad"]], az, (400, 400), knee_box, el=6))
         for az in (0, 45, 90, 180, 270, 315)],
        [("elbow_pad fit az%d" % az, render_textured(base + [lod0_m["elbow_pad"]], az, (400, 400), elbow_box, el=8))
         for az in (0, 45, 90, 180, 225, 315)],
        [("holster+belt fit az%d" % az, render_textured(base + [lod0_m["belt"], lod0_m["holster"]], az, (400, 400), hol_box, el=8))
         for az in (0, 120, 180, 225, 270, 315)],
    ]
    R.sheet("training_v2 — game-ready fit on real male_04/army/field/body.smd", rows_fit,
            os.path.join(out_dir, "fit_on_male_04.jpg"))

    rows_lod = []
    for pname, az, iso_az, box, el in (
        ("belt", 30, 30, waist_box, 10),
        ("knee_pad", 30, 45, knee_box, 8),
        ("elbow_pad", 145, 165, elbow_box, 10),
        ("holster", 225, 260, hol_box, 10),
    ):
        base_for_p = base + ([lod0_m["belt"]] if pname == "holster" else [])
        rows_lod.append([
            (f"{pname} LOD0 ({parts_info['tris'][pname]['lod0']} tris)",
             render_textured(base_for_p + [lod0_m[pname]], az, (420, 420), box, el=el)),
            (f"{pname} LOD1 ({parts_info['tris'][pname]['lod1']} tris)",
             render_textured(base_for_p + [lod1_m[pname]], az, (420, 420), box, el=el)),
            (f"{pname} LOD2 ({parts_info['tris'][pname]['lod2']} tris)",
             render_textured(base_for_p + [lod2_m[pname]], az, (420, 420), box, el=el)),
            (f"{pname} isolated LOD0",
             render_textured([lod0_m[pname]], iso_az, (420, 420), None, el=el)),
        ])
    R.sheet("training_v2 — LOD0 / LOD1 / LOD2 comparison (all manifold, 0 degenerate, clearance >= 0)", rows_lod,
            os.path.join(out_dir, "lods_comparison.jpg"))

    tex_imgs = {}
    for pname in ("belt", "knee_pad", "elbow_pad", "holster"):
        tex_imgs[pname] = tex_map[pname]
        tex_imgs[pname + "_normal"] = os.path.join(mat_dir, f"{pname}_normal.png")
    draw_uv_sheet(parts_info["uv_info"], tex_imgs, os.path.join(out_dir, "uv_and_textures.jpg"))


# ==============================================================================
# 8. Main Build & Assertion Pipeline
# ==============================================================================
def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--body", default="compile/v16/modelsrc/humans/male_04/army/field/body.smd")
    ap.add_argument("--head", default="compile/v16/modelsrc/humans/male_04/army/field/head.smd")
    ap.add_argument("--idle", default="compile/v16/modelsrc/humans/male_04/army/field/idle.smd")
    ap.add_argument("--out", default="training_v2")
    ap.add_argument("--render", default="training_v2/previews")
    ap.add_argument("--no-render", action="store_true")
    args = ap.parse_args()

    body_sha_before = sha256_file(args.body)
    out_dir = args.out
    parts_dir = os.path.join(out_dir, "parts")
    mat_dir = os.path.join(out_dir, "materials", "models", "groennerland", "training_gear_v2")
    qc_dir = os.path.join(out_dir, "qc")
    os.makedirs(os.path.join(parts_dir, "lod1"), exist_ok=True)
    os.makedirs(os.path.join(parts_dir, "lod2"), exist_ok=True)
    os.makedirs(qc_dir, exist_ok=True)

    body = read_body_smd(args.body)
    nodes_dict = body["smd"]["nodes"]
    frame0 = body["smd"]["frames"][min(body["smd"]["frames"])]
    checker_all = BodyClearanceChecker(body["tris_cm"])
    waist = measure_waist_envelope(body, z_mid=90.25, height_cm=5.0, nb=96)
    print(f"Measured male_04 waist (96-ray 5-slice envelope): r=[{waist[3].min():.2f}, {waist[3].max():.2f}] cm", flush=True)

    mat_reports = {pname: generate_gear_textures(mat_dir, pname, pname) for pname in ("belt", "knee_pad", "elbow_pad", "holster")}

    report = {
        "version": "training_gear_v2",
        "base_body": args.body,
        "base_body_sha256": body_sha_before,
        "body_bones": len(nodes_dict),
        "parts": {},
        "materials": mat_reports,
        "native_studiomdl_executed": False,
        "game_executed": False,
    }
    part_names = ["belt", "knee_pad", "elbow_pad", "holster"]
    uv_info_lod0 = {}
    tris_summary = {p: {} for p in part_names}

    for lod in LOD_SPECS:
        lod_name = lod["name"]
        dst_dir = parts_dir if lod_name == "lod0" else os.path.join(parts_dir, lod_name)
        suffix = "" if lod_name == "lod0" else f"_{lod_name}"

        built = {}
        v, f, uv, tags = build_training_belt(body, waist, lod, gap_cm=0.78, height_cm=5.0, thick_cm=1.0)
        built["belt"] = (v, f, uv, tags, {"gap_cm": 0.78, "height_cm": 5.0, "thick_cm": 1.0})

        (v, f, uv, tags), meta_k = build_training_knee_pad(body, checker_all, lod, gap_cm=0.55)
        built["knee_pad"] = (v, f, uv, tags, meta_k)

        (v, f, uv, tags), meta_e = build_training_elbow_pad(body, checker_all, lod, gap_cm=0.50)
        built["elbow_pad"] = (v, f, uv, tags, meta_e)

        (v, f, uv, tags), meta_h = build_training_holster(body, waist, 0.78, 1.0, lod, drop_cm=17.0)
        built["holster"] = (v, f, uv, tags, meta_h)

        for pname in part_names:
            verts_cm, faces, uvs, sub_tags, pmeta = built[pname]
            vnorms = compute_smooth_normals(verts_cm, faces)
            weights = eval_weights(verts_cm, sub_tags)
            mat_name = mat_reports[pname]["material"]
            qa = strict_mesh_qa(verts_cm, faces, uvs, weights, checker_all, nodes_dict)
            qa.update(pmeta)
            smd_path = os.path.join(dst_dir, f"{pname}{suffix}.smd")
            write_smd_real(smd_path, verts_cm, faces, [mat_name] * len(faces), nodes_dict, frame0, vnorms, uvs, weights)

            assert qa["non_manifold_edges"] == 0, (pname, lod_name, qa)
            assert qa["degenerate_tris"] == 0, (pname, lod_name, qa)
            assert qa["normals_outward"] and qa["volume_cm3"] > 0, (pname, lod_name, qa)
            assert qa["uv_in_0_1"] and qa["uv_degenerate_tris"] == 0, (pname, lod_name, qa)
            assert qa["weights_bad_bones"] == 0 and qa["weights_max_sum_err"] < 1e-4, (pname, lod_name, qa)
            assert qa["clearance_min_cm"] >= 0.0, (pname, lod_name, "BODY PENETRATION!", qa["clearance_min_cm"])
            if pname == "belt":
                assert 0.3 <= qa["clearance_min_cm"] <= 1.0, (pname, lod_name, qa["clearance_min_cm"])

            report["parts"].setdefault(pname, {})[lod_name] = dict(qa, file=os.path.relpath(smd_path, out_dir))
            tris_summary[pname][lod_name] = qa["tris"]
            if lod_name == "lod0":
                charts = []
                for tag, i0, i1, _ in sub_tags:
                    sf = [[k - i0 for k in t] for t in faces if i0 <= t[0] < i1]
                    charts.append((sf, uvs[i0:i1]))
                uv_info_lod0[pname] = charts
            print(
                f"  {pname:10s} {lod_name}: tris={qa['tris']:4d} nm={qa['non_manifold_edges']} "
                f"degen={qa['degenerate_tris']} vol={qa['volume_cm3']:6.1f} cm3 "
                f"clr=[{qa['clearance_min_cm']:+.3f}, {qa['clearance_max_cm']:+.2f}] cm",
                flush=True,
            )

    shutil.copy2(args.idle, os.path.join(qc_dir, "idle.smd"))
    write_strict_qc(qc_dir, part_names)
    assert sha256_file(args.body) == body_sha_before, "Base body.smd was modified!"

    report_path = os.path.join(out_dir, "report.json")
    with open(report_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)
    print("Wrote", report_path, flush=True)

    if not args.no_render:
        render_previews(args.body, args.head, args.render, mat_dir, {
            "parts_dir": parts_dir,
            "tris": tris_summary,
            "uv_info": uv_info_lod0,
        })
    print("TRAINING_GEAR_V2_COMPLETE", flush=True)


if __name__ == "__main__":
    main()
