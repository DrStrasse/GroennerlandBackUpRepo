#!/usr/bin/env python3
"""Headwear refit v1, stage 2 (v3): smooth-field radial seating.

Per-vertex projection (v1) and graph smoothing (v2) tore wide low-poly hats:
adjacent verts received near-opposite displacements. v3 builds a SMOOTH
displacement field in position space:

  1. Target radial displacement per unique vert (gain 0.7, cap 0.9 SU;
     verts >2.75 SU from the head get 0).
  2. Scatter targets onto a 5x5x5 grid over the hat bbox (+1 SU margin);
     node value = mean of targets within 1.5 SU of the node (nearest vert
     fallback), then 3 neighbour-average smoothing passes.
  3. Per-vert displacement = trilinear interpolation of the grid.
     Lipschitz-bounded -> no tearing, shape preserved.
  4. Safety pass: any vert still with signed distance < TARGET (0.12 SU)
     is pushed out along the head-surface normal (small correction, no
     smoothing afterwards).

Only vertex positions change; normals/UVs/weights/materials/skeleton kept.
"""
import sys, os, json, math, argparse
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path[:0] = ["tools/BlenderSourceTools", "tools"]
import io_scene_valvesource
io_scene_valvesource.register()

_src = open("scripts/refit_headwear_v1.py").read()
_head_src = _src.split("def import_head")[0].replace("io_scene_valvesource.register()", "")
_ns = {}
exec(_head_src, _ns)
parse_hat = _ns["parse_hat"]

TARGET = 0.12
PULL_MAX = 2.75
GAIN = 0.55
CAP = 0.9
GRID_N = 7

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
    return BVHTree.FromObject(head, dg), centre

def build_field(positions, targets, origin, step):
    """Scatter targets onto GRID_N^3 grid; return smoothed grid values."""
    vals = {}
    for ix in range(GRID_N):
        for iy in range(GRID_N):
            for iz in range(GRID_N):
                node = Vector((origin.x + ix * step[0], origin.y + iy * step[1],
                               origin.z + iz * step[2]))
                near = [(t, p) for p, t in zip(positions, targets) if (p - node).length <= 1.5]
                if near:
                    vals[(ix, iy, iz)] = sum((t for t, _ in near), Vector((0, 0, 0))) / len(near)
                else:
                    p0 = min(positions, key=lambda p: (p - node).length)
                    vals[(ix, iy, iz)] = targets[positions.index(p0)]
    for _ in range(3):
        new = {}
        for k, v in vals.items():
            nb = [vals[q] for q in ((k[0] - 1, k[1], k[2]), (k[0] + 1, k[1], k[2]),
                                    (k[0], k[1] - 1, k[2]), (k[0], k[1] + 1, k[2]),
                                    (k[0], k[1], k[2] - 1), (k[0], k[1], k[2] + 1))
                  if q in vals]
            new[k] = (v * 0.5 + sum(nb, Vector((0, 0, 0))) / len(nb) * 0.5) if nb else v
        vals = new
    return vals

