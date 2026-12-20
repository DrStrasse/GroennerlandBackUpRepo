"""Проверка манифеста FILES_SHA256.json против объектов git без распаковки дерева.

Текстовые файлы (SMD/QC/JSON/CSV/VMT/VTA) хешируются по содержимому.
Файлы под Git LFS (VTF/PNG/PDF/ZIP/...) проверяются по oid+size из указателя,
поэтому для проверки целостности не требуется скачивать сами бинарники.

Пример:
  python3 scripts/audit_fix05_v12/audit_manifest.py \
      --commit bad9a5a04288d0dfbcd9d588d618bc201cd6758b
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

LFS_HEAD = b"version https://git-lfs.github.com/spec/v1"
DEFAULT_PREFIX = ("projects/civil_service/female_fix05_full_sources/"
                  "agent_handoff_v12/source_current/")


def git(repo: Path, *args: str, input_text: str | None = None) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], input=input_text,
                          capture_output=True, text=True, check=True).stdout


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".", type=Path)
    ap.add_argument("--commit", required=True)
    ap.add_argument("--prefix", default=DEFAULT_PREFIX,
                    help="prefixed directory that holds FILES_SHA256.json")
    ap.add_argument("--manifest", default=None,
                    help="manifest file name inside --prefix")
    args = ap.parse_args()

    prefix = args.prefix if args.prefix.endswith("/") else args.prefix + "/"
    manifest_name = args.manifest or "FILES_SHA256.json"

    tree = [p for p in git(args.repo, "ls-tree", "-r", "--name-only",
                           args.commit, "--", prefix[:-1]).splitlines()]
    rel_tree = {p[len(prefix):] for p in tree}
    rows = json.loads(git(args.repo, "show", f"{args.commit}:{prefix}{manifest_name}"))["files"]
    listed = {r["file"]: r for r in rows}

    missing = sorted(set(listed) - rel_tree)
    extra = sorted(rel_tree - set(listed))
    print(f"manifest entries: {len(rows)}   tree files: {len(rel_tree)}")
    print(f"missing in tree: {len(missing)}   not in manifest: {len(extra)}")
    if extra:
        print("  not in manifest (expected: the manifest itself):", extra[:5])

    order = [prefix + f for f in sorted(listed) if f in rel_tree]
    proc = subprocess.Popen(["git", "-C", str(args.repo), "cat-file", "--batch"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)

    def read_exact(n: int) -> bytes:
        buf = b""
        while len(buf) < n:
            chunk = proc.stdout.read(n - len(buf))
            if not chunk:
                raise EOFError("git cat-file truncated")
            buf += chunk
        return buf

    stats = {"text_ok": 0, "text_bad": 0, "lfs_ok": 0, "lfs_bad": 0}
    bad: list[tuple] = []
    total_bytes = 0
    for i, path in enumerate(order, 1):
        rel = path[len(prefix):]
        row = listed[rel]
        proc.stdin.write(f"{args.commit}:{path}\n".encode())
        proc.stdin.flush()
        header = proc.stdout.readline().split()
        size = int(header[2])
        body = read_exact(size)
        read_exact(1)
        total_bytes += size
        if body.startswith(LFS_HEAD):
            oid = next((ln.split(b":", 1)[1].decode() for ln in body.splitlines()
                        if ln.startswith(b"oid sha256:")), None)
            psize = next((int(ln.split()[1]) for ln in body.splitlines()
                          if ln.startswith(b"size ")), None)
            if oid == row["sha256"] and psize == row["bytes"]:
                stats["lfs_ok"] += 1
            else:
                stats["lfs_bad"] += 1
                bad.append((rel, "LFS pointer mismatch", oid, psize, row["sha256"], row["bytes"]))
        else:
            digest = hashlib.sha256(body).hexdigest()
            if digest == row["sha256"] and len(body) == row["bytes"]:
                stats["text_ok"] += 1
            else:
                stats["text_bad"] += 1
                bad.append((rel, "content mismatch", digest, len(body),
                            row["sha256"], row["bytes"]))
        if i % 1000 == 0:
            print(f"  {i}/{len(order)}", flush=True)
    proc.stdin.close()
    proc.wait()

    print(json.dumps(stats, indent=1))
    print(f"streamed from git: {total_bytes / 2**30:.2f} GiB")
    for row_ in bad[:20]:
        print("BAD", row_)
    return 1 if (bad or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
