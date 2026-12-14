import bpy,bmesh,math,json,re,shutil
from pathlib import Path
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
O=Path('/home/user/design/v03');O.mkdir(parents=True,exist_ok=True);(O/'source_checks').mkdir(exist_ok=True)
SRC=Path('/home/user/forces_source/army/Groennerland Wehrmacht/models/groennerlandinfantry/malewehrmacht_dec/m04_weh')
s=bpy.context.scene;rig=bpy.data.objects['army_male_04_rig'];head=bpy.data.objects['army_male_04_male_04_reference'];body=bpy.data.objects['army_male_04_wehrmachtbody'];helmet=bpy.data.objects['army_male_04_stahlhelm_04_male'];P='ValveBiped.Bip01_';H=P+'Head1';CHEST=P+'Spine2';TOP=P+'Spine4'
# Remove unused source rigs from the design copy only.
for o in list(bpy.data.objects):
 if o.type=='ARMATURE' and o!=rig:bpy.data.objects.remove(o,do_unlink=True)
col=bpy.data.collections.new('V03_ENGINEERED_HELMET_AND_ATTACHMENTS');s.collection.children.link(col)
web=bpy.data.materials['V02_webbing'];foam=bpy.data.materials['V02_foam_backing'];metal=bpy.data.materials['V02_buckle_metal'];rubber=bpy.data.materials['V02_edge_elastomer'];cloth=bpy.data.materials['V02_woven_carrier']
report={'scope':'Human army male04 only. Blender engineering prototype, not GMod runtime validation.','corrections':[],'weights':[],'vta':{},'poses':{},'physics':{},'eyes':{},'baking':{'status':'pending'}}
# Remove old disconnected chinstrap and side fastener from helmet; preserve the shell component.
mesh=helmet.data.copy();helmet.data=mesh;adj={v.index:set() for v in mesh.vertices}
for e in mesh.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
seen=set();parts=[]
for v in mesh.vertices:
 if v.index in seen:continue
 stack=[v.index];seen.add(v.index);ids=[]
 while stack:
  i=stack.pop();ids.append(i)
  for j in adj[i]-seen:stack.append(j);seen.add(j)
 parts.append(ids)
keep=set(max(parts,key=len));bm=bmesh.new();bm.from_mesh(mesh);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in keep],context='VERTS');bm.to_mesh(mesh);bm.free();mesh.update();report['corrections'].append({'helmet_removed_component_vertices':len(adj)-len(keep),'shell_vertices_retained':len(keep)})

def add_obj(name,me,ma):
 o=bpy.data.objects.new('V03_'+name,me);col.objects.link(o);o.data.materials.append(ma);return o

def box(name,loc,dim,ma,w=.05):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.name='V03_'+name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(ma);b=o.modifiers.new('Rounded edges','BEVEL');b.width=w;b.segments=2;o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL');return o

def pathmesh(name,points,width,ma,normal=(0,-1,0),thick=.07):
 # Smoothed centreline, variable width direction from local surface normal.
 pts=[Vector(p) for p in points];sample=[]
 for i in range(len(pts)-1):
  a,b,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
  for j in range(6):
   t=j/6;sample.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 sample.append(pts[-1]);vs=[]
 for i,p in enumerate(sample):
  tangent=(sample[min(i+1,len(sample)-1)]-sample[max(i-1,0)]).normalized();n=Vector(normal);cross=tangent.cross(n).normalized()
  if cross.length<.01:cross=Vector((1,0,0))
  vs.extend([p-cross*width/2,p+cross*width/2])
 fs=[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(sample)-1)];me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();o=add_obj(name,me,ma);m=o.modifiers.new('Webbing thickness','SOLIDIFY');m.thickness=thick;b=o.modifiers.new('Soft strap edges','BEVEL');b.width=.035;b.segments=2
 return o

def frame(name,loc,w,h,normal='front'):
 x,y,z=loc
 for dx in [-w/2,w/2]:box(name+'_side',(x+dx,y,z),(.13,.20,h),metal,.035)
 for dz in [-h/2,h/2]:box(name+'_bar',(x,y,z+dz),(w,.20,.13),metal,.035)
 box(name+'_centre',(x,y-.05,z),(.12,.15,h*.8),rubber,.025)
