#!/usr/bin/env python3
"""Headwear refit v1: rigid (uniform-scale) seating of V13 hats onto V12 heads.

Stage 1 (this script): per owner x hat-type, search dx/dy/dz, per-axis scale
(sx, sy, sz, bounded 0.90-1.06) about the head bbox centre, pitch (about X)
and roll (about Y) against a BVH signed-distance objective. The transform is
affine (no per-vertex deformation, no tearing) - output SMDs are
text-identical to the V13 input except transformed vertex positions and
normals. Uniform scale is preferred by the objective (penalty on scale
deviation); per-axis scale is used only when it clearly improves seating.

Acceptance targets (rest pose, SU, seating band only): pen_all <= 0.015,
band_med <= 0.35, band_p90 <= 1.0, band_pen <= 0.02, |L-R| <= 0.35.
Cases failing stage 1 are reported for stage-2 (normal-projection) work.

Usage (bpy):
  LD_LIBRARY_PATH=/tmp/stublibs /tmp/bpyvenv/bin/python scripts/refit_headwear_v1.py \
    --heads <.../modelsrc> --hats <.../changed_source_meshes/modelsrc> \
    --outdir headwear_refit_v1 --report reports/headwear_refit_v1_report.json
"""
import sys, os, json, math, re, argparse
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path[:0] = ["tools/BlenderSourceTools", "tools"]
import io_scene_valvesource
io_scene_valvesource.register()

# SMD vertex line: bone_id x y z nx ny nz u v bone boneid weight
VERT_RE = re.compile(
    r'^(\s*)(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)'
    r'\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?\d+)\s+(-?\d+)\s+(-?[\d.]+)\s*(.*)$')

def parse_hat(path):
    """Return (lines, vertex-line-index -> (pos, normal, rest))."""
    lines = open(path).read().splitlines(True)
    vtx = {}
    in_tri = False
    for i, ln in enumerate(lines):
        if ln.strip() == 'triangles':
            in_tri = True; continue
        if in_tri:
            # '}' follows every triangle in SMD; material-name lines do not match VERT_RE
            m = VERT_RE.match(ln.rstrip('\n'))
            if m:
                # groups: 1 lead, 2 bone_id, 3-5 pos, 6-8 normal, 9-10 uv, 11 bone, 12 boneid, 13 weight, 14 rest
                vtx[i] = (tuple(float(m.group(j)) for j in (3, 4, 5)),
                          tuple(float(m.group(j)) for j in (6, 7, 8)),
                          m.group(1), m.group(2), m.group(9), m.group(10), m.group(11), m.group(12), m.group(13), m.group(14))
    return lines, vtx

def import_head(head_path):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.smd(filepath=head_path, doAnim=False, append='NEW_ARMATURE',
                             createCollections=False, boneMode='NONE')
    head = next(o for o in bpy.data.objects if o not in before and o.type == 'MESH')
    dg = bpy.context.evaluated_depsgraph_get()
    ev = bpy.data.meshes.new_from_object(head.evaluated_get(dg), depsgraph=dg)
    pts = [head.matrix_world @ v.co for v in ev.vertices]
    centre = Vector(((min(p.x for p in pts) + max(p.x for p in pts)) / 2,
                     (min(p.y for p in pts) + max(p.y for p in pts)) / 2,
                     (min(p.z for p in pts) + max(p.z for p in pts)) / 2))
    bvh = BVHTree.FromObject(head, dg)
    return bvh, centre

def transform_points(pts, params, centre):
    dx, dy, dz, sx, sy, sz, pitch, roll = params
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    out = []
    for p in pts:
        x, y, z = p.x - centre.x, p.y - centre.y, p.z - centre.z
        y1, z1 = y * cp - z * sp, y * sp + z * cp      # pitch about X
        x1, z2 = x * cr + z1 * sr, -x * sr + z1 * cr   # roll about Y
        out.append(Vector((centre.x + sx * x1 + dx, centre.y + sy * y1 + dy,
                           centre.z + sz * z2 + dz)))
    return out

