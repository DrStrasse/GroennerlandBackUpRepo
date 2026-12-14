import bpy,math,json,bmesh
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
O=Path('/home/user/design/v04');O.mkdir(parents=True,exist_ok=True);s=bpy.context.scene;rig=bpy.data.objects['army_male_04_rig'];rig.animation_data.action=bpy.data.actions['V03_TEST_neutral'];s.frame_set(1);bpy.context.view_layer.update();P='ValveBiped.Bip01_';CHEST=P+'Spine2';H=P+'Head1';dg=bpy.context.evaluated_depsgraph_get()
col=bpy.data.collections.new('V04_MOUNT_AND_CONTACT_CORRECTIONS');s.collection.children.link(col)
web=bpy.data.materials['V02_webbing'];cloth=bpy.data.materials['V02_woven_carrier'];rubber=bpy.data.materials['V02_edge_elastomer'];metal=bpy.data.materials['V02_buckle_metal'];lens=bpy.data.materials['V02_screen'];thread=bpy.data.materials['V02_stitch']
log={'scope':'Rest-pose mount and shape corrections on human army male04. Not a full collision/animation certification.','changes':[],'mounts':[],'label_projection':[],'open_issues':[]}

def worldtree(objs):
 if isinstance(objs,str):objs=[bpy.data.objects[objs]]
 elif not isinstance(objs,list):objs=[objs]
 vs=[];fs=[]
 for o in objs:
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();offset=len(vs);vs.extend([o.matrix_world@v.co for v in me.vertices]);fs.extend([tuple(i+offset for i in p.vertices) for p in me.polygons]);e.to_mesh_clear()
 return BVHTree.FromPolygons(vs,fs,all_triangles=False)
def bind(o,bone):
 o.vertex_groups.clear();vg=o.vertex_groups.new(name=bone);vg.add(list(range(len(o.data.vertices))),1,'REPLACE')
 for mod in list(o.modifiers):
  if mod.type=='ARMATURE':o.modifiers.remove(mod)
 mod=o.modifiers.new('V04_skin','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=False;o['v03_bound']=True;o['weight_policy']='rigid '+bone;o['v04_reviewed']=True
 return o
def meshobj(name,verts,faces,ma,bone=CHEST,thickness=None,bevel=0):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(ma)
 if thickness:
  m=o.modifiers.new('Material thickness','SOLIDIFY');m.thickness=thickness;m.offset=0
 if bevel:
  m=o.modifiers.new('Finished edges','BEVEL');m.width=bevel;m.segments=2
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 for m in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=m.name)
 bind(o,bone);return o
def replace_geometry(o,verts,faces,ma,bone=CHEST,smooth=False):
 me=bpy.data.meshes.new(o.name+'_V04');me.from_pydata(verts,[],faces);me.update();me.materials.append(ma);o.data=me;o.matrix_world=Matrix.Identity(4)
 for mod in list(o.modifiers):o.modifiers.remove(mod)
 if smooth:
  for p in me.polygons:p.use_smooth=True
 bind(o,bone)
 return o
def path(name,pts,width,ma,bone=CHEST,axis='X',thick=.08):
 pts=[Vector(p) for p in pts];v=[]
 for p in pts:
  d=Vector((width/2,0,0)) if axis=='X' else Vector((0,0,width/2));v.extend([p-d,p+d])
 return meshobj(name,v,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(pts)-1)],ma,bone,thick,.025)
def apply_world(o,M):o.matrix_world=M@o.matrix_world

def fit_front_point(tree,x,z,offset=.025):
 hit,n,f,d=tree.ray_cast(Vector((x,-100,z)),Vector((0,1,0)),200)
 if hit is None:return None,None
 if n.y>0:n=-n
 return hit+n*offset,n

def project_front_mesh(o,support,gap=.018):
 tree=worldtree(support);coords=[o.matrix_world@v.co for v in o.data.vertices];ymax=max(p.y for p in coords);ymin=min(p.y for p in coords);inv=o.matrix_world.inverted();moved=[];miss=0
 # For raised text, retain only the small original extrusion, not the old air gap.
 for v,p in zip(o.data.vertices,coords):
  q,n=fit_front_point(tree,p.x,p.z,gap)
  if q is None:miss+=1;continue
  q.y -= (ymax-p.y) if ymax-ymin<.02 else 0
  moved.append((q-p).length);v.co=inv@q
 log['label_projection'].append({'object':o.name,'support':support if isinstance(support,str) else support.name,'projected_vertices':len(moved),'missed_vertices':miss,'gap_units':gap,'max_shift':max(moved,default=0)})
 bpy.context.view_layer.update()

