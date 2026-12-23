#!/usr/bin/env python3
"""Headwear fit audit: head vs hat in rest pose, multi-sector signed gaps.

Imports head.smd (V12 base, unchanged) and hat SMDs (V13 changed overlay)
through Blender Source Tools, then measures, in world space at rest:
  - signed distance of hat verts to the head surface (BVH, evaluated mesh)
  - penetration fraction, median gap, 8-sector rim gap profile
  - left/right symmetry, visor front extent, hat bbox vs head bbox

Run with bpy (pip bpy==4.5.9), e.g.:
  LD_LIBRARY_PATH=/tmp/stublibs /tmp/bpyvenv/bin/python scripts/audit_headwear_fit.py \
      --heads /tmp/heads --hats /tmp/fix05/.../changed_source_meshes/modelsrc \
      --dept fg --owners female_04 female_06 --out reports/headwear_fit_audit_fg.json

SU = Source unit (1 SU = 0.79375 mm). Pure measurement; never edits SMDs.
"""
import sys, os, json, math, argparse
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path[:0] = ["tools/BlenderSourceTools", "tools"]
import io_scene_valvesource
io_scene_valvesource.register()

def import_smd(path, append):
    before = set(bpy.data.objects)
    r = bpy.ops.import_scene.smd(filepath=path, doAnim=False,
        append='APPEND' if append else 'NEW_ARMATURE',
        createCollections=False, boneMode='NONE')
    assert r == {'FINISHED'}, (path, r)
    return [o for o in bpy.data.objects if o not in before]

def evaluated_mesh(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    return bpy.data.meshes.new_from_object(ev, depsgraph=dg)

def audit_case(head_path, hat_path):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    objs = import_smd(head_path, append=False)
    head = next(o for o in objs if o.type == 'MESH')
    hat_objs = import_smd(hat_path, append=True)
    hats = [o for o in hat_objs if o.type == 'MESH']
    if not hats:
        return {"error": "no mesh in hat", "hat": hat_path}
    hat = max(hats, key=lambda o: len(o.data.vertices))

    hm = evaluated_mesh(head)
    bvh = BVHTree.FromObject(head, bpy.context.evaluated_depsgraph_get())
    # head bbox / centre in world
    hpts = [head.matrix_world @ v.co for v in hm.vertices]
    hx = [p.x for p in hpts]; hy = [p.y for p in hpts]; hz = [p.z for p in hpts]
    hc = Vector(((min(hx)+max(hx))/2, (min(hy)+max(hy))/2, (min(hz)+max(hz))/2))
    hdim = Vector((max(hx)-min(hx), max(hy)-min(hy), max(hz)-min(hz)))

    # hat verts in world
    em = evaluated_mesh(hat)
    pts = [hat.matrix_world @ v.co for v in em.vertices]
    signed = []
    for p in pts:
        loc, n, idx, dist = bvh.find_nearest(p)
        s = dist if (p - Vector(loc)).dot(n) >= 0 else -dist  # outside = +
        signed.append((s, p))
    vals = sorted(s for s, _ in signed)
    n = len(vals)
    med = vals[n//2]
    pen = sum(1 for v in vals if v < -0.02) / n
    contact = sum(1 for v in vals if -0.02 <= v <= 0.15) / n
    gap = sum(1 for v in vals if v > 1.0) / n  # >0.79 mm floaters
    band = [s for s in vals if -1.0 <= s <= 2.75]
    nb = len(band)
    band_pen = sum(1 for s in band if s < -0.02) / nb if nb else None
    band_med = sorted(band)[nb // 2] if nb else None
    band_p90 = sorted(band)[int(nb * 0.9)] if nb else None
    # sector rim profile: lowest hat z in 8 angular sectors (around Y axis, XZ plane)
    sectors = {}
    for s, p in signed:
        ang = math.degrees(math.atan2(p.x - hc.x, p.z - hc.z)) % 360
        sec = int(ang // 45)
        sectors.setdefault(sec, []).append((p.z, s))
    profile = {}
    for sec in range(8):
        if sec in sectors:
            zmin, smin = min(sectors[sec], key=lambda t: t[0])
            profile[str(sec)] = {"z_min": round(zmin, 4), "signed_at_zmin": round(smin, 4),
                                 "n": len(sectors[sec])}
    # left/right mean gap
    left = [s for s, p in signed if p.x < hc.x - 0.05]
    right = [s for s, p in signed if p.x > hc.x + 0.05]
    # front visor extent: max -Y (front is -Y in Source) among hat verts above head mid
    front = [p for p in pts if p.z > hc.z]
    visor_y = min((p.y for p in front), default=None) if front else None
    return {
        "head": head_path, "hat": hat_path,
        "head_bbox_dim": [round(hdim.x, 3), round(hdim.y, 3), round(hdim.z, 3)],
        "hat_verts": len(pts),
        "signed_median_SU": round(med, 4),
        "signed_p10_SU": round(vals[n//10], 4),
        "signed_p90_SU": round(vals[int(n*0.9)], 4),
        "penetration_frac": round(pen, 4),
        "band_med_SU": round(band_med, 4) if band_med is not None else None,
        "band_p90_SU": round(band_p90, 4) if band_p90 is not None else None,
        "band_pen_frac": round(band_pen, 4) if band_pen is not None else None,
        "band_n": nb,
        "contact_frac": round(contact, 4),
        "floater_frac_gt1SU": round(gap, 4),
        "left_mean_SU": round(sum(left)/len(left), 4) if left else None,
        "right_mean_SU": round(sum(right)/len(right), 4) if right else None,
        "visor_front_y": round(visor_y, 4) if visor_y is not None else None,
        "sector_profile": profile,
        "hat_bbox_dim": [round(max(p.x for p in pts)-min(p.x for p in pts), 3),
                         round(max(p.y for p in pts)-min(p.y for p in pts), 3),
                         round(max(p.z for p in pts)-min(p.z for p in pts), 3)],
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--heads", required=True)  # .../modelsrc/<owner>/common/head.smd
    ap.add_argument("--hats", required=True)   # changed_source_meshes/modelsrc
    ap.add_argument("--dept", default="fg")
    ap.add_argument("--owners", nargs="+", required=True)
    ap.add_argument("--hats-types", nargs="+", default=["hat_peaked", "hat_cap", "hat_beret"])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    results = []
    for owner in a.owners:
        hp = os.path.join(a.heads, owner, "common", "head.smd")
        for ht in a.hats_types:
            path = os.path.join(a.hats, owner, a.dept, ht + ".smd")
            if not os.path.exists(path):
                results.append({"owner": owner, "hat_type": ht, "error": "missing", "path": path}); continue
            try:
                r = audit_case(hp, path)
                r.update({"owner": owner, "dept": a.dept, "hat_type": ht})
                results.append(r)
                print(f"{owner} {a.dept} {ht}: median={r.get('signed_median_SU')} pen={r.get('penetration_frac')} float={r.get('floater_frac_gt1SU')} L/R={r.get('left_mean_SU')}/{r.get('right_mean_SU')}", flush=True)
            except Exception as e:
                import traceback; traceback.print_exc()
                results.append({"owner": owner, "dept": a.dept, "hat_type": ht, "error": str(e)})
    with open(a.out, "w") as f:
        json.dump(results, f, indent=2)
    print("WROTE", a.out, len(results), "cases")
    sys.stdout.flush(); os._exit(0)

if __name__ == "__main__":
    main()
