import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=Path('/home/user/design/v04');s=bpy.context.scene;rig=bpy.data.objects['army_male_04_rig'];rig.animation_data.action=bpy.data.actions['V03_TEST_neutral'];s.frame_set(1);bpy.context.view_layer.update();r=json.loads((O/'mounts_after.json').read_text())
def tree(objects):
 vs=[];fs=[];dg=bpy.context.evaluated_depsgraph_get()
 for o in objects:
  e=o.evaluated_get(dg);me=e.to_mesh();base=len(vs);vs.extend(o.matrix_world@v.co for v in me.vertices);fs.extend(tuple(i+base for i in p.vertices) for p in me.polygons);e.to_mesh_clear()
 return BVHTree.FromPolygons(vs,fs)
def bind(o,b):
 o.vertex_groups.clear();g=o.vertex_groups.new(name=b);g.add(list(range(len(o.data.vertices))),1,'REPLACE')
 for m in list(o.modifiers):
  if m.type=='ARMATURE':o.modifiers.remove(m)
 m=o.modifiers.new('V04_skin','ARMATURE');m.object=rig;m.use_deform_preserve_volume=False;o['v03_bound']=True;o['v04_reviewed']=True;o['weight_policy']='rigid '+b
for side in [-1,1]:
 body=bpy.data.objects['V02_utility_pouch_'+str(side)];flap=bpy.data.objects['V02_pouch_flap_'+str(side)];t=tree([body,flap]);o=bpy.data.objects['V02_pouch_closure_'+str(side)];x=side*4.1;v=[]
 for z in [48.66,48.45,48.2,47.95,47.7,47.35,47.0]:
  for dx in [-.215,.215]:
   hit,n,fi,d=t.ray_cast(Vector((x+dx,-100,z)),Vector((0,1,0)),200)
   if hit is None:raise RuntimeError('Closure has no cloth support')
   v.append(hit+Vector((0,-.05,0)))
 fs=[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(v)//2-1)];me=bpy.data.meshes.new(o.name+'_conformed');me.from_pydata(v,[],fs);me.materials.append(bpy.data.materials['V02_webbing']);me.update();o.data=me;o.matrix_world.identity()
 for m in list(o.modifiers):o.modifiers.remove(m)
 mod=o.modifiers.new('Closure web thickness','SOLIDIFY');mod.thickness=.07;mod.offset=0;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name);bind(o,'ValveBiped.Bip01_Spine2')
 # Attach the clasp behind its frame face to the actual lower pouch wall.
 z=47.2-.008533477783203125;hit,n,fi,d=t.ray_cast(Vector((x,-100,z)),Vector((0,1,0)),200)
 target=hit+Vector((0,-.17,0));old=Vector((x,-8.62+1.2815041542053223,z));delta=target-old
 for item in bpy.data.objects:
  if item.type=='MESH' and item.name.startswith('V02_pouch_clasp_'+str(side)):item.location+=delta
 r['changes'].append({'assembly':'pouch clasp/closure '+str(side),'refinement':'closure follows folded fabric surface, frame back brought to pouch wall','clasp_translation':list(delta)})
# Replace opaque solid bezel cylinder with an actual open annulus, recess the lens behind the lip.
o=bpy.data.objects['V04_optic_bezel'];centre=o.matrix_world.translation.copy();cx,cy,cz=centre;N=32;v=[];fs=[]
for y,rad in [(cy-.09,.30),(cy-.09,.23),(cy+.09,.30),(cy+.09,.23)]:
 for i in range(N):
  a=2*math.pi*i/N;v.append((cx+rad*math.cos(a),y,cz+rad*math.sin(a)))
for i in range(N):
 j=(i+1)%N;fs.extend([(i,j,N+j,N+i),(2*N+i,3*N+i,3*N+j,2*N+j),(i,2*N+i,2*N+j,j),(N+i,N+j,3*N+j,3*N+i)])
me=bpy.data.meshes.new('Open optic bezel');me.from_pydata(v,[],fs);me.materials.append(bpy.data.materials['V02_edge_elastomer']);me.update();o.data=me;o.matrix_world.identity();bind(o,'ValveBiped.Bip01_Head1');bpy.data.objects['V04_optic_lens'].location.y+=.035
r['changes'].append({'assembly':'optic front','refinement':'open annular bezel instead of a solid cylinder; lens recessed behind lip, not hovering in front'})
# Recheck every visual mesh after the refinements.
a=[]
for o in bpy.data.objects:
 if o.type!='MESH' or o.name=='Studio floor' or o.hide_render or o.name.startswith('PHYS_'):continue
 sums=[sum(g.weight for g in v.groups) for v in o.data.vertices];a.append({'object':o.name,'vertices':len(o.data.vertices),'unweighted':sum(v<1e-6 for v in sums),'bad_weight_sums':sum(abs(v-1)>1e-5 for v in sums),'max_influences':max((len([g for g in v.groups if g.weight>1e-7]) for v in o.data.vertices),default=0),'finite':all(all(math.isfinite(x) for x in v.co) for v in o.data.vertices),'rig':next((m.object.name for m in o.modifiers if m.type=='ARMATURE' and m.object),None)})
r['weights']=a;r['weight_summary']={'objects':len(a),'unweighted':sum(x['unweighted'] for x in a),'bad_sums':sum(x['bad_weight_sums'] for x in a),'max_influences':max(x['max_influences'] for x in a)};(O/'mounts_after.json').write_text(json.dumps(r,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(O/'human_mounts_v04.blend'),compress=True);print('V04_DETAILS_FINISHED',flush=True)
