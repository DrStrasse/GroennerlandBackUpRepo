#!/usr/bin/env python3
"""Insert field bodygroups into a QC, preserving USER_QC_RULES formatting.

Appends, after the last existing $bodygroup block and before the first
$sequence line, four new bodygroups (state 0 = studio, state 1 = blank,
matching the v16 male_04 field QC pattern):

    $bodygroup "field_helmet" { studio "field_helmet.smd" blank }
    $bodygroup "field_cap"    { studio "field_cap.smd" blank }
    $bodygroup "knee"         { studio "part_knee.smd" blank }
    $bodygroup "elbow"        { studio "part_elbow.smd" blank }

Only additions - no existing line is reordered, re-cased or reformatted.
Existing bodygroups keep their state numbers; new groups are appended at
the end of the bodygroup list, so their state numbers are stable.

Usage:
  python3 scripts/add_field_bodygroups.py in.qc out.qc [--groups helmet,cap,knee,elbow]
"""
import sys

BLOCKS = {
    "helmet": '$bodygroup "field_helmet"\n{\n\tstudio "field_helmet.smd"\n\tblank\n}',
    "cap": '$bodygroup "field_cap"\n{\n\tstudio "field_cap.smd"\n\tblank\n}',
    "knee": '$bodygroup "knee"\n{\n\tstudio "part_knee.smd"\n\tblank\n}',
    "elbow": '$bodygroup "elbow"\n{\n\tstudio "part_elbow.smd"\n\tblank\n}',
}

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    groups = ["helmet", "cap", "knee", "elbow"]
    for a in sys.argv[1:]:
        if a.startswith("--groups="):
            groups = a.split("=", 1)[1].split(",")
    src, dst = args[0], args[1]
    text = open(src).read()
    lines = text.splitlines(True)
    # find insertion point: first $sequence line (after all $bodygroup blocks)
    idx = None
    for i, ln in enumerate(lines):
        if ln.startswith("$sequence"):
            idx = i; break
    if idx is None:
        idx = len(lines)
    addition = "\n".join(BLOCKS[g] for g in groups) + "\n"
    if not lines[idx - 1].endswith("\n"):
        lines[idx - 1] += "\n"
    new = "".join(lines[:idx]) + addition + "".join(lines[idx:])
    open(dst, "w").write(new)
    print(f"{src} -> {dst}: inserted {len(groups)} bodygroups before line {idx + 1}")

if __name__ == "__main__":
    main()
