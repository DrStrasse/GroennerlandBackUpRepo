#!/usr/bin/env python3
"""Собрать единый пак источников: мужчины + женщины в одном дереве для StudioMDL.

  python build_pack.py --male modelsrc_male --female <FIX05_V13_modelsrc> --out build \
         [--hats_v14 <path to headwear_v14>] [--zip build.zip]

Что делает:
  * копирует мужское дерево как есть (в нём уже новый ремень v7);
  * копирует женское дерево, но БЕЗ наколенников/налокотников (part_knee.smd, part_elbow.smd —
    убраны по решению заказчика), и кладёт сверху женские шлемы и волосы из этого пака;
  * если указан --hats_v14, применяет принятые головные уборы V14 (apply_v14.py);
  * пишет BUILD_REPORT.json со списком файлов и тем, что было исключено.
"""
import argparse, json, os, shutil, subprocess, sys, zipfile

PADS = ("part_knee.smd", "part_elbow.smd")


def copytree(src, dst, skip=(), only=None):
    n = 0
    for root, _, files in os.walk(src):
        rel = os.path.relpath(root, src)
        for f in files:
            if f in skip:
                continue
            if only and not any(f.startswith(p) for p in only):
                continue
            s = os.path.join(root, f)
            d = os.path.join(dst, rel, f)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(s, d)
            n += 1
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--male", required=True)
    ap.add_argument("--female", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--hats_v14", default=None)
    ap.add_argument("--zip", default=None)
    a = ap.parse_args()
    rep = {"male_src": a.male, "female_src": a.female, "out": a.out,
           "removed_by_decision": list(PADS)}
    out = a.out
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out, exist_ok=True)
    rep["male_files"] = copytree(a.male, os.path.join(out, "modelsrc"))
    rep["female_files"] = copytree(a.female, os.path.join(out, "modelsrc"), skip=PADS)
    here = os.path.dirname(os.path.abspath(__file__))
    fp = os.path.join(here, "female")
    if os.path.isdir(fp):
        n = 0
        for d in sorted(os.listdir(fp)):
            for f in sorted(os.listdir(os.path.join(fp, d))):
                dst = os.path.join(out, "modelsrc", "humans", d, f)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(os.path.join(fp, d, f), dst)
                n += 1
        rep["female_hats_hair_files"] = n
    if a.hats_v14:
        scr = os.path.join(a.hats_v14, "apply_v14.py")
        if os.path.isfile(scr):
            r = subprocess.run([sys.executable, scr, "--sources", os.path.join(out, "modelsrc"),
                                "--out", os.path.join(out, "modelsrc")], capture_output=True, text=True)
            rep["v14_hats"] = (r.stdout.strip().splitlines() or [""])[-1]
    if a.zip:
        with zipfile.ZipFile(a.zip, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for root, _, files in os.walk(out):
                for f in files:
                    p = os.path.join(root, f)
                    z.write(p, os.path.relpath(p, out))
        rep["zip"] = a.zip
        rep["zip_mb"] = round(os.path.getsize(a.zip) / 1e6, 1)
    json.dump(rep, open(os.path.join(out, "BUILD_REPORT.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(rep, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
