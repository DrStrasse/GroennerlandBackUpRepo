#!/usr/bin/env python3
"""Compact-first repoprobe for token-lean agent work.

Computes inventories locally and returns only aggregates/slices to context.
Full details go to files (--out), never as recursive listings to stdout.

Usage:
  fast_agent.py branches [--out FILE] [--limit N]
  fast_agent.py headings [--limit N] FILE...
  fast_agent.py show REF:PATH [--lines N] [--offset N] [--grep PAT]
  fast_agent.py ls REF:DIR
  fast_agent.py count REF:PATH [--ext .md,.smd]
"""
import subprocess, sys, collections, os

def git(*args, text=True):
    return subprocess.check_output(['git', *args], text=text, stderr=subprocess.DEVNULL)

def cap(s, n=12000):
    return s if len(s) <= n else s[:n] + f"\n...[truncated {len(s)-n} chars]"

def opt(args, name, default=None):
    return args[args.index(name)+1] if name in args else default

def cmd_branches(args):
    base = opt(args, '--base', 'origin/main')
    limit = int(opt(args, '--limit', '0') or 0)
    out = opt(args, '--out')
    refs = [l.strip()[7:] for l in git('branch', '-r').splitlines()
            if l.strip() and 'origin/HEAD' not in l]
    rows = ["| branch | tip | date | ahead | files | top-diff-dirs | subject |",
            "|---|---|---|---:|---:|---|---|"]
    for i, b in enumerate(sorted(refs)):
        if limit and i >= limit: break
        ref = f'origin/{b}'
        tip = git('rev-parse', '--short', ref).strip()
        date = git('show', '-s', '--format=%cs', ref).strip()
        subj = git('show', '-s', '--format=%s', ref).strip()[:72].replace('|', '/')
        ahead = git('rev-list', '--count', f'{base}..{ref}').strip()
        files = git('diff', '--name-only', f'{base}..{ref}').splitlines() if ahead != '0' else []
        top = collections.Counter('/'.join(f.split('/')[:2]) for f in files)
        tops = ', '.join(f'{k}:{v}' for k, v in top.most_common(2))
        rows.append(f"| {b} | {tip} | {date} | {ahead} | {len(files)} | {tops} | {subj} |")
    text = '\n'.join(rows) + '\n'
    if out:
        open(out, 'w', encoding='utf-8').write(text)
        print(f"branches={len(rows)-2} out={out} bytes={len(text.encode())}")
    else:
        print(cap(text, 16000))

def cmd_headings(args):
    limit = int(opt(args, '--limit', '0') or 0)
    files = [a for a in args if not a.startswith('--') and a not in (sys.argv[0],)
             and not (args and a == opt(args, '--limit'))]
    # drop the value consumed by --limit
    if '--limit' in args:
        i = args.index('--limit'); files = [f for j, f in enumerate(args) if j != i+1 and not f.startswith('--')]
    else:
        files = [f for f in args if not f.startswith('--')]
    n = 0
    for path in files:
        if not os.path.exists(path):
            print(f"{path}: MISSING"); continue
        for i, line in enumerate(open(path, encoding='utf-8', errors='replace'), 1):
            if line.startswith('#'):
                print(f"{path}:{i}: {line.rstrip()}"); n += 1
                if limit and n >= limit: return

def split_ref(s):
    ref, _, path = s.partition(':')
    return ref, path

def cmd_show(args):
    spec = next(a for a in args if ':' in a)
    ref, path = split_ref(spec)
    lines_n = int(opt(args, '--lines', '120') or 120)
    offset = int(opt(args, '--offset', '1') or 1)
    pat = opt(args, '--grep')
    text = git('show', f'{ref}:{path}')
    lines = text.splitlines()
    start = max(offset-1, 0)
    sel = lines[start:start+lines_n]
    if pat:
        sel = [l for l in sel if pat.lower() in l.lower()]
    print(cap('\n'.join(sel)))

def cmd_ls(args):
    spec = next(a for a in args if ':' in a)
    ref, path = split_ref(spec)
    path = path.strip('/')
    prefix = (path + '/') if path else ''
    # walk recursively internally, report only first level + counts:
    allf = git('ls-tree', '-r', '--name-only', ref, '--', prefix).splitlines() if prefix else \
           git('ls-tree', '-r', '--name-only', ref).splitlines()
    first = sorted({f[len(prefix):].split('/')[0] for f in allf if f.startswith(prefix)})
    counts = collections.Counter(f[len(prefix):].split('/')[0] for f in allf if f.startswith(prefix))
    print(f"total_files_under={prefix or '.'}: {len(allf)}")
    for name in first[:80]:
        print(f"{counts[name]:>6}  {prefix}{name}")
    if len(first) > 80: print(f"...[{len(first)-80} more top entries]")

def cmd_count(args):
    spec = next(a for a in args if ':' in a)
    ref, path = split_ref(spec)
    exts = [e for e in (opt(args, '--ext', '') or '').split(',') if e]
    files = git('ls-tree', '-r', '--name-only', ref, '--', path).splitlines()
    if exts: files = [f for f in files if f.endswith(tuple(exts))]
    print(f"count={len(files)} path={path} ext={exts or 'all'}")

CMDS = {'branches': cmd_branches, 'headings': cmd_headings, 'show': cmd_show, 'ls': cmd_ls, 'count': cmd_count}

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in CMDS:
        print(__doc__); sys.exit(2)
    CMDS[sys.argv[1]](sys.argv[2:])
