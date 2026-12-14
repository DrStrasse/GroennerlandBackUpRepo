from pathlib import Path
import json,shutil,re,struct
from PIL import Image
from smdkit_v16 import *
R=Path(__file__).resolve().parents[1];C=R/'compile/v16';Q=R/'reports/v16';native=next((R/'forces_source/cwtc').rglob('CWTC_SuperSoldierv2.qc'));sourceqc=native.read_text();results=[]
def encode(p,dst):
 im=Image.open(p).convert('RGBA');w,h=im.size;levels=[im]
 while levels[-1].size!=(1,1):a,b=levels[-1].size;levels.append(levels[-1].resize((max(1,a//2),max(1,b//2)),Image.Resampling.LANCZOS))
 header=bytearray(80);struct.pack_into('<4sIIIHHIHH',header,0,b'VTF\0',7,2,80,w,h,0,1,0);struct.pack_into('<3f',header,32,.2,.2,.2);struct.pack_into('<fIBI',header,48,1.,0,len(levels),0xffffffff);struct.pack_into('<BBH',header,61,0,0,1);dst.write_bytes(header+b''.join(i.tobytes() for i in reversed(levels)))
for v in ['woodland','urban','winter','parade']:
 old=R/'design/v16/export_work/modelsrc/cyborgs/core'/v;er=json.loads((old/'export_report.json').read_text());assert er['export_scene_coordinate_checks'] and all(a['pass'] for a in er['export_scene_coordinate_checks']);D=C/'modelsrc/cyborgs/core'/v;D.mkdir(parents=True,exist_ok=True)
 for p in (old/'mesh').glob('*.smd'):shutil.copy2(p,D/p.name)
 shutil.copy2(old/'anim/idle.smd',D/'idle.smd');body=read_smd(D/'body.smd');phy,_,_=convert_mesh(read_smd(native.parent/'CWTC_SuperSoldierv2_physics.smd'),body);write_smd(D/'physics.smd',phy);write_smd(D/'ragdoll.smd',reindex_animation(read_smd(native.parent/'CWTC_SuperSoldierv2_anims/ragdoll.smd'),body));qc=(old/'uniform_diagnostic.qc').read_text().replace('"mesh/','"').replace('"anim/','"');qc=re.sub(r'^//[^\n]*','// V16 local inputs; native NPCMedium collision and ragdoll, no invented facial VTA or locomotion.',qc,count=1);qc+='\n$sequence "ragdoll" "ragdoll.smd" activity ACT_DIERAGDOLL 1 fps 30\n';pc=block(sourceqc,sourceqc.index('$collisionjoints'));pc=re.sub(r'\$collisionjoints\s+"[^"]+"','$collisionjoints "physics.smd"',pc);qc+='\n'+pc+'\n';(D/'model.qc').write_text(qc)
 runtime=er['layout']['runtime'];MT=C/'addon/materials'/runtime;MT.mkdir(parents=True,exist_ok=True);ST=R/'design/v16/export_work/materialsrc/cyborgs/core'/v
 for p in ST.glob('*.vmt'):shutil.copy2(p,MT/p.name)
 for p in ST.glob('*.png'):encode(p,MT/(p.stem+'.vtf'))
 TS=C/'texture_sources/cyborgs/core'/v;TS.mkdir(parents=True,exist_ok=True)
 for p in ST.glob('*.png'):shutil.copy2(p,TS/p.name)
 results.append({'variant':'cyborg_'+v,'folder':str(D.relative_to(C)),'vta':'NOT_APPLICABLE: rigid cyborg head; native source QC contains no flexfile/VTA. No fake empty VTA created.','physics_source':str((native.parent/'CWTC_SuperSoldierv2_physics.smd').relative_to(R)),'animations':'Local native ragdoll plus reference only; full NPC locomotion not yet retargeted/implemented.','gear_groups':[p['category'] for p in er['field_parts']],'scene_smd_checks':er['export_scene_coordinate_checks'],'compiled':False,'runtime_validated':False});print('V16_CYBORG_ASSEMBLED',v,flush=True)
(Q/'cyborg_assembly.json').write_text(json.dumps(results,indent=2));print('V16_CLEAN_CYBORGS_COMPLETE',len(results),flush=True)
