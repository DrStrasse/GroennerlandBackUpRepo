"""Сборка (компиляция) паков Грённерланда вашим StudioMDL. Только стандартная библиотека Python 3.

Что делает:

1. проверяет, что рядом с каждым QC лежат SMD, что материалы установлены в игру
   и что предполётная проверка прошла;
2. запускает StudioMDL на каждый QC: `studiomdl -nop4 -game <папка игры> <qc>`;
3. проверяет, что появились свежие `.mdl`, `.vvd`, `.dx90.vtx` и `.phy`
   (если в QC есть `$collisionmodel`);
4. ищет в логе компилятора строки ERROR / FATAL / EXCEPTION и считает запуск
   неуспешным, даже если код возврата 0;
5. пишет логи и `compile_logs/runs.json` — отчёт по каждому QC с хешами входов
   и компилятора.

Примеры:

    python compile_all.py --studiomdl "C:/GModSDK/bin/studiomdl.exe" ^
        --game "C:/Program Files (x86)/Steam/steamapps/common/GarrysMod/garrysmod" ^
        --pack-root "D:/gr/reactor" --pack-root "D:/gr/props"

    python compile_all.py --dry-run --pack-root "D:/gr/props"

`--dry-run` ничего не компилирует: печатает план и найденные проблемы.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ERROR_RE = re.compile(r"(?im)^\s*(?:ERROR|FATAL)\b|EXCEPTION_ACCESS_VIOLATION")


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_qc(path):
    text = path.read_text(errors="replace")
    modelname = cdmaterials = collision = None
    bodies = []
    for line in text.splitlines():
        s = line.strip()
        m = re.match(r'\$modelname\s+"([^"]+)"', s, re.I)
        if m:
            modelname = m.group(1)
        m = re.match(r'\$cdmaterials\s+"([^"]+)"', s, re.I)
        if m:
            cdmaterials = m.group(1)
        m = re.match(r'\$body\s+(?:"[^"]*"|[\w.]+)\s+"([^"]+)"', s, re.I)
        if m:
            bodies.append(m.group(1))
        m = re.match(r'\$collisionmodel\s+"([^"]+)"', s, re.I)
        if m:
            collision = m.group(1)
    return {"modelname": modelname, "cdmaterials": cdmaterials, "bodies": bodies,
            "collision": collision}


def find_qcs(pack_root):
    return sorted(Path(pack_root).rglob("*.qc"))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--studiomdl", type=Path, help="путь к studiomdl.exe")
    ap.add_argument("--game", type=Path,
                    help="папка игры с gameinfo.txt (например .../GarrysMod/garrysmod)")
    ap.add_argument("--pack-root", type=Path, action="append", default=[],
                    help="распакованный пак (можно несколько раз)")
    ap.add_argument("--only", nargs="*", default=None,
                    help="скомпилировать только эти модели (по имени папки)")
    ap.add_argument("--dry-run", action="store_true", help="только план и проверки")
    ap.add_argument("--keep-going", action="store_true", help="не останавливаться на первой ошибке")
    ap.add_argument("--skip-preflight", action="store_true")
    a = ap.parse_args()

    if not a.pack_root:
        ap.error("укажите хотя бы один --pack-root (распакованный пак)")

    plan = []
    problems = []
    for root in a.pack_root:
        root = root.resolve()
        if not root.is_dir():
            problems.append(f"нет папки пака: {root}")
            continue
        qcs = find_qcs(root)
        if not qcs:
            problems.append(f"в {root} нет ни одного QC")
            continue
        if not a.skip_preflight:
            script = HERE / "preflight.py"
            if script.is_file():
                rc = subprocess.run([sys.executable, str(script), "--pack", str(root)],
                                    stdout=subprocess.DEVNULL).returncode
                if rc != 0:
                    problems.append(f"предполётная проверка не прошла: {root} "
                                    f"(запустите preflight.py --pack \"{root}\" и посмотрите вывод)")
        for qc in qcs:
            if a.only and qc.parent.name not in a.only:
                continue
            info = parse_qc(qc)
            missing = [b for b in info["bodies"] if not (qc.parent / b).is_file()]
            if info["collision"] and not (qc.parent / info["collision"]).is_file():
                missing.append(info["collision"])
            if not info["modelname"]:
                problems.append(f"{qc}: нет $modelname")
            if missing:
                problems.append(f"{qc}: нет файлов {missing}")
            plan.append({"pack_root": str(root), "qc": str(qc),
                         "folder": qc.parent.name, "modelname": info["modelname"],
                         "cdmaterials": info["cdmaterials"],
                         "phys": bool(info["collision"]),
                         "bodies": info["bodies"]})

    if not plan:
        print("Нечего компилировать.")
        for p in problems:
            print("  " + p)
        return 2

    for p in problems:
        print("[проблема] " + p)

    if a.dry_run:
        print(json.dumps({"dry_run": True, "selected": len(plan),
                          "problems": problems, "plan": plan},
                         ensure_ascii=False, indent=1))
        return 1 if problems else 0

    if problems:
        print("Сначала устраните проблемы выше (или --skip-preflight, если уверены).")
        return 2
    if not a.studiomdl or not a.studiomdl.is_file():
        ap.error("укажите --studiomdl путь к настоящему studiomdl.exe")
    if not a.game or not (a.game / "gameinfo.txt").is_file():
        ap.error('--game должен указывать на папку игры с gameinfo.txt')

    compiler = str(a.studiomdl.resolve())
    game = str(a.game.resolve())
    compiler_sha = sha256(a.studiomdl)

    logs = HERE / "compile_logs"
    logs.mkdir(exist_ok=True)
    receipt = logs / "runs.json"
    previous = json.loads(receipt.read_text()) if receipt.exists() else []
    runs = {r["key"]: r for r in previous}

    failed = False
    for item in plan:
        qc = Path(item["qc"])
        key = f"{Path(item['pack_root']).name}/{item['folder']}"
        log = logs / (key.replace("/", "__") + ".log")
        start = time.time()
        print(f"[compile] {key} -> {item['modelname']}")
        try:
            with log.open("wb") as fh:
                proc = subprocess.run([compiler, "-nop4", "-game", game, str(qc)],
                                      cwd=str(qc.parent), stdout=fh, stderr=subprocess.STDOUT)
            code = proc.returncode
        except OSError as exc:
            log.write_text(str(exc), encoding="utf-8")
            code = -1
        text = log.read_text(errors="replace")
        reported = bool(ERROR_RE.search(text))
        stem = Path(game) / "models" / Path(item["modelname"]).with_suffix("")
        exts = [".mdl", ".vvd", ".dx90.vtx"] + ([".phy"] if item["phys"] else [])
        outputs = [Path(str(stem) + e) for e in exts]
        fresh = all(f.is_file() and f.stat().st_mtime >= start - 2 for f in outputs)
        ok = code == 0 and not reported and fresh
        run = {"key": key, "qc": item["qc"], "modelname": item["modelname"],
               "returncode": code, "successful": ok,
               "started_unix": start, "finished_unix": time.time(),
               "qc_sha256": sha256(qc), "compiler_sha256": compiler_sha,
               "compiler": compiler, "game": game, "log": str(log),
               "compiler_log_error": reported,
               "outputs": [str(o) for o in outputs],
               "outputs_fresh": fresh,
               "runtime_accepted": False}
        runs[key] = run
        receipt.write_text(json.dumps(list(runs.values()), ensure_ascii=False, indent=1),
                           encoding="utf-8")
        if ok:
            print(f"  PASS, лог: {log}")
        else:
            failed = True
            why = []
            if code != 0:
                why.append(f"код {code}")
            if reported:
                why.append("в логе ERROR/FATAL")
            if not fresh:
                why.append("нет свежих выходных файлов")
            print(f"  FAIL ({', '.join(why)}), лог: {log}")
            if not a.keep_going:
                break

    print("Готово. Игра и материалы этой сборкой НЕ проверяются: "
          "нужен запуск в игре и просмотр моделей.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