# Physical scalp/cheek reference mesh for fitting, unaffected by gear.
deps=bpy.context.evaluated_depsgraph_get();skin=BVHTree.FromObject(head,deps)
def skin_side(side,y,z,clear=.12):
 hit,n,face,dist=skin.ray_cast(Vector((side*8,y,z)),Vector((-side,0,0)),14)
 return (hit+Vector((side*clear,0,0))) if hit is not None else Vector((side*2.5,y,z))
def skin_under(x,y):
 hit,n,face,dist=skin.ray_cast(Vector((x,y,59)),Vector((0,0,1)),10)
 return hit-Vector((0,0,.13)) if hit is not None else Vector((x,y,62.1))
helmet_tree=BVHTree.FromObject(helmet,deps)
for side in [-1,1]:
 for label,y,z in [('front',-1.05,67.25),('rear',2.1,67.6)]:
  hit,n,face,dist=helmet_tree.ray_cast(Vector((side*8,y,z)),Vector((-side,0,0)),12)
  anchor=hit if hit is not None else Vector((side*3.85,y,z))
  lug=box('helmet_'+label+'_web_anchor_'+str(side),anchor,(.22,.68,.70),rubber,.10)
  # Rivet is local to the webbing anchor, not random shell decoration.
  box('helmet_'+label+'_anchor_rivet_'+str(side),anchor+Vector((side*.15,0,0)),(.12,.20,.20),metal,.05)
  lower=skin_side(side,-1.65,63.75,.16)
  if label=='front':mid=skin_side(side,-1.20,65.5,.17)
  else:mid=skin_side(side,.30,65.0,.17)
  pathmesh('helmet_'+label+'_suspension_'+str(side),[anchor,mid,lower],.45,web,normal=(side,0,0))
 # The chin saddle is the real connection across the underside, not a loose diagonal beside the jaw.
 jaw=skin_side(side,-1.65,63.75,.16);under=skin_under(side*1.3,-3.15)
 pathmesh('helmet_jaw_branch_'+str(side),[jaw,skin_side(side,-2.35,63.25,.15),under],.48,web,normal=(side,0,-.3))
 # Buckle follows the side strap and has a frame + latch + retaining tail.
 box('helmet_side_buckle_'+str(side),jaw+Vector((side*.12,-.02,.08)),(.30,.65,.80),rubber,.12)
 box('helmet_buckle_latch_'+str(side),jaw+Vector((side*.30,-.03,.08)),(.12,.30,.38),metal,.05)
 # Interior sweatband segments are deliberately inside shell, not ornament on its exterior.
 for y in [-.6,1.7]:
  pad=skin_side(side,y,68.4,.06)
  box('helmet_liner_pad_'+str(side),pad,(.32,1.3,1.3),foam,.15)
underpoints=[skin_under(x,y) for x,y in [(-1.3,-3.15),(-.65,-3.55),(0,-3.68),(.65,-3.55),(1.3,-3.15)]]
chin=pathmesh('helmet_chin_saddle',underpoints,.78,foam,normal=(0,0,-1),thick=.14)
report['corrections'].append('Replaced old helmet strap with four shell anchors, two Y-side suspensions, underside chin saddle and side buckles, fitted by ray intersections with source skin.')
# Sensor mount: replace single V01 block with a rail fixed against the actual helmet.
for o in list(bpy.data.objects):
 if 'human_helmet_sensor' in o.name:bpy.data.objects.remove(o,do_unlink=True)
