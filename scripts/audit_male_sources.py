"""Read-only source identity and skeleton audit. Folder names are not canon."""
from pathlib import Path
import re,json,hashlib
R=Path(__file__).resolve().parents[1];OUT=R/'reports';OUT.mkdir(exist_ok=True)
def smd(p):
 lines=p.read_text(errors='replace').splitlines();a=lines.index('nodes');b=lines.index('end',a);nodes={}
 for row in lines[a+1:b]:
  m=re.match(r'\s*(\d+)\s+"([^"]+)"\s+(-?\d+)',row)
  if m:nodes[int(m[1])]=(m[2],int(m[3]))
 a=lines.index('skeleton');b=lines.index('end',a);poses={}
 for row in lines[a+1:b]:
  x=row.split()
  if not x or x[0]=='time':continue
  idx=int(x[0]);poses[nodes[idx][0]]=[round(float(v),5) for v in x[1:7]]
 hierarchy={n:(nodes[parent][0] if parent>=0 else None) for i,(n,parent) in nodes.items()}
 return {'bones':len(nodes),'hierarchy':hierarchy,'bind_pose':poses,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
records=[];baseline=None
for n in range(4,10):
 paths=sorted((R/f'decompiled/male{n:02d}_dec').glob('*.qc'));rec={'requested_id':f'male_{n:02d}','folder':f'decompiled/male{n:02d}_dec','status':'NOT_AUDITED','issues':[]}
 if not paths:rec['issues'].append('QC absent');records.append(rec);continue
 qc=paths[0];text=qc.read_text(errors='replace');name=re.search(r'\$modelname\s+"([^"]+)"',text,re.I);head=re.search(r'\$model\s+"[^"]+"\s+"([^"]+)"',text,re.I);rec.update(qc=str(qc.relative_to(R)),declared_modelname=name[1] if name else None,head_smd=head[1] if head else None)
 if name and f'male_{n:02d}' not in name[1].lower():rec['issues'].append('Declared modelname differs from requested folder identity; do not rename/clone automatically')
 if head and (qc.parent/head[1]).exists():
  sig=smd(qc.parent/head[1]);rec['skeleton']=sig
  if n==4:baseline=sig
  rec['same_bone_hierarchy_as_male_04']=bool(baseline and sig['hierarchy']==baseline['hierarchy']);rec['same_rest_pose_as_male_04_rounded_1e5']=bool(baseline and sig['bind_pose']==baseline['bind_pose'])
  deltas=[]
  for bone,pose in sig['bind_pose'].items():
   if baseline and bone in baseline['bind_pose']:
    ref=baseline['bind_pose'][bone];pos=max(abs(pose[i]-ref[i]) for i in range(3));ang=max(abs((pose[i]-ref[i]+3.141592653589793)%(2*3.141592653589793)-3.141592653589793) for i in range(3,6));deltas.append((pos,ang,bone))
  rec['max_local_translation_component_delta']=max((d[0] for d in deltas),default=0);rec['max_wrapped_local_euler_component_delta_rad']=max((d[1] for d in deltas),default=0);rec['within_bind_tolerance_1e4']=rec['same_bone_hierarchy_as_male_04'] and all(d[0]<=1e-4 and d[1]<=1e-4 for d in deltas)
  rec['bind_differences_above_tolerance']=[{'bone':d[2],'translation_component_delta':d[0],'euler_component_delta_rad':d[1]} for d in deltas if d[0]>1e-4 or d[1]>1e-4]
  if not rec['within_bind_tolerance_1e4']:rec['issues'].append('Meaningful bind difference; explicit retarget/animation review required')
  elif not rec['same_rest_pose_as_male_04_rounded_1e5']:rec['floating_point_note']='Exact source signatures differ, but only within numeric tolerance; do not mislabel rounding noise as a broken rig. Runtime tests still required.'
 else:rec['issues'].append('Head reference not available')
 rec['source_vta']=[str(p.relative_to(R)) for p in sorted(qc.parent.glob('*.vta'))];rec['diagnostic_v11_exports']=n==4;rec['new_compiled_release']=False;rec['status']='IDENTITY_BLOCKED' if any('identity' in i for i in rec['issues']) else 'SOURCE_AUDITED_NOT_RUNTIME_TESTED';records.append(rec)
(OUT/'male_sources.json').write_text(json.dumps(records,ensure_ascii=False,indent=2));print('\n'.join(f"{r['requested_id']}: {r['status']} {r.get('declared_modelname')} {r['issues']}" for r in records))
