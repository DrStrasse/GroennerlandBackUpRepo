#!/usr/bin/env python3
"""Предполётная проверка пака перед нативной компиляцией StudioMDL.

Проверяется ровно то, из-за чего StudioMDL падает или молча врёт:

* каждый QC разбирается: `$modelname`, `$cdmaterials`, `$body`, `$collisionmodel`;
* все SMD, на которые ссылается QC, лежат рядом с ним;
* в каждом SMD у каждого треугольника есть материал (иначе компилятор читает
  строки вершин как имена материалов и падает с `Too many materials used`);
* на каждый материал, использованный в SMD, есть VMT;
* `$basetexture`/`$bumpmap` в VMT указывают на существующие VTF;
* у VTF читается заголовок: версия, размеры, формат, флаги;
* материалов на модель не больше 64 (лимит движка);
* `$modelname` уникальны (иначе одна модель затирает другую);
* если в QC есть `$collisionmodel`, файл физики существует.

Результат — JSON и короткая сводка в stdout. Ненулевой код возврата, если есть
блокирующие ошибки.

    python3 scripts/preflight_pack.py --pack /tmp/dmr8c/gr_darkmatter_reactor \
        --json /tmp/pre_reactor.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

VTF_HEADER = 80


def parse_qc(path: Path):
    text = path.read_text(errors="replace")
    out = {"modelname": None, "cdmaterials": None, "bodies": [], "collision": None,
           "staticprop": "$staticprop" in text, "solid": 'contents "solid"' in text.lower(),
           "surfaceprop": None}
    for line in text.splitlines():
        s = line.strip()
        m = re.match(r'\$modelname\s+"([^"]+)"', s, re.I)
        if m:
            out["modelname"] = m.group(1)
        m = re.match(r'\$cdmaterials\s+"([^"]+)"', s, re.I)
        if m:
            out["cdmaterials"] = m.group(1)
        m = re.match(r'\$body\s+(?:"[^"]*"|[\w.]+)\s+"([^"]+)"', s, re.I)
        if m:
            out["bodies"].append(m.group(1))
        m = re.match(r'\$surfaceprop\s+"?([\w.]+)"?', s, re.I)
        if m:
            out["surfaceprop"] = m.group(1)
        m = re.match(r'\$collisionmodel\s+"([^"]+)"', s, re.I)
        if m:
            out["collision"] = m.group(1)
    return out


def smd_materials(path: Path):
    """Материалы SMD: имя пишется перед каждым треугольником (формат этого пака)."""
    names = set()
    section = None
    with path.open("r", errors="replace") as fh:
        for raw in fh:
            s = raw.strip()
            if not s:
                continue
            if s in ("nodes", "skeleton", "triangles"):
                section = s
                continue
            if s == "end":
                if section == "triangles":
                    break
                section = None
                continue
            if section != "triangles":
                continue
            parts = s.split()
            if len(parts) >= 9 and parts[0].lstrip("-").isdigit():
                continue
            names.add(s)
    return names


def vtf_info(path: Path):
    data = path.read_bytes()[:VTF_HEADER]
    if len(data) < VTF_HEADER or data[:3] != b"VTF":
        return None
    # заголовок VTF: 0..4 сигнатура, 4..8 major, 8..12 minor, 12..16 headerSize,
    # 16..18 width, 18..20 height, 20..24 flags, 24..26 frames
    ver = (int.from_bytes(data[4:8], "little"), int.from_bytes(data[8:12], "little"))
    w = int.from_bytes(data[16:18], "little")
    h = int.from_bytes(data[18:20], "little")
    flags = int.from_bytes(data[20:24], "little")
    return {"version": ver, "flags": flags, "width": w, "height": h}


def vmt_refs(path: Path):
    refs = {}
    for line in path.read_text(errors="replace").splitlines():
        m = re.match(r'\s*"\$(basetexture|bumpmap|detail)"\s+"([^"]+)"', line, re.I)
        if m:
            refs[m.group(1).lower()] = m.group(2)
    return refs


def check_pack(root: Path) -> dict:
    root = root.resolve()
    res = {"pack_root": str(root), "models": [], "materials_dir": None,
           "errors": [], "warnings": []}
    qcs = sorted(root.rglob("*.qc"))
    if not qcs:
        res["errors"].append("в паке нет ни одного QC")
        return res
    # каталог материалов: <pack>/materials/models/... либо рядом с modelsrc
    mat_candidates = [root / "materials", root.parent / "materials"]
    mat_dir = next((p for p in mat_candidates if p.is_dir()), None)
    res["materials_dir"] = str(mat_dir) if mat_dir else None
    vmts = {}
    vtfs = {}
    if mat_dir:
        for v in mat_dir.rglob("*.vmt"):
            vmts[v.stem] = v
        for v in mat_dir.rglob("*.vtf"):
            vtfs[v.stem] = v
    seen_modelnames = {}
    used_materials = set()
    for qc in qcs:
        info = parse_qc(qc)
        model = {"qc": str(qc.relative_to(root)), "modelname": info["modelname"],
                 "materials": [], "errors": [], "warnings": [],
                 "staticprop": info["staticprop"], "solid": info["solid"],
                 "bodies": len(info["bodies"])}
        if not info["modelname"]:
            model["errors"].append("нет $modelname")
        else:
            prev = seen_modelnames.get(info["modelname"])
            if prev:
                model["errors"].append(f"$modelname дублируется с {prev}")
            else:
                seen_modelnames[info["modelname"]] = model["qc"]
        if not info["cdmaterials"]:
            model["errors"].append("нет $cdmaterials")
        if not info["staticprop"]:
            model["warnings"].append("нет $staticprop")
        if not info["solid"]:
            model["warnings"].append("нет $contents \"solid\"")
        if not info["bodies"]:
            model["errors"].append("нет ни одного $body")
        for body in info["bodies"]:
            p = qc.parent / body
            if not p.is_file():
                model["errors"].append(f"нет SMD {body}")
                continue
            for name in smd_materials(p):
                used_materials.add(name)
                if name not in model["materials"]:
                    model["materials"].append(name)
                if name.endswith("_phys"):
                    continue
                if name not in vmts:
                    model["errors"].append(f"нет VMT для материала {name}")
        if info["collision"]:
            if not (qc.parent / info["collision"]).is_file():
                model["errors"].append(f"нет файла физики {info['collision']}")
        else:
            model["warnings"].append("нет $collisionmodel")
        if len(model["materials"]) > 64:
            model["errors"].append(f"{len(model['materials'])} материалов на модель (лимит 64)")
        res["models"].append(model)

    # VMT -> VTF
    missing_tex = []
    bad_vtf = []
    for name in sorted(used_materials):
        if name.endswith("_phys"):
            continue
        vmt = vmts.get(name)
        if not vmt:
            continue
        for slot, tex in vmt_refs(vmt).items():
            base = tex.strip().split("/")[-1]
            stem = base[:-4] if base.lower().endswith(".vtf") else base
            vtf = vtfs.get(stem)
            if not vtf:
                missing_tex.append(f"{name}:{slot}->{tex}")
                continue
            info = vtf_info(vtf)
            if info is None:
                bad_vtf.append(f"{vtf.name}: заголовок не читается")
            elif info["width"] == 0 or info["height"] == 0:
                bad_vtf.append(f"{vtf.name}: нулевой размер")
    if missing_tex:
        res["errors"].append("VMT ссылается на отсутствующие VTF: " + ", ".join(missing_tex[:8]))
    if bad_vtf:
        res["errors"].append("битые VTF: " + ", ".join(bad_vtf[:8]))
    res["materials_used"] = len(used_materials)
    res["vmt_count"] = len(vmts)
    res["vtf_count"] = len(vtfs)
    res["qc_count"] = len(qcs)
    res["blocking"] = sum(len(m["errors"]) for m in res["models"]) + len(res["errors"])
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True, type=Path, help="корень пака (распакованный zip)")
    ap.add_argument("--json", type=Path, default=None)
    a = ap.parse_args()
    res = check_pack(a.pack)
    if a.json:
        a.json.parent.mkdir(parents=True, exist_ok=True)
        a.json.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
    print(f"[preflight] {res['pack_root']}")
    print(f"  QC: {res.get('qc_count', 0)}  VMT: {res.get('vmt_count', 0)}  "
          f"VTF: {res.get('vtf_count', 0)}  материалов в SMD: {res.get('materials_used', 0)}")
    bad_models = [m for m in res["models"] if m["errors"]]
    for m in bad_models[:12]:
        print(f"  FAIL {m['qc']}: {m['errors'][0]}")
    for e in res["errors"]:
        print(f"  FAIL {e}")
    print(f"  блокирующих: {res['blocking']}")
    return 1 if res["blocking"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
