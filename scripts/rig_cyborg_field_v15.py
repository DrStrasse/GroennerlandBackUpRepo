"""Repair previously unweighted V01 derived field panels in a NEW V15 copy."""
import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
R=Path(__file__).resolve().parents[1];O=R/'design/v15';bpy.ops.wm.open_mainfile(filepath=str(R/'design/v01/cyborg_field.blend'));s=bpy.context.scene
body=next(o for o in bpy.data.objects if o.type=='MESH' and 'Body' in o.get('source_smd','') and not o.hide_render);rig=next(m.object for m in body.modifiers if m.type=='ARMATURE');me=body.data;me.calc_loop_triangles();vs=[body.matrix_world@v.co for v in me.vertices];ts=[tuple(t.vertices) for t in me.loop_triangles];tree=BVHTree.FromPolygons(vs,ts,all_triangles=True);names={g.index:g.name for g in body.vertex_groups};rows=[]
for ob in bpy.data.objects:
 if ob.type!='MESH' or ob.hide_render or ob.name=='Studio floor':continue
 fixed=0;gaps=[]
 for v in ob.data.vertices:
  old=[(ob.vertex_groups[g.group].name,g.weight) for g in v.groups if g.weight>1e-8]
  if old and len(old)<=3 and abs(sum(w for _,w in old)-1)<1e-5:continue
  if old:ws=dict(old)
  else:
   p=ob.matrix_world@v.co;h,n,idx,dist=tree.find_nearest(p);ids=ts[idx];w=barycentric_transform(h,*[vs[i] for i in ids],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)));w=[max(0,a) for a in w];total=sum(w);ws={};gaps.append(dist)
   for vi,f in zip(ids,w):
    for g in me.vertices[vi].groups:ws[names[g.group]]=ws.get(names[g.group],0)+g.weight*f/total
  best=[(n,w) for n,w in sorted(ws.items(),key=lambda a:-a[1])[:3] if w>1e-8];tot=sum(w for _,w in best);assert tot>0
  for g in ob.vertex_groups:g.remove([v.index])
  for n,w in best:(ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add([v.index],w/tot,'REPLACE')
  fixed+=1
 if fixed:
  if not any(m.type=='ARMATURE' and m.object==rig for m in ob.modifiers):m=ob.modifiers.new('V15 original NPCMedium skeleton','ARMATURE');m.object=rig
  rows.append({'object':ob.name,'vertices_fixed':fixed,'max_transfer_distance':max(gaps,default=0)})
bad=[]
for ob in bpy.data.objects:
 if ob.type!='MESH' or ob.hide_render or ob.name=='Studio floor':continue
 for v in ob.data.vertices:
  w=[g.weight for g in v.groups if g.weight>1e-7]
  if not w or len(w)>3 or abs(sum(w)-1)>1e-5:bad.append([ob.name,v.index])
assert not bad,bad[:20];report={'source':'design/v01/cyborg_field.blend','repairs':rows,'unweighted_or_bad_remaining':len(bad),'geometry_and_materials_unchanged':True,'method':'Only missing/bad weights repaired from nearest original weighted suit triangles, barycentrically, normalized top3; armature added where absent. No original V01 overwritten.','not_validated':['Articulation/contact in motion','Separate final armor/gear bodygroups','Production physics, LOD and bake'],'compiled':False};(O/'cyborg_core_field_qa.json').write_text(json.dumps(report,indent=2));s['V15_field_rig_repair']='Missing panel weights transferred from original weighted suit, top3; motion fit not yet accepted.';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/'cyborg_core_field.blend'),compress=True)
visible=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and o.name!='Studio floor'];points=[o.matrix_world@Vector(c) for o in visible for c in o.bound_box];zmin=min(p.z for p in points);zmax=max(p.z for p in points);height=zmax-zmin;cam=s.camera;cam.data.type='ORTHO';cam.data.ortho_scale=height*1.22;target=Vector((0,0,(zmax+zmin)/2));cam.location=(height*.6,-height*2.8,height*1.1);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=900;s.render.resolution_y=1250;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=str(O/'cyborg_core_field_full.png');bpy.ops.render.render(write_still=True);print('V15_CYBORG_FIELD_RIG_REPAIRED',sum(r['vertices_fixed'] for r in rows),len(rows),flush=True)
