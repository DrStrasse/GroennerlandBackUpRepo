"""Remove knee / elbow pads from a modelsrc tree (user decision 2026-12-23: "убери наколенники и налокотники").

Deletes every part_knee*.smd / part_elbow*.smd and comments out the matching
`studio "..."` lines in the .qc files, so the compiled model has no pads at all.

Usage:
  python scripts/remove_pads_v1.py --tree compile/v16/modelsrc --dry-run
  python scripts/remove_pads_v1.py --tree compile/v16/modelsrc --apply --report pads_removed_v1/report.json
"""
import argparse, fnmatch, json, os, re

PAT = ("part_knee*.smd", "part_elbow*.smd")
LINE = re.compile(r'^\s*studio\s+"([^"]*(part_knee|part_elbow)[^"]*)"', re.I)


def scan(tree):
    smd, qc = [], []
    for root, _, files in os.walk(tree):
        for f in files:
            if any(fnmatch.fnmatch(f, p) for p in PAT):
                smd.append(os.path.join(root, f))
            elif f.lower().endswith(".qc"):
                qc.append(os.path.join(root, f))
    edits = []
    for p in qc:
        lines = open(p, errors="replace").read().split("\n")
        hit = [i for i, s in enumerate(lines) if LINE.match(s)]
        if hit:
            edits.append((p, lines, hit))
    return smd, edits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report", default=None)
    a = ap.parse_args()
    smd, edits = scan(a.tree)
    rep = {"tree": a.tree, "deleted": [], "qc_lines_removed": []}
    for p in smd:
        rep["deleted"].append(os.path.relpath(p, a.tree))
        if a.apply:
            os.remove(p)
    for p, lines, hit in edits:
        for i in hit:
            rep["qc_lines_removed"].append("%s:%d: %s" % (os.path.relpath(p, a.tree), i + 1, lines[i].strip()))
            lines[i] = "// pads removed (user decision): " + lines[i].strip()
        if a.apply:
            open(p, "w").write("\n".join(lines))
    print(json.dumps(rep, indent=1, ensure_ascii=False))
    if a.report:
        os.makedirs(os.path.dirname(a.report) or ".", exist_ok=True)
        json.dump(rep, open(a.report, "w"), indent=1, ensure_ascii=False)
    print("smd: %d, qc lines: %d, applied: %s" % (len(rep["deleted"]), len(rep["qc_lines_removed"]), a.apply))


if __name__ == "__main__":
    main()
