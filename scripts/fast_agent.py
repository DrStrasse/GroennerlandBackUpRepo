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
  fast_agent.py grep PATTERN [--ref REF] [--path PATH] [--lines N] [--count]
  fast_agent.py budget [PATH...]
  fast_agent.py selfcheck
  fast_agent.py handoff --task T --done D --next N [--files F] [--blocker B]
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

BINARY_EXT = ('.zip', '.blend', '.vtf', '.vmt', '.png', '.jpg', '.jpeg', '.gif',
              '.blend1', '.7z', '.rar', '.mdl', '.vvd', '.vtx', '.phy', '.smd')

def cmd_grep(args):
    """grep PATTERN [--ref REF] [--path PATH] [--lines N] [--count]"""
    pat = args[0]
    ref = opt(args, '--ref'); path = opt(args, '--path', '.')
    lines_n = int(opt(args, '--lines', '40') or 40)
    base = ['grep', '-n', '-I', '-e', pat]
    if ref: base.append(ref)
    base += ['--', path]
    try:
        out = subprocess.run(['git', *base], capture_output=True, text=True, timeout=120).stdout
    except subprocess.TimeoutExpired:
        print("grep timeout"); return
    hits = out.splitlines()
    if '--count' in args:
        files = len({h.split(':')[0] for h in hits if ':' in h})
        print(f"matches={len(hits)} files={files} pattern={pat}")
        return
    print(cap('\n'.join(h[:220] for h in hits[:lines_n])))

def cmd_budget(args):
    """budget [PATH...] — estimate reading cost BEFORE opening big files."""
    roots = [a for a in args if not a.startswith('--')] or ['.']
    rows = []
    for root in roots:
        if os.path.isfile(root):
            files = [root]
        else:
            files = []
            for dp, dns, fns in os.walk(root):
                dns[:] = [d for d in dns if d not in ('.git', 'node_modules', '__pycache__')]
                files += [os.path.join(dp, f) for f in fns]
        for f in files:
            try: size = os.path.getsize(f)
            except OSError: continue
            if f.lower().endswith(BINARY_EXT) or size > 3_000_000:
                rows.append((0, size, f + ' [binary/large, ~0 read]')); continue
            try: chars = len(open(f, encoding='utf-8', errors='ignore').read())
            except OSError: continue
            rows.append((chars // 3, chars, f))  # rough token estimate
    rows.sort(reverse=True)
    print(f"files_scanned={len(rows)} est_tokens_total~{sum(r[0] for r in rows)} (chars/3, rough)")
    for est, chars, f in rows[:15]:
        print(f"~{est:>8} tok  {chars:>9} chars  {f}")

def cmd_selfcheck(args):
    ok = True
    def check(name, cond, detail=''):
        nonlocal ok; ok = ok and cond
        print(f"{'PASS' if cond else 'FAIL'} {name} {detail}")
    try:
        n = len(git('branch', '-r').splitlines())
        check('remote-branches-fetched', n >= 40, f'({n} refs; if low: fetch all refs, see AGENTS.md)')
    except Exception as e:
        check('git-ok', False, str(e)[:80])
    check('fast_agent-present', os.path.exists('scripts/fast_agent.py'))
    check('agents-protocol', os.path.exists('AGENTS.md'))
    try:
        heads = subprocess.run([sys.executable, 'scripts/fast_agent.py', 'headings', '--limit', '200', 'AGENTS.md'],
                                 capture_output=True, text=True, timeout=60).stdout
        check('headings-capped-workflow', '## 0.' in heads and len(heads) < 20000, f'(chars={len(heads)})')
        cnt = subprocess.run([sys.executable, 'scripts/fast_agent.py', 'count', 'HEAD:scripts', '--ext', '.py'],
                               capture_output=True, text=True, timeout=60).stdout.strip()
        check('count-scripts', cnt.startswith('count='), f'({cnt})')
    except Exception as e:
        check('subcommands', False, str(e)[:80])
    print('SELFCHECK', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)

def cmd_handoff(args):
    """handoff --task T --done D --next N [--files F] [--blocker B]
    Writes compact resumable state so the NEXT turn reads ~1-2k tokens, not history."""
    def val(k): return opt(args, k, '') or ''
    branch = git('branch', '--show-current').strip() if os.path.exists('.git') else '?'
    head = ''
    try: head = git('rev-parse', '--short', 'HEAD').strip()
    except Exception: pass
    dirty = ''
    try: dirty = '\n'.join(git('status', '--short').splitlines()[:20])
    except Exception: pass
    text = (f"# SESSION_HANDOFF\n\n- branch: `{branch}` HEAD `{head}`\n"
            f"- задача: {val('--task')}\n- сделано: {val('--done')}\n"
            f"- дальше: {val('--next')}\n- файлы: {val('--files')}\n- блокер: {val('--blocker') or 'нет'}\n\n"
            f"## dirty\n```\n{dirty or '(clean)'}\n```\n")
    out = 'project_notes/SESSION_HANDOFF.md'
    open(out, 'w', encoding='utf-8').write(text)
    print(f"handoff={out} bytes={len(text.encode())}")

CMDS = {'branches': cmd_branches, 'headings': cmd_headings, 'show': cmd_show, 'ls': cmd_ls,
        'count': cmd_count, 'grep': cmd_grep, 'budget': cmd_budget,
        'selfcheck': cmd_selfcheck, 'handoff': cmd_handoff}

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in CMDS:
        print(__doc__); sys.exit(2)
    CMDS[sys.argv[1]](sys.argv[2:])