# Pouch fabric shells are shaped by ring profiles; no scaled cube body.
carrier=worldtree('V02_front_textile_envelope');insert=worldtree('V02_front_multicurve_insert')
for side in [-1,1]:
 x=side*4.1;cy=-7.45;cz=47.4;o=bpy.data.objects['V02_utility_pouch_'+str(side)];verts=[];faces=[];N=20
 levels=[(-1.6,.66,.65),(-1.48,.90,.88),(-1.10,1,1),(.85,1,1),(1.35,.92,.92),(1.55,.76,.78)]
 for z,wx,dy in levels:
  for i in range(N):
   a=2*math.pi*i/N;cs=math.cos(a);sn=math.sin(a);xx=math.copysign(abs(cs)**.48,cs)*1.175*wx;yy=math.copysign(abs(sn)**.48,sn)*.80*dy
   if yy<0:yy-=.10*(1-(z/1.8)**2)
   verts.append((x+xx,cy+yy,cz+z))
 for j in range(len(levels)-1):
  for i in range(N):faces.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
 faces += [tuple(range(N-1,-1,-1)),tuple((len(levels)-1)*N+i for i in range(N))]
 replace_geometry(o,verts,faces,cloth,smooth=True)
 # Folded flap: back lip -> rounded crown -> hanging front, tapered lower corners.
 flap=bpy.data.objects['V02_pouch_flap_'+str(side)];rows=[(-6.92,48.85,1.03),(-7.3,49.08,1.14),(-8.10,48.96,1.19),(-8.43,48.63,1.18),(-8.48,48.02,1.04),(-8.45,47.88,.89)];v=[]
 for y,z,w in rows:
  for j in range(7):
   t=-1+j/3;v.append((x+t*w,y+.09*t*t,z-.04*t*t))
 fs=[(j*7+i,j*7+i+1,(j+1)*7+i+1,(j+1)*7+i) for j in range(len(rows)-1) for i in range(6)]
 replace_geometry(flap,v,fs,cloth,smooth=True);m=flap.modifiers.new('Flap cloth thickness','SOLIDIFY');m.thickness=.09
 bpy.context.view_layer.objects.active=flap;bpy.ops.object.modifier_apply(modifier=m.name)
 # Measure carrier surface at actual backing centre, orient assembly to its tangent plane.
 q,n=fit_front_point(carrier,x,47.4,.035)
 if q is None:raise RuntimeError('No carrier support under pouch '+str(side))
 theta=math.atan2(n.x,-n.y);pivot=Vector((x,-6.45,47.4));M=Matrix.Translation(q)@Matrix.Rotation(theta,4,'Z')@Matrix.Translation(-pivot)
 group=[o for o in bpy.data.objects if o.type=='MESH' and (o.name.startswith('V02_pouch_') or o.name.startswith('V02_utility_pouch_')) and (('_'+str(side)) in o.name)]
 # Explicit seam objects are numbered by creation order; assign them by physical side, not suffix.
 group=[o for o in group if 'pouch_seam' not in o.name]
 for seam in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('V02_pouch_seam')]:
  center=seam.matrix_world.translation.x
  if abs(center)<.01:center=sum((seam.matrix_world@v.co).x for v in seam.data.vertices)/len(seam.data.vertices)
  if center*side>0:group.append(seam)
 for item in group:apply_world(item,M)
 bpy.context.view_layer.update()
 # Two real hanging web straps, with their upper ends meeting carrier geometry.
 for dx in [-.57,.57]:
  bottom=M@Vector((x+dx,-6.57,46.0));mid=M@Vector((x+dx,-6.57,48.8));top,n2=fit_front_point(carrier,mid.x,50.45,.06)
  path('V04_pouch_attachment_'+str(side),[top,Vector((mid.x,mid.y,49.3)),mid,bottom],.38,web,thick=.08)
  # Short top bartacks visibly fix the webbing to the carrier.
  for dz in [-.11,.11]:path('V04_attachment_bartack',[(top.x-.16,top.y-.05,top.z+dz),(top.x+.16,top.y-.05,top.z+dz)],.025,thread,axis='Z',thick=.015)
 log['changes'].append({'assembly':'pouch '+str(side),'reason':'backing stood away from carrier and box body had no visible load path','tangent_rotation_deg':math.degrees(theta),'pivot_move_units':tuple(q-pivot),'parts_moved':len(group),'new_geometry':'profiled textile body, folded flap, two carrier-anchored straps'})

# Curved label support: the flat name patch had an air gap over the curved insert.
patch=bpy.data.objects['V02_id_patch'];coords=[patch.matrix_world@v.co for v in patch.data.vertices];yback=max(v.y for v in coords);inv=patch.matrix_world.inverted();count=0
for v,p in zip(patch.data.vertices,coords):
 q,n=fit_front_point(insert,p.x,p.z,.024)
 if q is None:continue
 q.y-=yback-p.y;v.co=inv@q;count+=1
