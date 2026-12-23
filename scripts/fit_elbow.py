#!/usr/bin/env python3
"""Fit elbow pads (from knee-pad master) to a forearm reference.

The elbow master is built by make_elbow_master.py (placed at the joint).
This script grid-searches (pitch, roll, yaw) about the pad centre plus a
small translation, scoring with the BVH band objective against the arm
reference, then refines with coordinate descent. Per owner, per sex.
"""
import sys, os, json, math, argparse
import bpy
from mathutils import Vector, Euler, Matrix
from mathutils.bvhtree import BVHTree

sys.path[:0] = ["tools/BlenderSourceTools", "tools"]
import io_scene_valvesource
io_scene_valvesource.register()

_src = open("scripts/refit_headwear_v1.py").read()
_head_src = _src.split("def import_head")[0].replace("io_scene_valvesource.register()", "")
_ns = {}
exec(_head_src, _ns)
parse_hat = _ns["parse_hat"]

def import_ref(path):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.smd(filepath=path, doAnim=False, append='NEW_ARMATURE',
                             createCollections=False, boneMode='NONE')
    head = next(o for o in bpy.data.objects if o not in before and o.type == 'MESH')
    dg = bpy.context.evaluated_depsgraph_get()
    ev = bpy.data.meshes.new_from_object(head.evaluated_get(dg), depsgraph=dg)
    pts = [head.matrix_world @ v.co for v in ev.vertices]
    centre = Vector(((min(p.x for p in pts) + max(p.x for p in pts)) / 2,
                     (min(p.y for p in pts) + max(p.y for p in pts)) / 2,
                     (min(p.z for p in pts) + max(p.z for p in pts)) / 2))
    return BVHTree.FromObject(head, dg), centre

def evaluate(bvh, pivot, samples, rot, t, joint):
    """rot: Euler (pitch, roll, yaw) deg about the pad pivot; t: translation."""
    e = Euler(tuple(math.radians(a) for a in rot), 'XYZ')
    pts = []
    for p in samples:
        pts.append(pivot + e.to_matrix() @ (p - pivot) + t)
    signed = []
    for p in pts:
        loc, n, idx, dist = bvh.find_nearest(p)
        signed.append(dist if (p - Vector(loc)).dot(n) >= 0 else -dist)
    n = len(signed)
    pen_all = sum(1 for v in signed if v < -0.02) / n
    band = [v for v in signed if -1.0 <= v <= 2.75]
    if len(band) < 10:
        return 10.0, {"pen_all": round(pen_all, 4), "band_med": None}
    bv = sorted(band)
    med = bv[len(bv) // 2]; p90 = bv[int(len(bv) * 0.9)]
    band_pen = sum(1 for v in bv if v < -0.02) / len(bv)
    # stay at the elbow joint: pad centre after transform must be near joint
    new_centre = pivot + e.to_matrix() @ (pivot - pivot) + t  # pivot itself
    centre_dist = (pivot + t - joint).length
    return (20.0 * pen_all + 10.0 * band_pen + 2.5 * max(0.0, med - 0.2)
            + 1.5 * max(0.0, p90 - 1.0) + 1.0 * centre_dist,
            {"pen_all": round(pen_all, 4), "band_med": round(med, 4),
             "band_p90": round(p90, 4), "band_pen": round(band_pen, 4)})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", required=True)
    ap.add_argument("--refname", required=True)
    ap.add_argument("--master", required=True)
    ap.add_argument("--owners", nargs="+", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--report", required=True)
    a = ap.parse_args()
    lines, vtx = parse_hat(a.master)
    uniq = list({pos for pos, _n, *_r in vtx.values()})
    stride = max(1, len(uniq) // 800)
    samples = [Vector(p) for p in uniq[::stride]]
    pivot = Vector(((min(p[0] for p in uniq) + max(p[0] for p in uniq)) / 2,
                    (min(p[1] for p in uniq) + max(p[1] for p in uniq)) / 2,
                    (min(p[2] for p in uniq) + max(p[2] for p in uniq)) / 2))
    report = []
    for owner in a.owners:
        bvh, centre = import_ref(os.path.join(a.ref, owner, a.refname))
        # elbow joint = midpoint of the two forearm bone heads (rest pose)
        arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
        bpy.context.view_layer.update()
        jl = arm.pose.bones["ValveBiped.Bip01_L_Forearm"].head.copy()
        jr = arm.pose.bones["ValveBiped.Bip01_R_Forearm"].head.copy()
        joint = (jl + jr) / 2
        best = (10.0, (0, 0, 0), Vector((0, 0, 0)), None)
        for pitch in (-90, -45, 0, 45, 90):
            for roll in (-90, -45, 0, 45, 90):
                for yaw in (-90, -45, 0, 45, 90):
                    p, m = evaluate(bvh, pivot, samples, (pitch, roll, yaw), Vector((0, 0, 0)), joint)
                    if p < best[0]:
                        best = (p, (pitch, roll, yaw), Vector((0, 0, 0)), m)
        print(f"{owner}: grid best rot={best[1]} pen={best[3]}", flush=True)
        # refine: coordinate descent on rot (deg) and translation
        rot = list(best[1]); t = Vector((0, 0, 0)); best_p, best_m = best[0], best[3]
        steps = [15.0, 15.0, 15.0, 0.4, 0.4, 0.4]
        bounds = [(-120, 120), (-120, 120), (-120, 120), (-1.5, 1.5), (-1.5, 1.5), (-1.5, 1.5)]
        while max(steps) > 0.1:
            improved = False
            for i in range(6):
                for sign in (1, -1):
                    trial_rot = list(rot); trial_t = Vector(t)
                    if i < 3:
                        trial_rot[i] += sign * steps[i]
                        trial_rot[i] = max(bounds[i][0], min(bounds[i][1], trial_rot[i]))
                    else:
                        trial_t[i - 3] += sign * steps[i]
                        trial_t[i - 3] = max(bounds[i][0], min(bounds[i][1], trial_t[i - 3]))
                    p, m = evaluate(bvh, pivot, samples, tuple(trial_rot), trial_t, joint)
                    if p < best_p - 1e-6:
                        best_p, best_m, rot, t = p, m, trial_rot, trial_t; improved = True
            if not improved:
                steps = [s / 2 for s in steps]
        print(f"{owner}: refined rot={tuple(round(x,2) for x in rot)} t={tuple(round(v,3) for v in t)} -> {best_m}", flush=True)
        # apply to file
        e = Euler(tuple(math.radians(x) for x in rot), 'XYZ')
        out = list(lines)
        for i, (pos, norm, lead, bone_id, u, v, bone, boneid, w, rest) in vtx.items():
            np_ = pivot + e.to_matrix() @ (Vector(pos) - pivot) + t
            nn = e.to_matrix() @ Vector(norm)
            out[i] = (f"{lead}{bone_id} {np_.x:.7f} {np_.y:.7f} {np_.z:.7f} "
                      f"{nn.x:.7f} {nn.y:.7f} {nn.z:.7f} {u} {v} {bone} {boneid} {w}{rest}\n")
        odir = os.path.join(a.outdir, owner)
        os.makedirs(odir, exist_ok=True)
        with open(os.path.join(odir, "part_elbow.smd"), "w") as f:
            f.write(''.join(out))
        report.append({"owner": owner, "rot_deg": [round(x, 3) for x in rot],
                       "translation": [round(v, 4) for v in t], "after": best_m})
    with open(a.report, "w") as f:
        json.dump(report, f, indent=2)
    print("WROTE", a.report)
    sys.stdout.flush(); os._exit(0)

if __name__ == "__main__":
    main()
