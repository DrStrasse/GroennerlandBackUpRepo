import bpy,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'design/v14';results=[]
def sha(x):return hashlib.sha256(repr(x).encode()).hexdigest()
def geom(o):return sha(([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],list(map(tuple,o.matrix_world)),[[tuple(d.uv) for d in u.data] for u in o.data.uv_layers],[(g.index,g.name) for g in o.vertex_groups],[[(g.group,g.weight) for g in v.groups] for v in o.data.vertices]))
def mat(o):return sha(([m.name if m else None for m in o.data.materials],(sorted(set(p.material_index for p in o.data.polygons)) if closure(o) else [p.material_index for p in o.data.polygons])))
def rig():return sha([(b.name,b.parent.name if b.parent else None,list(map(tuple,b.matrix_local))) for b in bpy.data.objects['male_04_rig'].data.bones])
def closure(o):return o.name.startswith(('V05_center_fly','V05_parade_fly_edge'))
def inventory():return {o.name:(len(o.data.vertices),len(o.data.polygons),[m.name if m else None for m in o.data.materials]) for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('V05_welt') and not closure(o)}
for f in ['fg','orpo','army','sec']:
 for role in ['office','parade']:
  tag=f+'_'+role;bpy.ops.wm.open_mainfile(filepath=str(R/'design/v13'/f'{tag}.blend'));before={o.name:(geom(o),mat(o)) for o in bpy.data.objects if o.type=='MESH' and o.name!='Studio floor' and not o.name.startswith('V05_welt') and (not o.hide_render or 'CAP_' in o.name)};r0=rig();inv0=inventory();oldm=[p.material_index for p in bpy.data.objects['04_tunic'].data.polygons];cuffs={p.index:p.material_index for p in bpy.data.objects['04_tunic'].data.polygons if max(bpy.data.objects['04_tunic'].data.vertices[i].co.z for i in p.vertices)<58}
  bpy.ops.wm.open_mainfile(filepath=str(O/f'{tag}.blend'));t=bpy.data.objects['04_tunic'];r={'variant':tag,'rig_unchanged':r0==rig(),'remaining_mesh_inventory_unchanged':inv0==inventory(),'selected_meshes_geometry_uv_weights_checked':len(before),'geometry_uv_weights_mismatches':[],'unexpected_material_changes':[],'cap_unchanged':True,'pocket_remnants':[],'tunic_unweighted':0,'tunic_bad_weights':0,'cuffs_unchanged':all(t.data.polygons[i].material_index==mi for i,mi in cuffs.items())}
  for name,(g,m) in before.items():
   ob=bpy.data.objects[name];samegeom=geom(ob)==g;samemat=mat(ob)==m
   if not samegeom and not closure(ob):r['geometry_uv_weights_mismatches'].append(name)
   if not samemat and name!='04_tunic':r['unexpected_material_changes'].append(name)
   if 'CAP_' in name and (not samegeom or not samemat):r['cap_unchanged']=False
  r['closure_max_z']={ob.name:max((ob.matrix_world@v.co).z for v in ob.data.vertices) for ob in bpy.data.objects if ob.type=='MESH' and closure(ob)};r['closure_trim_pass']=len(r['closure_max_z'])==(2 if role=='parade' else 1) and all(z<58.201 for z in r['closure_max_z'].values())
  r['closure_geometry_errors']=[]
  for ob in bpy.data.objects:
   if ob.type!='MESH' or not closure(ob):continue
   ob.data.calc_loop_triangles()
   bad=not bool(ob.data.uv_layers) or any(t.area<1e-10 for t in ob.data.loop_triangles) or any(not v.groups or len(v.groups)>3 or abs(sum(g.weight for g in v.groups)-1)>1e-5 for v in ob.data.vertices)
   if bad:r['closure_geometry_errors'].append(ob.name)
  r['pocket_remnants']=[o.name for o in bpy.data.objects if o.name.startswith('V05_welt')];r['rank_objects']=sum(o.name.startswith('V10_RANK_') for o in bpy.data.objects);r['faces_recolored']=sum(p.material_index!=oldm[p.index] for p in t.data.polygons)
  for v in t.data.vertices:
   ws=[g.weight for g in v.groups if g.weight>1e-7];r['tunic_unweighted']+=not bool(ws);r['tunic_bad_weights']+=len(ws)>3 or abs(sum(ws)-1)>1e-5
  r['pass']=all(r[k] for k in ['rig_unchanged','remaining_mesh_inventory_unchanged','cap_unchanged','cuffs_unchanged','closure_trim_pass']) and not any(r[k] for k in ['geometry_uv_weights_mismatches','unexpected_material_changes','pocket_remnants','tunic_unweighted','tunic_bad_weights','closure_geometry_errors']) and r['rank_objects']==136
  results.append(r);(O/'audit.json').write_text(json.dumps({'results':results,'scope':'Saved V14 vs V13: selected visible and all cap geometry / UV / weights; full remaining mesh count-material inventory; rig rest matrices; cuffs. Intentional center closure geometry clipped and capped below neck opening; excluded from unchanged-geometry requirement, materials retained. Hidden reference geometry not fully rehashed. Static checks, not animation / runtime acceptance.','compiled':False,'source_export':'V11_STALE_FOR_V14'},indent=2));print('V14_SAVED_AUDIT',tag,json.dumps(r),flush=True);assert r['pass'],r
print('V14_SAVED_AUDIT_COMPLETE',flush=True)
