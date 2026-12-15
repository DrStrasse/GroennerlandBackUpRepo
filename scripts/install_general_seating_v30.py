"""Install dense-checked medium no-post candidates into unified source sets.
Require every original general mesh to match the canonical geometry+UV+bind
before replacing; leaves old compilation versions and originals unchanged.
"""
from pathlib import Path
import sys,re,json,os,hashlib,collections
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,write_smd
O=R/'compile/v30_rc1';Q=R/'reports/v30';tests=json.loads((Q/'general_dense_tests.json').read_text());assert tests['all_pass'] and len(tests['results'])==12;index=json.loads((O/'index.json').read_text());humans=[r for r in index['variants'] if r.get('role','').startswith('unified_service')];assert len(humans)==12
canon={};expected={};cached=[]
def norm(d):return dict(d,triangles=[(re.sub(r'^humans_male_\d\d_[a-z]+_(?:office|parade)_','',m),vs) for m,vs in d['triangles']])
def counter(d):return collections.Counter((m,tuple(tuple(v) for v in vs)) for m,vs in d['triangles'])
for rank in range(13,17):
 old=norm(read_smd(R/f'staging/v20/modelsrc/humans/male_04/sec/parade/rank_{rank:02d}.smd'));new=norm(read_smd(R/f'staging/v30_rank_candidates/medium/rank_{rank:02d}.smd'));assert old['nodes']==new['nodes'] and old['frames']==new['frames'];expected[rank]=old
 p=R/f'staging/v30_general_installed/rank_{rank:02d}.smd';p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();write_smd(p,new);canon[rank]=p
pending=[]
for row in humans:
 D=O/row['folder']
 for rank in range(13,17):
  path=D/f'rank_{rank:02d}.smd';old=read_smd(path);ex=expected[rank];assert old['nodes']==ex['nodes'] and old['frames']==ex['frames'] and counter(old)==counter(ex),(row['variant'],rank,'Canonical geometry mismatch: do not install blindly');backup=Q/'pregeneral'/Path(row['folder']).relative_to('modelsrc')/path.name;assert not backup.exists();pending.append((path,backup,canon[rank],row['variant'],rank))
assert len(pending)==48
rows=[]
for path,backup,src,variant,rank in pending:
 backup.parent.mkdir(parents=True,exist_ok=True);os.link(path,backup);tmp=path.with_suffix('.v30tmp');os.link(src,tmp);os.replace(tmp,path)
 with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 rows.append({'variant':variant,'rank':rank,'file':str(path.relative_to(O)),'sha256':sha,'candidate':'medium .065in /1.651mm depth band above board','canonical_original_geometry_verified':True,'intermediate_emblem_posts_removed':True,'board_buttons_and_other_geometry_preserved':True,'board_vs_cloth_motion_fit_accepted':False,'compiled':False})
(Q/'general_seating_installation.json').write_text(json.dumps({'results':rows,'states':48,'unique_geometry_files':4,'all_original_variants_matched':True,'compiled':False,'runtime_accepted':False},indent=2));print('V30_FORTY_EIGHT_UNIFIED_GENERAL_STATES_SEATED_NO_EMBLEM_POSTS',flush=True)
