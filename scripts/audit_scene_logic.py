#!/usr/bin/env python3
"""Аудит логики размещения для сборочных скриптов (ДМ-4 и не только).

Зачем: глазами я пропускал «летающие» кронштейны, перегородки на маршах и
консоли посреди прохода. Этот скрипт проверяет геометрию формально — по
правилам из `docs/AUDIT_RULES_RU.md` — и печатает список нарушений с адресами
деталей (модель, материал, bbox). Гонять после каждой правки сборки:

    python3 scripts/audit_scene_logic.py                 # отчёт в stdout
    python3 scripts/audit_scene_logic.py --repeat 12     # 12 прогонов подряд
    python3 scripts/audit_scene_logic.py --json /tmp/a.json --journal docs/REMARKS_LOG_RU.md

Правила (подробно — в документе):

* **R1 опора** — деталь либо стоит на полу/потолке, либо примыкает к стене,
  либо пересекается габаритом с другой деталью. Висящих деталей нет.
* **R2 проход** — в габарите обхода и на маршах лестницы ничего не стоит.
* **R3 площадка** — над ходовой поверхностью свободно 100 юнитов.
* **R4 дубли** — нет деталей-двойников в одной точке.
* **R5 утопленные** — нет деталей, целиком спрятанных внутри другой.
* **R6 крепление** — кронштейны/лотки/щиты касаются стены или несущей детали.

Габариты проходов берутся из констант сборочного модуля, поэтому правило
работает и после изменения размеров зала.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R = load(HERE / "build_darkmatter_reactor.py", "build_darkmatter_reactor")


# --------------------------------------------------------------------------- #
# сбор деталей
# --------------------------------------------------------------------------- #

class Part:
    __slots__ = ("model", "index", "mat", "ntri", "lo", "hi", "c", "pts", "key")

    def __init__(self, model, index, mat, tris):
        self.model, self.index, self.mat = model, index, mat
        v = np.array([p for t in tris for p in t[:3]], dtype=np.float64)
        self.lo, self.hi = v.min(axis=0), v.max(axis=0)
        self.c = (self.lo + self.hi) / 2.0
        self.ntri = len(tris)
        # вершины нужны радиусным правилам: bbox дуги даёт ложные срабатывания
        if len(v) > 6000:
            v = v[np.linspace(0, len(v) - 1, 6000).astype(int)]
        self.pts = v
        # ключ дубля — исходный набор вершин (сортировка склеивала повёрнутые
        # на 45/135° копии одной и той же коробки)
        self.key = hash(np.round(v, 2).tobytes())

    def radii(self):
        return np.hypot(self.pts[:, 0], self.pts[:, 1])

    def volume(self):
        s = self.size
        return float(max(s[0], 1e-6) * max(s[1], 1e-6) * max(s[2], 1e-6))

    @property
    def size(self):
        return self.hi - self.lo

    def as_dict(self):
        return {"model": self.model, "part": self.index, "mat": self.mat,
                "tri": self.ntri,
                "lo": [round(float(x), 1) for x in self.lo],
                "hi": [round(float(x), 1) for x in self.hi]}

    def label(self):
        s = self.size
        return (f"{self.model}#{self.index:03d} {self.mat:14s} "
                f"центр ({self.c[0]:7.1f},{self.c[1]:7.1f},{self.c[2]:7.1f}) "
                f"габарит ({s[0]:5.1f}×{s[1]:5.1f}×{s[2]:5.1f})")


def collect():
    """Детали всех сборок в мировых координатах + консоли в точках установки."""
    parts: list[Part] = []
    for model, fn in (("hall", R.hall), ("core", R.core), ("gantry", R.gantry)):
        asm = fn()
        for i, (mat, tris) in enumerate(asm.items):
            parts.append(Part(model, i, mat, tris))
    # консоль — отдельный проп; проверяем её в точках, где её ставит уровень
    con = R.console()
    for k, spot in enumerate(R.CONSOLE_PLACEMENTS):
        az, rad, yaw = spot["az"], spot["radius"], spot["yaw"]
        moved = con.xf(move=(rad * np.cos(np.radians(az)), rad * np.sin(np.radians(az)), 0.0),
                       rot=(0.0, 0.0, yaw))
        for i, (mat, tris) in enumerate(moved.items):
            parts.append(Part(f"console@{az:.0f}", i, mat, tris))
    return parts


# --------------------------------------------------------------------------- #
# проверки
# --------------------------------------------------------------------------- #

def bbox_overlap(a: Part, b: Part, tol=2.0) -> bool:
    return bool(np.all(a.lo - tol <= b.hi) and np.all(b.lo - tol <= a.hi))


def rule_support(parts):
    """R1/R6: деталь стоит на полу, примыкает к стене/потолку или к другой детали."""
    bad = []
    for p in parts:
        if p.lo[2] <= 2.0:                       # пол
            continue
        if p.hi[2] >= R.HEIGHT - 2.0:            # потолок
            continue
        if max(abs(p.lo[0]), abs(p.hi[0]), abs(p.lo[1]), abs(p.hi[1])) >= R.HALF - 2.0:
            continue                             # стена
        if any(q is not p and bbox_overlap(p, q) for q in parts):
            continue                             # примыкает к другой детали
        bad.append(p)
    return bad


def rule_aisle(parts):
    """R2: габарит прохода по обходу — свободен."""
    r0, r1 = R.WALK_IN + 34.0, R.WALK_OUT - 34.0
    z0, z1 = R.WALK_Z + 12.0, R.WALK_Z + 200.0
    bad = []
    for p in parts:
        if p.hi[2] < z0 or p.lo[2] > z1:
            continue
        rr = p.radii()
        if rr.max() >= r0 and rr.min() <= r1:
            bad.append(p)
    return bad


def rule_stairs(parts):
    """R2: габарит маршей — над проступью 12…110 юнитов свободно.

    Проверяются реальные вершины детали (bbox дуги/цилиндра давал ложные
    срабатывания на стене и подиуме). Настил и проступи (`dm_ribbed`) в
    проверку не входят только пока сами лежат на линии проступи: настил
    мостика над маршем по-прежнему считается препятствием.
    """
    bad = []
    for fl in R.STAIR_FLIGHTS:
        fx_top, fz_top = fl["x_top"], fl["z_top"]
        direction = fl["dir"]
        fy0, fy1 = fl["y0"] + 20.0, fl["y1"] - 20.0
        run = R.STEP_TREAD * fl["steps"]
        drop = R.STEP_RISE * fl["steps"]
        for p in parts:
            v = p.pts
            inb = (v[:, 1] > fy0) & (v[:, 1] < fy1)
            if direction < 0:
                inb &= (v[:, 0] > fx_top - run - 8.0) & (v[:, 0] < fx_top + 8.0)
                t = np.clip((fx_top - v[:, 0]) / run, 0.0, 1.0)
            else:
                inb &= (v[:, 0] < fx_top + run + 8.0) & (v[:, 0] > fx_top - 8.0)
                t = np.clip((v[:, 0] - fx_top) / run, 0.0, 1.0)
            if not inb.any():
                continue
            z_line = fz_top - drop * t[inb]
            vv = v[inb]
            hit = (vv[:, 2] > z_line + 12.0) & (vv[:, 2] < z_line + 110.0)
            if p.mat == "dm_ribbed" and np.all(vv[:, 2] <= z_line + 12.0):
                continue                       # сама проступь/настил марша
            if hit.any():
                bad.append(p)
                break
    return bad


def rule_headroom(parts):
    """R3: над настилом обхода свободно 100 юнитов (кроме ограждений у кромок)."""
    bad = []
    z0 = R.WALK_Z + 2.0
    z1 = R.WALK_Z + 100.0
    for p in parts:
        if p.hi[2] < z0 or p.lo[2] > z1:
            continue
        rr = p.radii()
        # полоса хода: внутри настила, минус 22 юнита у каждой кромки
        if rr.max() >= R.WALK_IN + 22.0 and rr.min() <= R.WALK_OUT - 22.0:
            bad.append(p)
    return bad


def rule_duplicates(parts):
    """R4: детали-двойники в одной точке (одинаковая геометрия, z-fighting)."""
    bad = []
    seen = {}
    for i, a in enumerate(parts):
        for b in parts[i + 1:]:
            if a.model != b.model or a.mat != b.mat:
                continue
            if np.all(np.abs(a.lo - b.lo) < 1.0) and np.all(np.abs(a.hi - b.hi) < 1.0):
                if a.key == b.key:
                    bad.append((a, b))
    return bad


def rule_submerged(parts):
    """R5: мусор — мелкая деталь того же материала целиком внутри крупной.

    Накладные панели, врезные лотки и спицы в ступице сюда не попадают: они
    либо другого материала, либо заметной доли объёма. Ловится именно «остаток»
    от перестроенной геометрии.
    """
    bad = []
    for i, a in enumerate(parts):
        for b in parts[i + 1:]:
            if a.model != b.model or a.mat != b.mat:
                continue
            for inner, outer in ((a, b), (b, a)):
                if np.all(inner.lo > outer.lo + 1.5) and np.all(inner.hi < outer.hi - 1.5) \
                        and inner.volume() < 0.02 * outer.volume():
                    bad.append((inner, outer))
                    break
    return bad


# (код, описание, функция, считать ли нарушением сборки)
RULES = [
    ("R1", "опора: деталь ни на чём не держится", rule_support, True),
    ("R2", "проход обхода: габарит перекрыт", rule_aisle, True),
    ("R2", "проход маршей: габарит перекрыт", rule_stairs, True),
    ("R3", "высота над настилом меньше 100", rule_headroom, True),
    ("R4", "деталь-двойник в той же точке", rule_duplicates, True),
    ("R5", "мелкий мусор внутри детали", rule_submerged, False),
]


def run_once(parts, verbose=True, limit=8):
    findings = []
    for code, text, fn, blocking in RULES:
        bad = fn(parts)
        findings.append({"rule": code, "text": text, "count": len(bad), "blocking": blocking,
                         "items": [p.label() if isinstance(p, Part)
                                   else (p[0].label(), p[1].label()) for p in bad[:limit]]})
        if verbose:
            mark = "ok " if not bad else ("!! " if blocking else "~  ")
            print(f"{mark}{code} {text:44s} {len(bad):3d}")
            for p in bad[:limit]:
                if isinstance(p, Part):
                    print(f"      {p.label()}")
                else:
                    print(f"      {p[0].label()}  ⊂  {p[1].label()}")
    return findings


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=1, help="сколько прогонов подряд")
    ap.add_argument("--json", default=None)
    ap.add_argument("--journal", default=None, help="дописать строку в журнал замечаний")
    ap.add_argument("--label", default="", help="метка правки для журнала")
    a = ap.parse_args()

    parts = collect()
    print(f"[audit] деталей: {len(parts)}, моделей: "
          f"{len({p.model.split('@')[0] for p in parts})}")
    worst = None
    for i in range(a.repeat):
        if a.repeat > 1:
            print(f"--- прогон {i + 1}/{a.repeat} ---")
        findings = run_once(parts, verbose=(a.repeat == 1 or i == a.repeat - 1))
        total = sum(f["count"] for f in findings if f["blocking"])
        if worst is None or total < worst:
            worst = total
    total = sum(f["count"] for f in findings if f["blocking"])
    print(f"[audit] нарушений: {total}")
    if a.json:
        Path(a.json).write_text(json.dumps({"parts": len(parts), "findings": findings},
                                           indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if a.journal:
        line = (f"| {a.label or 'прогон'} | {len(parts)} | "
                + " | ".join(str(f["count"]) for f in findings)
                + f" | **{total}** |\n")
        with open(a.journal, "a", encoding="utf-8") as fh:
            fh.write(line)
    return 1 if total else 0


if __name__ == "__main__":
    raise SystemExit(main())
