#!/usr/bin/env python3
"""Headless SMD/QC preview renderer (Blender 4.x/5.x, Cycles CPU).

Renders a Source .qc (with its $model head + bodygroups) or an explicit list of
.smd files to PNG images, so that every delivered model can be *seen* before
being handed back. No textures are needed: materials from the SMD are mapped to
a fixed semantic palette (uniform / leather / metal / glass / skin ...), which
also makes UV/material splits visible for QC.

Requires a python with the `bpy` module (pip install bpy) and works without any
GPU / OpenGL stack (Cycles CPU only).

Usage:
  python render_smd_preview.py --qc army/civil_service_female_01_army.qc \
      --kit full --out /tmp/prev --views front,threequarter,side
  python render_smd_preview.py --smd a.smd --smd b.smd --out /tmp/prev --json

Exit code 0 on success; 1 on a fatal problem (missing files, no geometry).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time

# --------------------------------------------------------------------------- #
# SMD parsing
# --------------------------------------------------------------------------- #


def parse_smd(path):
    """Return a list of triangles: (material, ((x,y,z),...)*3, ((nx,ny,nz),...)*3)."""
    tris = []
    material = "default"
    mode = None
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = raw.strip()
            if not line:
                continue
            if line in ("nodes", "skeleton", "triangles"):
                mode = line
                continue
            if line == "end":
                mode = None
                continue
            if mode != "triangles":
                continue
            parts = line.split()
            if len(parts) < 9:          # material line
                material = parts[0]
                continue
            # SMD vertex space is Z-up, same handedness as Blender (verified on
            # the civil-service sources: height along +Z, arms along +/-Y).
            pos = (float(parts[1]), float(parts[2]), float(parts[3]))
            nrm = (float(parts[4]), float(parts[5]), float(parts[6]))
            tris.append(((pos, nrm), material))
    out = []
    for i in range(0, len(tris) - 2, 3):
        v0, m0 = tris[i]
        v1, m1 = tris[i + 1]
        v2, m2 = tris[i + 2]
        out.append((m0, (v0[0], v1[0], v2[0]), (v0[1], v1[1], v2[1])))
    return out


# --------------------------------------------------------------------------- #
# QC parsing (head $model + bodygroups)
# --------------------------------------------------------------------------- #


def _strip_comments(text):
    lines = []
    for line in text.splitlines():
        idx = line.find("//")
        if idx >= 0:
            line = line[:idx]
        lines.append(line)
    return "\n".join(lines)


def parse_qc(path):
    """Return dict(model_smds=[...], bodygroups={name: [entry|None]}, modelname=str)."""
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        text = _strip_comments(fh.read())
    result = {"model_smds": [], "bodygroups": {}, "modelname": "", "cdmaterials": []}

    i = 0
    tokens = text.replace("{", " { ").replace("}", " } ").split()
    while i < len(tokens):
        tok = tokens[i].lower()
        if tok == "$modelname" and i + 1 < len(tokens):
            result["modelname"] = tokens[i + 1].strip('"')
            i += 2
            continue
        if tok == "$cdmaterials" and i + 1 < len(tokens):
            result["cdmaterials"].append(tokens[i + 1].strip('"'))
            i += 2
            continue
        if tok == "$model" and i + 3 < len(tokens):
            result["model_smds"].append(tokens[i + 2].strip('"'))
            i += 3
            continue
        if tok == "$bodygroup" and i + 2 < len(tokens):
            name = tokens[i + 1].strip('"')
            i += 2
            if i < len(tokens) and tokens[i] == "{":
                i += 1
                entries = []
                while i < len(tokens) and tokens[i] != "}":
                    if tokens[i].lower() == "studio" and i + 1 < len(tokens):
                        entries.append(tokens[i + 1].strip('"'))
                        i += 2
                    elif tokens[i].lower() == "blank":
                        entries.append(None)
                        i += 1
                    else:
                        i += 1
                result["bodygroups"][name] = entries
                i += 1
                continue
            continue
        i += 1
    return result


def resolve(base_dir, rel):
    rel = rel.replace("\\", "/")
    return os.path.normpath(os.path.join(base_dir, rel))


def select_kit(qc, qc_dir, kit, overrides=None):
    """Return (list of smd paths, description dict)."""
    picked = {}
    files = []
    for rel in qc["model_smds"]:
        p = resolve(qc_dir, rel)
        if os.path.exists(p):
            files.append(p)
            picked["$model"] = rel
    for name, entries in qc["bodygroups"].items():
        if not entries:
            continue
        ov = {k.lower(): v for k, v in (overrides or {}).items()}
        if ov and name.lower() in ov:
            idx = ov[name.lower()]
        elif kit == "full":
            idx = next((n for n, e in enumerate(entries) if e), 0)
        else:
            idx = 0
        entry = entries[idx] if idx < len(entries) else None
        if entry is None:
            picked[name] = None
            continue
        p = resolve(qc_dir, entry)
        if os.path.exists(p):
            files.append(p)
            picked[name] = entry
        else:
            picked[name] = f"MISSING:{entry}"
    return files, picked


# --------------------------------------------------------------------------- #
# Palette
# --------------------------------------------------------------------------- #

SKIN = (0.78, 0.60, 0.50)
UNIFORM = (0.22, 0.25, 0.22)
UNIFORM_DARK = (0.16, 0.18, 0.16)
HAT = (0.18, 0.20, 0.18)
LEATHER = (0.24, 0.155, 0.095)
GOLD = (0.72, 0.60, 0.26)
METAL = (0.42, 0.44, 0.47)
GLASS = (0.12, 0.16, 0.20)
RED = (0.45, 0.10, 0.10)
NEUTRAL = (0.30, 0.31, 0.33)

# Material names are only trusted where they carry an unambiguous meaning
# (the sources mix per-department names, hashed `u_...` ids and shared skin
# shaders). Everything else is coloured by the SMD file the triangles come from.
MATERIAL_RULES = [
    (("eyeball", "iris"), (0.86, 0.86, 0.88)),
    (("mouth",), (0.55, 0.28, 0.28)),
    (("hair",), (0.20, 0.13, 0.09)),
    (("glove",), (0.16, 0.15, 0.14)),
    (("gl_lens", "gl_dark", "gl_oval", "gl_round", "lens", "glasses"), GLASS),
    (("metal", "steel", "buckle"), METAL),
    (("epaulette", "rank", "ribbon", "badge", "collar", "insignia"), GOLD),
    (("headset", "hologram", "holo"), (0.14, 0.16, 0.22)),
    (("armband",), RED),
]

# file-name → colour (checked after MATERIAL_RULES)
FILE_RULES = [
    (("armband", "band1", "band2"), RED),
    (("head",), SKIN),
    (("hand",), SKIN),
    (("belt", "holster"), LEATHER),
    (("hat", "cap_", "beret"), HAT),
    (("upper", "tunic", "cloth_upper"), UNIFORM),
    (("lo_", "cloth_lower", "pants", "skirt", "trouser"), UNIFORM_DARK),
    (("gl_", "glasses"), GLASS),
]

# weak material hints, used only when the file name says nothing useful
WEAK_MATERIAL_RULES = [
    (("_s_pal", "facemap", "skin"), SKIN),
    (("boot", "shoe", "pump"), (0.09, 0.09, 0.10)),
]


def color_for_smd(smd_path, material):
    n = (material or "").lower()
    for keys, rgb in MATERIAL_RULES:
        if any(k in n for k in keys):
            return rgb
    base = os.path.basename(smd_path or "").lower()
    for keys, rgb in FILE_RULES:
        if any(k in base for k in keys):
            return rgb
    for keys, rgb in WEAK_MATERIAL_RULES:
        if any(k in n for k in keys):
            return rgb
    return NEUTRAL


# --------------------------------------------------------------------------- #
# Scene
# --------------------------------------------------------------------------- #


def build_mesh(bpy, name, smd_files):
    verts = []
    faces = []
    loop_normals = []
    mat_names = []
    mat_index = {}
    face_mats = []
    for path in smd_files:
        for mat, positions, normals in parse_smd(path):
            key = (mat, color_for_smd(path, mat))
            if key not in mat_index:
                mat_index[key] = len(mat_names)
                mat_names.append(key)
            base = len(verts)
            for p in positions:
                verts.append(p)
            faces.append((base, base + 1, base + 2))
            for n in normals:
                loop_normals.append(n)
            face_mats.append(mat_index[key])
    if not faces:
        return None, [], []
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)

    for mname, (r, g, b) in mat_names:
        mat = bpy.data.materials.new(f"M_{mname}")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
            if "Roughness" in bsdf.inputs:
                bsdf.inputs["Roughness"].default_value = 0.65
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = 0.25
            elif "Specular" in bsdf.inputs:
                bsdf.inputs["Specular"].default_value = 0.25
        mesh.materials.append(mat)
    for poly, midx in zip(mesh.polygons, face_mats):
        poly.material_index = midx

    # smooth shading + custom normals straight from the SMD, if possible
    try:
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        mesh.normals_split_custom_set(loop_normals)
    except Exception:
        pass
    return obj, [m for m, _ in mat_names], [(m, rgb) for m, rgb in mat_names]


def bbox_of(objs):
    xs, ys, zs = [], [], []
    for o in objs:
        for v in o.data.vertices:
            co = o.matrix_world @ v.co
            xs.append(co.x)
            ys.append(co.y)
            zs.append(co.z)
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def setup_scene(bpy, size, samples, floor=True):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = "Standard"
    except Exception:
        pass

    world = bpy.data.worlds.new("W")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.045, 0.048, 0.055, 1.0)
    bg.inputs[1].default_value = 1.0

    if floor:
        bpy.ops.mesh.primitive_plane_add(size=2000, location=(0, 0, 0))
        plane = bpy.context.active_object
        plane.name = "floor"
        m = bpy.data.materials.new("floor")
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        if b:
            b.inputs["Base Color"].default_value = (0.16, 0.17, 0.19, 1.0)
            b.inputs["Roughness"].default_value = 0.8
        plane.data.materials.append(m)

    def add_light(kind, loc, rot, energy, size_=None):
        data = bpy.data.lights.new("L", kind)
        data.energy = energy
        if size_ and hasattr(data, "size"):
            data.size = size_
        ob = bpy.data.objects.new("L", data)
        ob.location = loc
        ob.rotation_euler = rot
        sc.collection.objects.link(ob)
        return ob

    # key from the camera side (-Y), fill from the right, rim from behind (+Y)
    add_light("AREA", (60, -220, 230), (math.radians(35), 0, math.radians(-15)), 480000, 180)
    add_light("AREA", (-200, -120, 120), (math.radians(60), 0, math.radians(-60)), 150000, 180)
    add_light("AREA", (40, 220, 200), (math.radians(125), 0, math.radians(10)), 300000, 150)
    return sc


# Angle around +Z of the *camera* relative to the model. Verified on the
# civil-service sources: the characters face -Y, so the front camera sits at
# 270 deg; 305 deg gives the classic 3/4 portrait.
VIEWS = {
    "front": 270.0,
    "threequarter": 305.0,
    "threequarter_left": 235.0,
    "side": 180.0,
    "back": 90.0,
}


def place_camera(bpy, sc, center, extent, angle_deg, ortho=True):
    from mathutils import Vector

    cam_data = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam

    a = math.radians(angle_deg)
    direction = Vector((math.cos(a), math.sin(a), 0.0))
    dist = max(extent) * 3.0 + 600.0
    target = Vector(center)
    cam.location = target + direction * dist + Vector((0, 0, 0))
    cam.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()

    if ortho:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = max(extent[0], extent[2]) * 1.12
    else:
        cam_data.lens = 85
    return cam


def render_views(bpy, objs, outdir, views, size, samples, tag, focus=None):
    """Render `views` by rotating the *model* in front of a fixed camera.

    Rotating the model instead of orbiting the camera keeps one identical
    lighting setup for every view, so the back/side views are exposed the same
    way as the front and a fixed orthographic scale makes the views comparable.
    """
    (minb, maxb) = bbox_of(objs)
    center = ((minb[0] + maxb[0]) / 2, (minb[1] + maxb[1]) / 2, (minb[2] + maxb[2]) / 2)
    extent = (maxb[0] - minb[0], maxb[1] - minb[1], maxb[2] - minb[2])
    if focus:
        height = maxb[2] - minb[2]
        if focus == "head":
            band = (maxb[2] - height * 0.20, maxb[2] + height * 0.02)
        elif focus == "waist":
            band = (maxb[2] - height * 0.58, maxb[2] - height * 0.34)
        else:
            band = focus
        center = (center[0], center[1], (band[0] + band[1]) / 2.0)
        extent = (max(extent[0], band[1] - band[0]) * 0.55, extent[1], band[1] - band[0])
    sc = setup_scene(bpy, size, samples)

    cam_data = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    from mathutils import Vector

    base = VIEWS["front"]
    d = math.radians(base)
    direction = Vector((math.cos(d), math.sin(d), 0.0))
    cam.location = Vector(center) + direction * (max(extent) * 3.0 + 600.0)
    cam.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = max(extent[0], extent[2]) * 1.14

    outputs = []
    for view in views:
        if view in VIEWS:
            angle = VIEWS[view]
        else:
            try:
                angle = float(view)
            except ValueError:
                angle = base
        for obj in objs:
            obj.rotation_euler = (0.0, 0.0, math.radians(angle - base))
        bpy.context.view_layer.update()
        path = os.path.join(outdir, f"{tag}_{view}.png")
        sc.render.filepath = path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        outputs.append({"view": view, "path": path, "seconds": round(time.time() - t0, 1)})
        print(f"  rendered {path} in {outputs[-1]['seconds']}s", flush=True)
    return outputs


def render_job(bpy, smd_files, outdir, views, size, samples, tag, focus=None):
    """Reset the scene, build all SMDs into one mesh, render the requested views."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj, mats, colors = build_mesh(bpy, "model", smd_files)
    if obj is None:
        return None
    (minb, maxb) = bbox_of([obj])
    obj.location = (-(minb[0] + maxb[0]) / 2, -(minb[1] + maxb[1]) / 2, -minb[2])
    bpy.context.view_layer.update()
    outputs = render_views(bpy, [obj], outdir, views, size, samples, tag, focus)
    return {
        "tag": tag,
        "smd_files": smd_files,
        "bbox": {"min": [round(v, 2) for v in minb], "max": [round(v, 2) for v in maxb]},
        "triangles": len(obj.data.polygons),
        "materials": [{"name": m, "rgb": [round(c, 3) for c in rgb]} for m, rgb in colors],
        "size": list(size),
        "samples": samples,
        "renders": outputs,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--qc", help="single QC file to preview")
    ap.add_argument("--pack", help="pack directory: render every */[*.qc] inside it")
    ap.add_argument("--smd", action="append", default=[], help="explicit SMD (repeatable)")
    ap.add_argument("--kits", default="full", help="for --pack/--qc: default,full")
    ap.add_argument("--kit", choices=["default", "full"], help="single-kit shortcut")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--tag", help="filename prefix (default: derived from qc/kit)")
    ap.add_argument("--views", default="front,threequarter")
    ap.add_argument("--focus", default="full",
                    help="full | head | waist | z0,z1 — crop the framing to a height band")
    ap.add_argument("--size", default="800x1000", help="WxH")
    ap.add_argument("--samples", type=int, default=40)
    ap.add_argument("--json", action="store_true", help="print a JSON report to stdout")
    ap.add_argument("--report", help="write the JSON report to this file (clean, no log noise)")
    ap.add_argument("--set", action="append", default=[], metavar="BODYGROUP=INDEX",
                    help="force a bodygroup index, e.g. --set Hair=1 (repeatable)")
    args = ap.parse_args(argv)

    os.makedirs(args.out, exist_ok=True)
    width, height = (int(x) for x in args.size.lower().split("x"))
    views = [v.strip() for v in args.views.split(",") if v.strip()]
    if args.focus not in ("full", "head", "waist"):
        try:
            lo, hi = (float(x) for x in args.focus.split(","))
            args.focus = (lo, hi)
        except ValueError:
            args.focus = "full"
    kits = [args.kit] if args.kit else [k.strip() for k in args.kits.split(",") if k.strip()]

    overrides = {}
    for item in args.set:
        if "=" in item:
            k, v = item.split("=", 1)
            try:
                overrides[k.strip()] = int(v)
            except ValueError:
                pass

    jobs = []          # (tag, list of smd files, picked bodygroups, qc path, kit)
    if args.pack:
        pack = os.path.abspath(args.pack)
        qcs = []
        for root, _dirs, files in os.walk(pack):
            for f in sorted(files):
                if f.lower().endswith(".qc"):
                    qcs.append(os.path.join(root, f))
        for qcpath in sorted(qcs):
            qc = parse_qc(qcpath)
            dept = os.path.basename(os.path.dirname(qcpath)) or "root"
            for kit in kits:
                files, picked = select_kit(qc, os.path.dirname(qcpath), kit, overrides)
                if not files:
                    continue
                jobs.append((f"{dept}_{kit}", files, picked, qcpath, kit))
    elif args.qc:
        qc = parse_qc(args.qc)
        for kit in kits:
            files, picked = select_kit(qc, os.path.dirname(os.path.abspath(args.qc)), kit,
                                       overrides)
            dept = os.path.basename(os.path.dirname(os.path.abspath(args.qc)))
            tag = args.tag or f"{dept}_{kit}"
            jobs.append((tag, files, picked, os.path.abspath(args.qc), kit))
    else:
        tag = args.tag or "preview"
        jobs.append((tag, list(args.smd), {}, None, "custom"))

    jobs = [j for j in jobs if j[1]]
    if not jobs:
        print("no SMD files to render", file=sys.stderr)
        return 1

    import bpy

    reports = []
    for tag, files, picked, qcpath, kit in jobs:
        print(f"[job] {tag}: {len(files)} smd", flush=True)
        rep = render_job(bpy, files, args.out, views, (width, height), args.samples, tag,
                         args.focus if args.focus != "full" else None)
        if rep is None:
            print(f"[job] {tag}: no triangles, skipped", file=sys.stderr)
            continue
        rep.update({"qc": qcpath, "kit": kit, "bodygroups": picked})
        reports.append(rep)

    payload = reports if len(reports) != 1 else reports[0]
    blob = json.dumps(payload, indent=2, ensure_ascii=False)
    if args.report:
        with open(args.report, "w", encoding="utf-8") as fh:
            fh.write(blob)
    print(blob)
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    sys.exit(main())
