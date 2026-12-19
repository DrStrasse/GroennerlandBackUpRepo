#!/usr/bin/env python3
"""Headless Blender probe for repository SMD/QC assets (bpy module + Blender Source Tools).

Purpose: prove that a source mesh can really be opened, measured and re-exported in
an environment where only the `bpy` wheel exists (see toolchain/restore_bpy.py).
It does not need StudioMDL, Wine or the game: SMD in, SMD out, plus optional render.

Run with the restored environment, e.g.

    source ~/.groenner_tools/use-blender.sh
    python scripts/blender_smd_probe.py compile/v15/modelsrc/humans/male_04/fg/office/mesh/body.smd
    python scripts/blender_smd_probe.py <smd> --export /tmp/rt.smd --render /tmp/probe.png

Output is one JSON line prefixed SMD_PROBE for machine reading.
"""
from __future__ import annotations

import argparse
import json
import os
import sys


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("smd", nargs="+", help="one or more .smd files to import together")
    ap.add_argument("--export", help="write a round-trip .smd here")
    ap.add_argument("--render", help="write a PNG preview here")
    ap.add_argument("--engine", default="CYCLES", choices=["CYCLES", "BLENDER_WORKBENCH"])
    ap.add_argument("--size", type=int, default=800)
    args = ap.parse_args()

    import bpy  # must come first: it puts Blender's scripts/modules on sys.path
    import addon_utils

    # reset before enabling: read_factory_settings drops registered scene properties
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("io_scene_valvesource", default_set=True)
    result: dict = {"files": args.smd, "objects": [], "materials": [], "warnings": []}

    for path in args.smd:
        if not os.path.isfile(path):
            result["warnings"].append(f"missing: {path}")
            continue
        before = set(bpy.data.objects)
        try:
            bpy.ops.import_scene.smd(filepath=os.path.abspath(path))
        except Exception as exc:  # noqa: BLE001
            result["warnings"].append(f"import failed {path}: {exc!r}")
            continue
        for obj in set(bpy.data.objects) - before:
            entry = {"name": obj.name, "type": obj.type}
            if obj.type == "MESH":
                entry["verts"] = len(obj.data.vertices)
                entry["tris"] = sum(len(p.vertices) - 2 for p in obj.data.polygons)
                entry["uv_layers"] = [uv.name for uv in obj.data.uv_layers]
                entry["materials"] = [m.name if m else None for m in obj.data.materials]
                entry["vertex_groups"] = len(obj.vertex_groups)
                entry["modifiers"] = [m.type for m in obj.modifiers]
            if obj.type == "ARMATURE":
                bones = obj.data.bones
                entry["bones"] = len(bones)
                entry["root_bones"] = [b.name for b in bones if b.parent is None][:8]
                entry["valve_bip01"] = sum(1 for b in bones if b.name.startswith("ValveBiped"))
            result["objects"].append(entry)

    result["materials"] = sorted(m.name for m in bpy.data.materials)
    result["scene_tris"] = sum(
        sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH"
    )

    if args.export:
        bpy.ops.export_scene.smd(filepath=os.path.abspath(args.export))
        result["exported"] = os.path.abspath(args.export)
        result["exported_bytes"] = os.path.getsize(args.export) if os.path.exists(args.export) else 0

    if args.render:
        scene = bpy.context.scene
        scene.render.engine = args.engine
        scene.render.resolution_x = args.size
        scene.render.resolution_y = args.size
        scene.render.filepath = os.path.abspath(args.render)
        if args.engine == "CYCLES":
            scene.cycles.samples = 16
            scene.cycles.device = "CPU"
            scene.cycles.use_denoising = False
        world = bpy.data.worlds.new("probe_world")
        world.use_nodes = True
        world.node_tree.nodes["Background"].inputs[0].default_value = (0.18, 0.19, 0.22, 1.0)
        scene.world = world
        light_data = bpy.data.lights.new("probe_sun", type="SUN")
        light_data.energy = 3.0
        light = bpy.data.objects.new("probe_sun", light_data)
        light.rotation_euler = (0.9, 0.0, 0.6)
        scene.collection.objects.link(light)

        meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name != "smd_bone_vis"]
        coords = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
        if not coords:
            result["warnings"].append("nothing to frame for render")
        else:
            xs = [c.x for c in coords]
            ys = [c.y for c in coords]
            zs = [c.z for c in coords]
            cx, cz = (min(xs) + max(xs)) / 2.0, (min(zs) + max(zs)) / 2.0
            height = max(zs) - min(zs)
            width = max(xs) - min(xs)
            cam_data = bpy.data.cameras.new("probe_cam")
            cam_data.type = "ORTHO"
            cam_data.ortho_scale = max(height, width) * 1.15
            cam = bpy.data.objects.new("probe_cam", cam_data)
            cam.location = (cx, min(ys) - max(height, width) * 3.0, cz)
            cam.rotation_euler = (1.5707963, 0.0, 0.0)
            scene.collection.objects.link(cam)
            scene.camera = cam
            result["render_bbox"] = {
                "height": round(height, 4),
                "width": round(width, 4),
                "ortho_scale": round(cam_data.ortho_scale, 4),
            }
            bpy.ops.render.render(write_still=True)
            result["rendered"] = os.path.abspath(args.render)
            result["rendered_bytes"] = (
                os.path.getsize(args.render) if os.path.exists(args.render) else 0
            )

    print("SMD_PROBE " + json.dumps(result, ensure_ascii=False), flush=True)
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
