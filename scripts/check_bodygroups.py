#!/usr/bin/env python3
"""Audit BODYGROUPS.json manifests against each other and against the kit CSV indexes.

A bodygroup index is a contract with the engine and with saved `skin` values. If two
departments of the same model disagree about group order or state count, a skin number
that looks right in one uniform silently shows the wrong hat, hands or armband in
another. If the manifest disagrees with the QC that is actually compiled, the manifest
is fiction.

Important nuance: a state that repeats another state's mesh is **not automatically a
bug**. The FIX02 index marks such states with a label:
`second_band_compatibility_alias`, `project_geometry_grade_00_retained_female_slot_4`,
`none_added_preserving_band1_band2_indices`. Those aliases keep old skin numbers
working, and rewriting them breaks saved configurations. The audit therefore reads the
CSV labels, reports intentional aliases as notes, and never swaps a mesh on its own.

Checks
  * duplicated states, classified as intentional alias (label says so) or suspicious
  * blank at an interior index - in game that index shows nothing
  * groups with a single state, or a single blank state - they cost a skin index
  * group order / set / state-count drift between departments of one model
  * output MDL trees that disagree between departments (stale MDL risk)
  * reference CSV comparison: group names, state counts, state files, labels
  * references outside the department folder (`../common/...`), reported

Usage
    python3 scripts/check_bodygroups.py BODYGROUPS*.json
    python3 scripts/check_bodygroups.py *.json --csv BODYGROUPS_ALL.csv BODYGROUPS_FIX02.csv \
        --json out.json --apply-fixes fixed/
`--apply-fixes` writes corrected copies: labels taken from the CSV, MDL root aligned,
trailing blanks padded for parity. It never changes which mesh a state uses.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

ALIAS_HINTS = ("alias", "compat", "retained", "preserving", "duplicate", "same_mesh",
               "identical", "deliberate", "intentional", "same shell")
BLANK_WORDS = (None, "", "blank", "none", "None", "-")


def norm_file(value):
    if value in BLANK_WORDS:
        return None
    return str(value).replace("\\", "/")


def load_manifest(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if "bodygroups" not in data:
        raise SystemExit(f"{path}: no 'bodygroups' key")
    groups = []
    for bg in data["bodygroups"]:
        states = [{"index": st.get("index"), "file": norm_file(st.get("file")),
                   "label": st.get("label")} for st in bg.get("states", [])]
        states.sort(key=lambda s: (s["index"] is None, s["index"]))
        groups.append({"name": bg.get("name"), "states": states})
    return {
        "path": str(path),
        "model": data.get("model"),
        "department": data.get("department"),
        "qc": data.get("qc"),
        "mdl": data.get("mdl"),
        "groups": groups,
        "native_compiled": data.get("native_compiled"),
        "default_recommended": data.get("default_recommended"),
        "raw_combinations": data.get("raw_independent_combinations"),
        "notes": data.get("notes"),
        "raw": data,
    }


def load_csv(paths: list[Path]) -> dict:
    """(model, department) -> {csv_path: [ {name, states:[{index,file,label}]} ]}."""
    out: dict[tuple, dict[str, list]] = defaultdict(dict)
    for path in paths:
        with path.open(newline="", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            cols = {c.strip().lower(): c for c in reader.fieldnames or []}
            if "model" not in cols or "group" not in cols:
                print(f"skip {path}: unexpected columns {reader.fieldnames}", file=sys.stderr)
                continue
            per_key: dict[tuple, dict[str, dict[int, dict]]] = defaultdict(dict)
            for row in reader:
                model = (row.get(cols["model"]) or "").strip()
                dept = (row.get(cols.get("department", "")) or "").strip()
                group = (row.get(cols["group"]) or "").strip()
                if not model or not group:
                    continue
                state_raw = row.get(cols.get("state") or "") or row.get(cols.get("index") or "")
                try:
                    sidx = int(str(state_raw).strip())
                except (TypeError, ValueError):
                    sidx = 0
                label = None
                if "label" in cols:
                    label = (row.get(cols["label"]) or "").strip() or None
                per_key[(model, dept)].setdefault(group, {})[sidx] = {
                    "index": sidx,
                    "file": norm_file(row.get(cols.get("file", ""))),
                    "label": label,
                }
            for key, groups in per_key.items():
                ref = []
                for name, states in groups.items():
                    ref.append({"name": name,
                                "states": [states[i] for i in sorted(states)],
                                "source": str(path)})
                out[key][str(path)] = ref
    return out


def similar(a: str | None, b: str | None) -> float:
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, Path(a).stem.lower(), Path(b).stem.lower()).ratio()


def notes_sentence(man: dict, group: str) -> str | None:
    """Find a manifest note that explains this group (aliases are documented there)."""
    raw_notes = man.get("raw", {}).get("notes")
    if not raw_notes:
        return None
    if isinstance(raw_notes, str):
        raw_notes = [raw_notes]
    for sentence in raw_notes:
        low = sentence.lower()
        if group.lower() in low and any(h in low for h in ALIAS_HINTS):
            return sentence.strip()
    return None


def label_is_alias(label: str | None) -> bool:
    if not label:
        return False
    low = label.lower()
    return any(h in low for h in ALIAS_HINTS)


# --------------------------------------------------------------------------- audits

def audit_manifest(man: dict, refs: dict) -> list[dict]:
    issues = []
    model, dept = man["model"], man["department"]

    def add(sev, code, message, **extra):
        issues.append({"severity": sev, "code": code, "model": model,
                       "department": dept, "message": message, **extra})

    seen_files: dict[str, str] = {}
    missing_labels: list[tuple[str, int, str]] = []
    for gi, g in enumerate(man["groups"]):
        name = g["name"]
        files = [s["file"] for s in g["states"]]
        labels = [s["label"] for s in g["states"]]
        nonblank = [f for f in files if f]
        csv_group = None
        for ref in refs.values():
            if gi < len(ref) and ref[gi]["name"] == name:
                csv_group = ref[gi]
                break

        if not nonblank:
            add("note", "GROUP_ALL_BLANK",
                f"group {name!r} has only blank states ({len(files)}): it costs a skin index "
                f"and exposes nothing")
        elif len(nonblank) == 1 and len(files) == 1:
            add("note", "GROUP_SINGLE_STATE",
                f"group {name!r} exposes one state only ({nonblank[0]}): the bodygroup adds "
                f"nothing but shifts every later index")

        by_file: dict[str, list[int]] = defaultdict(list)
        for i, f in enumerate(files):
            if f:
                by_file[f].append(i)
        for f, idx in by_file.items():
            if len(idx) < 2:
                continue
            csv_labels = []
            if csv_group:
                csv_labels = [csv_group["states"][i].get("label") for i in idx
                              if i < len(csv_group["states"])]
            alias_labels = [l for l in (labels[i] if i < len(labels) else None for i in idx)
                            if label_is_alias(l)]
            alias_labels += [l for l in csv_labels if label_is_alias(l)]
            note_sentence = notes_sentence(man, name)
            if note_sentence:
                add("note", "STATE_INTENTIONAL_ALIAS",
                    f"group {name!r}: states {idx} share {f} by design - manifest note says: "
                    f"{note_sentence[:120]!r}")
            elif alias_labels:
                add("note", "STATE_INTENTIONAL_ALIAS",
                    f"group {name!r}: states {idx} share {f} on purpose "
                    f"({alias_labels[0]}); do not 'fix' this - saved skins rely on it")
            else:
                add("error", "STATE_DUPLICATE",
                    f"group {name!r}: {f} is used on states {idx} and no label marks it as an "
                    f"alias - one of them is probably a missing mesh", states=idx)

        filled = [i for i, f in enumerate(files) if f]
        if filled:
            first, last = filled[0], filled[-1]
            for i in range(first + 1, last):
                if files[i] is None:
                    add("warning", "STATE_GAP",
                        f"group {name!r}: state {i} is blank between filled states {first}..{last} "
                        f"- that index shows nothing in game")
        for f in nonblank:
            if f.startswith("../") or f.startswith("common/"):
                add("note", "STATE_EXTERNAL_PATH",
                    f"group {name!r} uses shared file {f}: check the QC resolves it")
            if f in seen_files and seen_files[f] != name:
                add("warning", "FILE_REUSED_ACROSS_GROUPS",
                    f"{f} is used in both {seen_files[f]!r} and {name!r}")
            seen_files.setdefault(f, name)

        # labels vs reference: intent should live in the manifest, not only in the CSV
        if csv_group:
            for i, st in enumerate(g["states"]):
                if i >= len(csv_group["states"]):
                    continue
                ref_label = csv_group["states"][i].get("label")
                descriptive = bool(ref_label) and ref_label != Path(st["file"]).name if st["file"] else False
                if descriptive and st["label"] != ref_label:
                    missing_labels.append((name, i, ref_label))

    if missing_labels:
        group_names = sorted({g for g, _, _ in missing_labels})
        example = missing_labels[0]
        add("note", "LABELS_MISSING",
            f"{len(missing_labels)} states across {len(group_names)} groups carry no descriptive "
            f"label (label repeats the filename), e.g. {example[0]}[{example[1]}] -> "
            f"{example[2]!r}; the kit CSV records the intent, the manifest loses it")
    return issues


def audit_cross(model: str, manifests: list[dict]) -> list[dict]:
    issues = []
    if len(manifests) < 2:
        return issues
    base = manifests[0]
    base_names = [g["name"] for g in base["groups"]]

    def add(sev, code, message, dept=None, **extra):
        issues.append({"severity": sev, "code": code, "model": model,
                       "department": dept or ",".join(m["department"] for m in manifests),
                       "message": message, **extra})

    for other in manifests[1:]:
        names = [g["name"] for g in other["groups"]]
        if names != base_names:
            only_base = [n for n in base_names if n not in names]
            only_other = [n for n in names if n not in base_names]
            if only_base or only_other:
                add("error", "GROUP_SET_MISMATCH",
                    f"{other['department']} differs from {base['department']}: "
                    f"missing {only_base}, extra {only_other}", dept=other["department"])
            else:
                add("error", "GROUP_ORDER_MISMATCH",
                    f"{other['department']} lists the same groups in a different order than "
                    f"{base['department']}: one skin number will select different parts",
                    dept=other["department"])
        by_name = {g["name"]: g for g in other["groups"]}
        for g in base["groups"]:
            if g["name"] in by_name:
                a, b = len(g["states"]), len(by_name[g["name"]]["states"])
                if a != b:
                    add("warning", "STATE_COUNT_MISMATCH",
                        f"group {g['name']!r}: {base['department']}={a} states, "
                        f"{other['department']}={b} states (a saved skin written for one "
                        f"department clamps in the other)", dept=other["department"])

    roots = {m["department"]: str(Path(m["mdl"]).parent.parent) for m in manifests if m.get("mdl")}
    if len(set(roots.values())) > 1:
        add("error", "MDL_PATH_DRIFT",
            "one kit writes into several output roots: " +
            "; ".join(f"{d} -> {r}" for d, r in roots.items()) +
            " (an old MDL from another tree can shadow the new one in game)")
    return issues


def audit_reference(man: dict, refs: dict) -> list[dict]:
    issues = []
    model, dept = man["model"], man["department"]

    def add(sev, code, message, **extra):
        issues.append({"severity": sev, "code": code, "model": model,
                       "department": dept, "message": message, **extra})

    if len(refs) > 1:
        # do the references agree with each other?
        first, *rest = refs.values()
        for other in rest:
            diffs = []
            for gi, (a, b) in enumerate(zip(first, other)):
                if a["name"] != b["name"]:
                    diffs.append(f"group {gi}: {a['name']!r} vs {b['name']!r}")
                elif len(a["states"]) != len(b["states"]):
                    diffs.append(f"{a['name']}: {len(a['states'])} vs {len(b['states'])} states")
                else:
                    for si, (sa, sb) in enumerate(zip(a["states"], b["states"])):
                        if sa["file"] != sb["file"]:
                            diffs.append(f"{a['name']}[{si}]: {sa['file']} vs {sb['file']}")
            if diffs:
                src_a = Path(first[0]["source"]).name if first else "?"
                src_b = Path(other[0]["source"]).name if other else "?"
                add("warning", "REFERENCE_CONFLICT",
                    f"{src_a} and {src_b} disagree: "
                    + "; ".join(diffs[:4]) + (" ..." if len(diffs) > 4 else ""),
                    references=[src_a, src_b])
                return issues

    ref = next(iter(refs.values())) if refs else None
    if not ref:
        return issues
    if len(ref) != len(man["groups"]):
        add("error", "CSV_GROUP_COUNT",
            f"manifest has {len(man['groups'])} groups, CSV has {len(ref)}", source=ref[0].get("source"))
    for gi, (m_g, c_g) in enumerate(zip(man["groups"], ref)):
        if m_g["name"] != c_g["name"]:
            add("error", "CSV_GROUP_NAME",
                f"group {gi}: manifest {m_g['name']!r} vs CSV {c_g['name']!r}", source=c_g.get("source"))
        m_files = [s["file"] for s in m_g["states"]]
        c_files = [s["file"] for s in c_g["states"]]
        if len(m_files) != len(c_files):
            extra_nonblank = [f for f in m_files[len(c_files):] if f]
            if len(m_files) > len(c_files) and not extra_nonblank:
                add("note", "CSV_EXTRA_TRAILING_BLANKS",
                    f"group {m_g['name']!r}: manifest has {len(m_files)} states, CSV {len(c_files)} "
                    f"(extra ones are blank padding)", source=c_g.get("source"))
            else:
                add("error", "CSV_STATE_COUNT",
                    f"group {m_g['name']!r}: manifest {len(m_files)} states vs CSV {len(c_files)}",
                    source=c_g.get("source"))
        for si, (a, b) in enumerate(zip(m_files, c_files)):
            if a != b:
                add("error", "CSV_STATE_FILE",
                    f"group {m_g['name']!r} state {si}: manifest {a} vs CSV {b}",
                    source=c_g.get("source"))
    return issues


# --------------------------------------------------------------------------- fixes

def apply_fixes(manifests: list[dict], csv_index: dict, dest: Path) -> list[dict]:
    changes = []
    by_model: dict[str, list[dict]] = defaultdict(list)
    for m in manifests:
        by_model[m["model"]].append(m)

    for model, group in by_model.items():
        # 1. descriptive labels from the CSV
        for man in group:
            for src, ref in csv_index.get((model, man["department"]), {}).items():
                for gi, g in enumerate(man["groups"]):
                    if gi >= len(ref) or ref[gi]["name"] != g["name"]:
                        continue
                    for si, st in enumerate(g["states"]):
                        if si >= len(ref[gi]["states"]):
                            continue
                        csv_label = ref[gi]["states"][si].get("label")
                        if csv_label and csv_label != st["label"]:
                            changes.append({"model": model, "department": man["department"],
                                            "kind": "set_label", "group": g["name"], "state": si,
                                            "from": st["label"], "to": csv_label,
                                            "reason": "intent recorded in the kit CSV"})
                            st["label"] = csv_label
        # 2. one output root
        roots = [str(Path(m["mdl"]).parent.parent) for m in group if m.get("mdl")]
        if len(set(roots)) > 1:
            common_root = Counter(roots).most_common(1)[0][0]
            for m in group:
                if not m.get("mdl"):
                    continue
                path = Path(m["mdl"])
                if str(path.parent.parent) == common_root:
                    continue
                old = m["mdl"]
                m["mdl"] = f"{common_root}/{path.parent.name}/{path.name}"
                changes.append({"model": model, "department": m["department"],
                                "kind": "align_mdl_root", "from": old, "to": m["mdl"],
                                "reason": "one kit, several output roots; kept department folder"})
        # 3. trailing blanks for parity - reported only, because the QC must change with it
        for m in group:
            for g in m["groups"]:
                counts = {o["department"]: len(next((x["states"] for x in o["groups"]
                                                     if x["name"] == g["name"]), []))
                          for o in group}
                target = max(counts.values())
                before = len(g["states"])
                if before < target:
                    changes.append({"model": model, "department": m["department"],
                                    "kind": "manual_pad", "group": g["name"],
                                    "from": before, "to": target,
                                    "reason": f"state counts differ {counts}; add {target - before} "
                                              f"trailing blank state(s) in BOTH the manifest and the QC"})

    if changes:
        dest.mkdir(parents=True, exist_ok=True)
        for man in manifests:
            raw = dict(man["raw"])
            raw["bodygroups"] = [{"name": g["name"],
                                  "states": [{"index": st["index"], "file": st["file"],
                                              "label": st["label"]} for st in g["states"]]}
                                 for g in man["groups"]]
            raw["mdl"] = man["mdl"]
            raw["audited_from"] = man["path"]
            raw["audit_note"] = ("labels restored from kit CSV; alias states kept as-is; "
                                 "no mesh assignment was changed by this audit")
            name = f"BODYGROUPS.{man['model']}.{man['department']}.fixed.json"
            (dest / name).write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
    return changes


# --------------------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser(description="Audit BODYGROUPS.json manifests.")
    ap.add_argument("manifests", nargs="+")
    ap.add_argument("--csv", nargs="*", default=[], help="reference CSV indexes")
    ap.add_argument("--json", help="write JSON report")
    ap.add_argument("--apply-fixes", metavar="DIR", help="write corrected manifest copies into DIR")
    ap.add_argument("--max-print", type=int, default=60)
    args = ap.parse_args()

    manifests = [load_manifest(Path(p)) for p in args.manifests]
    csv_index = load_csv([Path(p) for p in args.csv]) if args.csv else {}
    if csv_index:
        print("reference CSV(s): " + ", ".join(Path(p).name for p in
                                               sorted({k for d in csv_index.values() for k in d})))

    per_model: dict[str, list[dict]] = defaultdict(list)
    for man in manifests:
        per_model[man["model"]].append(man)

    issues: list[dict] = []
    for model, group in sorted(per_model.items()):
        group.sort(key=lambda m: (m["department"] or ""))
        for man in group:
            refs = csv_index.get((model, man["department"]), {})
            issues += audit_manifest(man, refs)
            if refs:
                issues += audit_reference(man, refs)
        issues += audit_cross(model, group)

    counts = Counter(i["severity"] for i in issues)
    print(f"manifests: {len(manifests)}   "
          f"model/department keys with reference: {len(csv_index)}")
    print(f"errors: {counts['error']}   warnings: {counts['warning']}   notes: {counts['note']}")
    for sev in ("error", "warning", "note"):
        rows = [i for i in issues if i["severity"] == sev]
        if not rows:
            continue
        print(f"\n{sev.upper()} ({len(rows)}):")
        for i in rows[: args.max_print]:
            print(f"  {i['code']:<26} {i['model']}/{i['department']:<9} {i['message'][:140]}")
        if len(rows) > args.max_print:
            print(f"  ... {len(rows) - args.max_print} more")

    changes = []
    if args.apply_fixes:
        changes = apply_fixes(manifests, csv_index, Path(args.apply_fixes))
        print(f"\nfixes applied: {len(changes)}")
        for c in changes:
            print(f"  {c['kind']:<15} {c['model']}/{c['department']:<9} {c.get('group', ''):<12} "
                  f"{c.get('state', '')!s:<3} {c.get('from')} -> {c.get('to')}")

    if args.json:
        Path(args.json).write_text(json.dumps({
            "manifests": [m["path"] for m in manifests],
            "csv": args.csv,
            "counts": dict(counts),
            "issues": issues,
            "fixes": changes,
        }, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"\njson: {args.json}")
    raise SystemExit(1 if counts["error"] else 0)


if __name__ == "__main__":
    main()
