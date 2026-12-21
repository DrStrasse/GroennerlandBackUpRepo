#!/usr/bin/env python3
"""Проверка материалов и SMD реактора ДМ-4 перед упаковкой.

Проверяется ровно то, из-за чего раньше получалось «стекло — тупо стена»:

1. у каждого стеклянного VMT есть `$translucent`, `$nocull`, `$bumpmap`,
   `$envmap`, `$phong` и `$surfaceprop glass`;
2. базовая текстура стекла лежит в `.vtf` в формате с альфа-каналом
   (RGBA8888/ABGR8888/IA88/ARGB8888/BGRA8888/DXT3/DXT5) — без альфы
   `$translucent` физически нечего смешивать;
3. ни в одном VMT нет `$mostlyopaque` (`$mostlyopaque` — команда QC, в VMT
   она молча ломает материал);
4. все `$basetexture`/`$bumpmap` указывают на существующие `.vtf` в паке;
5. каждый материал из SMD имеет `.vmt`, а на модель не больше 64 материалов.

    python3 scripts/check_dm_materials.py /tmp/dmr/gr_darkmatter_reactor
"""
import argparse
import re
import struct
import sys
from pathlib import Path

ALPHA_FORMATS = {0: "RGBA8888", 1: "ABGR8888", 6: "IA88", 11: "ARGB8888",
                 12: "BGRA8888", 14: "DXT3", 15: "DXT5"}
VTF_FORMAT = {2: "RGB888", 3: "BGR888", 4: "RGB565", 5: "I8", 13: "DXT1"}

GLASS_REQUIRED = ("$translucent", "$nocull", "$bumpmap", "$envmap", "$phong",
                  "$allowalphatocoverage")
# плазма — аддитивное свечение, а не стекло: альфа и бамп ей не нужны
GLOW_REQUIRED = ("$additive", "$nocull", "$selfillum")
MAX_MATERIALS = 64


def parse_vmt(path: Path):
    """Return (shader, {key: value}) — плоский разбор без вложенных блоков."""
    text = path.read_text(encoding="utf-8", errors="replace")
    shader = None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith('"') and shader is None:
            shader = s.strip('"')
            break
    kv = {}
    # вложенных блоков в наших VMT нет: "ключ" "значение" по строкам
    for m in re.finditer(r'"(\$[A-Za-z0-9_]+)"\s+"([^"]*)"', text):
        kv[m.group(1).lower()] = m.group(2)
    return shader, kv


def vtf_info(path: Path):
    """(формат, ширина, высота) из заголовка VTF; None, если файл не VTF."""
    with open(path, "rb") as fh:
        head = fh.read(64)
    if len(head) < 64 or head[:4] != b"VTF\0":
        return None
    major, _minor = struct.unpack_from("<II", head, 4)
    width, height = struct.unpack_from("<HH", head, 16)
    if major >= 7:
        fmt = struct.unpack_from("<I", head, 52)[0]
    else:
        fmt = struct.unpack_from("<I", head, 48)[0]
    return fmt, width, height


