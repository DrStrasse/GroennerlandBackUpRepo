#!/usr/bin/env python3
"""Assemble one flat source tree (SMD + QC + materials) for a release branch.

Standard library only. Works on a normal (LFS-pulled) checkout; skips Git LFS
pointer files instead of copying 130-byte stubs, and reports everything it
skipped so the tree is never mistaken for complete.

Example (on a machine where `git lfs pull` works):

    python scripts/assemble_sources.py --out sources_latest \
        --v35-zip compile/v35/sources_v35.zip \
        --extra /path/to/modelsrc_female_and_party \
        --departments army fg orpo sec komitet gestapo party

Then:

    git checkout -b release/sources-latest
    git add sources_latest && git commit -m "All latest sources: males+females, 5 departments"
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

KINDS = {".smd", ".qc", ".vmt", ".vtf", ".vta", ".vrd", ".phy", ".vtx", ".vvd"}
DEPARTMENTS = ("army", "fg", "orpo", "sec", "komitet", "gestapo", "party")
# Trees that hold real, non-LFS sources in this repository (newest first).
DEFAULT_TREES = (
    "sources/v32",
    "compile/v16",
    "compile/v15",
    "source/modelsrc",
    "forces_source",
    "decompiled",
    "design/v11",
)


def is_lfs_pointer(path: Path) -> bool:
    try:
        with path.open("rb") as fh:
            return fh.read(64).startswith(b"version https://git-lfs")
    except OSError:
        return False


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def matches(path: Path, departments, kinds) -> bool:
    if kinds and path.suffix.lower() not in kinds:
        return False
    if departments:
        low = str(path).lower().replace("\\", "/")
        return any(re_part in low for d in departments for re_part in (f"/{d}/", f"_{d}_", f"_{d}.", f"/{d}_"))
    return True


def copy_tree(src_root: Path, dest_root: Path, rel_prefix: Path, departments, kinds, report, seen) -> None:
    """Copy every matching real file, skipping LFS pointers and duplicates."""
    if not src_root.is_dir():
        report["skipped_missing_trees"].append(str(src_root))
        return
    for path in sorted(src_root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in KINDS:
            continue
        if not matches(path, departments, kinds):
            continue
        if is_lfs_pointer(path):
            report["skipped_lfs_pointers"].append(str(path))
            continue
        digest = sha256(path)
        if digest in seen:
            report["skipped_duplicates"].append({"path": str(path), "duplicate_of": seen[digest]})
            continue
        seen[digest] = str(path)
        target = dest_root / rel_prefix / path.relative_to(src_root)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        report["copied"].append({"source": str(path), "target": str(target.relative_to(dest_root)),
                                 "bytes": path.stat().st_size, "sha256": digest})


def extract_zip(zip_path: Path, dest_root: Path, rel_prefix: Path, report) -> None:
    if not zip_path or not zip_path.is_file():
        report["skipped_missing_trees"].append(f"zip: {zip_path}")
        return
    if zip_path.stat().st_size < 1_000_000 or is_lfs_pointer(zip_path):
        report["skipped_lfs_pointers"].append(str(zip_path))
        return
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            if info.is_dir() or Path(info.filename).suffix.lower() not in KINDS:
                continue
            target = dest_root / rel_prefix / info.filename
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, target.open("wb") as out:
                shutil.copyfileobj(src, out)
            report["copied"].append({"source": f"{zip_path}!{info.filename}",
                                     "target": str(target.relative_to(dest_root)),
                                     "bytes": info.file_size, "sha256": sha256(target)})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", type=Path, default=Path("."), help="repository root (default: .)")
    ap.add_argument("--out", type=Path, required=True, help="destination folder, e.g. sources_latest")
    ap.add_argument("--v35-zip", type=Path, default=Path("compile/v35/sources_v35.zip"),
                    help="newest complete archive; must be a real file, not an LFS pointer")
    ap.add_argument("--extra", type=Path, action="append", default=[],
                    help="extra modelsrc tree (female_01 / party) copied to the top level; repeatable")
    ap.add_argument("--trees", nargs="*", default=list(DEFAULT_TREES), help="legacy trees to copy")
    ap.add_argument("--departments", nargs="*", default=list(DEPARTMENTS), help="departments to keep")
    ap.add_argument("--kinds", nargs="*", default=[k.lstrip(".") for k in sorted(KINDS)],
                    help="file kinds to keep (smd qc vmt vtf ...)")
    ap.add_argument("--zip-out", type=Path, default=None,
                    help="also write the assembled tree as one .zip (single-file handoff)")
    ap.add_argument("--dry-run", action="store_true", help="report only, copy nothing")
    args = ap.parse_args()

    repo = args.repo.resolve()
    out = args.out if args.out.is_absolute() else (repo / args.out)
    kinds = {"." + k.lower().lstrip(".") for k in args.kinds}
    report = {"copied": [], "skipped_lfs_pointers": [], "skipped_missing_trees": [],
              "skipped_duplicates": [], "dry_run": args.dry_run}
    seen: dict[str, str] = {}

    if args.dry_run:
        # Only enumerate what would be copied; do not touch the filesystem.
        for tree in args.trees:
            root = repo / tree
            if not root.is_dir():
                report["skipped_missing_trees"].append(tree)
                continue
            for path in root.rglob("*"):
                if path.is_file() and path.suffix.lower() in KINDS and matches(path, args.departments, kinds):
                    if is_lfs_pointer(path):
                        report["skipped_lfs_pointers"].append(str(path.relative_to(repo)))
                    else:
                        report["copied"].append({"source": str(path.relative_to(repo)),
                                                 "target": f"{tree}/{path.relative_to(root)}",
                                                 "bytes": path.stat().st_size})
        for extra in args.extra:
            if extra.is_dir():
                report["copied"].append({"source": f"extra: {extra}", "target": "(top level)"})
            else:
                report["skipped_missing_trees"].append(f"extra: {extra}")
        print(json.dumps(summarise(report), ensure_ascii=False, indent=2))
        return 0

    out.mkdir(parents=True, exist_ok=True)
    extract_zip((repo / args.v35_zip) if not args.v35_zip.is_absolute() else args.v35_zip,
                out, Path("v35"), report)
    for tree in args.trees:
        copy_tree(repo / tree, out, Path("legacy") / tree.replace("/", "_"),
                  args.departments, kinds, report, seen)
    for extra in args.extra:
        extra = extra if extra.is_absolute() else (repo / extra)
        copy_tree(extra, out, Path("latest"), args.departments, kinds, report, seen)

    if args.zip_out:
        args.zip_out.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(args.zip_out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for path in sorted(out.rglob("*")):
                if path.is_file():
                    zf.write(path, path.relative_to(out))
        report["zip_out"] = {"path": str(args.zip_out), "bytes": args.zip_out.stat().st_size,
                             "sha256": sha256(args.zip_out)}

    summary = summarise(report)
    (out / "MANIFEST.json").write_text(
        json.dumps({"summary": summary, **report}, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary["copied_files"] else 1


def summarise(report: dict) -> dict:
    by_kind: dict[str, int] = {}
    total = 0
    for row in report["copied"]:
        total += row.get("bytes", 0)
        suffix = Path(row["target"]).suffix.lower().lstrip(".") or "?"
        by_kind[suffix] = by_kind.get(suffix, 0) + 1
    return {
        "copied_files": len(report["copied"]),
        "copied_bytes": total,
        "copied_mib": round(total / 1048576, 1),
        "by_kind": dict(sorted(by_kind.items(), key=lambda kv: -kv[1])),
        "skipped_lfs_pointers": len(report["skipped_lfs_pointers"]),
        "skipped_duplicates": len(report["skipped_duplicates"]),
        "skipped_missing_trees": report["skipped_missing_trees"],
        "zip_out": report.get("zip_out"),
        "warning": "Textures (.vtf) and .blend/.zip come from Git LFS: run `git lfs pull` first, "
                   "otherwise they are 130-byte pointers and this script skips them.",
    }


if __name__ == "__main__":
    sys.exit(main())
