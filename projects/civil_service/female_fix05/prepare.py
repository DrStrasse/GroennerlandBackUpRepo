"""Collect a small, deduplicated fitting sample from a ZIP or an unpacked source tree."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def wanted(name, male):
    if male:
        return bool(re.fullmatch(r'modelsrc/(?:male_04/(?:fg|orpo|gestapo|komitet)|h/m04/army/svc)/rank_(?:0[0-9]|1[0-6])\.smd', name))
    if name in ('MODELS.json','BODYGROUPS_ALL.csv','FILES_SHA256.json'):
        return True
    if name.startswith('addon/materials/'):
        return name.endswith('.vmt') or name.endswith(('/skirt.vtf','/skirt_black.vtf'))
    if not name.startswith('modelsrc/female_'):
        return False
    f = Path(name).name
    if f.endswith('.qc') or f in ('BODYGROUPS.json','head.smd','upper_long.smd','belt.smd'):
        return True
    if f.startswith('native_') and f.endswith('.smd'):
        return 'hair' in f or 'skirt' in f or 'hands' in f or 'beret' in f
    # One fitted board per body; other colours and variants stay in the original.
    if '/fg/' in name and f in ('project_f_rank_00.smd','rank_approved_V04_blank.smd'):
        return True
    # Heavy hat meshes: include both designs for one head plus a clipping sample.
    return f in ('hat_cap.smd','hat_peaked.smd','hat_beret.smd') and (
        '/female_01/fg/' in name or '/female_01/party/' in name or '/female_03/fg/' in name)


def collect(source, male):
    if source.is_dir():
        for file in source.rglob('*'):
            if file.is_file() and not file.is_symlink():
                name = file.relative_to(source).as_posix()
                if wanted(name, male):
                    yield name, file.read_bytes()
    else:
        with ZipFile(source) as archive:
            for file in archive.namelist():
                name = file.removeprefix('v35/')
                if '..' not in Path(name).parts and wanted(name, male):
                    yield name, archive.read(file)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('women', type=Path, nargs='?', default=Path('CIVIL_SERVICE_WOMEN_ALL_6_DEPARTMENTS_FIX04_SOURCES.zip'))
    parser.add_argument('donors', type=Path, nargs='*')
    args = parser.parse_args()
    if not args.donors:
        args.donors = [Path(n) for n in ('CIVIL_SERVICE_FIX02_ALL_SOURCES_WIP.zip','sources_v35.zip') if Path(n).is_file()]
    for path in [args.women,*args.donors]:
        if not path.exists():
            parser.error('Not found: '+str(path))
        if path.is_file() and path.stat().st_size < 200:
            parser.error('Expected the real ZIP, not a Git LFS pointer: '+str(path))
    dest = Path('FIX05_inputs.zip')
    mapping = {}
    seen = set()
    with ZipFile(dest,'x',ZIP_DEFLATED,compresslevel=7) as output:
        for i,source in enumerate([args.women,*args.donors]):
            for name,data in collect(source,i != 0):
                digest = hashlib.sha256(data).hexdigest()
                mapping[name] = digest
                if digest not in seen:
                    output.writestr('files/'+digest,data)
                    seen.add(digest)
        output.writestr('paths.json',json.dumps(mapping,indent=2))
    heads = sum(k.endswith('/head.smd') for k in mapping)
    if heads != 11 or sum(k.endswith('.qc') for k in mapping) != 66:
        dest.unlink()
        raise SystemExit('Expected the root of the women-only FIX04 kit with 11 heads and 66 QC.')
    print(dest, dest.stat().st_size, 'bytes; rank_16 donors:',sum(k.endswith('/rank_16.smd') for k in mapping))


if __name__ == '__main__':
    main()