def check_materials(mat_dir: Path, errors, warnings):
    vtms = sorted(mat_dir.glob("*.vmt"))
    if not vtms:
        errors.append(f"нет ни одного .vmt в {mat_dir}")
        return {}
    found = {}
    for vmt in vtms:
        name = vmt.stem
        shader, kv = parse_vmt(vmt)
        found[name] = kv
        if not shader:
            errors.append(f"{name}.vmt: не найден шейдер (первая строка)")
        if "$mostlyopaque" in kv:
            errors.append(f"{name}.vmt: $mostlyopaque в VMT — это команда QC, "
                          f"а не свойство материала")
        glass = "glass" in name
        if glass:
            for key in GLASS_REQUIRED:
                if key not in kv:
                    errors.append(f"{name}.vmt: у стекла нет {key}")
            if kv.get("$surfaceprop", "") != "glass":
                warnings.append(f"{name}.vmt: $surfaceprop "
                                f"{kv.get('$surfaceprop')!r}, ожидалось 'glass'")
        if "plasma" in name:
            for key in GLOW_REQUIRED:
                if key not in kv:
                    errors.append(f"{name}.vmt: у плазмы нет {key}")
        for key in ("$basetexture", "$bumpmap"):
            rel = kv.get(key)
            if not rel:
                continue
            # путь в VMT задан от materials/: .../materials/<rel>.vtf
            root = mat_dir
            while root.name != "materials" and root.parent != root:
                root = root.parent
            target = (root / rel).with_suffix(".vtf")
            if not target.exists():
                errors.append(f"{name}.vmt: {key} -> {rel}.vtf не найден")
                continue
            info = vtf_info(target)
            if info is None:
                errors.append(f"{name}.vmt: {target.name} — не VTF")
                continue
            fmt, w, h = info
            if key == "$basetexture" and glass and fmt not in ALPHA_FORMATS:
                errors.append(
                    f"{name}.vmt: базовая текстура {target.name} в формате "
                    f"{VTF_FORMAT.get(fmt, fmt)} — без альфа-канала "
                    f"$translucent не сработает")
            if w < 64 or h < 64:
                warnings.append(f"{target.name}: {w}×{h} — мелкая текстура")
    return found


def check_smd(modelsrc: Path, mats, errors):
    total_tris = 0
    used_all = set()
    models = sorted(p for p in modelsrc.iterdir() if p.is_dir())
    for model in models:
        smds = [p for p in sorted(model.glob("*.smd"))
                if not p.name.endswith(("phys.smd", "idle.smd"))]
        used, tris = set(), 0
        for smd in smds:
            mode, pending = None, 0
            with open(smd, "r", encoding="utf-8", errors="replace") as fh:
                for raw in fh:
                    line = raw.strip()
                    if line in ("nodes", "skeleton", "triangles"):
                        mode = line
                        continue
                    if line == "end":
                        mode, pending = None, 0
                        continue
                    if mode != "triangles" or not line:
                        continue
                    parts = line.split()
                    if len(parts) == 1:
                        if pending:
                            errors.append(f"{smd.name}: материал {line!r} внутри "
                                          f"треугольника")
                        used.add(parts[0])
                        pending = 3
                    else:
                        pending = max(0, pending - 1)
                        tris += 1 if pending == 0 else 0
        total_tris += tris
        used_all |= used
        missing = sorted(u for u in used if u.split("/")[-1] not in mats)
        if missing:
            errors.append(f"{model.name}: нет .vmt для {', '.join(missing)}")
        if len(used) > MAX_MATERIALS:
            errors.append(f"{model.name}: {len(used)} материалов, лимит "
                          f"StudioMDL {MAX_MATERIALS}")
        print(f"  {model.name:22s} smd {len(smds):2d}  tris {tris:6d}  мат. {len(used):2d}")
    return total_tris, used_all


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pack", nargs="?", default="/tmp/dmr/gr_darkmatter_reactor")
    a = ap.parse_args()
    pack = Path(a.pack)
    mat_dir = pack / "materials" / "models" / "gr" / "props" / "darkmatter"
    modelsrc = pack / "modelsrc" / "gr" / "props"
    errors, warnings = [], []

    print(f"[vmt] {mat_dir}")
    mats = check_materials(mat_dir, errors, warnings)
    print(f"      материалов: {len(mats)} "
          f"(стекло: {sum(1 for n in mats if 'glass' in n)})")
    print(f"[smd] {modelsrc}")
    tris, used_all = check_smd(modelsrc, mats, errors)
    print(f"      треугольников всего: {tris}")
    unused = sorted(n for n in mats if n not in used_all)
    if unused:
        warnings.append("материалы не используются ни одной моделью: "
                        + ", ".join(unused))

    for w in warnings:
        print(f"  ! {w}")
    for e in errors:
        print(f"  ОШИБКА: {e}")
    if errors:
        print(f"\nне прошло: {len(errors)} ошибок")
        return 1
    print(f"\nок: {len(mats)} материалов, {tris} треугольников, "
          f"{len(warnings)} предупреждений")
    return 0


if __name__ == "__main__":
    sys.exit(main())
