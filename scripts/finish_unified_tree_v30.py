from pathlib import Path
import sys,re,json,os,csv
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd
S=R/'compile/v29_rc1';O=R/'compile/v30_rc1';Q=R/'reports/v30';index=json.loads((O/'index.json').read_text());rows=index['variants'];assert len(rows)==12

def ns(t):return t.replace('groennerland/v29_rc1/','groennerland/v30_rc1/')
def link(a,b):
 b.parent.mkdir(parents=True,exist_ok=True)
 if not b.exists():os.link(a,b)
# Collapse exact duplicate skin shaders (native heads/bare hands) instead of
# consuming a second Source material slot for an identical definition.
skinreports=[]
for row in rows:
 D=O/row['folder'];p=D/'model.qc';text=p.read_text();M=O/'addon/materials'/row['cdmaterials'];m=re.search(r'(\$texturegroup\s+"skinfamilies"\s*\{)([\s\S]*?)(\n\})',text);assert m
 families=[re.findall(r'"([^"]+)"',x) for x in re.findall(r'\{([^}]+)\}',m[2])];assert len(families)==2 and len(families[0])==len(families[1]);changed=0
 for i,(a,b) in enumerate(zip(*families)):
  if a!=b and (M/(a+'.vmt')).read_bytes()==(M/(b+'.vmt')).read_bytes():families[1][i]=a;changed+=1
 block='\n'+''.join(' { '+' '.join('"'+x+'"' for x in f)+' }\n' for f in families);text=text[:m.start(2)]+block+text[m.end(2):];p.write_text(text);unique=len(set(families[0]+families[1]));assert unique<=32,(row['variant'],unique)
 skinreports.append({'variant':row['variant'],'slots':len(families[0]),'distinct_skin_materials':unique,'duplicate_material_references_removed':changed,'two_valid_skin_rows':True})
 row['known_issues']=['General13–16 actual emblems lowered and intermediate emblem posts removed; whole board animation support still FAIL, not accepted.','uniform0+skin0=office, uniform1+skin1=parade; cap0off/1office/2parade, belt0off/1on.','Inherited footwear/knees/insignia9–12/garment/field/NPC/physics/eyes/runtime defects remain.']
# Fields keep their explicit role/bind; office/parade consolidation does not
# authorize blindly combining a different field bind with the service model.
old=json.loads((S/'index.json').read_text())
for row0 in old['variants']:
 if not (row0['variant'].startswith('humans_') and row0['variant'].endswith('_field')):continue
 row=dict(row0);D=O/row['folder'];D.mkdir(parents=True,exist_ok=True);src=S/row['folder'];qc=ns((src/'model.qc').read_text());(D/'model.qc').write_text(qc)
 for name in row['local_files']:
  if name!='model.qc':link(src/name,D/name)
 roots=[S/'addon/materials'/x for x in re.findall(r'\$cdmaterials\s+"([^"]+)"',(src/'model.qc').read_text())];materials={m for p in D.glob('*.smd') if p.name not in ['physics.smd','idle.smd','ragdoll.smd'] for m,vs in read_smd(p)['triangles']}
 for mat in materials:
  vmt=next((m/(mat+'.vmt') for m in roots if (m/(mat+'.vmt')).exists()),None);assert vmt,(row['variant'],mat);out=O/'addon/materials'/ns(str(vmt.relative_to(S/'addon/materials')));out.parent.mkdir(parents=True,exist_ok=True);out.write_text(ns(vmt.read_text()))
  for key,dep in re.findall(r'"(\$[^"\n]+)"\s+"([^"\n]+)"',vmt.read_text()):
   if key.lower() not in ['$basetexture','$bumpmap','$iris','$detail','$phongexponenttexture','$lightwarptexture','$ambientoccltexture','$envmap','$corneatexture','$envmapmask'] or dep.lower().startswith('engine/') or dep.lower()=='env_cubemap':continue
   link(S/'addon/materials'/(dep+'.vtf'),O/'addon/materials'/(ns(dep)+'.vtf'))
 row['modelname']=ns(row['modelname']);row['cdmaterials']=ns(row['cdmaterials']);row['cdmaterials_search_paths']=[ns(x) for x in row.get('cdmaterials_search_paths',[row['cdmaterials']])];row['expected_bodygroups']={'hands':2,'lowerbody':9};rows.append(row)
cy=json.loads((Q/'cyborg_merge.json').read_text())['record'];rows.append(cy);assert len(rows)==16 and sum(r['recommended_test'] for r in rows)==12
index.update(stage='UNIFIED_SOURCE_COMPILATION_TEST_NOT_FINAL_RELEASE',variants=rows,compiled_here=False,game_accepted=False);(O/'index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2))
with (O/'paths.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['variant','qc','modelname','cdmaterials','recommended_test'])
 for r in rows:w.writerow([r[k] for k in ['variant','qc','modelname','cdmaterials','recommended_test']])
(Q/'skin_material_tests.json').write_text(json.dumps(skinreports,indent=2));(Q/'unified_matrix.json').write_text(json.dumps({'previous_separate_qcs':31,'new_qcs':16,'service_qcs':12,'human_field_qcs':3,'cyborg_qcs':1,'service_looks':24,'cyborg_configurations':4,'physics_sets_merged_only_when_hashes_equal':True,'material_slot_limits_pass':True,'compiled':False,'runtime_accepted':False},indent=2));print('V30_SIXTEEN_UNIFIED_INPUT_SETS_READY',flush=True)
