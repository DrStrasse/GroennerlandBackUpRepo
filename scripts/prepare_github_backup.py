#!/usr/bin/env python3
"""Prepare (never push) a complete Git LFS staging copy, without credentials.
Usage: python scripts/prepare_github_backup.py git@github.com:DrStrasse/REPOSITORY.git
Needs Git LFS installed. Sources remain unchanged. Run only after choosing a private repository.
"""
import argparse, hashlib, json, os, re, shutil, subprocess
from pathlib import Path
ROOT = Path('/home/user')
STAGE = ROOT / '.cache/groennerland-github-stage'
SCOPE = ['audit_output','decompiled','design','forces_output','forces_source','google_drive','groenner_output','groenner_source','models_source','output','project_notes','scripts','tools','uploads','backup']
SKIP_DIRS = {'.git','__pycache__','.cache','.venv','node_modules','.ssh'}
SKIP_NAMES = {'.env','.netrc','.git-credentials','credentials','id_rsa','id_ed25519'}
LFS = ['*.blend','*.blend1','*.zip','*.7z','*.rar','*.png','*.jpg','*.jpeg','*.webp','*.vtf','*.vvd','*.vtx','*.mdl','*.phy','*.tga','*.dds','*.pdf','*.mp4','*.dll','*.so','*.a','*.exe']
def run(*args):
    return subprocess.run(args, cwd=STAGE, check=True)
def main():
    p = argparse.ArgumentParser(); p.add_argument('remote'); args=p.parse_args()
    if not re.fullmatch(r'git@github\.com:DrStrasse/[A-Za-z0-9_.-]+\.git',args.remote):
        p.error('Expected an SSH repository URL under DrStrasse; no tokens or passwords.')
    subprocess.run(['git','lfs','version'],check=True)
    if STAGE.exists():
        raise SystemExit(f'Staging directory already exists: {STAGE}. Inspect it; no automatic deletion.')
    STAGE.mkdir(parents=True)
    records=[]
    def copy(p):
        rel=p.relative_to(ROOT); out=STAGE/rel
        out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,out)
        h=hashlib.sha256()
        with out.open('rb') as f:
            for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
        records.append({'path':str(rel),'bytes':out.stat().st_size,'sha256':h.hexdigest()})
    for name in SCOPE:
        for directory,dirs,files in os.walk(ROOT/name):
            dirs[:]=sorted(d for d in dirs if d not in SKIP_DIRS)
            for namef in sorted(files):
                f=Path(directory)/namef
                if f.is_symlink() or namef in SKIP_NAMES or namef.startswith('.env.') or namef.endswith(('.pem','.key','.p12','.pfx')):
                    continue
                copy(f)
    copy(ROOT/'GROENNERLAND_MEMORY.md')
    (STAGE/'BACKUP_MANIFEST.json').write_text(json.dumps({'files':records,'bytes_total':sum(r['bytes'] for r in records),'note':'The Blender installation/cache and credentials are excluded. Bundled third-party tool sources retain their licenses.'},ensure_ascii=False,indent=2))
    (STAGE/'.gitignore').write_text('.env\n.env.*\n.netrc\n.git-credentials\n.ssh/\n__pycache__/\n*.pem\n*.key\n*.p12\n*.pfx\n')
    (STAGE/'README.md').write_text('# Groennerland — private project backup\n\nStart with `GROENNERLAND_MEMORY.md`. Sources, working scenes, textures, renders, scripts, reports and third-party tool sources are included. Binary assets use Git LFS. Caches, credentials, installed Blender and nested Git histories are excluded.\n\nClone with Git LFS installed, then run `git lfs pull`. The Source/GMod assets are working copies, not all game-validated releases. See `BACKUP_MANIFEST.json` for SHA-256 integrity records and `backup/GITHUB_SETUP.md` for restore limitations.\n')
    run('git','init','-b','main');run('git','config','user.name','Groennerland Project Backup');run('git','config','user.email','backup@localhost')
    run('git','lfs','install','--local')
    run('git','lfs','track',*LFS)
    # Catch any unexpectedly large extension, too.
    for r in records:
        if r['bytes'] >= 40*1024*1024:
            run('git','lfs','track','--filename',r['path'])
    run('git','remote','add','origin',args.remote)
    run('git','add','--all');run('git','commit','-m','Preserve project sources, working models, tools and design memory through V05')
    print(f'PREPARED LOCALLY: {STAGE}\nNothing pushed. Verify repository privacy, permissions and LFS storage, then push and validate remote assets separately.')
if __name__=='__main__':main()
