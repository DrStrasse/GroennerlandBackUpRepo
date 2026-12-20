"""Read-only inventory for the approved FIX05 specification."""
from pathlib import Path
import json,re,hashlib,collections
P=Path(__file__).resolve().parent;B=Path('/var/tmp/gr_female_fix05/baseline_FIX04');mods=json.loads((B/'MODELS.json').read_text());assert len(mods)==66
rows=[];grades=collections.Counter();hair={};materials={}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def smdmats(p):
 text=p.read_text();lines=text.splitlines()
 if 'triangles' not in lines:return []
 a=lines.index('triangles')+1;b=lines.index('end',a);return sorted(set(lines[a:b:4]))
for m in mods:
 q=B/m['qc'];text=q.read_text();groups={g['name']:g for g in m['bodygroups']};collar=groups['Collar'];party=m['department']=='party';assert [s['file'] for s in collar['states']]==([None] if party else ['native_f_collar_badges.smd',None])
 ep=groups['Epaulettes'];distinct=sorted({s['file'] for s in ep['states'] if s['file'] and s['file'].startswith('project_f_rank_')});grades[len(distinct)]+=not party
 inputs=set(re.findall(r'"([^"\n]+\.(?:smd|vta|qci))"',text,re.I))
 for f in inputs:assert (q.parent/f.replace('\\','/')).is_file(),(q,f)
 lower=groups['Pants'];skirts=[]
 for s in lower['states'][:2]:
  f=q.parent/s['file'];skirts.append({'index':s['index'],'file':s['file'],'sha256':sha(f),'materials':smdmats(f)})
 if m['department']=='fg':
  hair[m['model']]={'group_order':[g['name'] for g in m['bodygroups']],'hair_states':groups.get('Hair',{}).get('states',[]),'headwear_states':groups['headwear']['states'],'head_sha256':sha(q.parent/'../common/head.smd'),'skirts':skirts}
 rows.append({'model':m['model'],'department':m['department'],'qc':m['qc'],'group_order':[g['name'] for g in m['bodygroups']],'group_sizes':{g['name']:len(g['states']) for g in m['bodygroups']},'collar_file_exists':(q.parent/'native_f_collar_badges.smd').exists(),'epaulettes_distinct_project_files':distinct,'Ribbons':groups['Ribbons'],'default_recommended':m['default_recommended'],'upper_long_sha256':sha(q.parent/'upper_long.smd'),'band_sha256':sha(q.parent/('band2.smd' if party else 'armband.smd')) if m['department']!='army' else None,'skirts':skirts})
report={'status':'READ_ONLY_BASELINE_AUDIT','models':len(rows),'departments':dict(collections.Counter(m['department'] for m in mods)),'nonparty_distinct_rank_distribution':{str(k):v for k,v in grades.items() if v},'models_inventory':rows,'heads_and_hair':hair,'source_FIX04_unchanged':True,'specification_commit':'52f6995f060fe23907c302bf9a1b67b4ceeaef0e','no_native_test':True};(P/'FIX04_AUDIT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('READ_ONLY_AUDIT_PASS',len(rows),'models','ranks',report['nonparty_distinct_rank_distribution'],flush=True)