hit,n,face,dist=helmet_tree.ray_cast(Vector((-8,-1.7,69.3)),Vector((1,0,0)),12);mountx=hit.x if hit is not None else -4.2
box('helmet_sensor_rail',(mountx-.09,-1.7,69.3),(.23,2.35,.68),metal,.10)
box('helmet_sensor_housing',(mountx-.55,-1.7,69.3),(.85,1.8,.95),rubber,.15)
box('helmet_sensor_optic',(mountx-.55,-2.63,69.3),(.48,.09,.45),bpy.data.materials['V02_screen'],.06)
# Revision after 90-degree stress test: no short elastic bridge across the knee joint.
# Support on upper shin; both straps below the calf bone pivot at Z20.743.
bodytree=BVHTree.FromObject(body,deps)
for o in list(bpy.data.objects):
 if 'knee_' not in o.name or o.type not in {'MESH','CURVE','FONT'}:continue
 isband=any(k in o.name.lower() for k in ['elastic_band','band_stitch','adjuster','strap_tail'])
 if o.type=='MESH':zs=[(o.matrix_world@v.co).z for v in o.data.vertices]
 elif o.type=='CURVE':zs=[(o.matrix_world@Vector(p.co[:3])).z for sp in o.data.splines for p in sp.points]
 else:zs=[o.location.z]
 centre=sum(zs)/len(zs) if zs else o.location.z
 o.location.z += ((20.0-23.35) if centre>21 else (17.4-18.8)) if isband else -1.30
 bpy.context.view_layer.update()
 if 'elastic_band' in o.name and o.type=='MESH':
  side=1 if 'knee_L' in o.name else -1;cx=side*4.45;inv=o.matrix_world.inverted()
  for v in o.data.vertices:
   p=o.matrix_world@v.co;origin=Vector((cx,1.05,p.z));d=Vector((p.x-cx,p.y-1.05,0)).normalized();hit,n,face,dist=bodytree.ray_cast(origin,d,10)
   if hit is not None:v.co=inv@(hit+d*.14)
 if 'band_stitch' in o.name and o.type=='CURVE':
  side=1 if 'knee_L' in o.name else -1;cx=side*4.45;inv=o.matrix_world.inverted()
  for sp in o.data.splines:
   for pp in sp.points:
    p=o.matrix_world@Vector(pp.co[:3]);origin=Vector((cx,1.05,p.z));d=Vector((p.x-cx,p.y-1.05,0)).normalized();hit,n,face,dist=bodytree.ray_cast(origin,d,10)
    if hit is not None:pp.co=(*(inv@(hit+d*.22)),1)
for side in [-1,1]:
 cx=side*4.45
 for dx in [-1.8,1.8]:
  pathmesh('knee_'+('L' if side>0 else 'R')+'_shin_mount_link',[(cx+dx,-3.53,21.6),(cx+dx,-3.55,20.7),(cx+dx,-3.15,20.0)],.44,web,normal=(0,-1,0))
report['corrections'].append('90-degree knee stress exposed 7.78x strain in an earlier cross-joint bridge. Rejected that design. Shifted cups -1.30 units, moved both support bands below pivot to Z20.0/17.4, refitted bands to trouser surface; whole protector mounts rigidly to calf, not across two bones.')
# Rebuild hovering V02 shoulder arches against actual shoulder height (~61, not 63).
for o in list(bpy.data.objects):
 if any(t in o.name for t in ['padded_shoulder','load_strap','human_collar_clasp']):bpy.data.objects.remove(o,do_unlink=True)
for side in [-1,1]:
 pts=[(side*x,y,z) for x,y,z in [(4.9,-5.1,58.5),(5.4,-2.45,58.8),(5.5,-1.5,59.5),(5.5,0,60.6),(5.5,1.5,61.2),(5.4,3.0,61.3),(5.3,4.5,60.65),(5.1,5.7,59.0),(4.7,6.7,57.4)]]
 pathmesh('padded_shoulder_'+str(side),pts,1.65,foam,normal=(0,0,1),thick=.20)
 pathmesh('load_strap_'+str(side),[(x,y,z+.16) for x,y,z in pts],.92,web,normal=(0,0,1),thick=.09)
