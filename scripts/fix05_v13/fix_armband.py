"""Исправление групп состояний `armband` в QC и BODYGROUPS.json (FIX05 V13).

Ошибка предыдущей сборки: у партийных моделей группа `armband` описана как
`band2, band2, blank` — один и тот же файл дважды, а пустое состояние стоит
последним. Из-за этого в игре повязка не выключается (состояние 0 всегда
показывает `band2`), а вариант `band1` недоступен.

Правильный порядок: сначала пустое состояние (`blank`), затем существующие
варианты повязки по возрастанию номера: `band1`, `band2`.

Скрипт идемпотентен: повторный запуск ничего не меняет.

Запуск:
  python3 scripts/fix05_v13/fix_armband.py --src <source_current> --out <patched> [--check]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

GROUP = "armband"
STUDIO_RE = re.compile(r'^\s*studio\s+"([^"]+)"', re.IGNORECASE)


def natural_key(name: str) -> tuple:
    return tuple(int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", name))


def find_block(lines: list[str], name: str) -> tuple[int, int] | None:
    """Границы блока `$bodygroup "name" { ... }`: (первая строка, последняя строка)."""
    for i, line in enumerate(lines):
        stripped = line.strip().lower()
        if stripped.startswith("$bodygroup") and f'"{name.lower()}"' in stripped:
            depth = 0
            started = False
            for j in range(i, len(lines)):
                depth += lines[j].count("{") - lines[j].count("}")
                if "{" in lines[j]:
                    started = True
                if started and depth <= 0:
                    return i, j
            return None
    return None


def desired_states(dept_dir: Path) -> list[str | None]:
    bands = sorted((p.name for p in dept_dir.glob("band*.smd")), key=natural_key)
    if bands:
        return [None] + bands
    if (dept_dir / "armband.smd").exists():
        return [None, "armband.smd"]
    return [None]


def current_states(lines: list[str], block: tuple[int, int]) -> list[str | None]:
    out: list[str | None] = []
    for line in lines[block[0] + 1:block[1]]:
        s = line.strip()
        if s.lower().startswith("blank"):
            out.append(None)
            continue
        m = STUDIO_RE.match(line)
        if m:
            out.append(m.group(1))
    return out


def render_block(header: str, indent: str, states: list[str | None]) -> list[str]:
    out = [header, indent + "{"]
    for state in states:
        out.append(indent + " " + ("blank" if state is None else f'studio "{state}"'))
    out.append(indent + "}")
    return out


def fix_qc(path: Path, out_path: Path | None, report: list[dict]) -> bool:
    lines = path.read_text(errors="replace").split("\n")
    block = find_block(lines, GROUP)
    want = desired_states(path.parent)
    if block is None:
        report.append({"qc": str(path), "status": "группа не найдена"})
        return False
    have = current_states(lines, block)
    if have == want:
        report.append({"qc": str(path), "status": "уже верно", "states": have})
        return False
    header = lines[block[0]]
    indent = re.match(r"\s*", header).group(0)
    new_lines = lines[:block[0]] + render_block(header.rstrip(), indent, want) + lines[block[1] + 1:]
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text("\n".join(new_lines))
    report.append({"qc": str(path), "status": "исправлено", "before": have, "after": want})
    return True


def fix_bodygroups(json_path: Path, out_path: Path | None, report: list[dict]) -> bool:
    if not json_path.exists():
        return False
    data = json.loads(json_path.read_text())
    want = desired_states(json_path.parent)
    changed = False
    for group in data.get("bodygroups", []):
        if group.get("name") != GROUP:
            continue
        have = [s.get("file") for s in group.get("states", [])]
        if have == want:
            report.append({"json": str(json_path), "status": "уже верно", "states": have})
            return False
        group["states"] = [{"index": i, "file": f, "label": f} for i, f in enumerate(want)]
        changed = True
    if changed and out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    if changed:
        report.append({"json": str(json_path), "status": "исправлено", "after": want})
    return changed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, type=Path)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--check", action="store_true", help="только проверить, ничего не писать")
    ap.add_argument("--report", type=Path, default=None)
    args = ap.parse_args()

    src = args.src / "modelsrc" if (args.src / "modelsrc").is_dir() else args.src
    report: list[dict] = []
    fixed = 0
    for qc in sorted(src.glob("*/*/*.qc")):
        rel = qc.relative_to(src)
        out_path = None if args.check or args.out is None else args.out / "modelsrc" / rel
        if fix_qc(qc, out_path, report):
            fixed += 1
        bg = qc.parent / "BODYGROUPS.json"
        bg_out = None if args.check or args.out is None else args.out / "modelsrc" / rel.parent / "BODYGROUPS.json"
        if fix_bodygroups(bg, bg_out, report):
            fixed += 1

    for item in report:
        status = item["status"]
        if status == "исправлено":
            target = item.get("qc") or item.get("json")
            print(f"  {status:10} {target}")
            if "before" in item:
                print(f"      было:  {item['before']}")
            print(f"      стало: {item['after']}")
    bad = sum(1 for item in report if item["status"] not in ("уже верно", "исправлено"))
    print(f"исправлено объектов: {fixed}, требуют внимания: {bad}")
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=1, ensure_ascii=False))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