bpy.context.view_layer.update();project_front_mesh(bpy.data.objects['V02_unit_mark'],'V02_id_patch',.014)
log['changes'].append({'assembly':'chest ID patch','reason':'flat patch stood away from multicurve insert','conformed_vertices':count})
# Terminal label reduced and repositioned onto the actual bezel, then conformed to it.
label=bpy.data.objects['V02_terminal_label'];pts=[label.matrix_world@v.co for v in label.data.vertices];centre=sum(pts,Vector())/len(pts);inv=label.matrix_world.inverted()
for v,p in zip(label.data.vertices,pts):
 q=centre+(p-centre)*.68;q.z-=.12;v.co=inv@q
project_front_mesh(label,'V02_terminal_case',.013)
for side in ['L','R']:project_front_mesh(bpy.data.objects['V02_knee_'+side+'_part_mark'],'V02_knee_'+side+'_anatomical_cup',.014)

# Rotate and place side-buckle frames to the side straps, not the camera-facing plane.
for side in [-1,1]:
 theta=side*math.radians(79);old=Vector((side*6.9,-2.5,50.15));target=Vector((side*7.30,-1.25,50.10));normal=Vector((side*.98,-.19,0));target+=normal*.12
 M=Matrix.Translation(target)@Matrix.Rotation(theta,4,'Z')@Matrix.Translation(-old)
 parts=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('V02_side_adjuster_'+str(side))]
 for o in parts:apply_world(o,M)
 log['changes'].append({'assembly':'side carrier buckle '+str(side),'rotation_deg':math.degrees(theta),'parts':len(parts)})

# Re-place knee adjusters on the actual strap-bearing surface. Work in world coordinates.
bodytree=worldtree('army_male_04_wehrmachtbody')
for side in [-1,1]:
 knee='L' if side>0 else 'R';cx=side*4.45;names=[o for o in bpy.data.objects if o.type=='MESH' and (o.name.startswith('V02_knee_'+knee+'_adjuster') or o.name.startswith('V02_knee_'+knee+'_strap_tail'))]
 for z in [20.0,17.4]:
  group=[]
  for o in names:
   p=sum((o.matrix_world@v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
   if (p.z>18.5)==(z>18.5):group.append(o)
  d=Vector((side*.82,-.572,0)).normalized();hit,n,f,dist=bodytree.ray_cast(Vector((cx,1.05,z)),d,10)
  if hit is None:raise RuntimeError('No calf contact')
  target=hit+d*.28;old=Vector((cx+side*2.8,-1.65,z));theta=math.atan2(d.x,-d.y);M=Matrix.Translation(target)@Matrix.Rotation(theta,4,'Z')@Matrix.Translation(-old)
  for o in group:apply_world(o,M)
  log['changes'].append({'assembly':'knee '+knee+' buckle '+str(z),'rotation_deg':math.degrees(theta),'parts':len(group)})

# Replace the sensor rail with a shell-conforming saddle and the box module with a tapered housing.
helmet=bpy.data.objects['army_male_04_stahlhelm_04_male'];ht=worldtree(helmet);old=bpy.data.objects['V03_helmet_sensor_housing'];centre=old.matrix_world.translation.copy();cx,cy,cz=centre
for o in list(bpy.data.objects):
 if o.name.startswith('V03_helmet_sensor_'):bpy.data.objects.remove(o,do_unlink=True)
vs=[]
for j in range(5):
 y=cy-1.1+j*.55
 for k in range(3):
  z=cz-.36+k*.36;hit,n,f,d=ht.ray_cast(Vector((-12,y,z)),Vector((1,0,0)),20)
  if hit is None:raise RuntimeError('Helmet saddle outside shell')
  vs.append(hit+Vector((-.055,0,0)))
fs=[(j*3+k,(j+1)*3+k,(j+1)*3+k+1,j*3+k+1) for j in range(4) for k in range(2)]
base=meshobj('V04_helmet_conformal_saddle',vs,fs,rubber,H,.16,.035)
# Tapered elliptical section module, aligned along the viewing direction (-Y).
v=[];f=[];N=16;levels=[(-.92,.73),(-.74,1),(.55,1),(.85,.68)]
for yy,scale in levels:
 for i in range(N):
  a=2*math.pi*i/N;v.append((cx+.42*scale*math.cos(a),cy+yy,cz+.44*scale*math.sin(a)))
for j in range(len(levels)-1):
 for i in range(N):f.append((j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N))
f.extend([tuple(range(N-1,-1,-1)),tuple((len(levels)-1)*N+i for i in range(N))]);module=meshobj('V04_helmet_optic_housing',v,f,metal,H,bevel=.035)
for p in module.data.polygons:p.use_smooth=True
# Mechanical bridge links the device foot to the curved saddle at two real stations.
for yy in [-.48,.38]:
 y=cy+yy;hit,n,fi,d=ht.ray_cast(Vector((-12,y,cz)),Vector((1,0,0)),20)
 points=[(hit.x-.10,y,cz),(cx+.30,y,cz)]
 # Closed rectangular bridge, with rounded edges; small and structurally located.
 a,b=points;lo=min(a[0],b[0]);hi=max(a[0],b[0]);vv=[(x,y+dy,cz+dz) for x in [lo,hi] for dy in [-.17,.17] for dz in [-.17,.17]];ff=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
 meshobj('V04_optic_mount_bridge',vv,ff,rubber,H,bevel=.055)
# Bezel and recessed lens are concentric, no floating square glass plate.
for name,radius,depth,y,ma in [('bezel',.30,.18,cy-.98,rubber),('lens',.22,.025,cy-1.077,lens)]:
 bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=radius,depth=depth,location=(cx,y,cz),rotation=(math.pi/2,0,0));o=bpy.context.object
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.name='V04_optic_'+name;o.data.materials.append(ma);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);bind(o,H)
log['changes'].append({'assembly':'helmet module','geometry':'curved shell saddle, two mount bridges, tapered section housing, circular bezel and recessed lens','reason':'flat rail bridged curved helmet and rectangular sensor lacked fitted base'})

