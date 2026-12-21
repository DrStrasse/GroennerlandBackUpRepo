#!/usr/bin/env python3
"""Упаковать набор для сборки: список хешей, zip и ведомость проверки.

    python3 scripts/pack_compile_kit.py --dir compile/user_compile_kit_v2_bundle
"""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

EXCLUDE = {"SHA256SUMS.txt", "PACKAGE_VERIFICATION.json"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", type=Path, default=Path("compile/user_compile_kit_v2_bundle"))
    a = ap.parse_args()
    d = a.dir.resolve()
    files = sorted(p for p in d.iterdir() if p.is_file() and p.suffix not in (".zip",)
                   and p.name not in EXCLUDE)
    sums = "".join(f"{sha256(p)}  {p.name}\n" for p in files)
    (d / "SHA256SUMS.txt").write_text(sums)
    zip_path = d / "groennerland_compile_kit_v2.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, p.name)
    members = {}
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            members[info.filename] = {
                "bytes": info.file_size,
                "sha256": hashlib.sha256(zf.read(info)).hexdigest(),
            }
    verification = {
        "kit": "user_compile_kit_v2",
        "zip": zip_path.name,
        "zip_bytes": zip_path.stat().st_size,
        "zip_sha256": sha256(zip_path),
        "members": members,
        "native_compile": False,
        "note": "Набор для сборки нативным StudioMDL. Компилятор в песочницу не входит "
                "и здесь не запускался: compiled false, game_executed false.",
    }
    (d / "PACKAGE_VERIFICATION.json").write_text(
        json.dumps(verification, ensure_ascii=False, indent=1) + "\n")
    print(f"{zip_path.name}: {zip_path.stat().st_size} B, sha256 {verification['zip_sha256']}")
    print(f"файлов внутри: {len(members)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
