"""Сборка патча V13 (посадка головных уборов + группы armband) для FIX05.

Патч не тащит в репозиторий мегабайты SMD: для каждого изменённого файла
считается дельта из сдвинутых вершин (индекс + смещение), а маленькие файлы
(.qc, BODYGROUPS.json) кладутся целиком. Итог — ZIP на несколько мегабайт,
который применяется скриптом `apply_headwear_patch.py`.

Запуск:
  python3 scripts/fix05_v13/build_pack.py --src <source_current> --patched <patched_tree> \
      --zip <out.zip> --report <report.json> --previews <dir>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from smd_geometry import Smd

MAGIC = b"GFP2"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _fmt(values: np.ndarray) -> np.ndarray:
    """Текстовые значения координат ровно в том виде, как их пишет SMD."""
    return np.array([f"{float(v):.6f}" for v in values])


def delta_for_smd(src_path: Path, new_positions: np.ndarray) -> bytes:
    """Бинарная заплатка: только изменившиеся вершины (индекс + новые координаты).

    Признак «вершина изменилась» — изменился её текст в SMD (6 знаков после
    запятой), а не только числовое значение: иначе на округлении появлялись бы
    расхождения в один микрон. Координаты пишутся целыми в микроединицах
    (1e-6 SU) — это ровно то, что попадает в файл.
    """
    src = Smd(src_path)
    if len(src.positions) != len(new_positions):
        raise ValueError(f"{src_path}: разное число вершин")
    old_fmt = np.stack([_fmt(src.positions[:, k]) for k in range(3)], axis=1)
    new_fmt = np.stack([_fmt(new_positions[:, k]) for k in range(3)], axis=1)
    changed = np.any(old_fmt != new_fmt, axis=1)
    idx = np.nonzero(changed)[0]
    out = bytearray(MAGIC)
    out += struct.pack("<I", len(idx))
    out += struct.pack("<I", len(src.positions))
    for i in idx:
        x, y, z = (int(round(float(v) * 1_000_000)) for v in new_fmt[i])
        out += struct.pack("<Iiii", int(i), x, y, z)
    return bytes(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, type=Path)
    ap.add_argument("--patched", required=True, type=Path)
    ap.add_argument("--zip", required=True, type=Path)
    ap.add_argument("--report", type=Path, default=None)
    ap.add_argument("--previews", type=Path, default=None)
    ap.add_argument("--docs", type=Path, default=None, help="README_RU.md для вложения")
    args = ap.parse_args()

    src = args.src / "modelsrc" if (args.src / "modelsrc").is_dir() else args.src
    patched = args.patched / "modelsrc" if (args.patched / "modelsrc").is_dir() else args.patched

    entries = []
    blobs: dict[str, bytes] = {}
    blob_index: dict[str, str] = {}
    total_delta = 0
    moved_total = 0
    for path in sorted(patched.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(patched)
        src_path = src / rel
        if not src_path.exists():
            continue
        if path.suffix.lower() == ".smd":
            og = Smd(src_path)
            new = Smd(path)
            if new.vert_count != og.vert_count:
                raise SystemExit(f"{rel}: изменилось число вершин, патч так не собирается")
            delta = delta_for_smd(src_path, new.positions)
            count = struct.unpack("<I", delta[4:8])[0]
            if count == 0:
                continue
            # одинаковая геометрия у ведомств даёт одинаковую дельту — храним один раз
            digest = hashlib.sha256(delta).hexdigest()[:16]
            name = next((n for n, d in blob_index.items() if d == digest), None)
            if name is None:
                name = f"deltas/{digest}.bin"
                blob_index[name] = digest
                blobs[name] = delta
            total_delta += len(delta)
            moved_total += int(count)
            entries.append({
                "path": str(rel).replace("\\", "/"),
                "kind": "smd-delta",
                "delta": name,
                "moved_vertices": int(count),
                "sha256_before": sha256_file(src_path),
                "sha256_after": sha256_file(path),
            })
        else:
            data = path.read_bytes()
            if data == src_path.read_bytes():
                continue
            name = f"files/{rel}".replace("\\", "/")
            blobs[name] = data
            entries.append({
                "path": str(rel).replace("\\", "/"),
                "kind": "file",
                "new": name,
                "sha256_before": sha256_file(src_path),
                "sha256_after": sha256_bytes(data),
            })

    manifest = {
        "pack": "gr_female_fix05_v13_headwear",
        "source": "female_fix05_full_sources/agent_handoff_v12/source_current",
        "clearance_target": 0.10,
        "files": entries,
        "totals": {
            "files": len(entries),
            "smd_deltas": sum(1 for e in entries if e["kind"] == "smd-delta"),
            "full_files": sum(1 for e in entries if e["kind"] == "file"),
            "moved_vertices": moved_total,
        },
    }
    blobs["PATCH_MANIFEST.json"] = json.dumps(manifest, indent=1, ensure_ascii=False).encode()

    applier = Path(__file__).resolve().parent / "apply_headwear_patch.py"
    blobs["apply_headwear_patch.py"] = applier.read_bytes()
    if args.docs and args.docs.exists():
        blobs["README_RU.md"] = args.docs.read_bytes()
    if args.previews and args.previews.is_dir():
        for png in sorted(args.previews.glob("*.png")):
            blobs[f"previews/{png.name}"] = png.read_bytes()

    args.zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name, data in sorted(blobs.items()):
            zf.writestr(name, data)

    size = args.zip.stat().st_size
    print(f"{args.zip}: {size} B, файлов в манифесте {len(entries)} "
          f"(дельты {manifest['totals']['smd_deltas']}, полные {manifest['totals']['full_files']}), "
          f"сдвинутых вершин {moved_total}, дельты без сжатия {total_delta} B")
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        report = dict(manifest)
        report["zip"] = {"path": str(args.zip), "bytes": size, "sha256": sha256_file(args.zip)}
        args.report.write_text(json.dumps(report, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
