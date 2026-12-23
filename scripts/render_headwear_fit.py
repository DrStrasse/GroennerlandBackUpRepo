#!/usr/bin/env python3
"""Render head+hat from 8 angles (front/back/sides/3-4/top/low) for fit review.

Flat materials only (hat orange, head grey) - geometry review, not shading.
Run with bpy. Usage:
  LD_LIBRARY_PATH=/tmp/stublibs /tmp/bpyvenv/bin/python scripts/render_headwear_fit.py \
      --heads <modelsrc> --hats <changed/modelsrc> --dept fg \
      --cases female_hawke:hat_cap female_04:hat_peaked --outdir previews/headwear_fit_v1
"""
import sys, os, json, math, argparse
import bpy
from mathutils import Vector

sys.path[:0] = ["tools/BlenderSourceTools", "tools"]
import io_scene_valvesource
io_scene_valvesource.register()

def flat_mat(name, color):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.8
    return m

def import_smd(path, append):
    before = set(bpy.data.objects)
    r = bpy.ops.import_scene.smd(filepath=path, doAnim=False,
        append='APPEND' if append else 'NEW_ARMATURE',
        createCollections=False, boneMode='NONE')
    assert r == {'FINISHED'}, (path, r)
    return [o for o in bpy.data.objects if o not in before]

VIEWS = {
    "front":   ((0, -1, 0.15), 90.0),
    "back":    ((0,  1, 0.15), -90.0),
    "left":    ((-1, 0, 0.15), 0.0),
    "right":   ((1,  0, 0.15), 180.0),
    "front34": ((-0.7071, -0.7071, 0.25), 45.0),
    "back34":  ((0.7071,  1.0, 0.25), 135.0),
    "top":     ((0, -0.25, 1.0), 90.0),
    "low":     ((0, -1, -0.45), 90.0),
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--heads", required=True)
    ap.add_argument("--hats", required=True)
    ap.add_argument("--dept", default="fg")
    ap.add_argument("--cases", nargs="+", required=True)  # owner:hat_type
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--views", nargs="*", default=None)
    a = ap.parse_args()
    if a.views:
        views = {k: VIEWS[k] for k in a.views if k in VIEWS}
    else:
        views = VIEWS
    os.makedirs(a.outdir, exist_ok=True)
    hm = flat_mat("FIT_HEAD", (0.45, 0.45, 0.48))
    mm = flat_mat("FIT_HAT", (0.95, 0.45, 0.05))
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'; scene.cycles.samples = 32
    scene.render.resolution_x = 480; scene.render.resolution_y = 480
    sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 3.0
    so = bpy.data.objects.new("Sun", sun); scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), 0, math.radians(30))
    for case in a.cases:
        owner, ht = case.split(":")
        for o in list(bpy.data.objects):
            if o.name != "Sun": bpy.data.objects.remove(o, do_unlink=True)
        ho = next(o for o in import_smd(os.path.join(a.heads, owner, "common", "head.smd"), False) if o.type == 'MESH')
        hat = max([o for o in import_smd(os.path.join(a.hats, owner, a.dept, ht + ".smd"), True) if o.type == 'MESH'], key=lambda o: len(o.data.vertices))
        for o, m in [(ho, hm), (hat, mm)]:
            o.data.materials.clear(); o.data.materials.append(m)
        pts = [ho.matrix_world @ v.co for v in ho.data.vertices]
        c = Vector(((min(p.x for p in pts)+max(p.x for p in pts))/2,
                    (min(p.y for p in pts)+max(p.y for p in pts))/2,
                    (min(p.z for p in pts)+max(p.z for p in pts))/2))
        dist = max(p.z for p in pts) - min(p.z for p in pts)
        bpy.data.worlds["World"].node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.35, 0.38, 1.0)
        bpy.data.worlds["World"].node_tree.nodes["Background"].inputs[1].default_value = 1.0
        for name, (d, _rotz) in views.items():
            cam = bpy.data.cameras.new(name); cam_obj = bpy.data.objects.new("Cam", cam)
            scene.collection.objects.link(cam_obj); scene.camera = cam_obj
            d = Vector(d).normalized()
            cam_obj.location = c + d * dist * 1.6
            # camera -Z must point from camera position toward the head centre
            cam_obj.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
            scene.render.filepath = os.path.join(a.outdir, f"{owner}_{a.dept}_{ht}_{name}.png")
            bpy.ops.render.render(write_still=True)
            print("RENDERED", scene.render.filepath, flush=True)
            bpy.data.objects.remove(cam_obj, do_unlink=True)
    print("DONE"); sys.stdout.flush(); os._exit(0)

if __name__ == "__main__":
    main()