report['corrections'].append('Removed floating V01 collar clasp. Rebuilt both shoulder straps at measured shoulder surface height instead of V02 hovering arches.')
# Eye texture gets explicit deforming UVs: Object-coordinate projection swims under skeletal motion.
uv=head.data.uv_layers.new(name='Eye_Stable_UV');baseuv=head.data.uv_layers[0]
for i,l in enumerate(uv.data):l.uv=baseuv.data[i].uv
for mi,m in enumerate(head.data.materials):
 if 'eyeball' not in m.name:continue
 left='_l_' in m.name;cx=1.206 if left else -1.265;cz=67.87601 if left else 67.870014
 for p in head.data.polygons:
  if p.material_index==mi:
   for li in p.loop_indices:
    co=head.data.vertices[head.data.loops[li].vertex_index].co;uv.data[li].uv=((co.x-cx)/1.1+.5,(co.z-cz)/1.1+.5)
 nodes=m.node_tree.nodes;links=m.node_tree.links;tx=next(n for n in nodes if n.type=='TEX_IMAGE');p=nodes.get('Principled BSDF');u=nodes.new('ShaderNodeUVMap');u.uv_map=uv.name;links.new(u.outputs['UV'],tx.inputs['Vector']);tx.extension='EXTEND'
 hue=nodes.new('ShaderNodeHueSaturation');hue.inputs['Saturation'].default_value=.45;hue.inputs['Value'].default_value=.78;links.new(tx.outputs['Color'],hue.inputs['Color']);links.new(hue.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.27;p.inputs['Specular IOR Level'].default_value=.25
 if p.inputs.get('Emission Strength'):p.inputs['Emission Strength'].default_value=0
report['eyes']={'fix':'Original iris texture retained, explicit Eye_Stable_UV replaces model-space shader projection. Saturation reduced only in Blender shader.','eye_bones_added':False,'source_eyeball_QC_unchanged':True,'gaze_and_eyelid_runtime':'not tested in Source'}
# Recover original VTA facial deltas without touching the original head topology.
vta=(SRC/'Male_04_01.vta').read_text();anim=vta.split('vertexanimation',1)[1];frames={};f=None;duplicates={}
for line in anim.splitlines():
 a=line.split()
 if not a:continue
 if a[0]=='time':f=int(a[1]);frames[f]={}
 elif a[0]=='end':break
 elif f is not None:
  vid=int(a[0]);co=Vector(tuple(map(float,a[1:4])))
  if vid in frames[f]:
   stat=duplicates.setdefault(f,{'duplicate_records':0,'conflicting_positions':0});stat['duplicate_records']+=1;stat['conflicting_positions']+=int((frames[f][vid]-co).length>1e-7)
  frames[f][vid]=co
kdt=KDTree(len(head.data.vertices))
for v in head.data.vertices:kdt.insert(v.co,v.index)
kdt.balance();moving=set().union(*(set(v) for f,v in frames.items() if f));mapping={};distances=[]
for vid in moving:
 if vid not in frames[0]:continue
 co,index,d=kdt.find(frames[0][vid]);distances.append(d)
 if d<.001:mapping[vid]=index
qc=(SRC/'Male_04.qc').read_text();names={int(f):n for n,f in re.findall(r'flex(?:pair)?\s+"([^"]+)"(?:\s+[-\d.]+)?\s+frame\s+(\d+)',qc)}
if not head.data.shape_keys:head.shape_key_add(name='Basis')
shapereport=[]
for f,delta in frames.items():
 if f==0:continue
 key=head.shape_key_add(name=names.get(f,'VTA_'+str(f)));used=0;unmatched=[]
 for vid,co in delta.items():
  if vid in mapping:key.data[mapping[vid]].co=co;used+=1
  else:unmatched.append(vid)
 shapereport.append({'frame':f,'shape':key.name,'mapped_vta_entries':used,'unmatched_entries':len(unmatched)})
report['vta']={'source_frame0_entries':len(frames[0]),'moving_entries_unique':len(moving),'mapped_unique':len(mapping),'unmapped_unique':len(moving)-len(mapping),'max_mapping_distance_accepted':max([d for d in distances if d<.001],default=0),'frames':shapereport,'note':'Coordinate match to existing head. No claim of full QC flex-controller behavior in Blender; original VTA is preserved separately.'}
report['vta']['source_duplicate_index_frames']=duplicates
report['vta']['provisional_shapes']=['AU12','AU18']
report['vta']['duplicate_policy']='Last record used provisionally for Blender display. Conflicting source frames 1 and 8 must be resolved before final VTA export; not certified as recovered.'
head['VTA_source_conflicts']='Frames 1/AU12 and 8/AU18 contain conflicting duplicate indices; provisional last-record display only.'
# Convert only new equipment and text, applying construction modifiers BEFORE skinning.
original={head,body,helmet,bpy.data.objects['army_male_04_hands_glove'],bpy.data.objects['army_male_04_officer_belt'],bpy.data.objects['army_male_04_officer_holster']}
gear=[o for o in bpy.data.objects if o not in original and o.type in {'MESH','CURVE','FONT'} and o.name!='Studio floor' and (o.name.startswith('V0') or 'human_' in o.name)]
for o in gear:
 bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
 if o.type!='MESH':bpy.ops.object.convert(target='MESH')
 for mod in list(o.modifiers):
  if mod.type!='ARMATURE':
   try:bpy.ops.object.modifier_apply(modifier=mod.name)
   except Exception as e:print('MODIFIER_WARNING',o.name,mod.name,str(e),flush=True)

def bind(o,fn,policy):
 o.vertex_groups.clear();groups={}
 for v in o.data.vertices:
  pos=o.matrix_world@v.co;weights=fn(pos);total=sum(weights.values())
  for bone,w in weights.items():
   if w<=1e-7:continue
   if bone not in groups:groups[bone]=o.vertex_groups.new(name=bone)
   groups[bone].add([v.index],w/total,'REPLACE')
 for mod in list(o.modifiers):
  if mod.type=='ARMATURE':o.modifiers.remove(mod)
 mod=o.modifiers.new('V03_skin_to_ValveBiped','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=False;o['weight_policy']=policy;o['v03_bound']=True

def rigid(b):return lambda p:{b:1.0}
for o in gear:
 name=o.name;low=name.lower();pos=o.matrix_world@o.data.vertices[0].co if o.data.vertices else Vector()
 if 'helmet_' in low or 'collar_clasp' in low:
  b=H if 'helmet_' in low else TOP;bind(o,rigid(b),'rigid '+b)
 elif 'knee_' in low:
  side='L' if 'knee_L' in name else 'R';calf=P+side+'_Calf';thigh=P+side+'_Thigh';zs=[(o.matrix_world@v.co).z for v in o.data.vertices];centre=sum(zs)/len(zs) if zs else 0
  bind(o,rigid(calf),'rigid upper-shin mounted protector: cup, both below-joint bands and all hardware share calf transform; no cross-joint stretch')
 elif any(k in low for k in ['padded_shoulder','load_strap']):
  def shoulder_mix(p):
   clav=P+('L' if p.x>0 else 'R')+'_Clavicle';top=max(0,min(1,(p.z-59.0)/2.8));return {CHEST:1-top,clav:top*.55,TOP:top*.45}
  bind(o,shoulder_mix,'graded textile: chest -> spine4/clavicle; max 3 influences')
 else:bind(o,rigid(CHEST),'rigid carrier system; shared chest transform for plate, hardware, pouches and terminal')
# Helmet shell is rigid; its former Source weights are not averaged into neck.
bind(helmet,rigid(H),'helmet shell rigid Head1')
# Original face/body/hand weighting is retained; normalise only if necessary and cap to 3 strongest.
for o in original:
 if o==helmet:continue
 before=0
 for v in o.data.vertices:
  entries=sorted([(g.group,g.weight) for g in v.groups if g.weight>1e-7],key=lambda x:-x[1]);chosen=entries[:3];total=sum(w for _,w in chosen)
  if total and (len(entries)>3 or abs(total-1)>.00001):
   before+=1
   for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
   for gi,w in chosen:o.vertex_groups[gi].add([v.index],w/total,'REPLACE')
 report['corrections'].append({'source_object':o.name,'weight_vertices_normalised_or_pruned':before})
# Chin strap facial correctives mirror head deltas near the jaw; shell anchors remain fixed.
# Not driven by jaw bones: the source skeleton has no jaw bone, jaw motion is VTA.
for o in gear:
 if not any(t in o.name for t in ['helmet_chin_saddle','helmet_jaw_branch','helmet_front_suspension','helmet_rear_suspension']):continue
 o.shape_key_add(name='Basis')
 for hn in ['AU26','AU27','AU26Z','AU27Z']:
  sourcekey=head.data.shape_keys.key_blocks.get(hn)
  if not sourcekey:continue
  key=o.shape_key_add(name=hn)
  for i,v in enumerate(o.data.vertices):
   world=o.matrix_world@v.co;near,idx,d=kdt.find(world);factor=max(0,min(1,(64.6-world.z)/1.8))
   if d<1.8:key.data[i].co += (sourcekey.data[idx].co-head.data.vertices[idx].co)*factor
  dr=key.driver_add('value').driver;dr.type='AVERAGE';var=dr.variables.new();var.name='jaw';var.type='SINGLE_PROP';var.targets[0].id_type='KEY';var.targets[0].id=head.data.shape_keys;var.targets[0].data_path='key_blocks["'+hn+'"].value'
report['corrections'].append('Added jaw-flex corrective shape keys to chin webbing, driven by matching head AU26/AU27 keys inside Blender. These drivers are NOT a Source export mechanism.')
# Reuse simplified Source physics, no collision hull for each buckle.
phys=(SRC/'Male_04_physics.smd').read_text();nodespart=phys.split('nodes',1)[1].split('end',1)[0];boneids={int(i):n for i,n in re.findall(r'(\d+)\s+"([^"]+)"\s+-?\d+',nodespart)};lines=phys.split('triangles',1)[1].splitlines();i=0;chunks={}
while i<len(lines):
 line=lines[i].strip();i+=1
 if not line:continue
 if line=='end':break
 if i+2>=len(lines):break
 vs=[];bones=[]
 for _ in range(3):
  a=lines[i].split();i+=1;b=int(a[0]);bones.append(b);vs.append(tuple(map(float,a[1:4])))
 chunks.setdefault(bones[0],[]).append(vs)
phycol=bpy.data.collections.new('SOURCE_PHYSICS_REFERENCE_DO_NOT_RENDER');s.collection.children.link(phycol);phycol.hide_render=True;phycol.hide_viewport=True;physstats=[]
for bone,triangles in chunks.items():
 verts=[];faces=[];lookup={}
 for tri in triangles:
  face=[]
  for co in tri:
   key=tuple(round(x,5) for x in co)
   if key not in lookup:lookup[key]=len(verts);verts.append(co)
   face.append(lookup[key])
  faces.append(face)
 me=bpy.data.meshes.new('SourceCollision');me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new('PHYS_'+boneids[bone],me);phycol.objects.link(o);o.display_type='WIRE';o.hide_render=True
 bm=bmesh.new();bm.from_mesh(me);boundary=sum(not e.is_manifold for e in bm.edges);bm.free();physstats.append({'bone':boneids[bone],'triangles':len(faces),'vertices':len(verts),'nonmanifold_edges':boundary})
report['physics']={'source_triangles':sum(len(v) for v in chunks.values()),'bone_groups':physstats,'changed':False,'qc_mass_directive':0,'qc_collisiontext_totalmass':90,'note':'Source hulls preserved. QC mass 0 versus collisiontext 90 recorded, not auto-changed without compiler/runtime validation. Collision joints/gravity/physgun not tested in game.'}
for fn in ['Male_04_physics.smd','Male_04_01.vta','Male_04.qc']:shutil.copy2(SRC/fn,O/'source_checks'/fn)
# Diagnostics: all visual meshes, exact normalized sums, maximum 3 influences.
visual=list(original)+gear
for o in visual:
 if o.type!='MESH':continue
 sums=[sum(g.weight for g in v.groups) for v in o.data.vertices];invalid=[g.name for g in o.vertex_groups if g.name not in rig.data.bones]
 report['weights'].append({'object':o.name,'vertices':len(o.data.vertices),'unweighted':sum(x<1e-6 for x in sums),'bad_sum_1e-5':sum(abs(x-1)>1e-5 for x in sums),'max_influences':max([len([g for g in v.groups if g.weight>1e-7]) for v in o.data.vertices],default=0),'invalid_bone_groups':invalid,'policy':o.get('weight_policy','original source weights retained'),'rig':next((m.object.name for m in o.modifiers if m.type=='ARMATURE' and m.object),None)})
report['weight_summary']={'objects':len(report['weights']),'unweighted_vertices':sum(x['unweighted'] for x in report['weights']),'bad_sums':sum(x['bad_sum_1e-5'] for x in report['weights']),'max_influences':max(x['max_influences'] for x in report['weights'])}
# Synthetic poses in actual skeleton space, not an animation compatibility claim.
def reset():
 for p in rig.pose.bones:p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);p.location=(0,0,0);p.scale=(1,1,1)
 for k in head.data.shape_keys.key_blocks:k.value=0
 bpy.context.view_layer.update()
def rotate(b,axis,angle):
 p=rig.pose.bones[b];rest=rig.data.bones[b].matrix_local.to_quaternion();p.rotation_quaternion=rest.inverted()@Quaternion(Vector(axis),math.radians(angle))@rest
poses={'neutral':[], 'head_turn':[(H,(0,0,1),35),(P+'Neck1',(1,0,0),-10)],'knee_flex':[(P+'L_Calf',(1,0,0),90),(P+'R_Calf',(1,0,0),45)],'arms_up':[(P+'L_UpperArm',(0,1,0),-48),(P+'R_UpperArm',(0,1,0),48),(P+'L_Clavicle',(0,1,0),-10),(P+'R_Clavicle',(0,1,0),10)],'torso_twist':[(P+'Spine',(0,0,1),12),(CHEST,(0,0,1),18),(TOP,(1,0,0),-10)],'jaw_open':[]}
# Store actions for reproducible inspection. No bone renaming or rest-pose changes.
rig.animation_data_create();actions={}
for name,transforms in poses.items():
 reset();action=bpy.data.actions.new('V03_TEST_'+name);action.use_fake_user=True;rig.animation_data.action=action
 for b,axis,deg in transforms:rotate(b,axis,deg)
 for p in rig.pose.bones:p.keyframe_insert('rotation_quaternion',frame=1,group=p.name)
 if name=='jaw_open' and head.data.shape_keys.key_blocks.get('AU26'):head.data.shape_keys.key_blocks['AU26'].value=.8
 bpy.context.view_layer.update();entry={'synthetic':True,'finite_vertices':True,'max_displacement':0,'rigid_knee_edge_relative_error':0}
 dg=bpy.context.evaluated_depsgraph_get()
 for o in visual:
  if o.type!='MESH':continue
  eo=o.evaluated_get(dg);me=eo.to_mesh()
  if any(not all(math.isfinite(x) for x in v.co) for v in me.vertices):entry['finite_vertices']=False
  if len(me.vertices)==len(o.data.vertices):
   dis=max(((me.vertices[i].co-o.data.vertices[i].co).length for i in range(len(me.vertices))),default=0);entry['max_displacement']=max(entry['max_displacement'],dis)
   if 'anatomical_cup' in o.name:
    for edge in o.data.edges:
     a,b=edge.vertices;old=(o.data.vertices[a].co-o.data.vertices[b].co).length;now=(me.vertices[a].co-me.vertices[b].co).length
     if old>1e-5:entry['rigid_knee_edge_relative_error']=max(entry['rigid_knee_edge_relative_error'],abs(now/old-1))
  eo.to_mesh_clear()
 report['poses'][name]=entry;actions[name]=action.name
rig.animation_data.action=None;reset()
# Script available in the .blend for manual pose selection including facial test.
control='''import bpy\nR=bpy.data.objects['army_male_04_rig']\nH=bpy.data.objects['army_male_04_male_04_reference']\ndef test_pose(name='neutral'):\n    R.animation_data_create()\n    R.animation_data.action=bpy.data.actions.get('V03_TEST_'+name)\n    for k in H.data.shape_keys.key_blocks: k.value=0\n    if name=='jaw_open': H.data.shape_keys.key_blocks['AU26'].value=.8\n    bpy.context.scene.frame_set(1)\n    bpy.context.view_layer.update()\nprint('test_pose: neutral, head_turn, knee_flex, arms_up, torso_twist, jaw_open')\n'''
bpy.data.texts.new('V03_POSE_TESTS.py').write(control)
s['engineering_status']='V03: skinning + helmet + source flex recovery. Synthetic pose checks only; GMod runtime not tested.'
# Save before the atlas/exports stage; all geometry still independently editable.
bpy.ops.wm.save_as_mainfile(filepath=str(O/'human_engineering_v03.blend'),compress=True)
(O/'engineering_report.json').write_text(json.dumps(report,indent=2));print('ENGINEERING_V03_BUILT',report['weight_summary'],flush=True)
