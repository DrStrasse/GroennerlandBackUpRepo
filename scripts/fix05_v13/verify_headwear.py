"""Проверка посадки головных уборов: до/после (FIX05 V13).

Читает исходное дерево (`--src`) и исправленное (`--patched`), для каждого
состояния headwear считает знаковую дистанцию до головы по уникальным вершинам:

  inside  — сколько вершин внутри головы (проникновение),
  deep    — максимальная глубина проникновения,
  gap     — минимальный зазор до поверхности головы,
  contact — сколько вершин в контакте (0 < зазор < 0.35),
  moved   — сколько вершин сдвинуто относительно исходника.

Запуск:
  python3 scripts/fix05_v13/verify_headwear.py --src <source_current> --patched <patched> \
      --report <json> [--model female_01 ...]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from smd_geometry import Smd, Surface

HEADWEAR = ("hat_peaked.smd", "hat_cap.smd", "hat_beret.smd",
            "hat_peaked_hair.smd", "hat_cap_hair.smd", "hat_beret_hair.smd")
DEPARTMENTS = ("fg", "orpo", "gestapo", "komitet", "army", "party")


def metrics(smd: Smd, head: Surface, positions: np.ndarray | None = None) -> dict:
    pos = smd.positions if positions is None else positions
    groups = smd.welded_groups(pos)
    uniq, first = np.unique(groups, return_index=True)
    signed, _ = head.signed_distance(pos[first])
    return {
        "unique_verts": int(len(uniq)),
        "inside": int((signed < 0).sum()),
        "deep": round(float((-signed[signed < 0]).max()) if (signed < 0).any() else 0.0, 3),
        "gap": round(float(signed.min()), 3),
        "contact": int(((signed > 0) & (signed < 0.35)).sum()),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, type=Path)
    ap.add_argument("--patched", required=True, type=Path)
    ap.add_argument("--report", type=Path, default=None)
    ap.add_argument("--models", nargs="*", default=None)
    args = ap.parse_args()

    src = args.src / "modelsrc" if (args.src / "modelsrc").is_dir() else args.src
    patched = args.patched / "modelsrc" if (args.patched / "modelsrc").is_dir() else args.patched
    models = args.models or sorted(p.name for p in src.iterdir() if (p / "common" / "head.smd").exists())

    rows = []
    bad = 0
    for model in models:
        head = Surface.from_smd(Smd(src / model / "common" / "head.smd"))
        for hat_name in HEADWEAR:
            for dept in DEPARTMENTS:
                src_path = src / model / dept / hat_name
                if not src_path.exists():
                    continue
                patched_path = patched / model / dept / hat_name
                before = metrics(Smd(src_path), head)
                if patched_path.exists():
                    patched_smd = Smd(patched_path)
                    after = metrics(patched_smd, head)
                    moved = int((np.linalg.norm(patched_smd.positions
                                                - Smd(src_path).positions, axis=1) > 1e-4).sum())
                else:
                    after = dict(before)
                    moved = 0
                status = "ok" if after["inside"] == 0 else "ЕСТЬ ПРОНИКНОВЕНИЕ"
                if after["inside"]:
                    bad += 1
                rows.append({"model": model, "dept": dept, "file": hat_name,
                             "before": before, "after": after, "moved_verts": moved,
                             "status": status})

    for row in rows:
        b, a = row["before"], row["after"]
        print(f"{row['model']:16}{row['dept']:9}{row['file']:22}"
              f" inside {b['inside']:5}->{a['inside']:3}"
              f"  deep {b['deep']:5.2f}->{a['deep']:5.2f}"
              f"  gap {b['gap']:6.2f}->{a['gap']:5.2f}"
              f"  contact {b['contact']:5}->{a['contact']:5}"
              f"  moved {row['moved_verts']:6}")
    print(f"строк: {len(rows)}, с остаточным проникновением: {bad}")
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
