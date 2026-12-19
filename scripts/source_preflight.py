#!/usr/bin/env python3
"""Source preflight: predict what StudioMDL will complain about, before you compile.

The point is not to compile anything. It is to catch the source-side problems that
turn into dropped weights, stretched limbs and engine warnings at compile time:

  * more than 3 bone links on a vertex   -> studiomdl keeps the strongest three, the
                                            rest silently disappear (limbs "sag")
  * weights that do not sum to 1         -> studiodml renormalises, but a vertex can
                                            end up on the wrong bone
  * degenerate / zero-area triangles     -> "Degenerate triangle" warnings, broken
                                            collision and lighting
  * bone index or count over the engine limits
  * vertex count over 65535 per mesh
  * QC that points at files, bones or materials that do not exist
  * QC whose bodygroup blocks lost their structure (USER_QC_RULES.md)
  * material budget over 32 (old studiomdl) or 64 (modern GMod)

Usage
    python3 scripts/source_preflight.py compile/v15/modelsrc
    python3 scripts/source_preflight.py modelsrc/foo.qc --json out.json
    python3 scripts/source_preflight.py <root> --fix-weights /tmp/fixed   # writes copies

Exit codes: 0 = clean or warnings only, 1 = errors found, 2 = usage problem.
`--fix-weights DIR` never edits the originals: it writes corrected SMDs
(top-3 weights kept, renormalised to 1.0) into DIR, preserving everything else.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

MAX_LINKS = 3
MAX_BONES_OLD = 128
MAX_VERTS_PER_MESH = 65535
MAT_WARN_OLD = 32
MAT_WARN_MODERN = 64

SEV_ORDER = {"error": 3, "warning": 2, "note": 1}


class Issue(dict):
    def __init__(self, sev: str, code: str, path: str, message: str, **extra):
        super().__init__(sev=sev, code=code, path=path, message=message, **extra)


def issue(sev, code, path, message, **extra):
    return Issue(sev, code, str(path), message, **extra)


# --------------------------------------------------------------------------- SMD

def parse_smd(path: Path, tolerance: float = 1e-3) -> dict:
    """Stream a .smd and collect every property studiomdl will react to."""
    res = {
        "path": str(path),
        "version": None,
        "nodes": [],            # [(index, name, parent)]
        "names_by_index": {},
        "frames": 0,
        "triangles": 0,
        "vertices": 0,          # triangle corners as written in the file
        "unique_vertices": 0,   # after studiomdl-style welding of pos/normal/uv
        "unique_positions": 0,
        "materials": [],
        "max_links": 0,
        "links_hist": Counter(),
        "bad_weight_sums": 0,
        "worst_weight_sum": None,
        "unknown_bone_links": 0,
        "no_links": 0,
        "max_bone_index": -1,
        "degenerate": 0,
        "nan": 0,
        "zero_normal": 0,
        "bad_uv": 0,
        "materials_missing": 0,
        "physics": path.name.endswith("physics.smd"),
        "errors": [],
    }
    try:
        raw = path.read_bytes()
    except OSError as exc:
        res["errors"].append(f"unreadable: {exc}")
        return res
    if raw.startswith(b"version https://git-lfs"):
        res["errors"].append("Git LFS pointer, not the real file")
        return res
    text = raw.decode("utf-8", "replace")

    section = None
    node_re = re.compile(r'^\s*(\d+)\s+"([^"]*)"\s+(-?\d+)')
    tri: list[tuple] = []
    vert_keys: set = set()
    pos_keys: set = set()
    worst = 0.0
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("//"):
            continue
        low = s.lower()
        if low.startswith("version"):
            res["version"] = s.split()[-1]
            continue
        if low in ("nodes", "skeleton", "triangles", "vertexanimation"):
            section = low
            continue
        if low == "end":
            section = None
            continue
        if section == "nodes":
            m = node_re.match(s)
            if m:
                idx, name, parent = int(m.group(1)), m.group(2), int(m.group(3))
                res["nodes"].append((idx, name, parent))
                res["names_by_index"][idx] = name
            continue
        if section == "skeleton":
            res["frames"] += 1
            continue
        if section == "triangles":
            parts = s.split()
            if len(parts) < 9:
                # material-name line
                if len(parts) == 1 and not parts[0].lstrip("-").replace(".", "").isdigit():
                    res["materials"].append(parts[0])
                continue
            try:
                parent = int(parts[0])
                x, y, z = (float(parts[1]), float(parts[2]), float(parts[3]))
                nx, ny, nz = (float(parts[4]), float(parts[5]), float(parts[6]))
                u, v = float(parts[7]), float(parts[8])
            except ValueError:
                res["errors"].append(f"unparsable triangle line: {s[:60]}")
                continue
            tri.append((x, y, z))
            res["vertices"] += 1
            vert_keys.add((parent, round(x, 4), round(y, 4), round(z, 4),
                           round(nx, 4), round(ny, 4), round(nz, 4), round(u, 4), round(v, 4)))
            pos_keys.add((round(x, 4), round(y, 4), round(z, 4)))
            res["max_bone_index"] = max(res["max_bone_index"], parent)
            if any(math.isnan(c) for c in (x, y, z, nx, ny, nz, u, v)):
                res["nan"] += 1
                tri.pop()
                continue
            if nx == 0.0 and ny == 0.0 and nz == 0.0:
                res["zero_normal"] += 1
            if not (-1e-4 <= u <= 1.0001 and -1e-4 <= v <= 1.0001):
                res["bad_uv"] += 1
            if parent not in res["names_by_index"]:
                res["unknown_bone_links"] += 1
            if len(parts) >= 11:
                try:
                    nlinks = int(parts[9])
                except ValueError:
                    nlinks = 0
                    res["errors"].append(f"bad link count: {s[:60]}")
                res["links_hist"][nlinks] += 1
                if nlinks == 0:
                    res["no_links"] += 1
                if nlinks > res["max_links"]:
                    res["max_links"] = nlinks
                rest = parts[10:]
                total = 0.0
                for i in range(min(nlinks, len(rest) // 2)):
                    b = rest[2 * i]
                    try:
                        w = float(rest[2 * i + 1])
                    except ValueError:
                        continue
                    total += w
                    try:
                        if int(b) not in res["names_by_index"]:
                            res["unknown_bone_links"] += 1
                    except ValueError:
                        res["unknown_bone_links"] += 1
                if total > 0:
                    dev = abs(total - 1.0)
                    if dev > tolerance:
                        res["bad_weight_sums"] += 1
                        worst = max(worst, dev)
            if len(tri) == 3:
                res["triangles"] += 1
                a, b, c = tri
                ux, uy, uz = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
                vx, vy, vz = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
                cx = uy * vz - uz * vy
                cy = uz * vx - ux * vz
                cz = ux * vy - uy * vx
                if cx * cx + cy * cy + cz * cz < 1e-12:
                    res["degenerate"] += 1
                tri = []
            continue
    if tri:
        res["errors"].append("triangles section ends mid-face")
    res["unique_vertices"] = len(vert_keys)
    res["unique_positions"] = len(pos_keys)
    res["worst_weight_sum"] = round(worst, 4)
    res["materials"] = sorted(set(res["materials"]))
    return res


# --------------------------------------------------------------------------- QC

QC_TOKEN_RE = re.compile(r'"([^"]*)"|(\S+)')


def tokenize(line: str) -> list[str]:
    out = []
    for quoted, bare in QC_TOKEN_RE.findall(line):
        out.append(quoted if quoted else bare)
    return out


def parse_qc(path: Path) -> dict:
    res = {
        "path": str(path),
        "modelname": None,
        "body": [],             # (label, smd)
        "cdmaterials": [],
        "includes": [],
        "bodygroups": [],       # list of dict(label=, entries=[...], block_lines=)
        "attachments": [],      # (name, bone, offsets)
        "sequences": [],        # dict(name=, file=, fps=, loop=, activity=)
        "collisionjoints": None,
        "surfaceprop": None,
        "eyeposition": False,
        "texturegroups": 0,
        "procedural": 0,
        "ikchain": 0,
        "jointconstrain": 0,
        "definebone": 0,
        "warnings": [],
        "errors": [],
    }
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    brace_depth = 0
    current_bg = None
    bg_block_start = None
    in_bodygroup_brace = False
    for lineno, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("//"):
            continue
        toks = tokenize(stripped)
        if not toks:
            continue
        head = toks[0].lower()
        if head == "$bodygroup":
            current_bg = {"label": toks[1] if len(toks) > 1 else "", "entries": [], "line": lineno, "multi_line": 0}
            res["bodygroups"].append(current_bg)
            in_bodygroup_brace = "{" in stripped
            bg_block_start = lineno
            continue
        if current_bg is not None:
            if "{" in stripped:
                in_bodygroup_brace = True
                current_bg["multi_line"] += 1
            if "}" in stripped:
                in_bodygroup_brace = False
                if current_bg["multi_line"] == 0:
                    current_bg["warnings"] = current_bg.get("warnings", []) + [
                        "single-line bodygroup (USER_QC_RULES: keep block structure)"]
                current_bg = None
                continue
            if in_bodygroup_brace:
                current_bg["multi_line"] += 1
                if toks[0].lower() == "studio" and len(toks) > 1:
                    current_bg["entries"].append(toks[1])
                elif toks[0].lower() == "blank":
                    current_bg["entries"].append("__blank__")
                continue
            current_bg = None
        if head == "$modelname":
            res["modelname"] = toks[1] if len(toks) > 1 else None
        elif head == "$body":
            if len(toks) >= 3:
                res["body"].append((toks[1], toks[2]))
            else:
                res["errors"].append(f"line {lineno}: $body needs name and file")
        elif head in ("$cdmaterials", "$cabeamaterials"):
            res["cdmaterials"].append(toks[1] if len(toks) > 1 else "")
        elif head == "$include":
            res["includes"].append(toks[1] if len(toks) > 1 else "")
        elif head == "$attachment":
            res["attachments"].append(
                {"name": toks[1] if len(toks) > 1 else "",
                 "bone": toks[2] if len(toks) > 2 else "",
                 "line": lineno}
            )
        elif head in ("$sequence", "$animation", "$anim"):
            res["sequences"].append({
                "keyword": head,
                "name": toks[1] if len(toks) > 1 else "",
                "file": toks[2] if len(toks) > 2 and not toks[2].startswith("{") else None,
                "fps": _value_after(toks, "fps"),
                "loop": "loop" in (t.lower() for t in toks),
                "activity": _value_after(toks, "activity"),
                "line": lineno,
            })
        elif head == "$texturegroup":
            res["texturegroups"] += 1
        elif head in ("$collisionjoints", "$collisionmodel"):
            res["collisionjoints"] = toks[1] if len(toks) > 1 else ""
        elif head == "$surfaceprop":
            res["surfaceprop"] = toks[1] if len(toks) > 1 else None
        elif head == "$eyeposition":
            res["eyeposition"] = True
        elif head in ("$proceduralbones", "$proceduralbone"):
            res["procedural"] += 1
        elif head == "$ikchain":
            res["ikchain"] += 1
        elif head.startswith("$jointconstrain"):
            res["jointconstrain"] += 1
        elif head == "$definebone":
            res["definebone"] += 1
        brace_depth += stripped.count("{") - stripped.count("}")
    if current_bg is not None:
        res["errors"].append("unterminated $bodygroup block")
    if brace_depth != 0:
        res["warnings"].append(f"brace balance in file is {brace_depth} (may be legitimate inside blocks)")
    return res


def _value_after(toks: list[str], key: str):
    for i, t in enumerate(toks):
        if t.lower() == key and i + 1 < len(toks):
            try:
                return float(toks[i + 1])
            except ValueError:
                return toks[i + 1]
    return None


# --------------------------------------------------------------------------- checks

def resolve(ref: str, qc_path: Path, root: Path) -> Path | None:
    candidates = [
        qc_path.parent / ref,
        qc_path.parent / ref.replace("\\", "/"),
        root / ref,
        root / ref.replace("\\", "/"),
    ]
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def check_qc(qc_path: Path, root: Path, parse_cache: dict) -> tuple[list, dict]:
    issues: list = []
    qc = parse_qc(qc_path)
    info = {"qc": str(qc_path), "modelname": qc["modelname"], "bodygroups": len(qc["bodygroups"]),
            "sequences": len(qc["sequences"]), "attachments": len(qc["attachments"]),
            "materials": 0, "bones": 0, "tris": 0, "meshes": 0}

    if not qc["modelname"]:
        issues.append(issue("error", "QC_NO_MODELNAME", qc_path, "no $modelname: studiomdl cannot write output"))
    elif not qc["modelname"].lower().endswith(".mdl"):
        issues.append(issue("warning", "QC_MODELNAME_EXT", qc_path,
                            f"$modelname {qc['modelname']!r} has no .mdl extension"))

    for bg in qc["bodygroups"]:
        for warn in bg.get("warnings", []):
            issues.append(issue("warning", "QC_BODYGROUP_STRUCTURE", qc_path,
                                f"bodygroup {bg['label']!r}: {warn}", line=bg["line"]))
        blanks = [e for e in bg["entries"] if e == "__blank__"]
        if len(blanks) > 1:
            issues.append(issue("warning", "QC_BODYGROUP_BLANKS", qc_path,
                                f"bodygroup {bg['label']!r} has {len(blanks)} blank entries", line=bg["line"]))
        if not bg["entries"]:
            issues.append(issue("error", "QC_BODYGROUP_EMPTY", qc_path,
                                f"bodygroup {bg['label']!r} has no studio entries", line=bg["line"]))

    smds: list[Path] = []
    for label, ref in qc["body"]:
        found = resolve(ref, qc_path, root)
        if not found:
            issues.append(issue("error", "QC_BODY_MISSING", qc_path, f"$body {label!r} -> missing {ref}"))
        else:
            smds.append(found)
    for bg in qc["bodygroups"]:
        for entry in bg["entries"]:
            if entry == "__blank__":
                continue
            found = resolve(entry, qc_path, root)
            if not found:
                issues.append(issue("error", "QC_BODYGROUP_MISSING", qc_path,
                                    f"bodygroup {bg['label']!r} -> missing {entry}"))
            elif found.suffix.lower() == ".smd":
                smds.append(found)

    seq_files = []
    for seq in qc["sequences"]:
        if not seq["file"]:
            continue
        if seq["file"].startswith(("{", "$", "{")):
            continue
        found = resolve(seq["file"], qc_path, root)
        if not found:
            issues.append(issue("error", "QC_SEQUENCE_MISSING", qc_path,
                                f"{seq['keyword']} {seq['name']!r} -> missing {seq['file']}", line=seq["line"]))
        else:
            seq_files.append((seq, found))
        if seq["fps"] is None and seq["keyword"] != "$anim":
            issues.append(issue("note", "QC_SEQUENCE_NO_FPS", qc_path,
                                f"{seq['name']!r} has no fps (studiomdl assumes 30)", line=seq["line"]))

    coll = None
    if qc["collisionjoints"]:
        found = resolve(qc["collisionjoints"], qc_path, root)
        if not found:
            issues.append(issue("error", "QC_PHYSICS_MISSING", qc_path,
                                f"collision model missing {qc['collisionjoints']}"))
        else:
            coll = found

    # parse every referenced SMD once
    parsed = {}
    for smd in dict.fromkeys(smds + [p for _, p in seq_files] + ([coll] if coll else [])):
        key = str(smd.resolve())
        if key not in parse_cache:
            parse_cache[key] = parse_smd(smd)
        parsed[smd] = parse_cache[key]

    ref_bones: list[str] | None = None
    mat_names: set[str] = set()
    total_tris = 0
    for smd, data in parsed.items():
        for err in data["errors"]:
            issues.append(issue("error", "SMD_PARSE", smd, err))
        if data["nan"]:
            issues.append(issue("error", "SMD_NAN", smd, f"{data['nan']} vertices with NaN"))
        if data["unknown_bone_links"]:
            issues.append(issue("error", "SMD_UNKNOWN_BONE", smd,
                                f"{data['unknown_bone_links']} vertex links reference undeclared bones"))
        if data["no_links"]:
            issues.append(issue("error", "SMD_NO_LINKS", smd,
                                f"{data['no_links']} vertices with no bone link: the engine leaves them "
                                f"at the origin (holes, spikes, 'sagging' silhouettes)"))
        if data["max_links"] > MAX_LINKS:
            issues.append(issue("error", "SMD_TOO_MANY_LINKS", smd,
                                f"{data['links_hist'][data['max_links']]} vertices with {data['max_links']} bone links; "
                                f"studiomdl keeps {MAX_LINKS} (dropped weights cause sagging)"))
        if data["bad_weight_sums"]:
            issues.append(issue("warning", "SMD_WEIGHT_SUM", smd,
                                f"{data['bad_weight_sums']} vertices whose weights do not sum to 1 "
                                f"(worst deviation {data['worst_weight_sum']})"))
        if data["degenerate"]:
            issues.append(issue("warning", "SMD_DEGENERATE", smd,
                                f"{data['degenerate']} zero-area triangles (studiomdl prints Degenerate triangle)"))
        if data["unique_vertices"] > MAX_VERTS_PER_MESH:
            issues.append(issue("error", "SMD_TOO_MANY_VERTS", smd,
                                f"{data['unique_vertices']} welded vertices > {MAX_VERTS_PER_MESH} per mesh "
                                f"({data['vertices']} corners, {data['unique_positions']} positions)"))
        elif data["vertices"] > MAX_VERTS_PER_MESH and data["unique_vertices"] * 1.25 < data["vertices"]:
            issues.append(issue("note", "SMD_SPLIT_VERTICES", smd,
                                f"{data['vertices']} corners collapse to {data['unique_vertices']} vertices "
                                f"({data['unique_positions']} positions): heavy UV/normal splits"))
        if len(data["nodes"]) > MAX_BONES_OLD:
            issues.append(issue("warning", "SMD_MANY_BONES", smd, f"{len(data['nodes'])} bones (> {MAX_BONES_OLD})"))
        if data["zero_normal"]:
            issues.append(issue("note", "SMD_ZERO_NORMAL", smd, f"{data['zero_normal']} vertices with zero normal"))
        if data["bad_uv"]:
            issues.append(issue("note", "SMD_UV_RANGE", smd, f"{data['bad_uv']} UVs outside 0..1 (tiling/material wrap)"))
        if data["physics"] and data["max_links"] > 3:
            issues.append(issue("error", "SMD_PHYSICS_LINKS", smd, "physics mesh with more than 3 links per vertex"))
        if not data["physics"] and smd in smds:
            mat_names.update(data["materials"])
            total_tris += data["triangles"]
            if ref_bones is None and data["nodes"]:
                ref_bones = [n for _, n, _ in data["nodes"]]

    # sequence bone compatibility
    if ref_bones:
        ref_set = set(ref_bones)
        for seq, smd in seq_files:
            data = parsed[smd]
            if data["physics"] or not data["nodes"]:
                continue
            anim_bones = [n for _, n, _ in data["nodes"]]
            if anim_bones != ref_bones:
                missing = [b for b in ref_bones if b not in set(anim_bones)]
                extra = [b for b in anim_bones if b not in ref_set]
                if missing or extra:
                    issues.append(issue("error", "SMD_ANIM_BONE_MISMATCH", smd,
                                        f"sequence {seq['name']!r}: bones differ from body "
                                        f"(missing {len(missing)}, extra {len(extra)})",
                                        missing=missing[:6], extra=extra[:6]))
                else:
                    issues.append(issue("note", "SMD_ANIM_BONE_ORDER", smd,
                                        f"sequence {seq['name']!r}: same bones, different order"))

    # attachments must sit on real bones
    if ref_bones:
        bones = set(ref_bones)
        for att in qc["attachments"]:
            if att["bone"] and att["bone"] not in bones:
                issues.append(issue("error", "QC_ATTACHMENT_BONE", qc_path,
                                    f"$attachment {att['name']!r} on unknown bone {att['bone']!r}", line=att["line"]))

    if mat_names:
        if len(mat_names) > MAT_WARN_MODERN:
            issues.append(issue("error", "QC_MATERIAL_BUDGET", qc_path,
                                f"{len(mat_names)} materials (> {MAT_WARN_MODERN} hard limit)"))
        elif len(mat_names) > MAT_WARN_OLD:
            issues.append(issue("note", "QC_MATERIAL_BUDGET_OLD", qc_path,
                                f"{len(mat_names)} materials (> {MAT_WARN_OLD} legacy cap, needs modern GMod studiomdl)"))

    # VTA bones must exist in the body skeleton
    vta_refs = [p for p in qc_path.parent.rglob("*.vta")] if qc_path.parent.is_dir() else []
    for vta in vta_refs[:6]:
        head = vta.read_text(encoding="utf-8", errors="replace").split("end", 1)[0]
        vta_bones = re.findall(r'^\s*\d+\s+"([^"]+)"', head, re.M)
        if ref_bones and vta_bones:
            missing = [b for b in vta_bones if b not in set(ref_bones)]
            if missing:
                issues.append(issue("error", "VTA_BONE_MISSING", vta,
                                    f"{len(missing)} flex bones not in skeleton, first {missing[:4]}"))

    info["materials"] = len(mat_names)
    info["bones"] = len(ref_bones or [])
    info["tris"] = total_tris
    info["meshes"] = len(mat_names and smds or smds)
    return issues, info


# --------------------------------------------------------------------------- fixes

def _fix_links(parts: list[str], keep: int = MAX_LINKS):
    """Return a corrected link tail for one vertex, or None when nothing to change."""
    try:
        nlinks = int(parts[9])
        rest = parts[10:]
        pairs = [(int(rest[2 * i]), float(rest[2 * i + 1])) for i in range(min(nlinks, len(rest) // 2))]
    except (ValueError, IndexError):
        return None
    if not pairs:
        return None
    total = sum(w for _, w in pairs)
    if total <= 0:
        return None
    top = sorted(pairs, key=lambda p: -p[1])[:keep]
    s_ = sum(w for _, w in top)
    if s_ <= 0:
        return None
    norm = [(b, w / s_) for b, w in top]
    if len(pairs) <= keep and abs(total - 1.0) <= 1e-4:
        return None
    return f" {len(norm)} " + " ".join(f"{b} {w:.6f}" for b, w in norm)


def _degenerate(pts) -> bool:
    ax, ay, az = pts[0]
    bx, by, bz = pts[1]
    cx, cy, cz = pts[2]
    ux, uy, uz = (bx - ax, by - ay, bz - az)
    vx, vy, vz = (cx - ax, cy - ay, cz - az)
    nx = uy * vz - uz * vy
    ny = uz * vx - ux * vz
    nz = ux * vy - uy * vx
    return nx * nx + ny * ny + nz * nz < 1e-12


def fix_smd(src: Path, dst: Path, do_weights: bool = True, do_degenerate: bool = True) -> dict:
    """Write a corrected copy of one .smd. Returns counters for the report."""
    stats = {"weights_rewritten": 0, "triangles_dropped": 0, "lines_before": 0, "lines_after": 0}
    out: list[str] = []
    section = None
    pending: list[str] = []
    last_material_idx = None
    text = src.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines(keepends=True)
    stats["lines_before"] = len(lines)

    def flush_pending():
        if pending:
            out.extend(pending)
            pending.clear()

    for line in lines:
        s_ = line.strip()
        low = s_.lower()
        if low in ("nodes", "skeleton", "triangles", "vertexanimation"):
            flush_pending()
            section = low
            out.append(line)
            continue
        if low == "end":
            flush_pending()
            section = None
            out.append(line)
            continue
        if section == "triangles" and len(s_.split()) == 1:
            # material name line: it labels the face that follows, so remember it
            flush_pending()
            out.append(line)
            last_material_idx = len(out) - 1
            continue
        if section == "triangles" and len(s_.split()) >= 9:
            parts = s_.split()
            if do_weights and len(parts) >= 11:
                tail = _fix_links(parts)
                if tail is not None:
                    stats["weights_rewritten"] += 1
                    line = " ".join(parts[:9]) + tail + ("\n" if line.endswith("\n") else "")
                    parts = line.split()
            try:
                pts = (float(parts[1]), float(parts[2]), float(parts[3]))
            except ValueError:
                out.append(line)
                continue
            pending.append(line)
            if len(pending) == 3:
                if do_degenerate:
                    tri_pts = []
                    for cand in pending:
                        q = cand.split()
                        tri_pts.append((float(q[1]), float(q[2]), float(q[3])))
                    if _degenerate(tri_pts):
                        stats["triangles_dropped"] += 1
                        pending.clear()
                        # drop the material label too, otherwise it dangles before the next face
                        if last_material_idx is not None and last_material_idx == len(out) - 1:
                            out.pop()
                            last_material_idx = None
                        continue
                out.extend(pending)
                pending.clear()
            continue
        flush_pending()
        out.append(line)
    flush_pending()
    stats["lines_after"] = len(out)
    if stats["weights_rewritten"] or stats["triangles_dropped"]:
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text("".join(out), encoding="utf-8")
    return stats


FIXABLE = {"SMD_TOO_MANY_LINKS", "SMD_WEIGHT_SUM", "SMD_PHYSICS_LINKS", "SMD_DEGENERATE"}


# --------------------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser(description="Predict StudioMDL complaints from sources only.")
    ap.add_argument("root", nargs="+", help="directories or .qc files")
    ap.add_argument("--json", help="write full JSON report here")
    ap.add_argument("--fix-weights", metavar="DIR", help="write weight-corrected copies of affected SMDs")
    ap.add_argument("--max-print", type=int, default=40)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    targets: list[Path] = []
    for raw in args.root:
        p = Path(raw).expanduser()
        if p.is_dir():
            targets += sorted(p.rglob("*.qc"))
        elif p.is_file():
            targets.append(p)
        else:
            print(f"not found: {p}", file=sys.stderr)
            raise SystemExit(2)
    if not targets:
        print("no .qc files found", file=sys.stderr)
        raise SystemExit(2)

    root = Path(os.path.commonpath([str(t.parent) for t in targets])) if len(targets) > 1 else targets[0].parent
    cache: dict = {}
    all_issues: list[Issue] = []
    infos = []
    for qc in targets:
        try:
            issues, info = check_qc(qc, root, cache)
        except Exception as exc:  # noqa: BLE001
            all_issues.append(issue("error", "QC_EXCEPTION", qc, repr(exc)[:300]))
            continue
        all_issues += issues
        infos.append(info)

    counts = Counter(i["sev"] for i in all_issues)
    by_code = Counter(i["code"] for i in all_issues)

    if not args.quiet:
        print(f"QC files: {len(targets)}   SMD parsed: {len(cache)}")
        print(f"errors: {counts['error']}   warnings: {counts['warning']}   notes: {counts['note']}")
        if by_code:
            print("\nBy code:")
            for code, n in by_code.most_common():
                sev = next(i["sev"] for i in all_issues if i["code"] == code)
                print(f"  {sev:<8} {code:<26} {n}")
        shown = 0
        for sev in ("error", "warning"):
            rows = [i for i in all_issues if i["sev"] == sev]
            if not rows:
                continue
            print(f"\n{sev.upper()} ({len(rows)}):")
            for i in rows[: max(0, args.max_print - shown)]:
                print(f"  {i['code']:<24} {Path(i['path']).name:<28} {i['message'][:120]}")
                shown += 1
            if len(rows) > max(0, args.max_print - shown) and shown >= args.max_print:
                print(f"  ... {len(rows) - (args.max_print - shown)} more (see --json)")

    fixed = 0
    if args.fix_weights:
        dest = Path(args.fix_weights)
        seen = set()
        for i in all_issues:
            if i["code"] in FIXABLE and i["path"] not in seen:
                seen.add(i["path"])
                src = Path(i["path"])
                try:
                    rel = src.resolve().relative_to(Path(root).resolve())
                except ValueError:
                    rel = Path(src.name)
                out_path = dest / rel
                try:
                    stats = fix_smd(src, out_path)
                except Exception as exc:  # noqa: BLE001
                    print(f"fix failed {src}: {exc}", file=sys.stderr)
                    continue
                if stats["weights_rewritten"] or stats["triangles_dropped"]:
                    fixed += 1
                    print(f"  fixed {rel}: {stats['weights_rewritten']} vertices reweighted, "
                          f"{stats['triangles_dropped']} degenerate triangles dropped")
        print(f"\ncorrected copies written: {fixed} -> {dest}")
        print("originals untouched; re-run preflight on the copy to confirm, then swap it in")

    if args.json:
        Path(args.json).write_text(json.dumps({
            "generated_by": "scripts/source_preflight.py",
            "root": str(root),
            "qc_count": len(targets),
            "smd_parsed": len(cache),
            "counts": dict(counts),
            "by_code": dict(by_code),
            "models": infos,
            "issues": all_issues,
        }, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"json: {args.json}")

    raise SystemExit(1 if counts["error"] else 0)


if __name__ == "__main__":
    main()