# Refit pouch seams onto new fabric instead of leaving old straight stitches in the air.
for seam in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('V02_pouch_seam')]:
 pts=[seam.matrix_world@v.co for v in seam.data.vertices];side=1 if sum(p.x for p in pts)>0 else -1;target=bpy.data.objects['V02_utility_pouch_'+str(side)];t=worldtree(target);inv=seam.matrix_world.inverted()
 for v,p in zip(seam.data.vertices,pts):
  q,n,fi,d=t.find_nearest(p)
  if q is not None:
   if n.y>0:n=-n
   v.co=inv@(q+n*.018)

# Final static checks for actual supported pairs, world-space surfaces.
bpy.context.view_layer.update()
def distance_stats(name,support):
 o=bpy.data.objects[name];t=worldtree(support);ds=[]
 for v in o.data.vertices:
  hit,n,f,d=t.find_nearest(o.matrix_world@v.co)
  if hit is not None:ds.append(d)
 ds.sort();return {'object':name,'support':support,'min':min(ds) if ds else None,'median':ds[len(ds)//2] if ds else None,'p90':ds[int(.9*len(ds))] if ds else None}
for a,b in [('V02_id_patch','V02_front_multicurve_insert'),('V02_unit_mark','V02_id_patch'),('V02_terminal_label','V02_terminal_case'),('V02_knee_L_part_mark','V02_knee_L_anatomical_cup'),('V02_knee_R_part_mark','V02_knee_R_anatomical_cup'),('V02_pouch_backing_-1','V02_front_textile_envelope'),('V02_pouch_backing_1','V02_front_textile_envelope'),('V04_helmet_conformal_saddle','army_male_04_stahlhelm_04_male')]:log['mounts'].append(distance_stats(a,b))
checks=[]
for o in bpy.data.objects:
 if o.type!='MESH' or o.name=='Studio floor' or o.hide_render or o.name.startswith('PHYS_'):continue
 sums=[sum(g.weight for g in v.groups) for v in o.data.vertices];finite=all(all(math.isfinite(x) for x in v.co) for v in o.data.vertices);arm=next((m.object for m in o.modifiers if m.type=='ARMATURE'),None)
 checks.append({'object':o.name,'vertices':len(o.data.vertices),'unweighted':sum(x<1e-6 for x in sums),'bad_weight_sums':sum(abs(x-1)>1e-5 for x in sums),'max_influences':max([len([g for g in v.groups if g.weight>1e-7]) for v in o.data.vertices],default=0),'finite':finite,'rig':arm.name if arm else None})
log['weights']=checks;log['weight_summary']={'objects':len(checks),'unweighted':sum(a['unweighted'] for a in checks),'bad_sums':sum(a['bad_weight_sums'] for a in checks),'max_influences':max(a['max_influences'] for a in checks)}
log['open_issues']=['Knee tracking/contact at deep flex remains NOT approved; static mount correction does not fix patellar tracking.','Extreme-pose deformation of original clothing remains flagged.','Source VTA conflicts AU12/AU18 remain unresolved.','V03 texture atlas is out of date for changed V04 geometry; rebake required after final topology.','No GMod compilation/physics/gaze validation; no new headphones or glasses added to this human loadout.']
s['design_stage']='V04 mount/shape/contact refinement; new geometry means V03 atlas is not current. Deep-knee tracking and game tests pending.'
(O/'mounts_after.json').write_text(json.dumps(log,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(O/'human_mounts_v04.blend'),compress=True);print('V04_BUILT',log['weight_summary'],flush=True)
