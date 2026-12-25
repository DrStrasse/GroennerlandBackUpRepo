#!/usr/bin/env python3
"""Combat Gear v1 (male_04/army/field) — procedural method applied to combat belt & holster drop-mount.

Builds combat_gear_v1/ WITHOUT modifying compile/v16/ or source_assets/user_holster/holster.smd:
- Upper combat belt: external-wrap closed loop r(theta)=profile(theta)+gap (gap=0.65 cm in 3..10 mm),
  hollow front combat buckle (-Y), 5 closed belt loops / шлёвки, rivets, AND the 2 original front pouches
  (rigidly preserved whole pieces from compile/v16/.../part_belt.smd comps 3,4,5,6,8,9, shifted radially
  outward just enough to sit flush on the new external-wrap belt with clearance >= 0).
- Preserved lower unload strap (Z~76.3..81.5 cm): external-wrap closed loop r(theta)=profile(theta)+gap
  (gap=0.65 cm, h=5.2 cm, thick=0.9 cm, clearance_min >= 0) + closed front unload buckle (-Y) + 3 closed
  keeper loops. Also exports verbatim extracted original lower_unload_strap_orig_preserved.smd for reference.
- Combat holster drop-mount (подвес кобуры) on right hip:
  * 2 CLOSED belt loops completely encircling the upper combat belt (-162 deg & +162 deg).
  * Contoured hanger shroud + drop-leg cradle with 14.8 cm drop from belt center (in 10..18 cm range),
    strictly external to male_04/body.smd (clearance_min >= 0), cradling canonical USER HOLSTER.
- Canonical USER HOLSTER (source_assets/user_holster/holster.smd, 548 tris, SHA256 7db49483...) copied
  BYTE-FOR-BYTE UNTOUCHED into parts/user_holster_canonical.smd and used verbatim for fit-check renderings.
- Existing combat gear (part_vest, part_gear, part_helmet, body, head) untouched; NO knee/elbow pads added.
- Real 58-bone ValveBiped.* weights, clean [0..1] UVs, 512x512 PNG (alpha=255) + VTF 7.2 + VMT,
  LOD0/LOD1/LOD2, strict USER_QC_RULES.md QCs, qa.json & report.json, before/after renders.
"""
import argparse
import collections
import hashlib
import json
import math
import os
import shutil
import sys
import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy.spatial import ConvexHull

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_split_parts as R
import smdkit_v16 as S
import train_gear_v2 as T

CM = 1.905
TAU = 2.0 * math.pi

UV_MAIN  = (0.02, 0.04, 0.60, 0.96)
UV_HW_A  = (0.65, 0.54, 0.97, 0.96)
UV_HW_B  = (0.67, 0.58, 0.95, 0.92)
UV_SEC_A = (0.65, 0.04, 0.97, 0.46)
UV_SEC_B = (0.68, 0.08, 0.94, 0.42)

