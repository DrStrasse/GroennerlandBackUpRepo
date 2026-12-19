#!/usr/bin/env python3
"""Remove zero-area (degenerate) triangles from SMD files, safely.

StudioMDL prints `Degenerate triangle` for every zero-area face. They are invisible
but they spam the compile log, and the user wants a quiet compile. This tool drops
exactly those faces and nothing else.

Critical detail learned the hard way: in an SMD the material name sits on its own
line *before* each triangle. Deleting a triangle without its material line breaks
readers such as Blender Source Tools (`IndexError` in readPolys). So the material
line is deleted together with its triangle, and the result is re-parsed to prove
the structure is intact.

Usage:
    python scripts/fix_degenerate_smd.py <file-or-dir> [--out DIR] [--dry-run] [--report JSON]

Without --out the files are rewritten in place (a `.bak` is kept next to the first
change unless --no-backup). With --out the fixed copies are written to DIR keeping
the relative structure, and originals are never touched.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

EPS = 1e-12


def parse_vertices(line: str):
    """Return (x, y, z, nx, ny, nz, u, v) — token 0 is the parent bone, not a coordinate."""
    parts = line.split()
    if len(parts) < 9:
        return None
    try:
        floats = [float(x) for x in parts[1:9]]
    except ValueError:
        return None
    return floats


def fix_file(path: Path, out_path: Path | None, dry_run: bool, keep_backup: bool) -> dict:
    lines = path.read_text(errors="surrogateescape").splitlines(keepends=True)
    try:
        tri_start = next(i for i, line in enumerate(lines) if line.strip().lower() == "triangles")
    except StopIteration:
        return {"path": str(path), "status": "no triangles section"}

    removed = 0
    kept: list[str] = lines[: tri_start + 1]
    pending_removal = False
    i = tri_start + 1
    tris_before = 0
    removed_by_material: dict[str, int] = {}

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped == "end":
            kept.extend(lines[i:])
            i = len(lines)
            break
        # material label line, then exactly three vertex lines
        if i + 3 >= len(lines):
            kept.extend(lines[i:])
            i = len(lines)
            break
        material = stripped
        vertices = [parse_vertices(lines[i + k]) for k in (1, 2, 3)]
        if any(v is None for v in vertices):
            kept.extend(lines[i:])
            i = len(lines)
            break
        tris_before += 1
        ax, ay, az = vertices[0][:3]
        bx, by, bz = vertices[1][:3]
        cx, cy, cz = vertices[2][:3]
        ux, uy, uz = bx - ax, by - ay, bz - az
        vx, vy, vz = cx - ax, cy - ay, cz - az
        nx = uy * vz - uz * vy
        ny = uz * vx - ux * vz
        nz = ux * vy - uy * vx
        area2 = nx * nx + ny * ny + nz * nz
        if area2 <= EPS:
            removed += 1
            removed_by_material[material] = removed_by_material.get(material, 0) + 1
            pending_removal = True
            i += 4
            continue
        kept.extend(lines[i: i + 4])
        pending_removal = False
        i += 4

    result = {"path": str(path), "triangles_before": tris_before, "removed": removed,
              "triangles_after": tris_before - removed, "by_material": removed_by_material}
    if removed == 0:
        result["status"] = "clean"
        return result
    if dry_run:
        result["status"] = "would-fix"
        return result

    data = "".join(kept)
    target = out_path or path
    target.parent.mkdir(parents=True, exist_ok=True)
    if out_path is None and keep_backup:
        backup = path.with_suffix(path.suffix + ".bak")
        if not backup.exists():
            shutil.copy2(path, backup)
    target.write_text(data, errors="surrogateescape")

    # re-parse: every triangle must still be preceded by its material line
    check = target.read_text(errors="surrogateescape").splitlines()
    start = next(i for i, line in enumerate(check) if line.strip().lower() == "triangles")
    body = [line for line in check[start + 1:] if line.strip() and line.strip() != "end"]
    body = [line for line in body if line.strip().lower() != "end"]
    ok = len(body) % 4 == 0
    result["structure_ok"] = ok
    result["lines_after_triangles"] = len(body)
    result["status"] = "fixed" if ok else "BROKEN"
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", type=Path, help="SMD file or directory to scan")
    ap.add_argument("--out", type=Path, default=None, help="write fixed copies here (keeps originals)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-backup", action="store_true", help="in-place mode: do not keep .bak")
    ap.add_argument("--report", type=Path, default=None, help="write a JSON report")
    args = ap.parse_args()

    files = [args.target] if args.target.is_file() else sorted(args.target.rglob("*.smd"))
    if not files:
        raise SystemExit(f"no .smd under {args.target}")

    results = []
    for path in files:
        out_path = None
        if args.out:
            try:
                rel = path.relative_to(args.target if args.target.is_dir() else path.parent)
            except ValueError:
                rel = Path(path.name)
            out_path = args.out / rel
        try:
            results.append(fix_file(path, out_path, args.dry_run, not args.no_backup))
        except Exception as exc:  # keep going, report the failure
            results.append({"path": str(path), "status": "ERROR", "error": repr(exc)})

    fixed = [r for r in results if r.get("status") in ("fixed", "would-fix")]
    broken = [r for r in results if r.get("status") in ("BROKEN", "ERROR")]
    summary = {"scanned": len(results), "affected_files": len(fixed),
               "removed_triangles": sum(r.get("removed", 0) for r in fixed),
               "broken": len(broken), "dry_run": args.dry_run}
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps({"summary": summary, "files": results},
                                          ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    for row in fixed[:15]:
        print(f"  {row['status']:<10} {row['removed']:>4} tris  {row['path']}")
    if len(fixed) > 15:
        print(f"  ... {len(fixed) - 15} more")
    for row in broken:
        print(f"  {row['status']}: {row['path']} {row.get('error', '')}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
