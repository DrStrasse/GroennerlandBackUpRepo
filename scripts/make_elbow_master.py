#!/usr/bin/env python3
"""Build part_elbow.smd from the male_04 part_knee.smd master.

L_Calf half (bone 55) -> L_Forearm (31): mirror Y (cup faces the back of
the arm), scale 0.78 about the half's own centre, then translate so the
half centre lands on the L elbow joint (from the ref skeleton) + back
offset. R half: X-mirror of the R_Calf (51) half, reweighted to
R_Forearm (10), placed on the R joint. Nodes/skeleton/material sections
are copied from part_knee verbatim; only the triangles section is
rebuilt. The pad shape, straps and buckles come from the existing knee
pad - no new geometry is invented.
"""
import re, sys, math
import bpy
from mathutils import Vector, Euler, Matrix

SRC = "/tmp/field/compile/v16/modelsrc/humans/male_04/army/field/part_knee.smd"
SCALE = 0.5
BACK_OFFSET = 1.4

def joint_positions(ref_path):
    """Return {bone_name: rest-pose world position} via BST armature import."""
    import bpy
    sys.path[:0] = ["tools/BlenderSourceTools", "tools"]
    try:
        import io_scene_valvesource
        io_scene_valvesource.register()
    except Exception:
        pass
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.import_scene.smd(filepath=ref_path, doAnim=False, append='NEW_ARMATURE',
                             createCollections=False, boneMode='NONE')
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    bpy.context.view_layer.update()
    return {b.name: b.head.copy() for b in arm.pose.bones}

def main():
    ref = sys.argv[1]
    out = sys.argv[2]
    joints = joint_positions(ref)
    print("joints L/R Forearm:", joints.get("ValveBiped.Bip01_L_Forearm"), joints.get("ValveBiped.Bip01_R_Forearm"))
    text = open(SRC).read()
    head, _, rest = text.partition("triangles")
    tris = []
    cur_mat = "palette"; cur = []
    for ln in rest.splitlines():
        s = ln.strip()
        if not s or s == "}":
            continue
        if re.match(r'^-?\d+\s+-?[\d.]+', s):
            parts = s.split()
            cur.append((int(parts[0]), float(parts[1]), float(parts[2]), float(parts[3]),
                        float(parts[4]), float(parts[5]), float(parts[6]),
                        parts[7], parts[8], int(parts[9]), int(parts[10]), parts[11]))
            if len(cur) == 3:
                tris.append((cur_mat, cur)); cur = []
        else:
            cur_mat = s
    L = [t for t in tris if all(v[10] == 55 for v in t[1])]
    R = [t for t in tris if all(v[10] == 51 for v in t[1])]
    print("L_Calf tris:", len(L), "R_Calf tris:", len(R))
    def half_centre(half):
        pts = [v[1:4] for t in half for v in t[1]]
        return Vector((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts),
                       sum(p[2] for p in pts) / len(pts)))
    def xform(v, mirror_x, mirror_y, bone_new, centre, target):
        _, x, y, z, nx, ny, nz, u, vv, bone, boneid, w = v
        relx = (centre.x - x) if mirror_x else (x - centre.x)
        rely = (centre.y - y) if mirror_y else (y - centre.y)
        X = target.x + relx * SCALE
        Y = target.y + rely * SCALE
        Z = target.z + (z - centre.z) * SCALE
        nX = -nx if mirror_x else nx
        nY = -ny if mirror_y else ny
        return (0, X, Y, Z, nX, nY, nz, u, vv, 1, bone_new, w)
    jl = joints["ValveBiped.Bip01_L_Forearm"] + Vector((0, BACK_OFFSET, 0))
    jr = joints["ValveBiped.Bip01_R_Forearm"] + Vector((0, BACK_OFFSET, 0))
    cl, cr = half_centre(L), half_centre(R)
    out_tris = []
    for mat, tv in L:
        out_tris.append((mat, list(reversed([xform(v, False, True, 31, cl, jl) for v in tv]))))
    for mat, tv in R:
        out_tris.append((mat, list(reversed([xform(v, True, True, 10, cr, jr) for v in tv]))))
    with open(out, "w") as f:
        f.write(head)
        f.write("triangles\n")
        for mat, tv in out_tris:
            f.write(mat + "\n")
            for v in tv:
                f.write(f"{v[0]} {v[1]:.7f} {v[2]:.7f} {v[3]:.7f} {v[4]:.7f} {v[5]:.7f} {v[6]:.7f} {v[7]} {v[8]} {v[9]} {v[10]} {v[11]}\n")
        f.write("end\n")
    print("WROTE", out, "triangles:", len(out_tris))

if __name__ == "__main__":
    main()
    import os; sys.stdout.flush(); os._exit(0)
