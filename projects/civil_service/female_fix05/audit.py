"""Test bodygroup edits using the exact FIX04 catalogue and reconstructed QC blocks.
Requires the historical women's branch in local Git; needs no LFS objects.
"""
import csv
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

from groups import apply, BADGE, CATALOG_SHA, signature, rank_files
from prepare import wanted


def historical(rel):
    return subprocess.check_output(['git','show','49d7492:projects/civil_service/'+rel])


def audit():
    root='female_fix04_full_sources/'
    inventory=json.loads(historical(root+'FILES_SHA256.json'))['files']
    files={item['file']:item for item in inventory}
    baseline=json.loads(historical(root+'PACKAGE_PREFLIGHT.json'))['models']
    rows=historical('uniform_fix02/BODYGROUPS_FIX02.csv').splitlines(keepends=True)
    catalogue=b''.join(row for row in rows if not row.startswith(b'male_'))
    assert hashlib.sha256(catalogue).hexdigest()==files['BODYGROUPS_ALL.csv']['sha256']==CATALOG_SHA
    grouped={}
    for row in csv.DictReader(catalogue.decode().splitlines()):
        key=row['model'],row['department']
        states=grouped.setdefault(key,{}).setdefault(row['group'],[])
        assert int(row['index'])==len(states)
        states.append(dict(index=len(states),file=row['file'] or None,label=row['label'] or None))
    assert len(grouped)==len(baseline)==66
    assert sum(wanted(f,False) and f.endswith('/head.smd') for f in files)==11
    assert sum(wanted(f,False) and f.endswith('.qc') for f in files)==66
    for expand in (False,True):
        with tempfile.TemporaryDirectory() as tmp:
            kit=Path(tmp)
            (kit/'BODYGROUPS_ALL.csv').write_bytes(catalogue)
            mods=[]
            for item in baseline:
                key=item['model'],item['department']
                groups=grouped[key]
                assert len(groups)==item['bodygroup_count']
                qc=kit/item['qc'];qc.parent.mkdir(parents=True)
                mods.append(dict(model=key[0],department=key[1],qc=item['qc'],
                                 default_recommended={name:0 for name in groups},
                                 bodygroups=[dict(name=k,states=v) for k,v in groups.items()]))
                lines=[]
                for name,states in groups.items():
                    lines.extend([f'$bodygroup "{name}"','{'])
                    for state in states:
                        f=state['file']
                        if f:
                            ref=(qc.parent/f).resolve().relative_to(kit).as_posix()
                            assert ref in item['referenced_local_inputs'] and ref in files
                        lines.append(' blank' if not f else f' studio "{f}"')
                    lines.append('}')
                qc.write_bytes(('\r\n'.join(lines)+'\r\n').encode())
                if key[1]!='party':
                    (qc.parent/BADGE).touch()
                    for f in rank_files():
                        if f and (expand or (qc.parent/f).relative_to(kit).as_posix() in files):
                            (qc.parent/f).write_bytes(b'triangles\nend\n')  # placeholder, not a model
            (kit/'MODELS.json').write_text(json.dumps(mods))
            apply(kit,expand)
            assert not list(kit.rglob(BADGE))
            for m in mods:
                actual=signature((kit/m['qc']).read_text())
                for name,states in actual:
                    old=grouped[m['model'],m['department']][name]
                    expected=[s['file'] for s in old]
                    if name=='Collar':expected=[None]
                    if expand and name=='Epaulettes' and m['department']!='party':expected=rank_files()
                    assert states==expected
            print('66 reconstructed QC blocks passed; expand =',expand)
    for ident,dept in sorted(grouped):
        if dept!='fg':continue
        g=grouped[ident,dept]
        print(ident, sorted({s['file'][-6:-4] for s in g['Epaulettes'] if s['file']}),g['Pants'][0]['file'])


if __name__=='__main__':
    audit()
