"""Targeted top-level QC reordering requested by user, not a general formatter.
Existing directive units stay byte-identical. Bodypart and bodygroup index order
and all per-block options remain unchanged. Unknown directives fail closed.
"""
import re,collections
ORDER=['settings','geometry','bodygroups','skins','rig','animation','physics']
LABELS={'settings':'Model settings','geometry':'Base geometry and face setup','bodygroups':'Bodygroups - preserve state order','skins':'Skin families','rig':'Attachments and procedural bones','animation':'Animations and includes','physics':'Physics'}
CATEGORIES={
 **{x:'settings' for x in ['modelname','cdmaterials','surfaceprop','contents','illumposition','eyeposition']},
 **{x:'geometry' for x in ['model','body']},'bodygroup':'bodygroups','texturegroup':'skins',
 **{x:'rig' for x in ['attachment','proceduralbones','definebone','bonemerge','hierarchy','realignbones','alwayscollapse','root','renamebone']},
 **{x:'animation' for x in ['sequence','animation','includemodel','declaresequence','poseparameter','ikchain','ikautoplaylock']},
 'collisionjoints':'physics','collisionmodel':'physics'}
def clean(line):return re.sub(r'//[^\n]*','',re.sub(r'"[^"\n]*"','""',line))
def units(text):
 lines=text.splitlines(keepends=True);out=[];i=0
 while i<len(lines):
  stripped=clean(lines[i]).strip()
  if not stripped:i+=1;continue
  m=re.match(r'^\s*\$([A-Za-z_]+)\b',lines[i]);assert m,('Unexpected top-level QC text',i+1,lines[i]);cmd=m[1];start=i;depth=clean(lines[i]).count('{')-clean(lines[i]).count('}');assert depth>=0;i+=1
  if depth==0 and '{' not in clean(lines[start]):
   j=i
   while j<len(lines) and not clean(lines[j]).strip():j+=1
   if j<len(lines) and clean(lines[j]).strip().startswith('{'):
    i=j+1;depth=clean(lines[j]).count('{')-clean(lines[j]).count('}')
  while depth:
   assert i<len(lines),'Unclosed QC block';c=clean(lines[i]);depth+=c.count('{')-c.count('}');assert depth>=0;i+=1
  out.append((cmd,''.join(lines[start:i]).rstrip()+'\n'))
 return out

def bodypart_order(parts):
 return [(c,re.search(r'\$'+c+r'\s+"([^"]+)"',t)[1]) for c,t in parts if c in ['model','body','bodygroup']]
def reorder(text):
 old=units(text);assert all(c in CATEGORIES for c,t in old),set(c for c,t in old)-set(CATEGORIES)
 result='// V35: short names; ordered QC sections. Native compiler validation required.\n\n'
 for group in ORDER:
  chosen=[(c,t) for c,t in old if CATEGORIES[c]==group]
  if group=='settings':
   setting_order=['modelname','cdmaterials','surfaceprop','contents','illumposition','eyeposition'];chosen.sort(key=lambda x:setting_order.index(x[0]))
  selected=[t for c,t in chosen]
  if selected:result+='// '+LABELS[group]+'\n\n'+'\n'.join(selected)+'\n'
 new=units(result);assert collections.Counter(old)==collections.Counter(new),'Directive bytes changed during ordering';assert bodypart_order(old)==bodypart_order(new),'Model/bodygroup index order changed'
 ranks=[ORDER.index(CATEGORIES[c]) for c,t in new];assert ranks==sorted(ranks)
 return result
