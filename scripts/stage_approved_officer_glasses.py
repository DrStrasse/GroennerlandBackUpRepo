"""Stage approved optional glasses states in isolated working overlay only.
Not a distributable patch; next full archive must incorporate after preview gates.
Old QC directive/bodypart indices and accepted source stay byte-identical.
"""
from pathlib import Path
import json,sys,re,hashlib,struct
from PIL import Image
import numpy as np
from scipy.spatial.transform import Rotation
sys.path.insert(0,str(Path(__file__).parent));from smd_io_v26 import read_smd,write_smd,weights
from qc_order_v35 import units,bodypart_order
B=Path('/var/tmp/gr36/final/v35');O=Path('/var/tmp/gr38/glasses_fit');W=Path('/var/tmp/gr38/approved_glasses_overlay');W.mkdir(parents=True,exist_ok=True)
def head_global(data,idx):
 v=data['frames'][0][idx];m=np.eye(4);m[:3,:3]=Rotation.from_euler('xyz',v[3:]).as_matrix();m[:3,3]=v[:3];parent=data['nodes'][idx][1];return head_global(data,parent)@m if parent>=0 else m
styles=[('01_oval','gl_oval',(48,51,56)),('02_round','gl_round',(28,24,19)),('03_dark','gl_dark',(3,4,5))];changes=[]
def vtf(dest,rgb):
 im=Image.new('RGBA',(8,8),(*rgb,255));hdr=bytearray(80);hdr[:4]=b'VTF\0';struct.pack_into('<III',hdr,4,7,2,80);struct.pack_into('<HHIHH',hdr,16,8,8,0x2300,1,0);struct.pack_into('<f',hdr,48,1);struct.pack_into('<I',hdr,52,0);hdr[56]=1;struct.pack_into('<I',hdr,57,0xffffffff);struct.pack_into('<H',hdr,63,1);dest.write_bytes(hdr+im.tobytes())
M=W/'addon/materials/models/gr/v35/accessories';M.mkdir(parents=True,exist_ok=True)
for key,name,rgb in styles:
 vtf(M/(name+'.vtf'),rgb);(M/(name+'.vmt')).write_text('"VertexLitGeneric"\n{\n    "$basetexture" "models/gr/v35/accessories/'+name+'"\n    "$model" "1"\n    "$phong" "1"\n    "$phongboost" "0.35"\n    "$phongexponent" "30"\n}\n')
vtf(M/'gl_lens.vtf',(242,250,255));(M/'gl_lens.vmt').write_text('"VertexLitGeneric"\n{\n    "$basetexture" "models/gr/v35/accessories/gl_lens"\n    "$model" "1"\n    "$translucent" "1"\n    "$alpha" "0.12"\n    "$nocull" "1"\n}\n')
for qc in sorted((B/'modelsrc/h').rglob('model.qc')):
 rel=qc.relative_to(B);who=rel.parts[2];old=qc.read_text();head=read_smd(qc.parent/'head.smd');target=W/rel.parent;target.mkdir(parents=True,exist_ok=True);assert len(bodypart_order(units(old)))<32
 for key,name,rgb in styles:
  data=read_smd(O/(who+'_'+key+'.smd'));assert data['nodes']==head['nodes'];ids={i for i,(n,p) in data['nodes'].items() if n=='ValveBiped.Bip01_Head1'};assert len(ids)==1
  idx=next(iter(ids));delta=head_global(head,idx)@np.linalg.inv(head_global(data,idx));assert np.max(np.abs(delta-np.eye(4)))<.01
  if data['frames'][0]!=head['frames'][0]:
   for m,vs in data['triangles']:
    for v in vs:
     pos=delta[:3,:3]@np.array(list(map(float,v[1:4])))+delta[:3,3];normal=delta[:3,:3]@np.array(list(map(float,v[4:7])));v[1:7]=[f'{x:.9f}' for x in [*pos,*normal]]
   data['frames']={0:head['frames'][0]}
  assert data['frames'][0]==head['frames'][0]
  assert all({i for i,w in weights(v) if w>0}==ids for m,vs in data['triangles'] for v in vs)
  data['triangles']=[('gl_lens' if m=='glass_lens' else name,vs) for m,vs in data['triangles']];write_smd(target/(name+'.smd'),data)
 block='$bodygroup "glasses"\n{\n\nblank\nstudio "gl_oval.smd"\nstudio "gl_round.smd"\nstudio "gl_dark.smd"\n\n}\n\n'
 assert old.count('$texturegroup')==1 and '$bodygroup "glasses"' not in old;new=old.replace('$texturegroup',block+'$texturegroup');loc=new.index('$cdmaterials');end=new.index('\n',loc);new=new[:end+1]+'$cdmaterials "models/gr/v35/accessories/"\n'+new[end+1:]
 oldunits=units(old);newunits=units(new);filtered=[(c,t) for c,t in newunits if not (c=='cdmaterials' and 'models/gr/v35/accessories/' in t) and not (c=='bodygroup' and '"glasses"' in t.splitlines()[0])];assert oldunits==filtered;assert bodypart_order(newunits)[:-1]==bodypart_order(oldunits);assert bodypart_order(newunits)[-1]==('bodygroup','glasses');(target/'model.qc').write_text(new)
 changes.append({'QC':str(rel),'old_QC_sha256':hashlib.sha256(qc.read_bytes()).hexdigest(),'new_QC_sha256':hashlib.sha256(new.encode()).hexdigest(),'old_directives_byte_exact':True,'old_bodypart_indices_preserved':True,'skeleton_bind_exact':True,'new_last_group':'glasses','states':['off','oval','round','dark']})
assert len(changes)==15
report={'staged_human_source_sets':15,'new_SMD':45,'styles_approved':True,'fit_correction_pending_visual_review':True,'accepted_archive_modified':False,'not_distributable_patch':True,'states':{'0':'off','1':'oval','2':'round','3':'dark'},'rank_note':'Optional bodygroup; Source bodygroups do not automatically enforce officer ranks','materials_note':'Source lens alpha is a provisional material; native/game appearance untested','compiler_executed':False,'game_executed':False,'sets':changes};(O/'STAGED_GLASS_INTEGRATION.json').write_text(json.dumps(report,indent=2)+'\n');print('ISOLATED_STAGE_OK',len(changes),'sets; accepted archive untouched')