EXPECTED_USER_HOLSTER_SHA = "7db494838d05a92353e1707d845828ddb8ff3c99d5e2e83b98eea1ef010bf9c8"


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def connected_components_smd(smd_path):
    d = S.read_smd(smd_path)
    tris_pos = np.array([[[float(x) for x in v[1:4]] for v in vs] for _, vs in d["triangles"]], float)
    tris_nrm = np.array([[[float(x) for x in v[4:7]] for v in vs] for _, vs in d["triangles"]], float)
    key2id = {}
    parent = list(range(len(tris_pos)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    for ti, tri in enumerate(tris_pos):
        for v in tri:
            k = tuple(np.round(v, 4))
            if k in key2id:
                union(ti, key2id[k])
            else:
                key2id[k] = ti
    comps = collections.defaultdict(list)
    for ti in range(len(tris_pos)):
        comps[find(ti)].append(ti)
    comp_list = sorted(comps.values(), key=lambda x: -len(x))
    return d, tris_pos, tris_nrm, comp_list


def extract_pouch_mesh_rigid(tris_pos_su, comp_indices, waist_prof, cx, cy, z0, belt_gap_cm, belt_thick_cm):
    """Extract existing front belt pouch (rigid whole piece) from original part_belt.smd,
    compute minimal radial outward translation so it rests flush on the outer face of the new combat belt
    with clearance >= 0 against body.smd (zero vertex cutting or deformation!)."""
    # Collect triangles & weld vertices
    verts = []
    vmap = {}
    faces = []
    for ti in comp_indices:
        tri_ids = []
        for p_su in tris_pos_su[ti]:
            k = tuple(np.round(p_su, 5))
            if k not in vmap:
                vmap[k] = len(verts)
                verts.append(p_su * CM)
            tri_ids.append(vmap[k])
        faces.append(tri_ids)
    verts = np.array(verts, float)
    faces = [f for f in faces if len(set(f)) == 3]
    verts, faces = T.orient_outward(verts, faces)

    # Compute radial direction of pouch centroid relative to waist center (cx, cy)
    c = verts.mean(0)
    dx, dy = c[0] - cx, c[1] - cy
    r_dir = np.array([dx, dy, 0.0])
    r_dir /= np.linalg.norm(r_dir)
    ang = math.atan2(dy, dx)
    r_belt_out = float(T.eval_circ_prof(waist_prof, ang)) + belt_gap_cm + belt_thick_cm
    r_cur_min = float(((verts - np.array([cx, cy, 0.0])) @ r_dir).min())
    # Place backing face of pouch at r_belt_out - 0.15 (slight clean contact overlap with belt outer surface, well outside body!)
    target_r_min = max(r_belt_out - 0.15, r_cur_min + 0.25)
    shift_cm = max(0.0, target_r_min - r_cur_min)
    verts_shifted = verts + r_dir * shift_cm

    # Clean non-degenerate UV in [0..1] (linear combination of all 3 axes -> zero collinear UV collapse!)
    mn, mx = verts_shifted.min(0), verts_shifted.max(0)
    sp = np.maximum(mx - mn, 1e-4)
    loc = (verts_shifted - mn) / sp
    u_loc = np.clip(0.50 * loc[:, 0] + 0.35 * loc[:, 1] + 0.15 * loc[:, 2], 0.02, 0.98)
    v_loc = np.clip(0.15 * loc[:, 0] + 0.50 * loc[:, 1] + 0.35 * loc[:, 2], 0.02, 0.98)
    return verts_shifted, faces, np.stack([u_loc, v_loc], 1), r_dir * shift_cm


def generate_combat_textures(mat_dir, mat_name, style):
    """512x512 opaque (alpha=255) diffuse + normal PNG, VTF 7.2 (10 mips) & VertexLitGeneric VMT."""
    os.makedirs(mat_dir, exist_ok=True)
    N = 512
    rng = np.random.default_rng({"combat_belt": 501, "lower_unload_strap": 602, "combat_drop_mount": 703}[style])
    yy, xx = np.mgrid[:N, :N]
    u = xx / float(N)
    v = 1.0 - yy / float(N)

    albedo = np.zeros((N, N, 3), float)
    height = np.zeros((N, N), float)
    in_main = u < 0.63
    in_hw = (u >= 0.63) & (v >= 0.50)
    in_sec = (u >= 0.63) & (v < 0.50)

    grain = rng.normal(0.0, 1.0, (N, N))
    if style == "combat_belt":
        # Dark military olive-drab / dark-brown tactical webbing with heavy double-row stitching
        warp = 0.5 + 0.5 * np.cos(TAU * yy / 5.0)
        weft = 0.5 + 0.5 * np.cos(TAU * xx / 5.0)
        weave = 0.6 * warp + 0.4 * weft
        stitch_y = (np.abs(v - 0.13) < 0.014) | (np.abs(v - 0.87) < 0.014)
        stitch = stitch_y & (((xx // 10) % 2) == 0) & in_main
        base_col = np.array([76.0, 82.0, 66.0])  # dark tactical olive-drab webbing (readable on dark uniform!)
        albedo[in_main] = base_col + (weave[in_main, None] - 0.5) * 15.0 + grain[in_main, None] * 2.5
        albedo[stitch] = np.array([132.0, 134.0, 112.0])
        height[in_main] = 0.45 + 0.25 * weave[in_main]
        height[stitch] += 0.22
        # Dark parkerized gunmetal buckle & rivets
        brushed = rng.normal(0.0, 1.0, (N, 1)) * 2.2 + grain * 1.5
        albedo[in_hw] = np.array([112.0, 116.0, 120.0]) + brushed[in_hw, None]
        height[in_hw] = 0.55 + 0.02 * brushed[in_hw]
        # Slightly darker matte olive webbing for belt loops & pouches
        albedo[in_sec] = np.array([58.0, 63.0, 52.0]) + (weave[in_sec, None] - 0.5) * 13.0 + grain[in_sec, None] * 2.0
        height[in_sec] = 0.46 + 0.24 * weave[in_sec]
    elif style == "lower_unload_strap":
        # Military khaki-olive heavy canvas / webbing for lower unload strap
        warp = 0.5 + 0.5 * np.cos(TAU * yy / 6.0)
        weft = 0.5 + 0.5 * np.cos(TAU * xx / 6.0)
        weave = 0.55 * warp + 0.45 * weft
        stitch_y = (np.abs(v - 0.14) < 0.014) | (np.abs(v - 0.86) < 0.014)
        stitch = stitch_y & (((xx // 11) % 2) == 0) & in_main
        albedo[in_main] = np.array([74.0, 76.0, 60.0]) + (weave[in_main, None] - 0.5) * 15.0 + grain[in_main, None] * 2.5
        albedo[stitch] = np.array([124.0, 122.0, 102.0])
        height[in_main] = 0.45 + 0.28 * weave[in_main]
        height[stitch] += 0.22
        brushed = rng.normal(0.0, 1.0, (N, 1)) * 2.2 + grain * 1.5
        albedo[in_hw] = np.array([104.0, 107.0, 110.0]) + brushed[in_hw, None]
        height[in_hw] = 0.55 + 0.02 * brushed[in_hw]
        albedo[in_sec] = np.array([55.0, 58.0, 47.0]) + (weave[in_sec, None] - 0.5) * 12.0
        height[in_sec] = 0.46 + 0.22 * weave[in_sec]
    else:  # combat_drop_mount
        # Dark brown-black heavy duty holster leather & Cordura shroud
        pebble = 0.5 + 0.5 * np.sin(xx * 0.45) * np.cos(yy * 0.45)
        stitch_y = (np.abs(v - 0.11) < 0.012) | (np.abs(v - 0.89) < 0.012)
        stitch = stitch_y & (((xx // 9) % 2) == 0) & in_main
        albedo[in_main] = np.array([50.0, 44.0, 38.0]) + grain[in_main, None] * 3.5 + (pebble[in_main, None] - 0.5) * 6.0
        albedo[stitch] = np.array([105.0, 96.0, 82.0])
        height[in_main] = 0.50 + 0.08 * pebble[in_main] + 0.03 * grain[in_main]
        height[stitch] += 0.22
        albedo[in_hw] = np.array([116.0, 118.0, 122.0]) + grain[in_hw, None] * 2.5
        height[in_hw] = 0.58 + 0.02 * grain[in_hw]
        warp = 0.5 + 0.5 * np.cos(TAU * xx / 4.0)
        weft = 0.5 + 0.5 * np.cos(TAU * yy / 4.0)
        weave = 0.6 * warp + 0.4 * weft
        albedo[in_sec] = np.array([40.0, 42.0, 38.0]) + (weave[in_sec, None] - 0.5) * 11.0
        height[in_sec] = 0.45 + 0.25 * weave[in_sec]

    rgba = np.ones((N, N, 4), np.uint8)  # ALPHA = 255
    rgba[:, :, :3] = np.clip(albedo, 0, 255).astype(np.uint8)
    img_dif = Image.fromarray(rgba, "RGBA")

    dy, dx = np.gradient(height)
    strength = 1.6
    nx, ny, nz = -dx * strength, dy * strength, np.ones_like(dx)
    nlen = np.sqrt(nx * nx + ny * ny + nz * nz)
    nrgba = np.ones((N, N, 4), np.uint8)  # ALPHA = 255
    nrgba[:, :, 0] = np.clip((nx / nlen * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    nrgba[:, :, 1] = np.clip((ny / nlen * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    nrgba[:, :, 2] = np.clip((nz / nlen * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    img_nrm = Image.fromarray(nrgba, "RGBA")

    dif_png = os.path.join(mat_dir, f"{mat_name}.png")
    nrm_png = os.path.join(mat_dir, f"{mat_name}_normal.png")
    img_dif.save(dif_png)
    img_nrm.save(nrm_png)
    dif_vtf = T.write_vtf72(os.path.join(mat_dir, f"{mat_name}.vtf"), img_dif, is_normal=False)
    nrm_vtf = T.write_vtf72(os.path.join(mat_dir, f"{mat_name}_normal.vtf"), img_nrm, is_normal=True)

    vmt_path = os.path.join(mat_dir, f"{mat_name}.vmt")
    vmt_text = "\n".join([
        '"VertexLitGeneric"',
        "{",
        f'    "$basetexture" "models/groennerland/combat_gear_v1/{mat_name}"',
        f'    "$bumpmap" "models/groennerland/combat_gear_v1/{mat_name}_normal"',
        '    "$model" "1"',
        '    "$phong" "0"',
        "}",
        "",
    ])
    with open(vmt_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(vmt_text)
    return {
        "material": f"models/groennerland/combat_gear_v1/{mat_name}",
        "vmt": os.path.basename(vmt_path),
        "diffuse_png": os.path.basename(dif_png),
        "diffuse_vtf": dif_vtf,
        "normal_png": os.path.basename(nrm_png),
        "normal_vtf": nrm_vtf,
    }


def measure_lower_unload_envelope(body, cx, cy, z_mid=79.55, height_cm=5.2, nb=96):
    torso_tris = T.filter_body_tris(
        body,
        lambda bw, c: (
            sum(w for b, w in bw.items() if any(k in b for k in ("Pelvis", "Spine", "Thigh", "Hip"))) >
            sum(w for b, w in bw.items() if any(k in b for k in ("UpperArm", "Forearm", "Hand", "Ulna", "Wrist", "Finger")))
            and sum(w for b, w in bw.items() if any(k in b for k in ("Pelvis", "Spine", "Thigh", "Hip"))) > 0.25
        ),
        pred_bbox=lambda c: 71.0 <= c[2] <= 86.0,
    )
    e1, e2 = np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])
    slices = np.linspace(z_mid - height_cm / 2.0, z_mid + height_cm / 2.0, 5)
    raws = [T.raycast_plane(torso_tris, np.array([cx, cy, z]), e1, e2, nb=nb, max_r=22.0) for z in slices]
    raw_max = np.nanmax(np.vstack(raws), axis=0)
    prof = T.smooth_and_fill_profile(raw_max, passes=2, pad=3)
    return cx, cy, prof, raw_max


def build_upper_combat_belt(body, waist, orig_pb, orig_comps, lod, gap_cm=0.65, height_cm=5.0, thick_cm=1.0):
    """External-wrap upper combat belt with closed front combat buckle (-Y), 5 closed loops (шлёвки),
    rivets, AND rigidly preserved original front belt pouches (c3,5,8 right + c4,6,9 left)."""
    cx, cy, prof, _ = waist
    z0 = 90.25
    n = lod["belt_n"]
    ang = TAU * np.arange(n) / n
    r_body = T.eval_circ_prof(prof, ang)
    r_in = r_body + gap_cm
    r_mid = r_in + thick_cm / 2.0
    centers = np.stack([cx + np.cos(ang) * r_mid, cy + np.sin(ang) * r_mid, np.full(n, z0)], 1)
    radials = np.stack([np.cos(ang), np.sin(ang), np.zeros(n)], 1)
    belt_band = T.closed_band_loop(centers, np.array([0.0, 0.0, 1.0]), radials,
                                   width_cm=height_cm, thick_cm=thick_cm,
                                   r_corner=0.18, n_corner=lod["sec_n"])

    th_f = -math.pi / 2.0  # front = -Y
    r_f_out = float(T.eval_circ_prof(prof, th_f)) + gap_cm + thick_cm
    out_f = np.array([math.cos(th_f), math.sin(th_f), 0.0])
    side_f = np.array([-math.sin(th_f), math.cos(th_f), 0.0])
    up = np.array([0.0, 0.0, 1.0])
    w_belt = lambda p: {"ValveBiped.Bip01_Spine2": 0.70, "ValveBiped.Bip01_Spine1": 0.30}
    parts = [("belt_strap", belt_band, UV_MAIN, w_belt)]

    # Sturdy closed tactical combat buckle at front (-Y): outer frame + center bar + prong
    bk_ctr = np.array([cx, cy, z0]) + out_f * (r_f_out + 0.48)
    buckle_frame = T.closed_hollow_frame(
        bk_ctr, out_f, side_f, up,
        size_out=0.95, size_side=5.6, size_up=5.9, bar_rad=0.40, n_corner=lod["sec_n"]
    )
    rot_bk = np.stack([out_f, side_f, up], 1)
    center_bar = T.superellipsoid(bk_ctr + out_f * 0.04, (0.62, 0.85, 5.1), e=0.30,
                                  nu=lod["box_u"], nv=lod["box_v"], basis=rot_bk)
    prong = T.superellipsoid(bk_ctr + out_f * 0.14 + side_f * 0.95, (0.45, 3.9, 0.78), e=0.32,
                             nu=lod["box_u"], nv=lod["box_v"], basis=rot_bk)
    parts.append(("buckle_frame", buckle_frame, UV_HW_A, w_belt))
    parts.append(("buckle_bar", center_bar, UV_HW_B, w_belt))
    parts.append(("buckle_prong", prong, UV_HW_B, w_belt))

    # 5 CLOSED belt loops / шлёвки encircling the upper combat belt
    loop_angles_deg = [-90.0 - 34.0, -90.0 + 34.0, 32.0, 148.0, 90.0]
    for li, deg in enumerate(loop_angles_deg):
        th = math.radians(deg)
        rb = float(T.eval_circ_prof(prof, th))
        r_bi = rb + gap_cm
        r_bo = r_bi + thick_cm + 0.16
        lp = T.closed_belt_loop_on_waist(
            cx, cy, z0, r_bi, r_bo, height_cm + 0.30,
            theta_rad=th, width_tang_cm=1.45, thick_rad_cm=0.34,
            gap_around_belt_cm=0.06, n_loop=lod["loop_n"], n_corner=0
        )
        parts.append((f"belt_loop_{li}", lp, UV_SEC_A if li % 2 == 0 else UV_SEC_B, w_belt))

    if lod["name"] != "lod2":
        for ri, ddeg in enumerate((10.0, 15.0, 20.0)):
            th = th_f + math.radians(ddeg)
            r_ro = float(T.eval_circ_prof(prof, th)) + gap_cm + thick_cm
            o = np.array([math.cos(th), math.sin(th), 0.0])
            sd = np.array([-math.sin(th), math.cos(th), 0.0])
            rot_r = np.stack([o, sd, up], 1)
            pos_r = np.array([cx, cy, z0]) + o * (r_ro + 0.22)
            riv = T.superellipsoid(pos_r, (0.32, 0.75, 0.75), e=0.45,
                                   nu=lod["rivet_u"], nv=max(5, lod["rivet_v"] + 1), basis=rot_r)
            parts.append((f"rivet_{ri}", riv, UV_HW_B, w_belt))

    # Preserve 2 existing front belt pouches rigidly (comps 3,5,8 right & comps 4,6,9 left -> 364 tris total)
    _, orig_tris_pos, _, _ = orig_pb
    pouch_meta = {}
    for side_name, comp_ids in (("front_pouch_right", (3, 5, 8)), ("front_pouch_left", (4, 6, 9))):
        tis = []
        for ci in comp_ids:
            tis.extend(orig_comps[ci])
        if lod["name"] == "lod0":
            vp, fp, uvp, shift_vec = extract_pouch_mesh_rigid(orig_tris_pos, tis, prof, cx, cy, z0, gap_cm, thick_cm)
            parts.append((side_name, (vp, fp, uvp), UV_SEC_A if "right" in side_name else UV_SEC_B, w_belt))
            pouch_meta[side_name] = {
                "source_comps": list(comp_ids),
                "tris": len(fp),
                "rigid_translation_cm": [round(float(x), 3) for x in shift_vec],
                "rigid_translation_mm": round(float(np.linalg.norm(shift_vec) * 10.0), 2),
            }
        else:
            # Lower-poly LOD bounding shell preserving exact pouch position & volume (pushed slightly outward so >= +0.3 cm clear!)
            vp, fp, uvp, shift_vec = extract_pouch_mesh_rigid(orig_tris_pos, tis, prof, cx, cy, z0, gap_cm, thick_cm)
            mn, mx = vp.min(0), vp.max(0)
            ctr = 0.5 * (mn + mx)
            sz = np.maximum(mx - mn, 0.5)
            r_out_u = shift_vec / max(float(np.linalg.norm(shift_vec)), 1e-6)
            shell = T.superellipsoid(ctr + r_out_u * 0.55, (0.55, sz[1] * 0.88, sz[2] * 0.92), e=0.30, nu=lod["box_u"], nv=lod["box_v"])
            parts.append((side_name, shell, UV_SEC_A if "right" in side_name else UV_SEC_B, w_belt))

    return T.composite_mesh(parts), pouch_meta


def build_lower_unload_strap(waist_lo, lod, gap_cm=0.65, height_cm=5.2, thick_cm=0.9):
    """Preserved lower unload strap around hips (Z~76.9..82.1 cm): closed external-wrap band + front buckle (-Y) + 3 closed keeper loops."""
    cx, cy, prof_lo, _ = waist_lo
    z0 = 79.55
    n = lod["belt_n"]
    ang = TAU * np.arange(n) / n
    r_body = T.eval_circ_prof(prof_lo, ang)
    r_in = r_body + gap_cm
    r_mid = r_in + thick_cm / 2.0
    centers = np.stack([cx + np.cos(ang) * r_mid, cy + np.sin(ang) * r_mid, np.full(n, z0)], 1)
    radials = np.stack([np.cos(ang), np.sin(ang), np.zeros(n)], 1)
    strap_band = T.closed_band_loop(centers, np.array([0.0, 0.0, 1.0]), radials,
                                    width_cm=height_cm, thick_cm=thick_cm,
                                    r_corner=0.16, n_corner=lod["sec_n"])

    th_f = -math.pi / 2.0  # front = -Y (matches original c15 lower unload buckle position!)
    r_f_out = float(T.eval_circ_prof(prof_lo, th_f)) + gap_cm + thick_cm
    out_f = np.array([math.cos(th_f), math.sin(th_f), 0.0])
    side_f = np.array([-math.sin(th_f), math.cos(th_f), 0.0])
    up = np.array([0.0, 0.0, 1.0])
    w_lo = lambda p: {"ValveBiped.Bip01_Pelvis": 0.65, "ValveBiped.Bip01_Spine": 0.35}
    parts = [("unload_strap_band", strap_band, UV_MAIN, w_lo)]

    bk_ctr = np.array([cx, cy, z0]) + out_f * (r_f_out + 0.42)
    lo_buckle = T.closed_hollow_frame(
        bk_ctr, out_f, side_f, up,
        size_out=0.85, size_side=4.8, size_up=5.5, bar_rad=0.36, n_corner=lod["sec_n"]
    )
    rot_bk = np.stack([out_f, side_f, up], 1)
    lo_bar = T.superellipsoid(bk_ctr + out_f * 0.06, (0.52, 0.80, 4.8), e=0.30,
                              nu=lod["box_u"], nv=lod["box_v"], basis=rot_bk)
    parts.append(("unload_buckle_frame", lo_buckle, UV_HW_A, w_lo))
    parts.append(("unload_buckle_bar", lo_bar, UV_HW_B, w_lo))

    # 3 CLOSED keeper loops around lower unload strap
    for li, deg in enumerate((-45.0, 45.0, 90.0)):
        th = math.radians(deg)
        rb = float(T.eval_circ_prof(prof_lo, th))
        lp = T.closed_belt_loop_on_waist(
            cx, cy, z0, rb + gap_cm, rb + gap_cm + thick_cm + 0.14, height_cm + 0.25,
            theta_rad=th, width_tang_cm=1.40, thick_rad_cm=0.32,
            gap_around_belt_cm=0.06, n_loop=lod["loop_n"], n_corner=0
        )
        parts.append((f"unload_keeper_{li}", lp, UV_SEC_A if li % 2 == 0 else UV_SEC_B, w_lo))

    return T.composite_mesh(parts), {
        "z_center_cm": z0,
        "height_cm": height_cm,
        "thick_cm": thick_cm,
        "gap_cm": gap_cm,
        "buckle_front_angle_deg": -90.0,
        "keeper_angles_deg": [-45.0, 45.0, 90.0],
    }


def build_combat_holster_drop_mount(body, waist, lod, belt_gap_cm=0.78, belt_thick_cm=1.0, drop_cm=14.8):
    """Right-hip combat holster drop-mount (подвес кобуры) engineered for canonical untouched USER HOLSTER:
    - 2 CLOSED belt loops completely encircling the upper combat belt at +162 deg (rear-right) and -162 deg (front-right).
    - Contoured external hanger shroud & lower retention cradle with 14.8 cm drop from belt center (in 10..18 cm!),
      strictly external to male_04/body.smd (clearance_min >= 0), positioning the cradle to support canonical USER HOLSTER
      without ever modifying USER HOLSTER or clipping body.smd."""
    cx, cy, prof, _ = waist
    z0 = 90.25
    belt_h = 5.0
    # Symmetrically centered around pure right (-X, +/-180 deg): rear-right +162 deg & front-right -162 deg (32 deg span!)
    th_rear = math.radians(162.0)
    th_front = math.radians(-162.0)
    th_mid = math.pi  # pure right (-X)
    up = np.array([0.0, 0.0, 1.0])
    out_r = np.array([-1.0, 0.0, 0.0])  # outward right (-X)
    fwd_r = np.array([0.0, -1.0, 0.0])  # forward (-Y)
    rot_r = np.stack([out_r, fwd_r, up], 1)

    # Measure true hip/tunic outer radius along right side for Z in [72, 92] so shroud & cradle stay strictly >= +0.35 cm clear of body!
    hip_tris = T.filter_body_tris(
        body,
        lambda bw, c: (
            sum(w for b, w in bw.items() if any(k in b for k in ("Pelvis", "Spine", "Thigh", "Hip"))) >
            sum(w for b, w in bw.items() if any(k in b for k in ("UpperArm", "Forearm", "Hand", "Ulna", "Wrist")))
            and sum(w for b, w in bw.items() if any(k in b for k in ("Pelvis", "Spine", "Thigh", "Hip"))) > 0.25
        ),
        pred_bbox=lambda c: c[0] < -4.0 and 68.0 <= c[2] <= 96.0,
    )
    e1, e2 = np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])

    def max_right_radius(z_lo, z_hi, ang_min_deg, ang_max_deg):
        zs = np.linspace(z_lo, z_hi, 5)
        rmax = 0.0
        for z in zs:
            m = (hip_tris[:, :, 2].min(1) <= z + 1.0) & (hip_tris[:, :, 2].max(1) >= z - 1.0)
            if not m.any():
                continue
            raw = T.raycast_plane(hip_tris[m], np.array([cx, cy, z]), e1, e2, nb=96, max_r=20.0)
            for deg in np.linspace(ang_min_deg, ang_max_deg, 13):
                idx = int(round(math.radians(deg) % TAU / TAU * 96)) % 96
                if not np.isnan(raw[idx]):
                    rmax = max(rmax, float(raw[idx]))
        return rmax

    r_belt_at_hip = max(float(T.eval_circ_prof(prof, th_rear)), float(T.eval_circ_prof(prof, th_mid)), float(T.eval_circ_prof(prof, th_front))) + belt_gap_cm + belt_thick_cm
    r_hip_upper = max_right_radius(81.0, 91.5, -178.0, -152.0)
    r_hip_lower = max_right_radius(73.5, 82.5, -175.0, -155.0)

    # Ensure shroud inner surface is strictly outside BOTH the belt outer face AND body hip/tunic (>= +0.45 cm clear!)
    shroud_thick = 0.95
    r_shroud_upper_in = max(r_belt_at_hip + 0.12, r_hip_upper + 0.80)
    r_shroud_lower_in = max(r_shroud_upper_in - 0.25, r_hip_lower + 0.80)
    r_shroud_mid_in = 0.5 * (r_shroud_upper_in + r_shroud_lower_in)

    def drop_weights(p):
        t_low = float(np.clip((88.0 - p[2]) / 10.0, 0.0, 1.0))
        t_low = t_low * t_low * (3.0 - 2.0 * t_low)
        w = {
            "ValveBiped.Bip01_Spine2": (1.0 - t_low) * 0.65,
            "ValveBiped.Bip01_Spine": (1.0 - t_low) * 0.35,
            "ValveBiped.Bip01_R_Thigh": t_low,
        }
        return {k: v for k, v in w.items() if v > 1e-5}

    parts = []
    # 1) Two CLOSED belt loops completely encircling the upper combat belt
    for li, th_l in enumerate((th_rear, th_front)):
        rb = float(T.eval_circ_prof(prof, th_l))
        lp = T.closed_belt_loop_on_waist(
            cx, cy, z0, rb + belt_gap_cm, rb + belt_gap_cm + belt_thick_cm + 0.18, belt_h + 0.25,
            theta_rad=th_l, width_tang_cm=2.4, thick_rad_cm=0.38,
            gap_around_belt_cm=0.10, n_loop=lod["loop_n"], n_corner=0
        )
        parts.append((f"holster_belt_loop_{li}", lp, UV_SEC_A if li == 0 else UV_SEC_B, drop_weights))

    # 2) Contoured tactical hanger shroud descending from belt loops (z=92.0) down 14.8 cm to z=75.45 cm
    # Drop measurement: belt center z0=90.25 -> cradle center/bottom z_bot = 75.45 cm (drop = 14.80 cm in [10..18]!)
    z_top_shroud = z0 + 1.85
    z_bot_shroud = z0 - drop_cm  # 75.45 cm (drop from belt center = 14.80 cm!)
    shroud_h = z_top_shroud - z_bot_shroud
    shroud_z_ctr = 0.5 * (z_top_shroud + z_bot_shroud)
    # Follow slight forward offset toward USER HOLSTER (which spans Y=-5.76..+7.74, center Y~+1.0 -> dy=+0.3)
    shroud_ctr = np.array([cx, cy, shroud_z_ctr]) + out_r * (r_shroud_mid_in + shroud_thick / 2.0) + fwd_r * (-0.25)
    shroud = T.superellipsoid(
        shroud_ctr, (shroud_thick, 8.4, shroud_h), e=0.30, nu=lod["box_u"], nv=lod["box_v"], basis=rot_r
    )
    parts.append(("drop_mount_shroud", shroud, UV_MAIN, drop_weights))

    # 3) Upper mounting saddle & reinforcement bridge linking the 2 closed belt loops firmly to the shroud
    sad_ctr = np.array([cx, cy, z0 - 0.8]) + out_r * (r_shroud_upper_in + 0.25) + fwd_r * (-0.25)
    saddle = T.superellipsoid(
        sad_ctr, (1.35, 8.2, 3.6), e=0.32, nu=lod["box_u"], nv=lod["box_v"], basis=rot_r
    )
    parts.append(("drop_mount_saddle", saddle, UV_SEC_A, drop_weights))

    # 4) Sleek lower holster retention cradle & strap lug at z = z_bot_shroud + 1.2 cm
    # Engineered so its outer profile (~17.1 cm) aligns flush with canonical USER HOLSTER (r_max=16.72 cm)
    # instead of protruding past it!
    cradle_z = z_bot_shroud + 1.4  # ~76.85 cm
    cradle_r_in = max(r_hip_lower + 0.78, r_shroud_lower_in)
    cradle_thick = max(1.2, min(2.2, 17.05 - cradle_r_in))
    cradle_ctr = np.array([cx, cy, cradle_z]) + out_r * (cradle_r_in + cradle_thick / 2.0) + fwd_r * (-0.35)
    cradle = T.superellipsoid(
        cradle_ctr, (cradle_thick, 5.2, 3.2), e=0.30, nu=lod["box_u"], nv=lod["box_v"], basis=rot_r
    )
    parts.append(("drop_mount_cradle", cradle, UV_MAIN, drop_weights))

    # Sleek horizontal retention strap cradling lower body of USER HOLSTER (flush at r ~ 16.9..17.3 cm!)
    r_ret_band = max(cradle_r_in + cradle_thick + 0.20, 16.95)
    ret_band_ctr = np.array([cx, cy, cradle_z + 1.1]) + out_r * r_ret_band + fwd_r * (-0.35)
    ret_band = T.superellipsoid(
        ret_band_ctr, (0.50, 5.4, 1.9), e=0.28, nu=lod["box_u"], nv=lod["box_v"], basis=rot_r
    )
    parts.append(("holster_retention_band", ret_band, UV_SEC_B, drop_weights))
    if lod["name"] != "lod2":
        for si, dy_s in enumerate((-1.6, 1.6)):
            stud = T.superellipsoid(
                ret_band_ctr + out_r * 0.36 + fwd_r * dy_s, (0.30, 0.90, 0.90), e=0.45,
                nu=lod["rivet_u"], nv=max(5, lod["rivet_v"] + 1), basis=rot_r
            )
            parts.append((f"retention_stud_{si}", stud, UV_HW_A, drop_weights))

    return T.composite_mesh(parts), {
        "belt_loop_angles_deg": [162.0, -162.0],
        "belt_loops_closed": True,
        "drop_from_belt_center_cm": drop_cm,
        "z_belt_center_cm": z0,
        "z_shroud_bottom_cm": round(z_bot_shroud, 2),
        "z_holster_retention_cm": round(cradle_z, 2),
        "r_shroud_upper_in_cm": round(r_shroud_upper_in, 2),
        "r_shroud_lower_in_cm": round(r_shroud_lower_in, 2),
    }


def extract_verbatim_smd_subcomponents(orig_pb, comp_ids):
    """Extract verbatim triangles from original part_belt.smd (for reference preservation, no vertex edits)."""
    d = orig_pb[0]
    out = []
    for ci in comp_ids:
        for ti in orig_pb[3][ci]:
            out.append(d["triangles"][ti])
    return out


def write_verbatim_smd_subset(path, orig_d, tri_list):
    lines = ["version 1", "nodes"]
    for i in sorted(orig_d["nodes"]):
        n, p = orig_d["nodes"][i]
        lines.append(f'{i} "{n}" {p}')
    lines += ["end", "skeleton", "time 0"]
    frame0 = orig_d["frames"][min(orig_d["frames"])]
    for i in sorted(orig_d["nodes"]):
        lines.append(f"{i} " + " ".join(f"{x:.9f}" for x in frame0[i]))
    lines.append("end")
    lines.append("triangles")
    for mat, vs in tri_list:
        lines.append(mat)
        for v in vs:
            lines.append(" ".join(str(x) for x in v))
    lines.append("end")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def write_combat_qcs(qc_dir, part_names):
    os.makedirs(qc_dir, exist_ok=True)
    # 1) Full combined combat belt + lower unload strap + holster drop-mount bodygroups
    lines = [
        "// Combat Gear v1 (male_04/army/field) — strict USER_QC_RULES.md syntax",
        "// StudioMDL compilation to be run by user.",
        '$modelname "groennerland/combat_gear_v1/combat_gear_v1.mdl"',
        '$surfaceprop "cloth"',
        '$contents "solid"',
        '$cdmaterials ""',
        '$cdmaterials "models/groennerland/combat_gear_v1/"',
        '$cdmaterials "models/groennerland/humans/male_04/army/field/"',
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
        'replacemodel "../parts/combat_belt_only.smd" "../parts/lod1/combat_belt_only_lod1.smd"',
        'replacemodel "../parts/lower_unload_strap.smd" "../parts/lod1/lower_unload_strap_lod1.smd"',
        'replacemodel "../parts/combat_drop_mount.smd" "../parts/lod1/combat_drop_mount_lod1.smd"',
        "",
        "}",
        "",
        "$lod 55",
        "{",
        "",
        'replacemodel "../parts/combat_belt_only.smd" "../parts/lod2/combat_belt_only_lod2.smd"',
        'replacemodel "../parts/lower_unload_strap.smd" "../parts/lod2/lower_unload_strap_lod2.smd"',
        'replacemodel "../parts/combat_drop_mount.smd" "../parts/lod2/combat_drop_mount_lod2.smd"',
        "",
        "}",
        "",
    ]
    with open(os.path.join(qc_dir, "combat_gear_v1.qc"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))

    # 2) Drop-in QC snippet for male_04/army/field/model.qc (does NOT touch compile/v16!)
    snip = [
        "// Strict USER_QC_RULES.md drop-in replacement / addition snippet for male_04/army/field/model.qc",
        "// Replace `studio \"part_belt.smd\"` inside $bodygroup \"belt\" ONLY if approved by user.",
        "// Canonical USER HOLSTER is untouched and listed as an optional separate bodygroup.",
        "",
        '$bodygroup "belt"',
        "{",
        "",
        'studio "combat_belt_and_dropmount.smd"',
        "blank",
        "",
        "}",
        '$bodygroup "user_holster_canonical"',
        "{",
        "",
        'studio "user_holster_canonical.smd"',
        "blank",
        "",
        "}",
        "",
    ]
    with open(os.path.join(qc_dir, "male_04_dropin_belt_replacement.qc.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(snip))

    # 3) Individual standalone QCs
    for pname in ("combat_belt_only", "lower_unload_strap", "combat_drop_mount", "combat_belt_and_dropmount"):
        plines = [
            f"// Standalone Combat Gear v1 part: {pname} (male_04 ValveBiped rig)",
            "// Strict USER_QC_RULES.md syntax; StudioMDL compilation to be run by user.",
            f'$modelname "groennerland/combat_gear_v1/{pname}.mdl"',
            '$surfaceprop "cloth"',
            '$contents "solid"',
            '$cdmaterials ""',
            '$cdmaterials "models/groennerland/combat_gear_v1/"',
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


@njit(cache=False)
def raster_tex(sx, sy, depth, shade, uvs_tri, tex, img, zb):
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


def render_tex(meshes, az, size, box=None, el=7.0, ss=2):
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
        u_t, v_t, d_t, lum_t = u[off:off + nm], v[off:off + nm], d[off:off + nm], lum[off:off + nm]
        sx = (u_t - cu) * scale + W_ / 2.0
        sy = H_ / 2.0 - (v_t - cv) * scale
        if m[4] is not None and m[3] is not None:
            shade = np.repeat(lum_t[..., None], 3, axis=2)
            raster_tex(sx, sy, d_t, shade, m[3], m[4], img, zb)
        else:
            C_t = m[2]
            shade = np.clip(C_t[:, None, :] * lum_t[..., None], 0, 255)
            R.raster(sx, sy, d_t, shade, img, zb)
        off += nm
    return Image.fromarray(img.astype(np.uint8)).resize(size, Image.LANCZOS)


def mesh_with_palette_tex(smd_path, tex_by_mat=None, default_col=(90, 90, 82)):
    """Load SMD as textured or vertex-colored mesh, supporting per-triangle material textures."""
    d = S.read_smd(smd_path)
    P, N, C, UV = [], [], [], []
    mat_groups = collections.defaultdict(list)
    for mat, vs in d["triangles"]:
        mat_groups[mat].append(vs)
    out = []
    for mat, vlist in mat_groups.items():
        P = np.array([[[float(x) for x in v[1:4]] for v in vs] for vs in vlist], float)
        N = np.array([[[float(x) for x in v[4:7]] for v in vs] for vs in vlist], float)
        nl = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        UV = np.array([[[float(x) for x in v[7:9]] for v in vs] for vs in vlist], float)
        tex = tex_by_mat.get(mat) if tex_by_mat else None
        col = tex_by_mat.get("__col__", {}).get(mat, default_col) if isinstance(tex_by_mat, dict) else default_col
        C = np.tile(np.array(col, float), (len(P), 1))
        out.append((P, nl, C, UV if tex is not None else None, tex))
    return out


def draw_combat_uv_sheet(parts_uv_info, tex_imgs, out_path):
    tile = 420
    rows = []
    for pname in ("combat_belt", "lower_unload_strap", "combat_drop_mount"):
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
    R.sheet("combat_gear_v1 — UV atlases & procedural 512x512 textures (VMT + VTF 7.2)", rows, out_path)


def render_combat_previews(base_dir, user_holster_path, out_dir, mat_dir, parts_info):
    os.makedirs(out_dir, exist_ok=True)
    body_m = R.mesh(f"{base_dir}/body.smd", "body")
    head_m = R.mesh(f"{base_dir}/head.smd", "head")
    vest_m = R.mesh(f"{base_dir}/part_vest.smd", "body")
    gear_m = R.mesh(f"{base_dir}/part_gear.smd", "body")
    body_t = (body_m[0], body_m[1], body_m[2], None, None)
    head_t = (head_m[0], head_m[1], head_m[2], None, None)
    vest_t = (vest_m[0], vest_m[1], vest_m[2], None, None)
    gear_t = (gear_m[0], gear_m[1], gear_m[2], None, None)
    combat_base = [body_t, head_t, vest_t, gear_t]

    tex_belt = Image.open(os.path.join(mat_dir, "combat_belt.png"))
    tex_unload = Image.open(os.path.join(mat_dir, "lower_unload_strap.png"))
    tex_drop = Image.open(os.path.join(mat_dir, "combat_drop_mount.png"))
    tex_map = {
        "models/groennerland/combat_gear_v1/combat_belt": np.asarray(tex_belt.convert("RGB"), float),
        "models/groennerland/combat_gear_v1/lower_unload_strap": np.asarray(tex_unload.convert("RGB"), float),
        "models/groennerland/combat_gear_v1/combat_drop_mount": np.asarray(tex_drop.convert("RGB"), float),
    }

    # USER HOLSTER (untouched) tinted distinctly so it's crystal-clear in renders!
    uh_raw = R.mesh(user_holster_path, "body")
    uh_t = [(uh_raw[0], uh_raw[1], np.tile(np.array([122.0, 86.0, 56.0]), (len(uh_raw[0]), 1)), None, None)]
    uh_hi = [(uh_raw[0], uh_raw[1], np.tile(np.array([218.0, 178.0, 62.0]), (len(uh_raw[0]), 1)), None, None)]

    # BEFORE: original compile/v16 part_belt.smd + untouched USER HOLSTER
    old_pb = R.mesh(f"{base_dir}/part_belt.smd", "body")
    old_pb_t = [(old_pb[0], old_pb[1], np.tile(np.array([115.0, 72.0, 62.0]), (len(old_pb[0]), 1)), None, None)]

    # AFTER: combat_gear_v1 parts + untouched USER HOLSTER
    pb_parts = parts_info["parts_dir"]
    new_belt_m = mesh_with_palette_tex(os.path.join(pb_parts, "combat_belt_only.smd"), tex_map, (65, 70, 56))
    new_unload_m = mesh_with_palette_tex(os.path.join(pb_parts, "lower_unload_strap.smd"), tex_map, (78, 78, 62))
    new_drop_m = mesh_with_palette_tex(os.path.join(pb_parts, "combat_drop_mount.smd"), tex_map, (52, 46, 40))
    new_comb_m = mesh_with_palette_tex(os.path.join(pb_parts, "combat_belt_and_dropmount.smd"), tex_map, (65, 68, 54))

    full_box = (np.array([0.0, 0.0, 72.0 / CM]), 134.0)
    waist_box = (np.array([-2.0 / CM, 0.0, 82.0 / CM]), 62.0)
    hip_box = (np.array([-14.5 / CM, 0.5 / CM, 81.5 / CM]), 30.0)

    rows_ba = [
        [("BEFORE full kit az%d (compile/v16)" % az,
          render_tex(combat_base + old_pb_t + uh_hi, az, (400, 420), full_box, el=6))
         for az in (0, 45, 90, 180, 270, 315)],
        [("AFTER full kit az%d (combat_gear_v1)" % az,
          render_tex(combat_base + new_comb_m + uh_t, az, (400, 420), full_box, el=6))
         for az in (0, 45, 90, 180, 270, 315)],
        [("BEFORE waist+holster az%d" % az,
          render_tex(combat_base + old_pb_t + uh_hi, az, (400, 400), waist_box, el=10))
         for az in (0, 45, 90, 180, 270, 315)],
        [("AFTER waist+holster az%d" % az,
          render_tex(combat_base + new_comb_m + uh_t, az, (400, 400), waist_box, el=10))
         for az in (0, 45, 90, 180, 270, 315)],
    ]
    R.sheet("combat_gear_v1 — BEFORE (compile/v16) vs AFTER (procedural belt + drop-mount + untouched USER HOLSTER)",
            rows_ba, os.path.join(out_dir, "before_vs_after_male_04.jpg"))

    rows_parts = [
        [("combat_belt_only isolated az%d" % az, render_tex(new_belt_m, az, (400, 400), None, el=14))
         for az in (0, 45, 90, 180, 270)],
        [("lower_unload_strap isolated az%d" % az, render_tex(new_unload_m, az, (400, 400), None, el=14))
         for az in (0, 45, 90, 180, 270)],
        [("combat_drop_mount + USER HOLSTER (tan) az%d" % az,
          render_tex(new_drop_m + uh_t, az, (400, 400), hip_box, el=12))
         for az in (0, 90, 180, 250, 300)],
        [("drop-mount + USER HOLSTER on male_04 az%d" % az,
          render_tex(combat_base + new_comb_m + uh_t, az, (400, 400), hip_box, el=10))
         for az in (0, 90, 180, 250, 300)],
    ]
    R.sheet("combat_gear_v1 — modular parts & holster drop-mount (2 closed loops, 14.8 cm drop) + untouched USER HOLSTER",
            rows_parts, os.path.join(out_dir, "parts_and_drop_mount.jpg"))

    tex_imgs = {
        "combat_belt": tex_belt,
        "combat_belt_normal": os.path.join(mat_dir, "combat_belt_normal.png"),
        "lower_unload_strap": tex_unload,
        "lower_unload_strap_normal": os.path.join(mat_dir, "lower_unload_strap_normal.png"),
        "combat_drop_mount": tex_drop,
        "combat_drop_mount_normal": os.path.join(mat_dir, "combat_drop_mount_normal.png"),
    }
    draw_combat_uv_sheet(parts_info["uv_info"], tex_imgs, os.path.join(out_dir, "uv_and_textures.jpg"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-dir", default="compile/v16/modelsrc/humans/male_04/army/field")
    ap.add_argument("--user-holster", default="source_assets/user_holster/holster.smd")
    ap.add_argument("--out", default="combat_gear_v1")
    ap.add_argument("--render", default="combat_gear_v1/previews")
    ap.add_argument("--no-render", action="store_true")
    args = ap.parse_args()

    body_path = os.path.join(args.base_dir, "body.smd")
    orig_pb_path = os.path.join(args.base_dir, "part_belt.smd")
    head_path = os.path.join(args.base_dir, "head.smd")
    idle_path = os.path.join(args.base_dir, "idle.smd")

    # Verify immutability of protected files BEFORE build
    protected_shas_before = {
        "body.smd": sha256_file(body_path),
        "part_belt_v16.smd": sha256_file(orig_pb_path),
        "part_vest.smd": sha256_file(os.path.join(args.base_dir, "part_vest.smd")),
        "part_gear.smd": sha256_file(os.path.join(args.base_dir, "part_gear.smd")),
        "user_holster.smd": sha256_file(args.user_holster),
    }
    assert protected_shas_before["user_holster.smd"] == EXPECTED_USER_HOLSTER_SHA, "USER HOLSTER SHA mismatch!"

    out_dir = args.out
    parts_dir = os.path.join(out_dir, "parts")
    mat_dir = os.path.join(out_dir, "materials", "models", "groennerland", "combat_gear_v1")
    qc_dir = os.path.join(out_dir, "qc")
    os.makedirs(os.path.join(parts_dir, "lod1"), exist_ok=True)
    os.makedirs(os.path.join(parts_dir, "lod2"), exist_ok=True)
    os.makedirs(qc_dir, exist_ok=True)

    # Copy canonical USER HOLSTER BYTE-FOR-BYTE UNTOUCHED
    uh_copy_path = os.path.join(parts_dir, "user_holster_canonical.smd")
    shutil.copy2(args.user_holster, uh_copy_path)
    assert sha256_file(uh_copy_path) == EXPECTED_USER_HOLSTER_SHA

    body = T.read_body_smd(body_path)
    nodes_dict = body["smd"]["nodes"]
    frame0 = body["smd"]["frames"][min(body["smd"]["frames"])]
    checker = T.BodyClearanceChecker(body["tris_cm"])

    orig_pb = connected_components_smd(orig_pb_path)
    orig_comps = orig_pb[3]

    # Baseline metrics of original part_belt.smd (for before/after comparison!)
    orig_pb_tris_cm = orig_pb[1] * CM
    orig_pb_clr = checker.signed_clearances_cm(orig_pb_tris_cm.reshape(-1, 3))
    orig_pb_qa = T.strict_mesh_qa(
        orig_pb_tris_cm.reshape(-1, 3),
        [[3 * i, 3 * i + 1, 3 * i + 2] for i in range(len(orig_pb_tris_cm))],
        np.array([[float(v[7]), float(v[8])] for _, vs in orig_pb[0]["triangles"] for v in vs]),
        [{"ValveBiped.Bip01_Spine2": 1.0} for _ in range(len(orig_pb_tris_cm) * 3)],
        checker,
        nodes_dict,
    )

    waist = T.measure_waist_envelope(body, z_mid=90.25, height_cm=5.0, nb=96)
    cx, cy = waist[0], waist[1]
    waist_lo = measure_lower_unload_envelope(body, cx, cy, z_mid=79.55, height_cm=5.2, nb=96)
    print(f"Measured male_04 upper waist: r=[{waist[3].min():.2f}, {waist[3].max():.2f}] cm | lower unload: r=[{waist_lo[3].min():.2f}, {waist_lo[3].max():.2f}] cm", flush=True)

    mat_reports = {
        "combat_belt": generate_combat_textures(mat_dir, "combat_belt", "combat_belt"),
        "lower_unload_strap": generate_combat_textures(mat_dir, "lower_unload_strap", "lower_unload_strap"),
        "combat_drop_mount": generate_combat_textures(mat_dir, "combat_drop_mount", "combat_drop_mount"),
    }

    # Also export verbatim reference copy of original lower unload strap (c7 + c15)
    orig_unload_tris = extract_verbatim_smd_subcomponents(orig_pb, (7, 15))
    write_verbatim_smd_subset(os.path.join(parts_dir, "lower_unload_strap_orig_preserved.smd"), orig_pb[0], orig_unload_tris)

    report = {
        "version": "combat_gear_v1",
        "base_body": body_path,
        "protected_files_sha256": protected_shas_before,
        "user_holster_canonical_copy_sha256": sha256_file(uh_copy_path),
        "user_holster_untouched_byte_for_byte": True,
        "native_studiomdl_executed": False,
        "game_executed": False,
        "original_part_belt_v16_baseline": {
            "tris": orig_pb_qa["tris"],
            "non_manifold_edges": orig_pb_qa["non_manifold_edges"],
            "degenerate_tris": orig_pb_qa["degenerate_tris"],
            "volume_cm3": orig_pb_qa["volume_cm3"],
            "normals_outward": orig_pb_qa["normals_outward"],
            "clearance_min_cm": orig_pb_qa["clearance_min_cm"],
            "clearance_max_cm": orig_pb_qa["clearance_max_cm"],
            "components": len(orig_comps),
        },
        "parts": {},
        "materials": mat_reports,
        "geometry_decisions": {},
    }

    uv_info_lod0 = {"combat_belt": [], "lower_unload_strap": [], "combat_drop_mount": []}
    part_records = ["combat_belt_only", "lower_unload_strap", "combat_drop_mount", "combat_belt_and_dropmount"]

    for lod in T.LOD_SPECS:
        lod_name = lod["name"]
        dst_dir = parts_dir if lod_name == "lod0" else os.path.join(parts_dir, lod_name)
        suffix = "" if lod_name == "lod0" else f"_{lod_name}"

        (vb, fb, uvb, tagsb), pouch_meta = build_upper_combat_belt(body, waist, orig_pb, orig_comps, lod, gap_cm=0.78, height_cm=5.0, thick_cm=1.0)
        (vu, fu, uvu, tagsu), meta_u = build_lower_unload_strap(waist_lo, lod, gap_cm=0.72, height_cm=5.2, thick_cm=0.9)
        (vd, fd, uvd, tagsd), meta_d = build_combat_holster_drop_mount(body, waist, lod, belt_gap_cm=0.78, belt_thick_cm=1.0, drop_cm=14.8)

        if lod_name == "lod0":
            report["geometry_decisions"]["preserved_front_pouches"] = pouch_meta
            report["geometry_decisions"]["lower_unload_strap"] = meta_u
            report["geometry_decisions"]["holster_drop_mount"] = meta_d

        # Combine all three into combat_belt_and_dropmount.smd (complete upgraded part_belt.smd candidate!)
        off1 = len(vb)
        off2 = off1 + len(vu)
        v_all = np.vstack([vb, vu, vd])
        f_all = fb + [[k + off1 for k in t] for t in fu] + [[k + off2 for k in t] for t in fd]
        uv_all = np.vstack([uvb, uvu, uvd])
        tags_all = (
            [(t, i0, i1, wf, "combat_belt") for (t, i0, i1, wf) in tagsb] +
            [(t, i0 + off1, i1 + off1, wf, "lower_unload_strap") for (t, i0, i1, wf) in tagsu] +
            [(t, i0 + off2, i1 + off2, wf, "combat_drop_mount") for (t, i0, i1, wf) in tagsd]
        )

        built_map = {
            "combat_belt_only": (vb, fb, uvb, [(t, i0, i1, wf) for (t, i0, i1, wf) in tagsb], mat_reports["combat_belt"]["material"]),
            "lower_unload_strap": (vu, fu, uvu, [(t, i0, i1, wf) for (t, i0, i1, wf) in tagsu], mat_reports["lower_unload_strap"]["material"]),
            "combat_drop_mount": (vd, fd, uvd, [(t, i0, i1, wf) for (t, i0, i1, wf) in tagsd], mat_reports["combat_drop_mount"]["material"]),
            "combat_belt_and_dropmount": (v_all, f_all, uv_all, [(t, i0, i1, wf) for (t, i0, i1, wf, _) in tags_all], mat_reports["combat_belt"]["material"]),
        }

        for pname in part_records:
            verts_cm, faces, uvs, stags, mat_name = built_map[pname]
            vnorms = T.compute_smooth_normals(verts_cm, faces)
            weights = T.eval_weights(verts_cm, stags)
            qa = T.strict_mesh_qa(verts_cm, faces, uvs, weights, checker, nodes_dict)
            smd_path = os.path.join(dst_dir, f"{pname}{suffix}.smd")
            T.write_smd_real(smd_path, verts_cm, faces, [mat_name] * len(faces), nodes_dict, frame0, vnorms, uvs, weights)

            assert qa["non_manifold_edges"] == 0, (pname, lod_name, qa)
            assert qa["degenerate_tris"] == 0, (pname, lod_name, qa)
            assert qa["normals_outward"] and qa["volume_cm3"] > 0, (pname, lod_name, qa)
            assert qa["uv_in_0_1"] and qa["uv_degenerate_tris"] == 0, (pname, lod_name, qa)
            assert qa["weights_bad_bones"] == 0 and qa["weights_max_sum_err"] < 1e-4, (pname, lod_name, qa)
            assert qa["clearance_min_cm"] >= 0.0, (pname, lod_name, "BODY PENETRATION!", qa["clearance_min_cm"])

            report["parts"].setdefault(pname, {})[lod_name] = dict(qa, file=os.path.relpath(smd_path, out_dir))
            uv_key = {"combat_belt_only": "combat_belt"}.get(pname, pname)
            if lod_name == "lod0" and uv_key in uv_info_lod0:
                charts = []
                for tag, i0, i1, _ in stags:
                    sf = [[k - i0 for k in t] for t in faces if i0 <= t[0] < i1]
                    charts.append((sf, uvs[i0:i1]))
                uv_info_lod0[uv_key] = charts
            print(
                f"  {pname:26s} {lod_name}: tris={qa['tris']:4d} nm={qa['non_manifold_edges']} "
                f"degen={qa['degenerate_tris']} uvdeg={qa['uv_degenerate_tris']} vol={qa['volume_cm3']:6.1f} cm3 "
                f"clr=[{qa['clearance_min_cm']:+.3f}, {qa['clearance_max_cm']:+.2f}] cm",
                flush=True,
            )

    shutil.copy2(idle_path, os.path.join(qc_dir, "idle.smd"))
    write_combat_qcs(qc_dir, ["combat_belt_only", "lower_unload_strap", "combat_drop_mount"])

    # Verify ALL protected files remained 100% untouched
    assert sha256_file(args.user_holster) == protected_shas_before["user_holster.smd"]
    assert sha256_file(uh_copy_path) == EXPECTED_USER_HOLSTER_SHA
    assert sha256_file(body_path) == protected_shas_before["body.smd"]
    assert sha256_file(orig_pb_path) == protected_shas_before["part_belt_v16.smd"]
    assert sha256_file(os.path.join(args.base_dir, "part_vest.smd")) == protected_shas_before["part_vest.smd"]
    assert sha256_file(os.path.join(args.base_dir, "part_gear.smd")) == protected_shas_before["part_gear.smd"]

    qa_path = os.path.join(out_dir, "qa.json")
    with open(qa_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)
    print("Wrote", qa_path, flush=True)

    if not args.no_render:
        render_combat_previews(args.base_dir, args.user_holster, args.render, mat_dir, {
            "parts_dir": parts_dir,
            "uv_info": uv_info_lod0,
        })
    print("COMBAT_GEAR_V1_COMPLETE", flush=True)


if __name__ == "__main__":
    main()
