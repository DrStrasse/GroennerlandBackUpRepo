"""Door-capable rigid Source export; fixed physics models and explicitly visual-only bodygroups."""
import os,json,math,sys,re
from pathlib import Path
Q=Path(__file__).resolve().parents[1];OUT=Q;os.environ['RAIL_SOURCE_OUT']=str(OUT);os.environ['RAIL_SOURCE_BLEND']=str(OUT/'native_scene/railway_compile_v07_4.blend')
# Reuse proven normal/UV/material extraction and convex construction, not its static-only export loop.
helper=(Q/'tools/static_geometry_helpers.py').read_text();exec(compile(helper[:helper.index('\nfor c in selected:\n if c.name==')],str(OUT/'tools/export_source.py'),'exec'))
from mathutils import Matrix
P=json.loads((OUT/'metadata/DOOR_FOUNDATION_V07_4.json').read_text());old=json.loads((OUT/'metadata/V07_3_BASE_MODEL_CATALOG.json').read_text());oldby={r['source_collection']:r for r in old};new=[];placements=[];original_mats=json.loads((OUT/'metadata/materials.json').read_text());missing_mats=[]
def transform(l,state):
 if state!='open':return Matrix.Identity(4)
 p=Vector(l['pivot_m']);return Matrix.Translation(Vector(l['open_translation_m']))@Matrix.Translation(p)@Matrix.Rotation(math.radians(l['open_rotation_z_deg']),4,'Z')@Matrix.Translation(-p)
def xtris(ts,m):
 if m==Matrix.Identity(4):return ts
 nm=m.to_3x3();result=[]
 for mat,vs in ts:
  vv=[]
  for v in vs:
   p=m@Vector([v[i]/SU for i in range(3)]);n=(nm@Vector(v[3:6])).normalized();vv.append(tuple(round(float(x),6) for x in (*[a*SU for a in p],*n,*v[6:8])))
  result.append((mat,vv))
 return result
def header(leaves,local=False):
 s='version 1\nnodes\n0 "root" -1\n1 "chassis" 0\n'
 for i,l in enumerate(leaves,2):s+=f'{i} "{l["key"]}" 1\n'
 s+='end\nskeleton\ntime 0\n0 0 0 0 0 0 0\n1 0 0 0 0 0 0\n'
 for i,l in enumerate(leaves,2):s+=str(i)+' '+' '.join(f'{v*SU:.6f}' for v in ([0,0,0] if local else l['pivot_m']))+' 0 0 0\n'
 return s+'end\n'
def write(p,entries,h):
 p.parent.mkdir(parents=True,exist_ok=True);count=0
 with p.open('w') as f:
  f.write(h+'triangles\n')
  for bone,ts in entries:
   for mat,vs in ts:
    f.write(mat+'\n');count+=1
    for v in vs:f.write(str(bone)+' '+' '.join(f'{x:.6f}' for x in v)+f' 1 {bone} 1\n')
  f.write('end\n')
 return count
def chunkify(obs,cache):
 parts=[];chunk=[];seen=set()
 for name in sorted(obs):
  keys={(mat,v) for mat,vs in cache[name][0] for v in vs};assert len(keys)<=22000,name
  if len(seen|keys)>22000 and chunk:parts.append(chunk);chunk=[];seen=set()
  chunk.append(name);seen|=keys
 if chunk:parts.append(chunk)
 return parts
def physical(c,row,leaves,state):
 # Existing locomotive hull fit and stairs retained, but omit moving door mesh from body hull generation.
 omit={name for l in leaves for name in l['objects']};tmp=bpy.data.collections.new('gr_m1_collision_v074' if 'locomotive' in row['kind'] else 'v074_shell');names=[];tris=[]
 if row['kind']=='container':
  body_names={'container_base_frame','container_side_wall','container_upper_edge','container_corner_column','container_roof','v074_container_floor'}
  body=[o for o in c.objects if o.type=='MESH' and safe(re.sub(r'\.\d+$','',o.name)) in body_names]
  for o in body:tris.extend(hull(objpoints(o)));names.append(o.name)
 elif row['kind']=='cabinet':
  for o in c.objects:
   if o.type=='MESH' and o.name not in omit and (o.name.startswith('v074_cabinet_') or base_name(o.name) in ['cabinet_plinth','cabinet_roof']):tris.extend(hull(objpoints(o)));names.append(o.name)
 else:
  for o in c.objects:
   if o.type=='MESH' and o.name not in omit:tmp.objects.link(o)
  tris,names=collisions(tmp)
 bpy.data.collections.remove(tmp)
 if state!='removed':
  for l in leaves:
   m=transform(l,state);pts=[m@p for name in l['objects'] for p in objpoints(bpy.data.objects[name])];tris.extend(hull(pts));names.append(l['key']+':'+state)
 assert len(names)<=128,(row['kind'],len(names))
 return tris,names
