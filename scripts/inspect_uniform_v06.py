import bpy,json
from mathutils import Vector
from pathlib import Path
r={}
for n in ['04_tunic','04_epaulette_0','04_cap_black_male04','04_pants_slacks','V05_cap_neutral_service_device','V05_woven_identifier','V05_parade_waist_belt','V05_belt_rectangular_clasp']:
 o=bpy.data.objects.get(n)
 if not o:continue
 pts=[o.matrix_world@v.co for v in o.data.vertices]
 r[n]={'v':len(pts),'bounds':[(min(v[k] for v in pts),max(v[k] for v in pts)) for k in range(3)],'mats':[m.name for m in o.data.materials], 'modifiers':[(m.name,m.type) for m in o.modifiers]}
 if n=='04_epaulette_0':
  adj={v.index:set() for v in o.data.vertices}
  for e in o.data.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
  seen=set();cs=[]
  for v in o.data.vertices:
   if v.index in seen:continue
   st=[v.index];seen.add(v.index);ids=[]
   while st:
    i=st.pop();ids.append(i)
    for j in adj[i]-seen:st.append(j);seen.add(j)
   ps=[pts[i] for i in ids];cs.append({'n':len(ids),'bounds':[(min(p[k] for p in ps),max(p[k] for p in ps)) for k in range(3)]})
  r[n]['components']=cs
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');r['bones']={n:tuple(rig.data.bones[n].head_local) for n in ['ValveBiped.Bip01_L_UpperArm','ValveBiped.Bip01_L_Clavicle','ValveBiped.Bip01_Spine2','ValveBiped.Bip01_Spine4','ValveBiped.Bip01_Head1']}
print('V06_INSPECT',json.dumps(r,indent=2))
