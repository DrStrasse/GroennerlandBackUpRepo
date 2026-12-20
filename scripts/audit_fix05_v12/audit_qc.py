"""Аудит структуры QC: бодигруппы против MODELS.json, разрешение ссылок на SMD/VTA.

Проверяется: порядок и состав бодигрупп в тексте QC совпадает с MODELS.json,
число состояний, blank/SMD на своих местах, все $model/studio/$collisionjoints/
$sequence/flexfile ссылки существуют, семьи рангов (17 в непартийных, blank в party).

Пример:
  python3 scripts/audit_fix05_v12/audit_qc.py \
      --commit bad9a5a04288d0dfbcd9d588d618bc201cd6758b
"""
from __future__ import annotations

import argparse
import collections
import json
import posixpath
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_PREFIX = ("projects/civil_service/female_fix05_full_sources/"
                  "agent_handoff_v12/source_current/")
BG_RE = re.compile(r'\$bodygroup\s+"([^"]+)"\s*\{([^}]*)\}', re.S)
STUDIO_RE = re.compile(r'studio\s+"([^"]+)"')


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args],
                          capture_output=True, text=True, check=True).stdout


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".", type=Path)
    ap.add_argument("--commit", required=True)
    ap.add_argument("--prefix", default=DEFAULT_PREFIX)
    ap.add_argument("--models", default="MODELS.json")
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args()

    prefix = args.prefix if args.prefix.endswith("/") else args.prefix + "/"
    tree = {p[len(prefix):] for p in git(args.repo, "ls-tree", "-r", "--name-only",
                                        args.commit, "--", prefix[:-1]).splitlines()}
    models = json.loads(git(args.repo, "show", f"{args.commit}:{prefix}{args.models}"))

    problems: list[str] = []
    bg_counts: collections.Counter = collections.Counter()
    rank_families: collections.Counter = collections.Counter()
    per_model_groups: dict[str, set] = collections.defaultdict(set)
    info: dict[str, dict] = {}

    for m in models:
        qc = m["qc"]
        dirname = posixpath.dirname(qc)
        text = git(args.repo, "show", f"{args.commit}:{prefix}{qc}")
        groups = BG_RE.findall(text)
        names = [n for n, _ in groups]
        json_names = [g["name"] for g in m["bodygroups"]]
        if names != json_names:
            problems.append(f"{qc}: bodygroup names/order {names} != MODELS.json {json_names}")
        bg_counts[len(names)] += 1
        per_model_groups[m["model"]].add(tuple(names))

        smds = set()
        for qc_group_name, body in groups:
            entries = [ln.strip() for ln in body.strip().splitlines() if ln.strip()]
            js = next((g for g in m["bodygroups"] if g["name"] == qc_group_name), None)
            if js is None:
                continue
            if len(entries) != len(js["states"]):
                problems.append(f"{qc}/{qc_group_name}: {len(entries)} QC entries "
                                f"vs {len(js['states'])} JSON states")
            for idx, (entry, state) in enumerate(zip(entries, js["states"])):
                if entry == "blank":
                    if state["file"] is not None:
                        problems.append(f"{qc}/{qc_group_name}[{idx}]: QC blank, JSON {state['file']}")
                    continue
                match = STUDIO_RE.match(entry)
                if not match:
                    problems.append(f"{qc}/{qc_group_name}[{idx}]: unparsed {entry!r}")
                    continue
                fname = match.group(1)
                if state["file"] != fname:
                    problems.append(f"{qc}/{qc_group_name}[{idx}]: QC {fname} != JSON {state['file']}")
                full = posixpath.normpath(posixpath.join(dirname, fname))
                smds.add(full)
                if full not in tree:
                    problems.append(f"{qc}/{qc_group_name}[{idx}]: missing {fname}")
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith(("$model", "$collisionjoints", "$sequence", "flexfile")):
                for fname in re.findall(r'"([^"]+\.(?:smd|vta))"', stripped):
                    full = posixpath.normpath(posixpath.join(dirname, fname))
                    smds.add(full)
                    if full not in tree:
                        problems.append(f"{qc}: reference not found: {fname}")

        epaulettes = next((g for g in m["bodygroups"] if g["name"] == "Epaulettes"), None)
        rank_states = sum(1 for s in (epaulettes or {}).get("states", [])
                           if s["file"] and re.search(r"project_f_rank_\d+", s["file"]))
        rank_families[(m["department"], rank_states)] += 1

        info[m["model"] + "/" + m["department"]] = {
            "qc": qc,
            "dir": dirname,
            "groups": {g["name"]: [s["file"] for s in g["states"]] for g in m["bodygroups"]},
            "cdmaterials": [c.replace("\\", "/") for c in
                            re.findall(r'\$cdmaterials\s+"([^"]+)"', text)],
            "smds": sorted(smds),
        }

    print("QC checked:", len(models))
    print("bodygroup count per QC:", dict(bg_counts))
    print("rank families (department, rank states in Epaulettes):", dict(sorted(rank_families.items())))
    print("distinct bodygroup layouts per model:",
          dict(collections.Counter(len(v) for v in per_model_groups.values())))
    print("problems:", len(problems))
    for p in problems[:40]:
        print("  -", p)
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(info, ensure_ascii=False, indent=1))
        print("wrote", args.json_out)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
