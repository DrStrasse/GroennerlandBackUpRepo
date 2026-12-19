#!/usr/bin/env python3
"""Ingest a modelsrc archive (single .zip, or split volumes) and inventory it.

Standard library only. Designed for the case where the archive arrives in
several pieces because a transfer channel caps file size:

    python scripts/ingest_modelsrc.py --zip part1.zip part2.zip --out sources/latest_modelsrc

or for 7-Zip style volumes (`modelsrc.zip.001`, `.002`, ...), which are one
stream split into bytes:

    python scripts/ingest_modelsrc.py --zip modelsrc.zip.001 modelsrc.zip.002 --concat ...

It extracts, de-duplicates nothing, never edits a file, and writes:
  * <out>/                 — the archive contents, structure preserved
  * reports/modelsrc_inventory.csv — path, kind, bytes, sha256, model, department
  * reports/modelsrc_summary.json  — counts per model/department + integrity notes
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

KINDS = {".smd", ".qc", ".vmt", ".vtf", ".vta", ".vrd", ".phy", ".vtx", ".vvd",
         ".txt", ".md", ".json", ".csv", ".blend", ".png", ".tga", ".psd"}
import re

MODEL_RE = re.compile(r"(?:^|/)((?:fe)?male_?\d+|cyborg\w*)(?:/|$)")
DEPARTMENTS = ("army", "fg", "orpo", "sec", "komitet", "gestapo", "party")


def lfs_pointer(data: bytes) -> bool:
    return data.startswith(b"version https://git-lfs")


def classify(name: str) -> tuple[str, str, str]:
    low = name.lower().replace("\\", "/")
    match = MODEL_RE.search(low)
    model = match.group(1) if match else ""
    dept = ""
    for token in DEPARTMENTS:
        if f"/{token}/" in low or f"_{token}_" in low or f"_{token}." in low:
            dept = token
            break
    kind = Path(low).suffix.lstrip(".")
    return model, dept, kind


def open_archive(paths: list[Path], concat: bool, tmpdir: Path) -> zipfile.ZipFile:
    if not concat and len(paths) == 1:
        return zipfile.ZipFile(paths[0])
    if not concat:
        raise SystemExit("Several archives given without --concat: pass one zip or use --concat "
                         "for 7-Zip style split volumes.")
    merged = tmpdir / "merged.zip"
    with merged.open("wb") as out:
        for part in paths:
            with part.open("rb") as src:
                shutil.copyfileobj(src, out, 1 << 20)
    return zipfile.ZipFile(merged)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--zip", type=Path, nargs="+", required=True, help="archive or ordered volumes")
    ap.add_argument("--concat", action="store_true", help="join the given files byte-by-byte first")
    ap.add_argument("--out", type=Path, required=True, help="extraction folder")
    ap.add_argument("--inventory", type=Path, default=Path("reports/modelsrc_inventory.csv"))
    ap.add_argument("--summary", type=Path, default=Path("reports/modelsrc_summary.json"))
    ap.add_argument("--kinds", nargs="*", default=sorted(k.lstrip(".") for k in KINDS))
    ap.add_argument("--dry-run", action="store_true", help="inventory only, extract nothing")
    args = ap.parse_args()

    for part in args.zip:
        if not part.is_file():
            raise SystemExit(f"missing part: {part}")
    kinds = {"." + k.lower().lstrip(".") for k in args.kinds}

    rows: list[dict] = []
    lfs_hits: list[str] = []
    empty: list[str] = []
    per_md = defaultdict(int)
    per_kind = Counter()

    with tempfile.TemporaryDirectory() as tmp:
        zf = open_archive(args.zip, args.concat, Path(tmp))
        try:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                suffix = Path(info.filename).suffix.lower()
                if suffix not in kinds:
                    continue
                model, dept, kind = classify(info.filename)
                with zf.open(info) as fh:
                    head = fh.read(64)
                    fh.seek(0)
                    digest = hashlib.sha256()
                    for chunk in iter(lambda: fh.read(1 << 20), b""):
                        digest.update(chunk)
                if lfs_pointer(head):
                    lfs_hits.append(info.filename)
                if info.file_size == 0:
                    empty.append(info.filename)
                target = args.out / info.filename
                if not args.dry_run:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(info) as src, target.open("wb") as out:
                        shutil.copyfileobj(src, out, 1 << 20)
                rows.append({"path": info.filename, "kind": kind, "bytes": info.file_size,
                             "sha256": digest.hexdigest(), "model": model,
                             "department": dept, "extracted": not args.dry_run})
                per_kind[kind] += 1
                per_md[f"{model or '?'}/{dept or '-'}"] += 1
        finally:
            zf.close()

    if not args.dry_run:
        args.inventory.parent.mkdir(parents=True, exist_ok=True)
        with args.inventory.open("w", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=["path", "kind", "bytes", "sha256",
                                                    "model", "department", "extracted"])
            writer.writeheader()
            writer.writerows(rows)
        summary = {
            "parts": [str(p) for p in args.zip],
            "part_bytes": sum(p.stat().st_size for p in args.zip),
            "files": len(rows),
            "bytes": sum(r["bytes"] for r in rows),
            "by_kind": dict(per_kind.most_common()),
            "by_model_department": dict(sorted(per_md.items(), key=lambda kv: -kv[1])),
            "lfs_pointer_members": lfs_hits,
            "empty_members": empty,
            "warning": "lfs_pointer_members would mean the archive carries pointers, not sources."
                       if lfs_hits else None,
        }
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        args.summary.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
        print(json.dumps({"files": summary["files"], "bytes": summary["bytes"],
                          "by_kind": summary["by_kind"],
                          "models": len(per_md), "lfs_pointers": len(lfs_hits)},
                         ensure_ascii=False, indent=2))
    else:
        print(json.dumps({"would_extract": len(rows),
                          "bytes": sum(r["bytes"] for r in rows),
                          "by_kind": dict(per_kind.most_common()),
                          "lfs_pointers": len(lfs_hits)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
