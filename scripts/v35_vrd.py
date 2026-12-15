"""VRD Source/XSI-name lookup lint. NOT a native StudioMDL compile.
Reference: public Source-family utils/studiomdl/simplify.cpp IsGlobalBoneXSI:
full equal names match only when the skeleton name has no dot; namespaced
bones match a suffix following a dot. Keep real SMD bone names untouched.
Functions below are also embedded in the delivered dependency validator.
"""
import re,math

def vrd_xsi_matches(reference,bone):
 return (len(reference)==len(bone) and '.' not in bone and reference.casefold()==bone.casefold()) or (len(bone)>len(reference) and bone[-len(reference)-1]=='.' and bone[-len(reference):].casefold()==reference.casefold())

def fix_vrd_references(data):
 """Only strip ValveBiped. from the three reference fields of helper records."""
 return re.sub(rb'(?m)^<helper>[^\r\n]*',lambda m:change_text(m),data)

def change_text(m):
 fields=m[0].decode('ascii').split();assert len(fields)==5 and fields[1].startswith('GroenKnee_')
 return ' '.join(fields[:2]+[v.removeprefix('ValveBiped.') for v in fields[2:]]).encode('ascii')

def vrd_source_errors(root,row,qctext):
 errors=[];checks=[]
 references=re.findall(r'\$proceduralbones\s+"([^"\n]+)"',qctext)
 if not references:return errors,checks
 D=root/row['folder'];nodes={}
 for name in row['local_files']:
  if not name.endswith('.smd') or not (D/name).is_file():continue
  current={};reading=False
  with (D/name).open() as f:
   for raw in f:
    line=raw.strip()
    if line=='nodes':reading=True;continue
    if reading and line=='end':break
    if reading:
     m=re.fullmatch(r'(\d+)\s+"([^"\n]+)"\s+(-?\d+)',line)
     if m:current[int(m[1])]=(m[2],int(m[3]))
  for _,(bone,parent) in current.items():
   parentname=current[parent][0] if parent!=-1 and parent in current else None
   if bone in nodes and nodes[bone]!=parentname:errors.append('VRD inconsistent source parent '+bone)
   nodes[bone]=parentname
 def resolve(ref):
  matches=[bone for bone in nodes if vrd_xsi_matches(ref,bone)]
  if len(matches)!=1:errors.append('VRD XSI reference '+ref+': expected one bone, found '+str(len(matches)));return None
  return matches[0]
 for filename in references:
  if not filename.endswith('.vrd'):errors.append('VRD extension required '+filename);continue
  if not (D/filename).is_file():errors.append('Missing VRD '+filename);continue
  tables=[];active=None
  for raw in (D/filename).read_text().splitlines():
   line=raw.split('//',1)[0].strip()
   if not line:continue
   w=line.split()
   if w[0]=='<helper>':
    if len(w)!=5:errors.append('Malformed VRD helper '+filename);active=None;continue
    active={'refs':w[1:],'triggers':0,'basepos':False};tables.append(active)
   elif w[0] in ['<basepos>','<trigger>']:
    if active is None:errors.append('VRD option outside helper '+filename);continue
    try:vals=[float(x) for x in w[1:]]
    except ValueError:errors.append('VRD nonnumeric data '+filename);continue
    needed=3 if w[0]=='<basepos>' else 10
    if len(vals)!=needed or not all(math.isfinite(x) for x in vals):errors.append('Invalid VRD numeric fields '+filename);continue
    if w[0]=='<trigger>':
     active['triggers']+=1
     if not 0<vals[0]<=180:errors.append('Invalid VRD trigger influence '+filename)
    else:active['basepos']=True
   else:errors.append('Unsupported VRD record '+w[0])
  if not tables:errors.append('Empty VRD '+filename)
  seen=set();dependencies={}
  for t in tables:
   helper,hparent,dparent,driver=t['refs'];resolved=list(map(resolve,t['refs']));h,hp,dp,d=resolved
   if h in seen:errors.append('Duplicate VRD helper '+helper)
   seen.add(h)
   if all(resolved):
    if nodes[h]!=hp:errors.append('VRD helper parent mismatch '+helper)
    if nodes[d]!=dp:errors.append('VRD driver parent mismatch '+driver)
    if h==d:errors.append('VRD helper drives itself '+helper)
    dependencies[h]=d
   if not 1<=t['triggers']<=32:errors.append('VRD needs 1..32 triggers '+helper)
   checks.append({'file':filename,'references':t['refs'],'resolved_bones':resolved,'triggers':t['triggers']})
  for h in dependencies:
   visited=set();n=h
   while n in dependencies:
    if n in visited:errors.append('VRD dependency cycle '+h);break
    visited.add(n);n=dependencies[n]
 return errors,checks
