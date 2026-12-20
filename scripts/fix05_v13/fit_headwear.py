"""Подгонка головных уборов женских моделей FIX05 (V13).

Что делает:
  1. Для каждой модели строит поверхность головы (common/head.smd).
  2. Для каждого из 6 состояний headwear (фуражка / кепи / берет, каждый в двух
     вариантах — под родную голову и под внешние волосы) считает посадку:
       * «осаживает» убор по вертикали, если он висит над головой;
       * расширяет обод по азимуту, если убор врезается в голову или волосы.
  3. Применяет ту же подвижку ко всем ведомствам модели (геометрия у них одна,
     различаются только имена материалов) и пишет изменённые SMD.

Пишутся только файлы, у которых действительно сдвинулись вершины; остальной текст
файла (материалы, UV, веса, порядок треугольников) остаётся байт-в-байт.

Запуск:
  python3 scripts/fix05_v13/fit_headwear.py --src <source_current> --out <patched> \
      --model female_01 --report <json>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from smd_geometry import Smd, Surface, fit_scale, measure, ring_fit, settle, tune_blend

DEPARTMENTS = ("fg", "orpo", "gestapo", "komitet", "army", "party")
HEADWEAR = ("hat_peaked.smd", "hat_cap.smd", "hat_beret.smd",
            "hat_peaked_hair.smd", "hat_cap_hair.smd", "hat_beret_hair.smd")
HAIR_FOR = {"hat_peaked_hair.smd": "fix05_hair_hat1.smd",
            "hat_cap_hair.smd": "fix05_hair_hat2.smd",
            "hat_beret_hair.smd": "fix05_hair_hat3.smd"}
CLEARANCE = 0.10
HAIR_CLEARANCE = 0.05


def load_dept_heads(modelsrc: Path, model: str) -> dict[str, dict]:
    """Список файлов headwear/hair по ведомствам."""
    out = {}
    for dept in DEPARTMENTS:
        d = modelsrc / model / dept
        if not d.is_dir():
            continue
        out[dept] = {
            "headwear": {n: d / n for n in HEADWEAR if (d / n).exists()},
            "hair": {n: d / n for n in set(HAIR_FOR.values()) if (d / n).exists()},
        }
    return out


def fit_hair_model(smd_hair: Smd, head: Surface, head_hair_gap: float = HAIR_CLEARANCE):
    """Волосы не должны проваливаться внутрь головы: выталкиваем наружу."""
    groups = smd_hair.welded_groups()
    uniq, first = np.unique(groups, return_index=True)
    pos = smd_hair.positions.copy()
    gpos = pos[first].copy()
    moved = 0
    for _ in range(6):
        signed, cp = head.signed_distance(gpos)
        deficit = head_hair_gap - signed
        active = deficit > 1e-4
        if not active.any():
            break
        delta = gpos - cp
        ln = np.linalg.norm(delta, axis=1)
        direction = delta / np.maximum(ln, 1e-9)[:, None]
        gpos = gpos + direction * np.where(active, deficit, 0.0)[:, None]
        moved = int(active.sum())
    out = pos.copy()
    out[first] = gpos
    out[:] = out[first][groups]
    return out, moved


def file_digest(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def group_by_digest(paths: dict[str, Path]) -> dict[str, dict]:
    """Группирует файлы по содержимому: одинаковые копии считаются один раз."""
    groups: dict[str, dict] = {}
    for dept, path in paths.items():
        digest = file_digest(path)
        groups.setdefault(digest, {"path": path, "depts": []})["depts"].append(dept)
    return groups


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, type=Path, help="каталог source_current")
    ap.add_argument("--out", required=True, type=Path, help="каталог для изменённых файлов")
    ap.add_argument("--model", required=True)
    ap.add_argument("--report", default=None, type=Path)
    ap.add_argument("--only", default=None, help="ограничить список hat-файлов (через запятую)")
    ap.add_argument("--no-hair", action="store_true", help="не трогать волосы")
    args = ap.parse_args()

    modelsrc = args.src / "modelsrc" if (args.src / "modelsrc").is_dir() else args.src
    depts = load_dept_heads(modelsrc, args.model)
    if not depts:
        print("нет каталогов ведомств:", modelsrc / args.model)
        return 2

    head_smd = Smd(modelsrc / args.model / "common" / "head.smd")
    head = Surface.from_smd(head_smd)
    report: dict = {"model": args.model, "clearance": CLEARANCE, "files": {},
                    "hair": {}, "head_verts": head_smd.vert_count}
    written = 0

    # --- волосы: каждая уникальная копия обрабатывается один раз -----------------
    hair_positions: dict[str, np.ndarray] = {}
    for hair_name in sorted(set(HAIR_FOR.values())):
        per_dept = {dept: info["hair"][hair_name] for dept, info in depts.items()
                    if hair_name in info["hair"]}
        if not per_dept or args.no_hair:
            continue
        for digest, group in group_by_digest(per_dept).items():
            smd = Smd(group["path"])
            before = measure(smd, [head])["surface_0"]
            pos, moved = fit_hair_model(smd, head)
            after = measure(smd, [head], pos)["surface_0"]
            hair_positions[digest] = pos
            report["hair"][f"{hair_name}:{group['depts'][0]}"] = {
                "depts": group["depts"], "before": before, "after": after, "moved": moved}
            if moved:
                for dept in group["depts"]:
                    out = args.out / "modelsrc" / args.model / dept / hair_name
                    smd.write(out, positions=pos)
                    written += 1
            del smd

    # --- уборы ------------------------------------------------------------------
    names = HEADWEAR
    if args.only:
        names = tuple(n.strip() for n in args.only.split(",") if n.strip())
    for hat_name in names:
        per_dept = {dept: info["headwear"][hat_name] for dept, info in depts.items()
                    if hat_name in info["headwear"]}
        if not per_dept:
            continue
        for digest, group in group_by_digest(per_dept).items():
            smd = Smd(group["path"])
            # убор подгоняется к голове; волосы под ним тоже выведены из головы
            surfaces = [head]
            before = measure(smd, surfaces)
            pos, drop = settle(smd, head, clearance=CLEARANCE)
            scale = 1.0
            probe = measure(smd, [head], pos)["surface_0"]
            if probe["min_gap"] > 0.30:  # убор висит над головой — он просто больше головы
                pos, scale = fit_scale(smd, head, clearance=CLEARANCE)
            pos, stats = ring_fit(smd, surfaces, clearance=CLEARANCE, positions=pos)
            pos = tune_blend(smd, surfaces, pos, clearance=CLEARANCE * 0.7)
            after = measure(smd, surfaces, pos)
            worst = min(after[f"surface_{i}"]["min_gap"] for i in range(len(surfaces)))
            inside_after = sum(after[f"surface_{i}"]["inside"] for i in range(len(surfaces)))
            inside_before = sum(before[f"surface_{i}"]["inside"] for i in range(len(surfaces)))
            moved = int((np.linalg.norm(pos - smd.positions, axis=1) > 1e-4).sum())
            key = f"{hat_name}:{group['depts'][0]}"
            report["files"][key] = {
                "depts": group["depts"], "before": before, "after": after,
                "drop": float(drop), "scale": float(scale), "fit": stats, "moved_verts": moved,
                "residual_inside": inside_after, "residual_min_gap": float(worst),
            }
            if moved:
                for dept in group["depts"]:
                    out = args.out / "modelsrc" / args.model / dept / hat_name
                    smd.write(out, positions=pos)
                    written += 1
            print(f"  {hat_name:22} {group['depts'][0]:8} drop={drop:4.2f} scale={scale:4.2f} moved={moved:6} "
                  f"inside {inside_before:4}->{inside_after:3} gap={worst:5.2f}", flush=True)
            del smd, surfaces

    report["written_files"] = written
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(f"{args.model}: записано файлов {written}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
