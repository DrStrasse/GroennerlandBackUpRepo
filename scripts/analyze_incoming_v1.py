#!/usr/bin/env python3
"""Разбор входящих SMD/QC/VTA (загрузка пользователя): что заявлено в QC, что из этого есть на диске,
сколько геометрии в каждом SMD, какие кости, что не так.  -> incoming_natguard_v1/{ANALYSIS.json,ANALYSIS_RU.md}"""
import json, os, re, sys


D = sys.argv[1] if len(sys.argv) > 1 else "incoming_natguard_v1"
FILES = sorted(os.listdir(D))


def qc_info(path):
    txt = open(path, errors="replace").read()
    get = lambda pat: re.findall(pat, txt, re.I)
    info = {
        "modelname": (get(r'\$modelname\s+"([^"]+)"') or [None])[0],
        "models": get(r'\$model\s+\S+\s+"([^"]+)"'),
        "body": get(r'\$body\s+\S+\s+"([^"]+)"'),
        "bodygroup": re.findall(r'\$bodygroup\s+(\S+)', txt, re.I),
        "studio": get(r'studio\s+"([^"]+)"'),
        "cdmaterials": get(r'\$cdmaterials\s+"([^"]+)"'),
        "surfaceprop": (get(r'\$surfaceprop\s+"([^"]+)"') or get(r'\$surfaceprop\s+(\S+)') or [None])[0],
        "sequences": len(get(r'\$sequence\s+')),
        "includes": get(r'\$include\s+"([^"]+)"'),
        "texturegroups": len(get(r'\$texturegroup')),
        "eyeballs": len(get(r'\beyeball\s+')),
        "flexpairs": len(get(r'flexpair')),
        "attachments": re.findall(r'\$attachment\s+(\S+)', txt, re.I),
        "hitboxes": len(get(r'\$hbox')),
        "scale": (get(r'\$scale\s+([\d.]+)') or ["1"])[0],
    }
    refs = set(info["models"] + info["body"] + info["studio"] + info["includes"])
    return info, refs


def smd_info(path):
    L = open(path, errors="replace").read().split("\n")
    try:
        i = L.index("nodes") + 1
    except ValueError:
        return {"error": "no nodes block"}
    bones, i2 = [], i
    while L[i2].strip() != "end":
        bones.append(L[i2].split('"')[1] if '"' in L[i2] else L[i2].strip())
        i2 += 1
    tri = [k for k, s in enumerate(L) if s.strip() == "triangles"]
    ntri, mats, i3 = 0, [], (tri[0] + 1 if tri else None)
    while i3 is not None and i3 < len(L) and L[i3].strip() != "end":
        m = L[i3].strip()
        if not m.split() or not m.split()[0].lstrip("-").isdigit():
            if m not in mats:
                mats.append(m)
        ntri += 1
        i3 += 4
    return {"bones": len(bones), "bone_names": bones, "tris": ntri, "verts": ntri * 3,
            "materials": mats, "size": os.path.getsize(path)}


def vta_info(path):
    raw = open(path, "rb").read()
    return {"size": len(raw), "head_hex": raw[:16].hex()}


out = {"dir": D, "files": {}, "qc": {}, "problems": []}
for f in FILES:
    p = os.path.join(D, f)
    if f.endswith(".smd"):
        out["files"][f] = smd_info(p)
    elif f.endswith(".vta"):
        out["files"][f] = vta_info(p)
qs = [f for f in FILES if f.endswith(".qc")]
refs_all = set()
for f in qs:
    info, refs = qc_info(os.path.join(D, f))
    out["qc"][f] = info
    refs_all |= refs
# what is referenced but missing (ignore engine files)
missing = sorted(r for r in refs_all if not os.path.exists(os.path.join(D, os.path.basename(r))))
if missing:
    out["problems"].append({"kind": "missing_refs", "files": missing})
# unusual things
for f, info in out["files"].items():
    if info.get("bones"):
        out["problems"].append({"kind": "bone_count", "file": f, "bones": info["bones"]})
json.dump(out, open(os.path.join(D, "ANALYSIS.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps({f: {"tris": v.get("tris"), "bones": v.get("bones")} for f, v in out["files"].items() if f.endswith(".smd")}, indent=1))
print("MISSING:", missing)
for f, i in out["qc"].items():
    print(f, "| modelname:", i["modelname"], "| smd:", len(set(i["models"] + i["body"] + i["studio"])), "| seq:", i["sequences"], "| bodygroups:", len(i["bodygroup"]), "| mats:", i["cdmaterials"])
