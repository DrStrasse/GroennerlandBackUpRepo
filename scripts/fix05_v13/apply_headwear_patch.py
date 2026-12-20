#!/usr/bin/env python3
"""Применение патча V13 «посадка головных уборов» к исходникам FIX05.

Патч содержит:
  * дельты SMD (`*.bin`): только сдвинутые вершины (индекс + смещение), поэтому
    патч в десятки раз меньше самих моделей;
  * целиком исправленные `.qc` и `BODYGROUPS.json` (они маленькие);
  * `PATCH_MANIFEST.json` с хешами «до» и «после».

Примеры:
  # проверить, что патч подходит к дереву (ничего не пишет)
  python3 apply_headwear_patch.py --patch . --target <source_current> --dry-run

  # применить «на месте», сохранив оригиналы рядом как *.bak
  python3 apply_headwear_patch.py --patch . --target <source_current> --in-place

  # собрать исправленное дерево в отдельный каталог
  python3 apply_headwear_patch.py --patch . --target <source_current> --out <patched>

  # откатить изменения, сделанные с --in-place
  python3 apply_headwear_patch.py --patch . --target <source_current> --restore
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import struct
import sys
from pathlib import Path

MAGIC = b"GFP2"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_delta(path: Path):
    data = path.read_bytes()
    if data[:4] != MAGIC:
        raise ValueError(f"{path}: не дельта-файл V13")
    count, = struct.unpack("<I", data[4:8])
    vert_count, = struct.unpack("<I", data[8:12])
    out = []
    off = 12
    for _ in range(count):
        index, x, y, z = struct.unpack("<Iiii", data[off:off + 16])
        out.append((index, x / 1e6, y / 1e6, z / 1e6))
        off += 16
    return vert_count, out


def vertex_line_numbers(lines: list[str]) -> list[int]:
    out = []
    section = None
    for i, raw in enumerate(lines):
        s = raw.strip()
        if not s:
            continue
        if s in ("nodes", "skeleton", "triangles"):
            section = s
            continue
        if section == "triangles":
            if s == "end":
                section = None
                continue
            parts = s.split()
            if len(parts) >= 9 and parts[0].lstrip("-").isdigit():
                out.append(i)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--patch", default=".", type=Path, help="каталог распакованного патча")
    ap.add_argument("--target", required=True, type=Path, help="каталог source_current")
    ap.add_argument("--out", type=Path, default=None, help="куда сложить исправленные файлы")
    ap.add_argument("--in-place", action="store_true", help="править target, оригиналы -> *.bak")
    ap.add_argument("--restore", action="store_true", help="вернуть *.bak обратно")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    manifest = json.loads((args.patch / "PATCH_MANIFEST.json").read_text())
    target = args.target
    ok = skipped = failed = 0

    for entry in manifest["files"]:
        rel = Path(entry["path"])
        dst_root = target if (args.in_place or args.restore) else (args.out or target)

        if args.restore:
            bak = (target / rel).with_suffix((target / rel).suffix + ".bak")
            if bak.exists():
                shutil.copy2(bak, target / rel)
                ok += 1
            else:
                skipped += 1
            continue

        dst = dst_root / rel
        src = target / rel
        if not src.exists():
            print(f"  нет файла: {rel}")
            failed += 1
            continue

        if entry["kind"] == "file":
            new_bytes = (args.patch / entry["new"]).read_bytes()
        else:
            vert_count, moves = read_delta(args.patch / entry["delta"])
            text = src.read_text(errors="replace")
            lines = text.split("\n")
            idx_lines = vertex_line_numbers(lines)
            if len(idx_lines) != vert_count:
                print(f"  ! {rel}: вершин в файле {len(idx_lines)}, в патче {vert_count}")
                failed += 1
                continue
            # как и при подгонке, координаты всех вершин пишутся с 6 знаками —
            # иначе текст файла разошёлся бы с манифестом из-за округления
            for line_idx in idx_lines:
                parts = lines[line_idx].split()
                parts[1] = f"{float(parts[1]):.6f}"
                parts[2] = f"{float(parts[2]):.6f}"
                parts[3] = f"{float(parts[3]):.6f}"
                lines[line_idx] = " " + " ".join(parts)
            for index, x, y, z in moves:
                line_idx = idx_lines[index]
                parts = lines[line_idx].split()
                parts[1] = f"{x:.6f}"
                parts[2] = f"{y:.6f}"
                parts[3] = f"{z:.6f}"
                lines[line_idx] = " " + " ".join(parts)
            new_bytes = "\n".join(lines).encode()

        digest = hashlib.sha256(new_bytes).hexdigest()
        if digest != entry["sha256_after"]:
            print(f"  ! {rel}: результат не совпал с манифестом")
            failed += 1
            continue
        if args.dry_run:
            ok += 1
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if args.in_place and not (dst.with_suffix(dst.suffix + ".bak")).exists():
            shutil.copy2(dst, dst.with_suffix(dst.suffix + ".bak"))
        dst.write_bytes(new_bytes)
        ok += 1

    verb = "проверено" if args.dry_run else "записано"
    print(f"{verb}: {ok}, пропущено: {skipped}, ошибок: {failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
