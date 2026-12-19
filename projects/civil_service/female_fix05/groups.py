"""FIX04 women: generate a separate QC tree. No mesh fitting is performed here."""
import argparse
import csv
import hashlib
import json
import math
import re
import shutil
import tempfile
from pathlib import Path

CATALOG_SHA = 'affd1b67944bc744a33ca9c0b720390f29144f44c9b8a8d03eecbbe59bef39f5'
BADGE = 'native_f_collar_badges.smd'
BLOCK = re.compile(r'\$bodygroup\s+"([^"]+)"\s*\{([^{}]*)\}',re.I)


def ordered(files):
    return [{'index':i,'file':f,'label':f or 'none'} for i,f in enumerate(files)]


def rank_files():
    return [f'project_f_rank_{i:02d}.smd' for i in range(17)] + [None,'rank_approved_V04_blank.smd']


def signature(text):
    return [(name,[p or None for p,_ in re.findall(r'\bstudio\s+"([^"\n]+)"|\b(blank)\b',body,re.I)])
            for name,body in BLOCK.findall(text)]


def update(model,text,expand=False):
    groups = model['bodygroups']
    def expected():
        return [(g['name'],[s['file'] for s in g['states']]) for g in groups]
    if signature(text) != expected():
        raise ValueError('QC/catalogue mismatch: '+model['qc'])
    states = dict(expected())
    party = model['department']=='party'
    if states['Collar'] != ([None] if party else [BADGE,None]):
        raise ValueError('Unexpected collar contents: '+model['qc'])
    defaults = model['default_recommended']
    # Keep an empty placeholder so all subsequent group numbers remain stable.
    for g in groups:
        if g['name']=='Collar':
            g['states']=ordered([None]);defaults['Collar']=0
        elif expand and not party and g['name']=='Epaulettes':
            files = rank_files()
            defaults['Epaulettes']=files.index(states['Epaulettes'][defaults['Epaulettes']])
            g['states']=ordered(files)
    def patch(match):
        name=match[1]
        new=dict(expected())[name]
        if new==states[name]:
            return match[0]
        lines=[' blank' if f is None else f' studio "{f}"' for f in new]
        nl='\r\n' if '\r\n' in text else '\n'
        return nl.join([f'$bodygroup "{name}"','{',*lines,'}'])
    result=BLOCK.sub(patch,text)
    if signature(result)!=expected() or BADGE in result:
        raise ValueError('Unresolved badge or state mismatch: '+model['qc'])
    model['raw_independent_combinations']=math.prod(len(g['states']) for g in groups)
    if model['raw_independent_combinations']>2**31-1:
        raise ValueError('Bodygroup combination overflow: '+model['qc'])
    return result


def dump(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def apply(root,expand):
    csv_path=root/'BODYGROUPS_ALL.csv'
    if hashlib.sha256(csv_path.read_bytes()).hexdigest()!=CATALOG_SHA:
        raise ValueError('Expected unmodified women-only FIX04 catalogue')
    models=json.loads((root/'MODELS.json').read_bytes())
    if len(models)!=66 or len({m['qc'] for m in models})!=66:
        raise ValueError('Expected 66 distinct models')
    with csv_path.open('w',newline='',encoding='utf-8') as out:
        writer=csv.writer(out);writer.writerow(['model','department','group','index','file','label'])
        for m in models:
            path=Path(m['qc'])
            if path.parent != Path('modelsrc')/m['model']/m['department'] or not m['model'].startswith('female_') or '..' in path.parts or path.is_absolute():
                raise ValueError(path)
            qc=root/path
            folder=qc.parent
            if expand and m['department']!='party':
                for f in rank_files():
                    if f and b'triangles' not in (folder/f).read_bytes():
                        raise ValueError('Missing mesh: '+str(folder/f))
            text=update(m,qc.read_bytes().decode('utf-8'),expand)
            qc.write_bytes(text.encode('utf-8'))
            if m['department']!='party':
                (folder/BADGE).unlink()
            dump(folder/'BODYGROUPS.json',m)
            for g in m['bodygroups']:
                for s in g['states']:
                    writer.writerow([m['model'],m['department'],g['name'],s['index'],s['file'],s['label']])
    dump(root/'MODELS.json',models)
    rows=[]
    manifest=root/'FILES_SHA256.json'
    for p in sorted(root.rglob('*')):
        if p.is_file() and p!=manifest:
            with p.open('rb') as data:
                digest=hashlib.file_digest(data,'sha256').hexdigest()
            rows.append(dict(file=p.relative_to(root).as_posix(),bytes=p.stat().st_size,sha256=digest))
    dump(manifest,dict(status='QC_WIP_NOT_NATIVE_TESTED',expanded=expand,files=rows))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('destination',type=Path)
    parser.add_argument('--expand',action='store_true',help='Requires fitted 00..16 meshes already installed')
    args=parser.parse_args()
    src,dest=args.source.resolve(),args.destination.resolve()
    if dest.exists() or src in dest.parents or not (src/'MODELS.json').is_file():
        parser.error('Choose the original FIX04 source folder and a new sibling folder')
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        kit=Path(temp)/'kit'
        shutil.copytree(src,kit)
        apply(kit,args.expand)
        kit.rename(dest)
