"""Потоковый разбор SMD: треугольники, вершины, материалы, веса, оценка сварки.

Читает только уникальные SMD, на которые ссылаются QC (файл qc.json от
audit_qc.py), ничего не распаковывая на диск.

Считается:
  * tris / verts / материалы / число используемых костей;
  * доля вершин с суммой весов != 1 (допуск 2%);
  * верхняя оценка сварки: уникальные (позиция, нормаль, UV) против всех вершин;
  * bbox.

Пример:
  python3 scripts/audit_fix05_v12/audit_qc.py --commit <sha> --json-out /tmp/qc.json
  python3 scripts/audit_fix05_v12/audit_smd.py --commit <sha> --qc-json /tmp/qc.json \
      --json-out /tmp/smd.json
"""
from __future__ import annotations

import argparse
import collections
import json
import posixpath
import sys
from pathlib import Path

DEFAULT_PREFIX = ("projects/civil_service/female_fix05_full_sources/"
                  "agent_handoff_v12/source_current/")
VVD_BYTES_PER_VERTEX = 76  # скелетная вершина: 3 веса + fixup


def parse_smd(text_chunks) -> dict:
    """Разбирает SMD построчно. Возвращает статистику по файлу."""
    section = None
    nodes = 0
    tris = 0
    verts = 0
    bad_weights = 0
    materials: collections.Counter = collections.Counter()
    bones: set[int] = set()
    unique_attrs: set[tuple] = set()
    bbox = [[1e30, -1e30], [1e30, -1e30], [1e30, -1e30]]
    for chunk in text_chunks:
        for raw in chunk.split(b"\n"):
            line = raw.strip()
            if not line:
                continue
            if line in (b"nodes", b"skeleton", b"triangles"):
                section = line
                continue
            if section == b"nodes":
                if line == b"end":
                    section = None
                    continue
                nodes += 1
                continue
            if section != b"triangles":
                continue
            if line == b"end":
                section = None
                continue
            parts = line.split()
            if len(parts) >= 9 and parts[0].lstrip(b"-").isdigit():
                verts += 1
                matrix = parts[1:10]
                unique_attrs.add(tuple(matrix))
                for axis in range(3):
                    value = float(parts[1 + axis])
                    if value < bbox[axis][0]:
                        bbox[axis][0] = value
                    if value > bbox[axis][1]:
                        bbox[axis][1] = value
                bones.add(int(parts[0]))
                count = int(parts[9]) if len(parts) > 9 else 0
                weight = 0.0
                for j in range(count):
                    if len(parts) > 11 + 2 * j:
                        weight += float(parts[11 + 2 * j])
                if count and abs(weight - 1.0) > 0.02:
                    bad_weights += 1
            else:
                materials[line.decode("utf-8", "replace")] += 1
                tris += 1
    return {
        "nodes": nodes,
        "verts": verts,
        "tris": tris,
        "mats": dict(materials),
        "bones": len(bones),
        "bad_weights": bad_weights,
        "unique_attrs": len(unique_attrs),
        "bbox": [[round(c, 2) for c in axis] for axis in bbox] if verts else None,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".", type=Path)
    ap.add_argument("--commit", required=True)
    ap.add_argument("--prefix", default=DEFAULT_PREFIX)
    ap.add_argument("--qc-json", required=True)
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args()

    import subprocess

    prefix = args.prefix if args.prefix.endswith("/") else args.prefix + "/"
    qc_info = json.loads(Path(args.qc_json).read_text())
    needed = sorted({s for info in qc_info.values() for s in info["smds"]})
    print("distinct SMD referenced:", len(needed))

    proc = subprocess.Popen(["git", "-C", str(args.repo), "cat-file", "--batch"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=1 << 20)

    def read_exact(n: int) -> bytes:
        parts = []
        got = 0
        while got < n:
            chunk = proc.stdout.read(min(1 << 22, n - got))
            if not chunk:
                raise EOFError("git cat-file truncated")
            parts.append(chunk)
            got += len(chunk)
        return b"".join(parts)

    stats: dict[str, dict] = {}
    for i, path in enumerate(needed, 1):
        proc.stdin.write(f"{args.commit}:{prefix}{path}\n".encode())
        proc.stdin.flush()
        header = proc.stdout.readline().split()
        body = read_exact(int(header[2]))
        read_exact(1)
        stats[path] = parse_smd([body])
        if i % 500 == 0:
            print(f"  {i}/{len(needed)}", flush=True)
    proc.stdin.close()
    proc.wait()

    # агрегаты по QC
    per_qc = {}
    for key, info in qc_info.items():
        verts = sum(stats[s]["verts"] for s in info["smds"])
        tris = sum(stats[s]["tris"] for s in info["smds"])
        mats = set()
        for s in info["smds"]:
            mats |= set(stats[s]["mats"])
        per_qc[key] = {
            "verts_all_states": verts,
            "tris_all_states": tris,
            "materials": len(mats),
            "materials_unresolved_phy": 1 if "phy" in mats else 0,
            "estimated_vvd_mb": round(verts * VVD_BYTES_PER_VERTEX / 2**20, 1),
        }

    total_tris = sum(s["tris"] for s in stats.values())
    unwelded = sum(1 for s in stats.values() if s["verts"] == 3 * s["tris"] and s["tris"])
    bad_weight_files = sum(1 for s in stats.values() if s["bad_weights"])
    print(f"SMD parsed: {len(stats)}   triangles: {total_tris}")
    print(f"fully unwelded (verts == 3*tris): {unwelded}/{len(stats)}")
    print(f"SMD with weight-sum deviations: {bad_weight_files}")
    worst = sorted(stats.items(), key=lambda kv: -kv[1]["tris"])[:10]
    print("heaviest SMD:")
    for path, s in worst:
        gain = 100 * (1 - s["unique_attrs"] / s["verts"]) if s["verts"] else 0
        print(f"  {s['tris']:7} tris {s['verts']:8} verts  weld_gain={gain:5.1f}%  {path}")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps({"stats": stats, "per_qc": per_qc}))
        print("wrote", args.json_out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
