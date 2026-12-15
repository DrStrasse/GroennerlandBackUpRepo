"""Deterministic semantic short names. No geometry/texture conversion."""
import re
from pathlib import PurePosixPath
OLD='models/groennerland/v34/';NEW='models/gr/v35/'
MODE={'service':'svc','field':'fld','office':'of','parade':'par','urban':'urb','woodland':'wood','winter':'win'}
def shortdir(value):
 parts=value.strip('/').split('/');out=[]
 for part in parts:
  if part=='humans':part='h'
  elif re.fullmatch(r'male_\d+',part):part='m'+part.split('_')[1]
  elif part=='cyborgs':part='cyb'
  elif part=='core':continue
  part=MODE.get(part,part);out.append(part)
 return '/'.join(out)
def folder(old):
 assert old.startswith('modelsrc/');s=shortdir(old[len('modelsrc/'):]);return 'modelsrc/'+('cyb' if s=='cyb/unified' else s)
def assetdir(old):
 assert old.startswith(OLD);return NEW+shortdir(old[len(OLD):]).rstrip('/')+'/'
def modelname(old):
 assert old.startswith('groennerland/v34/') and old.endswith('.mdl');s=shortdir(old[len('groennerland/v34/'):-4]);s='cyb' if s=='cyb/unified' else s;return 'gr/v35/'+s+'.mdl'

def stem(value):
 # The identity/outfit already appears in the containing directory.
 value=re.sub(r'^humans_male_\d+_[a-z]+_(?:office|parade|field)_','',value)
 m=re.match(r'^cyborgs_core_(parade|urban|woodland|winter)_(?:hf1_)?(.*)',value)
 if m:value={'parade':'par','urban':'urb','woodland':'wood','winter':'win'}[m[1]]+'_'+m[2]
 if value.startswith('parade_'):value='pa_'+value[7:]
 direct={'bare_hand_skin':'hand','bare_hand_normal':'hand_n','cap_device_satin':'cap_metal','glove_palette':'glove','lowerbody_palette':'legs','palette':'pal','eye-reflection-cubemap-':'eye_cube','uniform_office':'cloth_of','uniform_parade':'cloth_pa'}
 for prefix in ['','pa_','par_','urb_','wood_','win_']:
  if prefix and not value.startswith(prefix):continue
  tail=value[len(prefix):]
  if tail in direct:return prefix+direct[tail]
  if re.fullmatch(r'(eric|erdim|mike)_facemap(_n)?',tail):return prefix+'face'+('_n' if tail.endswith('_n') else '')
  m=re.fullmatch(r'eyeball_([lr])_(blue-yellow|blue|ambient)',tail)
  if m:return prefix+'eye_'+m[1]+{'blue':'','blue-yellow':'_by','ambient':'_ao'}[m[2]]
  m=re.fullmatch(r'eye-iris-(blue-yellow|blue|lt)',tail)
  if m:return prefix+'iris_'+{'blue-yellow':'by','blue':'b','lt':'lt'}[m[1]]
  m=re.fullmatch(r'general_(\d+)_([lr])(?:_(color|normal))?',tail)
  if m:return prefix+'gen'+m[1]+'_'+m[2]+({'color':'_c','normal':'_n',None:''}[m[3]])
  m=re.fullmatch(r'tex_(\d+)',tail)
  if m:return prefix+'tex'+m[1]
 return value

def sourcefile(old):
 p=PurePosixPath(old);s=p.stem
 m=re.fullmatch(r'lower_(shoes|jackboots|combatboots)_(plain|officer|general)',s)
 if m:s='lo_'+{'shoes':'sh','jackboots':'jb','combatboots':'cb'}[m[1]]+'_'+{'plain':'std','officer':'off','general':'gen'}[m[2]]
 else:
  d={'cap_office':'cap_of','cap_parade':'cap_pa','part_hands_bare':'hand_bare','part_hands_gloves':'hand_glove','part_knee':'knee','part_knee_jackboots':'knee_jb','part_knee_combatboots':'knee_cb','part_belt':'belt','part_gear':'gear','part_helmet':'helmet','part_vest':'vest','uniform_office':'body_of','uniform_parade':'body_pa','physics':'phys','ragdoll':'rag','knee_helpers':'knee','qa_arms_down':'qa_down','qa_arms_overhead':'qa_up','qa_forward_reach':'qa_reach','qa_natural_crouch':'qa_crouch','qa_torso_twist':'qa_twist'}
  if s in d:s=d[s]
  else:
   m=re.match(r'^(parade|urban|woodland|winter)_(.*)',s)
   if m:
    tail=m[2].removeprefix('part_');tail={'helmet':'helm','sensors':'sens','service':'svc','terminal':'term'}.get(tail,tail);s={'parade':'pa','urban':'ur','woodland':'wd','winter':'wi'}[m[1]]+'_'+tail
 return s+p.suffix

def bodygroups(text):
 def expand(m):
  name,body=m[1],m[2];items=re.findall(r'\bstudio\s+"[^"]+"|\bblank\b',body);res=re.sub(r'\bstudio\s+"[^"]+"|\bblank\b','',body);assert not res.strip(),('Unknown bodygroup option',name,res)
  return '$bodygroup "'+name+'"\n{\n\n'+''.join(x+'\n' for x in items)+'\n}'
 return re.sub(r'\$bodygroup\s+"([^"]+)"\s*\{([^}]*)\}',expand,text)


def material_stem(runtime):
 # Unique short VMT names are required even across different cdmaterials dirs.
 # Head and clothing searches may contain different identities simultaneously.
 p=PurePosixPath(runtime);parts=p.parts;role=stem(p.stem)
 if 'humans' in parts:
  i=parts.index('humans');ident,dept,outfit=parts[i+1:i+4]
  if ident.startswith('male_'):tag='m'+ident.split('_')[1]+'_'+dept+'_'+{'service':'s','field':'f','office':'o','parade':'p'}[outfit]+'_'
  else:tag='sh_'+dept+'_'
 elif 'cyborgs' in parts:tag='c_'
 else:raise AssertionError(runtime)
 result=tag+role
 assert len((result+'.vmt').encode())<=31,(runtime,result)
 return result