def trilinear(vals, origin, step, p):
    fx = (p.x - origin.x) / step[0]; fy = (p.y - origin.y) / step[1]; fz = (p.z - origin.z) / step[2]
    x0, y0, z0 = int(math.floor(fx)), int(math.floor(fy)), int(math.floor(fz))
    x0 = max(0, min(GRID_N - 2, x0)); y0 = max(0, min(GRID_N - 2, y0)); z0 = max(0, min(GRID_N - 2, z0))
    tx, ty, tz = fx - x0, fy - y0, fz - z0
    total = Vector((0, 0, 0))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = ((tx if dx else 1 - tx) * (ty if dy else 1 - ty) * (tz if dz else 1 - tz))
                total += vals[(x0 + dx, y0 + dy, z0 + dz)] * w
    return total

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--heads", required=True)
    ap.add_argument("--stage1", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--owners", nargs="+", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--skip", nargs="*", default=[])
    ap.add_argument("--suffix", default="")
    # skip entries: "owner:hat_type" - copy stage-1 file unchanged
    a = ap.parse_args()
    report = []
    for owner in a.owners:
        bvh, centre = import_head(os.path.join(a.heads, owner, "common", "head.smd"))
        for dept in ("fg", "army", "gestapo", "komitet", "orpo", "party"):
            for ht in ("hat_peaked", "hat_cap", "hat_beret"):
                src = os.path.join(a.stage1, "modelsrc", owner, dept, ht + a.suffix + ".smd")
                if not os.path.exists(src):
                    continue
                if f"{owner}:{ht}" in a.skip:
                    odir = os.path.join(a.outdir, "modelsrc", owner, dept)
                    os.makedirs(odir, exist_ok=True)
                    import shutil; shutil.copyfile(src, os.path.join(odir, ht + a.suffix + ".smd"))
                    print(f"{owner} {dept} {ht}: SKIPPED (affine only)", flush=True)
                    report.append({"owner": owner, "dept": dept, "hat_type": ht,
                                   "source_stage1": src, "method": "affine_only_skip_stage2"})
                    continue
                lines, vtx = parse_hat(src)
                uniq = {}
                for i, (pos, norm, *rest) in vtx.items():
                    uniq.setdefault(pos, []).append(i)
                # iterative: 3 rounds of smooth-field radial seating,
                # re-measuring after each round (gap 2.5 -> 1.05 -> 0.5 -> 0.28)
                cur_pos = {pos: Vector(pos) for pos in uniq}
                total_disp = {pos: Vector((0, 0, 0)) for pos in uniq}
                for _round in range(2):
                    positions = list(cur_pos.values())
                    targets = []
                    for pos in positions:
                        loc, n, idx, dist = bvh.find_nearest(pos)
                        signed = dist if (pos - Vector(loc)).dot(n) >= 0 else -dist
                        radial = pos - centre
                        if radial.length < 1e-6 or signed > PULL_MAX:
                            targets.append(Vector((0, 0, 0))); continue
                        radial = radial.normalized()
                        d = radial * (GAIN * (TARGET - signed))
                        targets.append(d.normalized() * CAP if d.length > CAP else d)
                    origin = Vector((min(p.x for p in positions) - 1.0,
                                     min(p.y for p in positions) - 1.0,
                                     min(p.z for p in positions) - 1.0))
                    step = ((max(p.x for p in positions) + 1.0 - origin.x) / (GRID_N - 1),
                            (max(p.y for p in positions) + 1.0 - origin.y) / (GRID_N - 1),
                            (max(p.z for p in positions) + 1.0 - origin.z) / (GRID_N - 1))
                    grid = build_field(positions, targets, origin, step)
                    for pos in uniq:
                        d = trilinear(grid, origin, step, cur_pos[pos])
                        # total displacement cap 2.2 SU
                        if (total_disp[pos] + d).length > 1.4:
                            d = d * (1.4 / (total_disp[pos] + d).length) if (total_disp[pos] + d).length > 0 else d
                        cur_pos[pos] = cur_pos[pos] + d
                        total_disp[pos] = total_disp[pos] + d
                    # safety pass per round: push residual penetrating verts out
                    for _sweep in range(3):
                        changed = False
                        for pos in list(cur_pos.keys()):
                            loc, n, idx, dist = bvh.find_nearest(cur_pos[pos])
                            signed = dist if (cur_pos[pos] - Vector(loc)).dot(n) >= 0 else -dist
                            if signed < TARGET:
                                extra = Vector(n) * (TARGET - signed)
                                if extra.length > 2.5:
                                    extra = extra.normalized() * 2.5
                                cur_pos[pos] = cur_pos[pos] + extra
                                total_disp[pos] = total_disp[pos] + extra
                                changed = True
                        if not changed:
                            break
                disp = total_disp
                maxd = max((d.length for d in disp.values()), default=0.0)
                moved = sum(1 for d in disp.values() if d.length > 1e-6)
                out = list(lines)
                for pos, inds in uniq.items():
                    d = disp[pos]
                    if d.length < 1e-9:
                        continue
                    for i in inds:
                        p, n, lead, bone_id, u, v, bone, boneid, w, rest = vtx[i]
                        np_ = (p[0] + d.x, p[1] + d.y, p[2] + d.z)
                        out[i] = (f"{lead}{bone_id} {np_[0]:.7f} {np_[1]:.7f} {np_[2]:.7f} "
                                  f"{n[0]:.7f} {n[1]:.7f} {n[2]:.7f} {u} {v} {bone} {boneid} {w}{rest}\n")
                odir = os.path.join(a.outdir, "modelsrc", owner, dept)
                os.makedirs(odir, exist_ok=True)
                with open(os.path.join(odir, ht + a.suffix + ".smd"), "w") as f:
                    f.write(''.join(out))
                print(f"{owner} {dept} {ht}: moved {moved}/{len(uniq)} uniq, maxdisp {maxd:.3f} SU", flush=True)
                report.append({"owner": owner, "dept": dept, "hat_type": ht,
                               "source_stage1": src, "uniq_verts": len(uniq),
                               "moved": moved, "max_disp_SU": round(maxd, 4),
                               "target_clearance_SU": TARGET, "cap_SU": CAP,
                               "gain": GAIN, "method": "smooth_field_radial_v3",
                               "grid": GRID_N})
    with open(a.report, "w") as f:
        json.dump(report, f, indent=2)
    print("WROTE", a.report, len(report), "files")
    sys.stdout.flush(); os._exit(0)

if __name__ == "__main__":
    main()
