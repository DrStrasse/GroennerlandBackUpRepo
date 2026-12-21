"""Установка материалов пака в папку игры (и проверка без установки).

StudioMDL ищет текстуры в `materials/` папки игры. Если материала там нет,
модель компилируется с ошибкой `Material not found` или с чёрной текстурой,
и это НЕ лечится перекомпиляцией QC.

    python install_materials.py --game "C:/.../GarrysMod/garrysmod" --pack-root "D:/gr/props"
    python install_materials.py --game "C:/.../GarrysMod/garrysmod" --pack-root "D:/gr/props" --verify-only

Скрипт копирует только `materials/` из пака, сохраняя пути
`materials/models/gr/...`. Ничего не удаляет. При `--verify-only` сравнивает
sha256 каждого файла и печатает расхождения.
"""
import argparse
import hashlib
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def collect(pack_root):
    """Все материалы пака: (относительный путь от materials, абсолютный путь)."""
    for base in (Path(pack_root) / "materials", Path(pack_root).parent / "materials"):
        if base.is_dir():
            files = [p for p in base.rglob("*") if p.is_file()]
            if files:
                return base, files
    return None, []


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--game", required=True, type=Path,
                    help="папка игры с gameinfo.txt (например .../GarrysMod/garrysmod)")
    ap.add_argument("--pack-root", type=Path, action="append", required=True,
                    help="распакованный пак (можно несколько раз)")
    ap.add_argument("--verify-only", action="store_true",
                    help="только сверить, ничего не копировать")
    a = ap.parse_args()

    if not (a.game / "gameinfo.txt").is_file():
        ap.error("--game должен указывать на папку игры с gameinfo.txt")

    total = copied = same = missing = differ = 0
    for root in a.pack_root:
        base, files = collect(root.resolve())
        if base is None:
            print(f"[нет материалов] {root}")
            continue
        print(f"[материалы] {root}: {len(files)} файлов из {base}")
        for src in files:
            rel = src.relative_to(base)
            dst = a.game / "materials" / rel
            total += 1
            if dst.is_file():
                if sha256(dst) == sha256(src):
                    same += 1
                    continue
                differ += 1
            else:
                missing += 1
            if a.verify_only:
                if not dst.is_file():
                    print(f"  нет: materials/{rel}")
                else:
                    print(f"  отличается: materials/{rel}")
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1

    print(f"всего {total}: скопировано {copied}, совпадает {same}, "
          f"отсутствовало {missing}, отличалось {differ}")
    if a.verify_only and (missing or differ):
        print("Материалы установлены не полностью: запустите без --verify-only.")
        return 1
    if not a.verify_only:
        print("Готово. Теперь можно запускать compile_all.py (StudioMDL).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