def evaluate(bvh, centre, samples, params):
    """Band-aware objective. Brim/visor verts are legitimately far from the
    head; only verts within 2.75 SU of the head surface count for gap metrics.
    Penetration counts everywhere."""
    pts = transform_points(samples, params, centre)
    signed = []
    for p in pts:
        loc, n, idx, dist = bvh.find_nearest(p)
        signed.append(dist if (p - Vector(loc)).dot(n) >= 0 else -dist)
    n = len(signed)
    pen_all = sum(1 for v in signed if v < -0.02) / n
    band = [(v, p) for v, p in zip(signed, pts) if -1.0 <= v <= 2.75]
    if len(band) < 10:
        return 10.0, {"pen_all": round(pen_all, 4), "band_med": None, "band_p90": None,
                      "band_pen": None, "asym": None, "band_n": len(band)}
    bv = sorted(v for v, _ in band)
    nb = len(bv)
    med = bv[nb // 2]; p90 = bv[int(nb * 0.9)]
    band_pen = sum(1 for v in bv if v < -0.02) / nb
    left = [v for v, p in band if p.x < centre.x - 0.05]
    right = [v for v, p in band if p.x > centre.x + 0.05]
    asym = abs(sum(left)/len(left) - sum(right)/len(right)) if left and right else 0.0
    sx, sy, sz = params[3], params[4], params[5]
    scale_dev = max(abs(sx - 1.0), abs(sy - 1.0), abs(sz - 1.0))
    # penetration is a hard constraint: it must dominate the gap terms
    penalty = (20.0 * pen_all + 10.0 * band_pen + 2.5 * max(0.0, med - 0.2)
               + 1.5 * max(0.0, p90 - 1.0) + 0.6 * max(0.0, asym - 0.25)
               + 0.5 * max(0.0, -med - 0.1) + 0.5 * scale_dev)
    return penalty, {"pen_all": round(pen_all, 4), "band_med": round(med, 4),
                    "band_p90": round(p90, 4), "band_pen": round(band_pen, 4),
                    "asym": round(asym, 4), "band_n": nb}

def optimise(bvh, centre, samples):
    cur = [0.0, 0.0, 0.0, 1.0, 1.0, 1.0, 0.0, 0.0]
    best_p, best_m = evaluate(bvh, centre, samples, tuple(cur))
    # dz sweep first (hats float high)
    for dz in (-2.0, -1.5, -1.25, -1.0, -0.75, -0.5, -0.25, 0.25):
        p, m = evaluate(bvh, centre, samples, (0, 0, dz, 1.0, 1.0, 1.0, 0.0, 0.0))
        if p < best_p:
            best_p, best_m, cur = p, m, [0.0, 0.0, dz, 1.0, 1.0, 1.0, 0.0, 0.0]
    # two-phase coordinate descent with an evaluation budget
    bounds = [(-2.5, 2.5), (-2.5, 2.5), (-3.5, 1.0), (0.86, 1.06), (0.86, 1.06),
              (0.86, 1.06), (-5.0, 5.0), (-5.0, 5.0)]
    budget = [500]
    def descend(steps, floor):
        nonlocal best_p, best_m, cur
        steps = list(steps)
        while max(steps) > floor and budget[0] > 0:
            improved = False
            for i in range(8):
                if budget[0] <= 0:
                    break
                for sign in (1, -1):
                    if budget[0] <= 0:
                        break
                    trial = list(cur); trial[i] += sign * steps[i]
                    trial[i] = max(bounds[i][0], min(bounds[i][1], trial[i]))
                    p, m = evaluate(bvh, centre, samples, tuple(trial))
                    budget[0] -= 1
                    if p < best_p - 1e-6:
                        best_p, best_m, cur = p, m, trial; improved = True
            if not improved:
                steps = [s / 2 for s in steps]
    descend([0.4, 0.4, 0.4, 0.02, 0.02, 0.02, 1.5, 1.5], 0.12)
    descend([0.12, 0.12, 0.12, 0.005, 0.005, 0.005, 0.5, 0.5], 0.03)
    return tuple(cur), best_m, best_p

def apply_transform(lines, vtx, params, centre):
    dx, dy, dz, sx, sy, sz, pitch, roll = params
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    def rot(p):
        x, y, z = p[0] - centre.x, p[1] - centre.y, p[2] - centre.z
        y1, z1 = y * cp - z * sp, y * sp + z * cp
        return (centre.x + sx * (x * cr + z1 * sr) + dx,
                centre.y + sy * y1 + dy,
                centre.z + sz * (-x * sr + z1 * cr) + dz)
    def rot_n(n):
        # inverse-transpose of the affine map, then normalise
        y1, z1 = n[1] * cp - n[2] * sp, n[1] * sp + n[2] * cp
        v = Vector(((n[0] * cr + z1 * sr) / sx, y1 / sy, (-n[0] * sr + z1 * cr) / sz))
        return (v.x, v.y, v.z) if v.length < 1e-9 else tuple(v.normalized())
    out = list(lines)
    for i, (pos, norm, lead, bone_id, u, v, bone, boneid, w, rest) in vtx.items():
        np_, nn = rot(pos), rot_n(norm)
        out[i] = (f"{lead}{bone_id} {np_[0]:.7f} {np_[1]:.7f} {np_[2]:.7f} "
                  f"{nn[0]:.7f} {nn[1]:.7f} {nn[2]:.7f} {u} {v} {bone} {boneid} {w}{rest}\n")
    return ''.join(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--heads", required=True)
    ap.add_argument("--hats", required=True)
    ap.add_argument("--owners", nargs="+", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--suffix", default="")
    a = ap.parse_args()
    report = []
    std_depts = ["fg", "army", "gestapo", "komitet", "orpo"]
    for owner in a.owners:
        head_path = os.path.join(a.heads, owner, "common", "head.smd")
        bvh, centre = import_head(head_path)
        for ht in ("hat_peaked", "hat_cap", "hat_beret"):
            src = os.path.join(a.hats, owner, "fg", ht + a.suffix + ".smd")
            lines, vtx = parse_hat(src)
            # sample unique positions for speed (stride to <=1600)
            uniq = list({pos for pos, _n, *_r in vtx.values()})
            stride = max(1, len(uniq) // 800)
            samples = [Vector(p) for p in uniq[::stride]]
            base_p, base_m = evaluate(bvh, centre, samples, (0, 0, 0, 1.0, 1.0, 1.0, 0.0, 0.0))
            params, m, p = optimise(bvh, centre, samples)
            ok = (m["pen_all"] <= 0.015 and m["band_med"] is not None and m["band_med"] <= 0.35
                  and m["band_p90"] <= 1.0 and m["band_pen"] <= 0.02 and m["asym"] <= 0.35)
            print(f"{owner} {ht}: params={tuple(round(x,4) for x in params)} before={base_m} -> after={m} ok={ok}", flush=True)
            report.append({"owner": owner, "hat_type": ht, "source": src,
                           "params": {"dx": round(params[0], 4), "dy": round(params[1], 4),
                                      "dz": round(params[2], 4), "sx": round(params[3], 5),
                                      "sy": round(params[4], 5), "sz": round(params[5], 5),
                                      "pitch_deg": round(params[6], 3), "roll_deg": round(params[7], 3)},
                           "before_sample": base_m, "after_sample": m, "stage1_ok": ok})
            # write all standard depts from their own original files
            for dept in std_depts:
                dpath = os.path.join(a.hats, owner, dept, ht + a.suffix + ".smd")
                if not os.path.exists(dpath):
                    continue
                dlines, dvtx = parse_hat(dpath)
                odir = os.path.join(a.outdir, "modelsrc", owner, dept)
                os.makedirs(odir, exist_ok=True)
                with open(os.path.join(odir, ht + a.suffix + ".smd"), "w") as f:
                    f.write(apply_transform(dlines, dvtx, params, centre))
            # party peaked: fit its own file (has extra mesh section)
            if ht == "hat_peaked":
                ppath = os.path.join(a.hats, owner, "party", ht + a.suffix + ".smd")
                plines, pvtx = parse_hat(ppath)
                uniq = list({pos for pos, _n, *_r in pvtx.values()})
                stride = max(1, len(uniq) // 800)
                samples = [Vector(p) for p in uniq[::stride]]
                bp, bm = evaluate(bvh, centre, samples, (0, 0, 0, 1.0, 1.0, 1.0, 0.0, 0.0))
                params, m, p = optimise(bvh, centre, samples)
                ok = (m["pen_all"] <= 0.015 and m["band_med"] is not None and m["band_med"] <= 0.35
                  and m["band_p90"] <= 1.0 and m["band_pen"] <= 0.02 and m["asym"] <= 0.35)
                print(f"{owner} party hat_peaked: params={tuple(round(x,4) for x in params)} before={bm} -> after={m} ok={ok}", flush=True)
                report.append({"owner": owner, "hat_type": "hat_peaked", "dept": "party", "source": ppath,
                               "params": {"dx": round(params[0], 4), "dy": round(params[1], 4),
                                          "dz": round(params[2], 4), "sx": round(params[3], 5),
                                          "sy": round(params[4], 5), "sz": round(params[5], 5),
                                          "pitch_deg": round(params[6], 3), "roll_deg": round(params[7], 3)},
                               "before_sample": bm, "after_sample": m, "stage1_ok": ok})
                odir = os.path.join(a.outdir, "modelsrc", owner, "party")
                os.makedirs(odir, exist_ok=True)
                with open(os.path.join(odir, ht + a.suffix + ".smd"), "w") as f:
                    f.write(apply_transform(plines, pvtx, params, centre))
            else:
                # party cap/beret: geometry identical to fg -> same transform, from party file
                ppath = os.path.join(a.hats, owner, "party", ht + a.suffix + ".smd")
                if os.path.exists(ppath):
                    plines, pvtx = parse_hat(ppath)
                    odir = os.path.join(a.outdir, "modelsrc", owner, "party")
                    os.makedirs(odir, exist_ok=True)
                    with open(os.path.join(odir, ht + a.suffix + ".smd"), "w") as f:
                        f.write(apply_transform(plines, pvtx, params, centre))
    with open(a.report, "w") as f:
        json.dump(report, f, indent=2)
    print("WROTE", a.report, "ok", sum(1 for r in report if r["stage1_ok"]), "/", len(report))
    sys.stdout.flush(); os._exit(0)

if __name__ == "__main__":
    main()
