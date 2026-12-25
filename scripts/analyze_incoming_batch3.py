#!/usr/bin/env python3
"""Разбор третьей входящей загрузки пользователя (коммиты 185f3af..origin/main)
плюс аудит ранее недостающих аксессуаров NatGuard (коммит 7996fbb).

Выход: incoming_batch3_v1/{ANALYSIS.json, REFS.json, MANIFEST.json, INCOMPLETE_MISSING.txt, ANALYSIS_RU.md, NATGUARD_AUDIT_RU.md}
"""
import collections
import hashlib
import json
import os
import re
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(REPO_ROOT, "incoming_batch3_v1")

COMMITS = ["1d2647f", "08a858e", "33ef8b5", "83a8b9b", "dac3749", "aa742ab", "f677701"]

COMMIT_GROUP = {
    "1d2647f": ("Группа 1: 6Б5 / М88 / ОЗК-снаряжение (EQ)", "Советско-германский модульный комплект амуниции и одежды (стыкуется с batch2)"),
    "08a858e": ("Группа 1: 6Б5 / М88 / КГБ / куртка (TORSO/PATCH)", "Торс 6Б5, воротник и рукава М88, шеврон КГБ, кожаная куртка"),
    "33ef8b5": ("Группа 2: DeathTrooper (Star Wars)", "Бронекостюм DeathTrooper (9 SMD + QC + физика)"),
    "83a8b9b": ("Группа 2: Darth Vader (Star Wars)", "Дарт Вейдер (SMD + QC + VRD + физика)"),
    "dac3749": ("Группа 3: USS Elite Grunt (Resident Evil Requiem)", "QC + VRD + физика без мешей"),
    "aa742ab": ("Группа 3: USS Commander (Resident Evil Requiem)", "Верхняя часть тела и разгрузка USS Commander (5 SMD)"),
    "f677701": ("Группа 3: USS Commander (Resident Evil Requiem)", "Дозагрузка подсумков, рации, перчатки и шлема USS Commander (4 SMD)"),
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def smd_info(path):
    L = open(path, errors="replace").read().splitlines()
    nodes = []
    try:
        i = L.index("nodes") + 1
        while L[i].strip() != "end":
            parts = L[i].split('"')
            idx = int(L[i].split()[0])
            name = parts[1]
            par = int(parts[2].strip())
            nodes.append((idx, name, par))
            i += 1
    except ValueError:
        return {"error": "no nodes block"}

    bones = [b[1] for b in nodes]
    bone_set = set(bones)
    non_vb = [b for b in bones if not b.lower().startswith("valvebiped.")]

    tris = 0
    mats = []
    used_bones = set()
    bbox = [[1e9] * 3, [-1e9] * 3]
    pos_flat = []
    err = None
    try:
        ti = L.index("triangles") + 1
        while ti < len(L) and L[ti].strip() != "end":
            m = L[ti].strip()
            if m not in mats:
                mats.append(m)
            for k in (1, 2, 3):
                v = L[ti + k].split()
                if len(v) >= 7:
                    p = [float(x) for x in v[1:4]]
                    pos_flat.append(p)
                    for ax in range(3):
                        if p[ax] < bbox[0][ax]:
                            bbox[0][ax] = p[ax]
                        if p[ax] > bbox[1][ax]:
                            bbox[1][ax] = p[ax]
                    if len(v) > 9:
                        nw = int(v[9])
                        for q in range(nw):
                            bi = int(v[10 + 2 * q])
                            bw = float(v[11 + 2 * q])
                            if bw > 0.01 and 0 <= bi < len(bones):
                                used_bones.add(bones[bi])
            tris += 1
            ti += 4
    except Exception as e:
        err = str(e)

    # Geometry quick-check: degenerate triangles & non-manifold check on welded positions
    degen = 0
    n_non_manifold = None
    if tris > 0 and err is None:
        import numpy as np
        P = np.array(pos_flat, float).reshape(-1, 3, 3)
        cross = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        areas = np.linalg.norm(cross, axis=1)
        degen = int((areas < 1e-8).sum())
        # Weld to 0.001 SU for topological check
        q = np.round(P * 1000.0).astype(np.int64).reshape(-1, 3)
        uniq, inv = np.unique(q, axis=0, return_inverse=True)
        F = inv.reshape(-1, 3)
        ec = collections.Counter()
        for a, b, c in F:
            for u, v in ((a, b), (b, c), (c, a)):
                if u != v:
                    ec[(min(u, v), max(u, v))] += 1
        n_non_manifold = sum(1 for c in ec.values() if c != 2)

    is_physics = "physics" in os.path.basename(path).lower()
    dims_cm = [round((bbox[1][i] - bbox[0][i]) * 1.905, 2) for i in range(3)] if tris > 0 else [0, 0, 0]
    return {
        "kind": "physics" if is_physics else "mesh",
        "tris": tris,
        "verts": tris * 3,
        "bones": len(bones),
        "used_bones": len(used_bones),
        "root_bones": [b[1] for b in nodes if b[2] == -1],
        "non_valvebiped_bones": non_vb,
        "bone_names": bones,
        "used_bone_names": sorted(used_bones),
        "materials": mats,
        "bbox_min_cm": [round(x * 1.905, 2) for x in bbox[0]] if tris > 0 else None,
        "bbox_max_cm": [round(x * 1.905, 2) for x in bbox[1]] if tris > 0 else None,
        "dims_cm": dims_cm,
        "degenerate_tris": degen,
        "non_manifold_edges_welded": n_non_manifold,
        "size_bytes": os.path.getsize(path),
        "sha256": sha256_file(path),
        "error": err,
    }


def _extract_braced_lines(txt, start_pos):
    """Return lines inside {...} starting at first '{' after start_pos."""
    i = txt.find("{", start_pos)
    if i < 0:
        return "", start_pos
    depth = 0
    j = i
    while j < len(txt):
        if txt[j] == "{":
            depth += 1
        elif txt[j] == "}":
            depth -= 1
            if depth == 0:
                return txt[i + 1 : j], j + 1
        j += 1
    return txt[i + 1 :], len(txt)


def _clean_win(p):
    return p.strip().replace("\\\\", "/").replace("\\", "/")


def qc_info(path):
    txt = open(path, errors="replace").read()
    # Strip // comments line by line for cleaner parsing
    clean_lines = []
    for ln in txt.splitlines():
        # keep // only outside quotes
        if "//" in ln and '"' not in ln.split("//")[0]:
            ln = ln.split("//", 1)[0]
        clean_lines.append(ln)
    clean = "\n".join(clean_lines)

    get = lambda pat: re.findall(pat, clean, re.I | re.M)

    # Parse bodygroups carefully
    bodygroups = []
    studios_all = []
    for m in re.finditer(r'\$bodygroup\s+"([^"]+)"', clean, re.I):
        bname = m.group(1)
        block, _ = _extract_braced_lines(clean, m.end())
        opts = []
        for ln in block.splitlines():
            s = ln.strip()
            if not s:
                continue
            ms = re.match(r'^studio\s+"([^"]+)"', s, re.I)
            if ms:
                fn = _clean_win(ms.group(1))
                studios_all.append(fn)
                opts.append(("studio", fn))
            elif re.match(r'^blank\b', s, re.I):
                opts.append(("blank", None))
        bodygroups.append({"name": bname, "options": opts})

    # Parse $model / $body
    models = [_clean_win(x) for x in get(r'\$model\s+\S+\s+"([^"]+)"')]
    bodies = [_clean_win(x) for x in get(r'\$body\s+\S+\s+"([^"]+)"')]

    # Parse $sequence and $animation (both inline and braced!)
    seq_anims = []
    for m in re.finditer(r'(\$sequence|\$animation)\s+"([^"]+)"\s*(.*)', clean, re.I):
        kind = m.group(1).lower()
        sname = m.group(2)
        rest = m.group(3).strip()
        if rest.startswith("{"):
            # braced sequence/animation
            block, _ = _extract_braced_lines(clean, m.start(3))
            smds = [_clean_win(x) for x in re.findall(r'"([^"]+\.smd)"', block, re.I)]
        else:
            # inline: next token is filename (quoted) or brace on next line
            mq = re.match(r'^"([^"]+)"\s*(.*)', rest)
            if mq:
                fn = _clean_win(mq.group(1))
                seq_anims.append({"kind": kind, "name": sname, "smd": fn})
                if mq.group(2).strip().startswith("{"):
                    _extract_braced_lines(clean, m.start(3) + mq.end(1))
                continue
            elif rest == "" or rest.startswith("{"):
                block, _ = _extract_braced_lines(clean, m.start(3))
                smds = [_clean_win(x) for x in re.findall(r'"([^"]+\.smd)"', block, re.I)]
            else:
                smds = []
        for fn in smds:
            seq_anims.append({"kind": kind, "name": sname, "smd": fn})

    coljoints = [_clean_win(x) for x in get(r'\$collisionjoints\s+"([^"]+)"')]
    colmodel = [_clean_win(x) for x in get(r'\$collisionmodel\s+"([^"]+)"')]
    vrd = [_clean_win(x) for x in get(r'\$proceduralbones\s+"([^"]+)"')]
    cdmats = [_clean_win(x) for x in get(r'\$cdmaterials\s+"([^"]+)"')]
    incmodels = [_clean_win(x) for x in get(r'\$includemodel\s+"([^"]+)"')]
    modelname = _clean_win((get(r'\$modelname\s+"([^"]+)"') or [""])[0])

    # Parse collision mass/rootbone
    col_mass = None
    col_root = None
    mc = re.search(r'\$collision(?:joints|model)\s+"[^"]+"', clean, re.I)
    if mc:
        cblock, _ = _extract_braced_lines(clean, mc.end())
        mm = re.search(r'\$mass\s+([\d.]+)', cblock, re.I)
        mr = re.search(r'\$rootbone\s+"([^"]*)"', cblock, re.I)
        if mm:
            col_mass = float(mm.group(1))
        if mr:
            col_root = mr.group(1)

    # Check existence in repo root
    def check_exists(rel):
        rel_clean = _clean_win(rel)
        if os.path.exists(os.path.join(REPO_ROOT, rel_clean)):
            return True, rel_clean
        if os.path.exists(os.path.join(REPO_ROOT, os.path.basename(rel_clean))):
            return True, os.path.basename(rel_clean)
        return False, rel_clean

    studio_present, studio_missing = [], []
    for s in studios_all:
        ok, p = check_exists(s)
        (studio_present if ok else studio_missing).append(p)
    for s in models + bodies:
        ok, p = check_exists(s)
        (studio_present if ok else studio_missing).append(p)

    anim_present, anim_missing = [], []
    seen_a = set()
    for a in seq_anims:
        key = (a["name"], a["smd"])
        if key in seen_a:
            continue
        seen_a.add(key)
        ok, p = check_exists(a["smd"])
        entry = {"name": a["name"], "kind": a["kind"], "smd": p}
        (anim_present if ok else anim_missing).append(entry)

    coll_present, coll_missing = [], []
    for c in coljoints + colmodel:
        ok, p = check_exists(c)
        (coll_present if ok else coll_missing).append(p)

    vrd_present, vrd_missing = [], []
    for v in vrd:
        ok, p = check_exists(v)
        (vrd_present if ok else vrd_missing).append(p)

    all_missing = (
        [{"kind": "studio_smd", "file": f} for f in sorted(set(studio_missing))]
        + [{"kind": "animation_smd", "file": a["smd"], "seq": a["name"]} for a in anim_missing]
        + [{"kind": "collision_smd", "file": f} for f in coll_missing]
        + [{"kind": "vrd", "file": f} for f in vrd_missing]
    )

    return {
        "modelname": modelname,
        "cdmaterials": cdmats,
        "includemodel": incmodels,
        "surfaceprop": (get(r'\$surfaceprop\s+"([^"]+)"') or [None])[0],
        "scale": (get(r'\$scale\s+([\d.]+)') or ["1"])[0],
        "bodygroups": bodygroups,
        "bodygroup_count": len(bodygroups),
        "eyeballs": len(get(r'\$eyeball\s+')),
        "attachments": re.findall(r'\$attachment\s+"([^"]+)"', clean, re.I),
        "hbox_count": len(get(r'\$hbox\s+')),
        "definebone_count": len(get(r'\$definebone\s+')),
        "collision_mass": col_mass,
        "collision_rootbone": col_root,
        "studio_present": sorted(set(studio_present)),
        "studio_missing": sorted(set(studio_missing)),
        "anim_present": anim_present,
        "anim_missing": anim_missing,
        "coll_present": coll_present,
        "coll_missing": coll_missing,
        "vrd_present": vrd_present,
        "vrd_missing": vrd_missing,
        "all_missing": all_missing,
        "compilable_standalone": len(all_missing) == 0,
        "size_bytes": os.path.getsize(path),
        "sha256": sha256_file(path),
    }


def vrd_info(path, smd_bones_by_file):
    txt = open(path, errors="replace").read()
    helpers = re.findall(r'^<helper>\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)', txt, re.M)
    has_vb_prefix = sum(1 for h in helpers if h[1].startswith("ValveBiped.") or h[2].startswith("ValveBiped.") or h[3].startswith("ValveBiped."))
    bare_bip = sum(1 for h in helpers if any(x.startswith("Bip01_") for x in h[1:]))
    # Check if referenced bones resolve in candidate SMDs
    check = {}
    for sf, bset in smd_bones_by_file.items():
        missing_ctrl = []
        for hname, parent, drv_p, drv in helpers:
            for role, b in (("helper", hname), ("parent", parent), ("driver_parent", drv_p), ("driver", drv)):
                if b not in bset and b not in ("", "static_prop"):
                    # try ValveBiped. prefix fallback
                    if ("ValveBiped." + b) in bset:
                        missing_ctrl.append((role, b, "needs_ValveBiped_prefix"))
                    else:
                        missing_ctrl.append((role, b, "absent"))
        check[sf] = {
            "ok": len(missing_ctrl) == 0,
            "issues_count": len(missing_ctrl),
            "sample_issues": missing_ctrl[:6],
        }
    return {
        "size_bytes": os.path.getsize(path),
        "sha256": sha256_file(path),
        "helpers_count": len(helpers),
        "helper_names": [h[0] for h in helpers],
        "valvebiped_prefixed_helpers": has_vb_prefix,
        "bare_bip01_helpers": bare_bip,
        "namespace_warning": bare_bip > 0 and has_vb_prefix == 0,
        "bone_resolution_check": check,
    }


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # Gather commit -> files map from 185f3af..origin/main
    commit_files = {}
    for ch in COMMITS:
        out = subprocess.check_output(["git", "show", "--name-status", "--format=%H|%ai|%s", ch], cwd=REPO_ROOT, text=True)
        lines = out.strip().splitlines()
        h_full, date_str, subj = lines[0].split("|", 2)
        flist = []
        for ln in lines[1:]:
            parts = ln.split("\t")
            if len(parts) >= 2:
                flist.append(parts[-1])
        commit_files[ch] = {"hash": h_full, "date": date_str, "subject": subj, "files": flist}

    all_files = []
    file_to_commit = {}
    for ch, meta in commit_files.items():
        for f in meta["files"]:
            all_files.append(f)
            file_to_commit[f] = ch

    # Reference skeleton: male_04 army/field body.smd
    m04_info = smd_info(os.path.join(REPO_ROOT, "compile/v16/modelsrc/humans/male_04/army/field/body.smd"))
    m04_bones = set(m04_info["bone_names"])

    # Parse all SMDs, QCs, VRDs
    smds, qcs, vrds, others = {}, {}, {}, {}
    for f in sorted(all_files):
        p = os.path.join(REPO_ROOT, f)
        if f.endswith(".smd"):
            info = smd_info(p)
            info["commit"] = file_to_commit[f]
            smds[f] = info
        elif f.endswith(".qc"):
            info = qc_info(p)
            info["commit"] = file_to_commit[f]
            qcs[f] = info
        elif f.endswith(".vrd"):
            others[f] = {"size_bytes": os.path.getsize(p), "commit": file_to_commit[f]}
        else:
            others[f] = {"size_bytes": os.path.getsize(p), "commit": file_to_commit[f]}

    # Parse VRDs with cross-checks against relevant SMDs
    cloth_bones = {k: set(v["bone_names"]) for k, v in smds.items() if "M88" in k or "6B5" in k or "JACKET" in k}
    cmd_bones = {k: set(v["bone_names"]) for k, v in smds.items() if "USS_Commander" in k or "commander_pm" in k}
    vader_bones = {k: set(v["bone_names"]) for k, v in smds.items() if "Vader" in k or "darth_vader" in k}
    vrd_targets = {
        "cloth_sleeves_6b5_a3.vrd": cloth_bones,
        "commander_pm.vrd": cmd_bones,
        "darth_vader.vrd": vader_bones,
    }
    for vf, tmap in vrd_targets.items():
        if os.path.exists(os.path.join(REPO_ROOT, vf)):
            info = vrd_info(os.path.join(REPO_ROOT, vf), tmap)
            info["commit"] = file_to_commit[vf]
            vrds[vf] = info

    # Skeleton summary across batch3 SMDs
    skeleton_groups = collections.defaultdict(list)
    for f, info in smds.items():
        skeleton_groups[info["bones"]].append(f)

    # Materials summary across batch3 SMDs
    all_mats = sorted({m for info in smds.values() for m in (info.get("materials") or [])})

    # Audit NatGuard missing SMDs against commit 7996fbb (root)
    ng_orig_missing_txt = open(os.path.join(REPO_ROOT, "incoming_natguard_v1/INCOMPLETE_MISSING.txt"), errors="replace").read()
    ng_orig_missing = sorted({ln.strip() for ln in ng_orig_missing_txt.splitlines() if ln.strip().endswith(".smd")})
    ng_refs = json.load(open(os.path.join(REPO_ROOT, "incoming_natguard_v1/REFS.json")))
    ng_found_root = {}
    for f in ng_orig_missing:
        p = os.path.join(REPO_ROOT, f)
        if os.path.exists(p):
            si = smd_info(p)
            ng_found_root[f] = {
                "tris": si["tris"],
                "bones": si["bones"],
                "used_bones": si["used_bones"],
                "materials": si["materials"],
                "matches_56bone_natguard": si["bones"] == 56 and len(si["non_valvebiped_bones"]) == 0,
                "size_bytes": si["size_bytes"],
            }
    ng_still_missing = sorted(f for f in ng_orig_missing if f not in ng_found_root)
    ng_per_qc = {}
    for qname, qinfo in ng_refs.items():
        miss = qinfo.get("missing", [])
        if not qname.startswith("natguard"):
            continue
        found_here = [m for m in miss if m in ng_found_root]
        rem_here = [m for m in miss if m not in ng_found_root]
        ng_per_qc[qname] = {
            "total_required": qinfo["n"],
            "present_in_incoming_natguard_v1": len(qinfo["have"]),
            "found_in_root_7996fbb": found_here,
            "still_missing": rem_here,
        }

    # Write INCOMPLETE_MISSING.txt for batch3
    miss_lines = ["Ссылки в присланных QC третьей загрузки, отсутствующие в репозитории:"]
    total_miss_refs = 0
    for qf, qi in sorted(qcs.items()):
        miss_lines.append(f"\n[{qf}] -> {qi['modelname']}")
        for m in qi["all_missing"]:
            total_miss_refs += 1
            extra = f" (sequence/animation {m.get('seq')})" if m.get("seq") else ""
            miss_lines.append(f"  - [{m['kind']}] {m['file']}{extra}")
    miss_lines.append(f"\nИтого отсутствующих ссылок QC в batch3: {total_miss_refs}")
    open(os.path.join(OUT_DIR, "INCOMPLETE_MISSING.txt"), "w").write("\n".join(miss_lines) + "\n")

    # Write REFS.json
    refs_json = {
        "batch3_qc": {
            qf: {
                "modelname": qi["modelname"],
                "have_studio": qi["studio_present"],
                "missing_studio": qi["studio_missing"],
                "have_anim": qi["anim_present"],
                "missing_anim": qi["anim_missing"],
                "have_coll": qi["coll_present"],
                "missing_coll": qi["coll_missing"],
                "have_vrd": qi["vrd_present"],
                "missing_vrd": qi["vrd_missing"],
                "compilable_standalone": qi["compilable_standalone"],
            }
            for qf, qi in qcs.items()
        },
        "natguard_after_7996fbb": ng_per_qc,
    }
    json.dump(refs_json, open(os.path.join(OUT_DIR, "REFS.json"), "w"), indent=1, ensure_ascii=False)

    # Write MANIFEST.json (with exact root paths so originals are not duplicated!)
    manifest = {
        "commits": commit_files,
        "note": "Все 42 исходных файла третьей загрузки (101.0 МБ) уже лежат в корне репозитория (влиты из main, коммиты 1d2647f..f677701) и не дублируются в incoming_batch3_v1/.",
        "total_files": len(all_files),
        "total_bytes": sum(os.path.getsize(os.path.join(REPO_ROOT, f)) for f in all_files),
        "files": [],
    }
    for ch in COMMITS:
        for f in commit_files[ch]["files"]:
            p = os.path.join(REPO_ROOT, f)
            manifest["files"].append({
                "name": f,
                "repo_root_path": f,
                "github_url": f"https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/main/{f.replace(' ', '%20')}",
                "commit": ch,
                "commit_full": commit_files[ch]["hash"],
                "date": commit_files[ch]["date"],
                "group": COMMIT_GROUP[ch][0],
                "size_bytes": os.path.getsize(p),
                "sha256": sha256_file(p),
            })
    json.dump(manifest, open(os.path.join(OUT_DIR, "MANIFEST.json"), "w"), indent=1, ensure_ascii=False)

    # Write full ANALYSIS.json
    analysis = {
        "commits": commit_files,
        "smds": smds,
        "qcs": qcs,
        "vrds": vrds,
        "materials": all_mats,
        "male_04_reference_bones": len(m04_bones),
        "natguard_audit": {
            "original_missing_count": len(ng_orig_missing),
            "found_in_root_7996fbb": ng_found_root,
            "still_missing_count": len(ng_still_missing),
            "still_missing": ng_still_missing,
            "per_qc": ng_per_qc,
        },
    }
    json.dump(analysis, open(os.path.join(OUT_DIR, "ANALYSIS.json"), "w"), indent=1, ensure_ascii=False)

    print(f"Analyzed {len(all_files)} files ({len(smds)} SMD, {len(qcs)} QC, {len(vrds)} VRD)")
    print(f"NatGuard audit: {len(ng_found_root)} of {len(ng_orig_missing)} found in root (7996fbb), {len(ng_still_missing)} still missing")
    for qf, qi in qcs.items():
        print(f"  QC {qf:20s}: studio_ok={len(qi['studio_present'])}, studio_miss={len(qi['studio_missing'])}, anim_miss={len(qi['anim_missing'])}, coll_ok={len(qi['coll_present'])}, vrd_ok={len(qi['vrd_present'])}")
    for vf, vi in vrds.items():
        print(f"  VRD {vf:25s}: helpers={vi['helpers_count']}, vb_prefixed={vi['valvebiped_prefixed_helpers']}, bare_bip01={vi['bare_bip01_helpers']}, ns_warn={vi['namespace_warning']}")


if __name__ == "__main__":
    main()
