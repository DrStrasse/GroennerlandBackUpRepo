"""Negative/positive VRD lookup regression + full-archive scope guard.
A tiny compiled C++ string-matching test is NOT a StudioMDL invocation.
"""
from pathlib import Path
import sys,json,zipfile,re,subprocess,io,hashlib
sys.path.insert(0,str(Path(__file__).parent));from v35_vrd import vrd_source_errors,vrd_xsi_matches
R=Path('/home/user');oldpath=Path('/tmp/groennerland-v35-delivery/sources_v35.zip');newpath=Path('/tmp/groennerland-v35-fix1/sources_v35.zip')
CPP=r'''#include <cstring>
#include <strings.h>
#include <string>
#include <iostream>
bool match(const char* ref,const char* bone){
 size_t n=std::strlen(ref),b=std::strlen(bone);
 if(b==n && std::strchr(bone,'.')==nullptr && strcasecmp(ref,bone)==0)return true;
 return b>n && bone[b-n-1]=='.' && strcasecmp(ref,bone+b-n)==0;
}
int main(){std::string r,b;while(std::cin>>r>>b)std::cout<<match(r.c_str(),b.c_str())<<'\n';}
'''
cpp=Path('/tmp/v35_vrd_lookup_regression.cpp');binary=Path('/tmp/v35_vrd_lookup_regression');cpp.write_text(CPP);subprocess.run(['g++','-std=c++11','-O2',str(cpp),'-o',str(binary)],check=True)
class ZipPath:
 def __init__(self,z,key=''):self.z=z;self.key=key.strip('/')
 def __truediv__(self,key):return ZipPath(self.z,self.key+'/'+str(key))
 def is_file(self):return 'v35/'+self.key in self.z.namelist()
 def open(self):return io.TextIOWrapper(self.z.open('v35/'+self.key),encoding='utf8')
 def read_text(self):return self.z.read('v35/'+self.key).decode()
with zipfile.ZipFile(oldpath) as old,zipfile.ZipFile(newpath) as new:
 assert old.namelist()==new.namelist(),'Member names or order changed'
 oldman={r['path']:r for r in json.loads(old.read('v35/manifest.json'))['files']};newman={r['path']:r for r in json.loads(new.read('v35/manifest.json'))['files']}
 assert oldman.keys()==newman.keys();changed=[n for n in oldman if oldman[n]!=newman[n]]
 assert set(changed)=={'modelsrc/h/m04/army/fld/knee.vrd','validate_inputs.py','README.md','KNOWN_ISSUES.md'},changed
 for n in oldman:
  if n.endswith(('.qc','.smd','.vta','.vtf','.vmt')):assert oldman[n]==newman[n],n
 row=next(r for r in json.loads(new.read('v35/index.json'))['variants'] if r['variant']=='humans_male_04_army_field');qc=new.read('v35/'+row['qc']).decode();negative,oldtables=vrd_source_errors(ZipPath(old),row,qc);positive,newtables=vrd_source_errors(ZipPath(new),row,qc)
 assert len(negative)==12 and all('expected one bone, found 0' in x for x in negative),negative
 assert not positive,positive
 assert len(newtables)==len(oldtables)==4
 for a,b in zip(oldtables,newtables):
  assert a['references'][0]==b['references'][0]
  assert a['triggers']==b['triggers']==14
  assert [x.removeprefix('ValveBiped.') for x in a['references']]==b['references']
  assert all(b['resolved_bones'])
 refs=[ref for t in oldtables+newtables for ref in t['references']]
 bones=set()
 for name in row['local_files']:
  if not name.endswith('.smd'):continue
  with ZipPath(new,row['folder']+'/'+name).open() as f:
   for l in f:
    if l.strip()=='skeleton':break
    m=re.fullmatch(r'\s*\d+\s+"([^"]+)"\s+-?\d+\s*',l)
    if m:bones.add(m[1])
 pairs=[(ref,bone) for ref in refs for bone in sorted(bones)];data=''.join(a+' '+b+'\n' for a,b in pairs);res=subprocess.run([str(binary)],input=data,text=True,capture_output=True,check=True)
 result=list(map(int,res.stdout.split()));assert len(result)==len(pairs)
 assert result==[int(vrd_xsi_matches(a,b)) for a,b in pairs]
 totals=[]
 for table in oldtables+newtables:
  totals.append([sum(vrd_xsi_matches(ref,bone) for bone in bones) for ref in table['references']])
 assert totals[:4]==[[1,0,0,0]]*4 and totals[4:]==[[1,1,1,1]]*4,totals
 report={'version':'v35','revision':'vrd_fix1','scope':'VRD source and standalone lookup-function regression ONLY; no StudioMDL or game execution','baseline_negative_regression':'PASS: rejected original VRD with 12 unresolved namespaced parent/driver references','revised_positive_regression':'PASS: all 16 references across four helpers resolve uniquely; parents/triggers checked','cpp_string_lookup_comparisons':len(pairs),'cpp_matches_python':True,'changed_members_including_manifest':changed+['manifest.json'],'all_16_qc_byte_identical':True,'all_smd_vta_vtf_vmt_byte_identical':True,'helper_and_driver_roles_not_swapped':True,'trigger_and_basepos_bytes_unchanged':True,'compiler_executed':False,'native_compile_success_claimed':False,'tables':newtables,'source_references':['https://raw.githubusercontent.com/nillerusr/source-engine/master/utils/studiomdl/simplify.cpp','https://raw.githubusercontent.com/GenaSG/BB/master/src/utils/studiomdl/studiomdl.cpp','https://developer.valvesoftware.com/wiki/$proceduralbones']}
 # Confirm all non-helper lines, including every trigger/basepos, are exact.
 key='v35/modelsrc/h/m04/army/fld/knee.vrd';a=old.read(key).splitlines(keepends=True);b=new.read(key).splitlines(keepends=True);assert len(a)==len(b)
 assert all(x==y for x,y in zip(a,b) if not x.startswith(b'<helper>'))
 (R/'compile/v35/VRD_REGRESSION.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