def base_name(name):return re.sub(r'\.\d+$','',name)
for row in P['assets']:
 c=bpy.data.collections[row['collection']];previous=oldby[c.name];base_name_model=previous['name'];original_attachment_text=(OUT/previous['qc']).read_text();leaves=row['leaves'];all_door={name for l in leaves for name in l['objects']};obs=[o for o in c.all_objects if o.type=='MESH'];cache={};print('CACHE',c.name,len(obs),flush=True)
 for ob in obs:
  levels=[triangles(ob)];disabled=[]
  for mod in ob.modifiers:
   if mod.type in ('BEVEL','WEIGHTED_NORMAL') and mod.show_viewport:mod.show_viewport=False;disabled.append(mod)
  if disabled:bpy.context.view_layer.update()
  for lev in (1,2):
   pts=[ob.matrix_world@Vector(v) for v in ob.bound_box];size=max(max(v[i] for v in pts)-min(v[i] for v in pts) for i in range(3))
   levels.append([] if lev==2 and ob.name not in all_door and (size<.35 or any(k in ob.name for k in ('bolt','fastener','nonslip','keycap','clamp','louvre','rotor_blade','bearing_bar'))) else triangles(ob,0,lev))
  for mod in disabled:mod.show_viewport=True
  if disabled:bpy.context.view_layer.update()
  cache[ob.name]=levels
 body_names=[o.name for o in obs if o.name not in all_door];bodyparts=chunkify(body_names,cache);h=header(leaves);body_stems=[];baked=[]
 for state in ['closed','open','removed','bodygroups']:
  name=base_name_model if state==row['default_state'] else base_name_model+'_doors_'+state
  p=OUT/'modelsrc'/name
  if p.exists():
   import shutil;shutil.rmtree(p)
  p.mkdir(parents=True);stems=[];counts=[];lodmap=[]
  for i,chunk in enumerate(bodyparts):
   stem='body_%02d'%i;stems.append(stem)
   for lev in (0,1,2):
    entries=[(1,cache[n][lev]) for n in chunk];entries=entries if any(ts for b,ts in entries) else [(1,cache[chunk[0]][0])]
    count=write(p/(stem+('' if lev==0 else '_lod'+str(lev))+'.smd'),entries,h)
    if lev==0:counts.append(count)
  door_stems=[]
  if state!='removed':
   for bi,l in enumerate(leaves,2):
    for st in (['closed','open'] if state=='bodygroups' else [state]):
     stem=l['key']+'_'+st;door_stems.append(stem)
     for lev in (0,1,2):
      entries=[(bi,xtris(cache[n][lev],transform(l,st))) for n in l['objects']];count=write(p/(stem+('' if lev==0 else '_lod'+str(lev))+'.smd'),entries,h)
      if lev==0 and state!='bodygroups':counts.append(count)
  coll,cnames=physical(c,row,leaves,'removed' if state=='bodygroups' else state);write(p/'collision.smd',[(0,coll)],h);(p/'idle.smd').write_text(h)
  # Deliberately no $staticprop: named door bones remain available for posing tools.
  qc=['// V07.4 source-only. Fixed VPhysics per MDL; bodygroups NEVER switch physics.','$modelname "groennerland/railway_v07/'+name+'.mdl"','$upaxis Z','$surfaceprop "metal"','$cdmaterials "'+MATPATH+'"','$maxverts 60000 30000']
  for stem in stems:qc.append('$body "'+stem+'" "'+stem+'.smd"')
  if state=='bodygroups':
   for l in leaves:qc.extend(['$bodygroup "'+l['key']+'"','{',' blank',' studio "'+l['key']+'_closed.smd"',' studio "'+l['key']+'_open.smd"','}'])
  else:
   for stem in door_stems:qc.append('$body "'+stem+'" "'+stem+'.smd"')
  # Keep even an unused door bone (removed-state models) for stable authoring/API skeleton.
  qc+=['$bonemerge "chassis"']+['$bonemerge "'+l['key']+'"' for l in leaves]
  qc+=['$sequence "idle" "idle.smd" fps 1']
  for lev,dist in [(1,2400),(2,6000)]:qc+=['$lod '+str(dist),'{']+[' replacemodel "'+stem+'.smd" "'+stem+'_lod'+str(lev)+'.smd"' for stem in stems+door_stems]+['}']
  original_qc=original_attachment_text
  qc.extend(line for line in original_qc.splitlines() if line.startswith('$attachment ') and '_pivot"' not in line)
  for l in leaves:qc.append('$attachment "'+l['key']+'_pivot" "'+l['key']+'" 0 0 0')
  mass=400000 if 'locomotive' in row['kind'] else 55000 if row['kind']=='wagon' else 5000 if row['kind']=='container' else 220
  qc+=['$collisionmodel "collision.smd"','{',' $mass '+str(mass),' $inertia 1',' $damping 0',' $rotdamping 0',' $concave',' $maxconvexpieces 128','}'];(p/(name+'.qc')).write_text('\n'.join(qc)+'\n')
  r=dict(previous);r.update(name=name,qc='modelsrc/'+name+'/'+name+'.qc',model='models/groennerland/railway_v07/'+name+'.mdl',mesh_parts=stems+door_stems,triangles_lod0=sum(counts),collision_convex_islands=len(cnames),collision_parts=cnames,rig='root -> chassis -> named door bones',staticprop=False,door_state=state,door_bodygroup_indices={'0':'removed','1':'closed','2':'open'} if state=='bodygroups' else None,physics_mode='shell_only_visual_doors' if state=='bodygroups' else 'fixed_'+state,native_tested=False);new.append(r);baked.append(name);print('EXPORTED_STATE',name,len(cnames),sum(counts),flush=True)
 # Separate leaves: mesh and physics both at hinge/rail datum, origin suitable for manual placing.
 for l in leaves:
  name=base_name_model+'_'+l['key']+'_separate';p=OUT/'modelsrc'/name;p.mkdir(parents=True,exist_ok=True);h2=header([l],local=True);m=Matrix.Translation(-Vector(l['pivot_m']));stem='door'
  for lev in (0,1,2):write(p/(stem+('' if lev==0 else '_lod'+str(lev))+'.smd'),[(2,xtris(cache[n][lev],m)) for n in l['objects']],h2)
  pts=[m@v for obj in l['objects'] for v in objpoints(bpy.data.objects[obj])];write(p/'collision.smd',[(0,hull(pts))],h2);(p/'idle.smd').write_text(h2)
  qc=['$modelname "groennerland/railway_v07/'+name+'.mdl"','$upaxis Z','$surfaceprop "metal"','$cdmaterials "'+MATPATH+'"','$body "door" "door.smd"','$bonemerge "'+l['key']+'"','$sequence "idle" "idle.smd" fps 1']
  for lev,dist in [(1,2400),(2,6000)]:qc+=['$lod '+str(dist),'{',' replacemodel "door.smd" "door_lod'+str(lev)+'.smd"','}']
  qc+=['$collisionmodel "collision.smd"','{',' $mass '+str(900 if row['kind']=='wagon' else 350 if row['kind']=='container' else 90 if 'locomotive' in row['kind'] else 12),' $concave','}'];(p/(name+'.qc')).write_text('\n'.join(qc)+'\n')
  r=dict(previous);r.update(name=name,qc='modelsrc/'+name+'/'+name+'.qc',model='models/groennerland/railway_v07/'+name+'.mdl',mesh_parts=['door'],triangles_lod0=sum(len(cache[n][0]) for n in l['objects']),collision_convex_islands=1,collision_parts=[l['key']],rig='root -> chassis -> '+l['key'],staticprop=False,ports_m_radians=None,door_state='separate',physics_mode='independent_leaf',native_tested=False);new.append(r)
  pm=transform(l,'open')@Vector(l['pivot_m']);placements.append({'model':name,'parent_collection':c.name,'bone':l['key'],'closed_origin_m':l['pivot_m'],'closed_yaw_deg':0,'open_origin_m':list(pm),'open_yaw_deg':l['open_rotation_z_deg'],'origin':'hinge/rail datum; use same parent yaw and transform these local coordinates'})
 print('ASSET_FINISHED',c.name,len(baked)+len(leaves),flush=True)
# Replace five originals with their default states; all other 39 model sources remain unchanged.
old=[r for r in old if r['source_collection'] not in {x['collection'] for x in P['assets']}];combined=old+new
(OUT/'metadata/models.json').write_text(json.dumps(combined,indent=2));(OUT/'metadata/SEPARATE_DOOR_PLACEMENT_V07_4.json').write_text(json.dumps(placements,indent=2));(OUT/'metadata/materials.json').write_text(json.dumps({**original_mats,**material_defs},indent=2));print('DOOR_EXPORT_COMPLETE',len(combined),'models;',len(new),'door-capable variants;',len(placements),'separate leaves',flush=True)
