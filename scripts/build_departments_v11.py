"""Independent departmental copies of author human uniform; actual Blender meshes and renders."""
import bpy,bmesh,json,math,sys,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
ROOT=Path('/home/user');O=ROOT/'design/v11';O.mkdir(exist_ok=True)
CONFIG={
 'FG':{'label':'Жандармерия','cloth':(.047,.064,.051),'collar':(.018,.025,.020),'accent':(.48,.017,.023),'band':(.115,.012,.017)},
 'ORPO':{'label':'Полиция Порядка','cloth':(.020,.065,.043),'collar':(.010,.026,.021),'accent':(.09,.34,.58),'band':(.025,.105,.145)},
 'ARMY':{'label':'Пехота','cloth':(.060,.085,.069),'collar':(.018,.032,.026),'accent':(.65,.45,.045),'band':(.065,.068,.027)},
 'SEC':{'label':'Гестапо / Комитет','cloth':(.009,.014,.019),'collar':(.006,.009,.013),'accent':(.025,.16,.26),'band':(.012,.045,.080)}
}
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
FAMILIES=[args[0]] if args else list(CONFIG)
ROLES=[args[1]] if len(args)>1 else ['office','parade']
def make_mat(name,c,metal=0,rough=.82):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
for family in FAMILIES:
 for role in ROLES:
  bpy.ops.wm.open_mainfile(filepath=str(ROOT/f'design/v10/human_{role}.blend'))
  C=CONFIG[family];tag=f'{family.lower()}_{role}';report={'family':family,'role':role,'label':C['label'],'removed':[],'additions':[]}
  s=bpy.context.scene;rig=bpy.data.objects['male_04_rig'];tunic=bpy.data.objects['04_tunic'];pants=bpy.data.objects['04_pants_slacks']
  for p in rig.pose.bones:p.rotation_euler=(0,0,0)
  bpy.context.view_layer.update()
  # Remove, do not merely hide, the two unsupported old cord ends at the throat.
  for ob in list(bpy.data.objects):
   if ob.name.startswith('V05_collar_edge'):report['removed'].append({'name':ob.name,'vertices':len(ob.data.vertices)});bpy.data.objects.remove(ob,do_unlink=True)
  c=tuple(v*(.72 if role=='parade' else 1) for v in C['cloth'])
  mats={'cloth':make_mat('V11_'+tag+'_cloth',c),'collar':make_mat('V11_'+tag+'_collar',C['collar']),'accent':make_mat('V11_'+tag+'_department_piping',C['accent']),'band':make_mat('V11_'+tag+'_cap_band',C['band'])}
  # Material replacement only on cloth slots, preserving skin, visor, leather, ribbons and author rank colors.
  for ob in bpy.data.objects:
   if ob.type!='MESH' or ob.name.startswith('V10_RANK_'):continue
   for sl in ob.material_slots:
    m=sl.material
    if not m:continue
    n=m.name
    if n.startswith(('V05_office_slate_green','V05_parade_graphite_green','V05_cap_cloth')):sl.material=mats['cloth']
    elif n.startswith('V06_collar_and_cuffs'):sl.material=mats['band'] if ob.name=='V07_CAP_CROWN_AND_BAND' else mats['collar']
  cache={}
  def surface(ob):
   if ob.name not in cache:
    ob.data.calc_loop_triangles();vs=[ob.matrix_world@v.co for v in ob.data.vertices];ts=[tuple(t.vertices) for t in ob.data.loop_triangles];tree=BVHTree.FromPolygons(vs,ts,all_triangles=True);cache[ob.name]=(tree,vs,ts,{g.index:g.name for g in ob.vertex_groups})
   return cache[ob.name]
  def attach(ob,src):
   tree,vs,ts,names=surface(src);ob.vertex_groups.clear()
   for v in ob.data.vertices:
    hit,no,idx,dist=tree.find_nearest(ob.matrix_world@v.co);ids=ts[idx];w=barycentric_transform(hit,*[vs[i] for i in ids],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)));w=[max(0,a) for a in w];tot=sum(w);ws={}
    for vi,f in zip(ids,w):
     for g in src.data.vertices[vi].groups:
      nm=names[g.group];ws[nm]=ws.get(nm,0)+g.weight*f/tot
    best=[(n,a) for n,a in sorted(ws.items(),key=lambda p:-p[1])[:3] if a>1e-8];tot=sum(a for n,a in best)
    for n,a in best:(ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add([v.index],a/tot,'REPLACE')
   for mod in list(ob.modifiers):
    if mod.type=='ARMATURE':ob.modifiers.remove(mod)
   mod=ob.modifiers.new('V11_Source_skeleton','ARMATURE');mod.object=rig
  def mesh(name,vs,fs,material,src):
   me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();me.materials.append(material);uv=me.uv_layers.new(name='UVMap')
   for p in me.polygons:
    for i,li in enumerate(p.loop_indices):uv.data[li].uv=((i==1 or i==2)*1.,(i>=2)*1.)
   ob=bpy.data.objects.new(name,me);s.collection.objects.link(ob);attach(ob,src);report['additions'].append(name);return ob
  # Thin, surface-sampled trouser stripes. Every edge is fitted separately; no straight floating rods.
  tree,*_=surface(pants)
  for side in [-1,1]:
   vs=[];fs=[]
   for j in range(113):
    z=4.1+(39.0-4.1)*j/112
    for y in [-.09,.09]:
     hit,no,idx,dist=tree.ray_cast(Vector((side*30,y,z)),Vector((-side,0,0)),30)
     if hit is None:raise RuntimeError(('pants side missing',side,z))
     vs.append(tuple(hit+Vector((side*.035,0,0))))
    if j:fs.append((2*j-2,2*j-1,2*j+1,2*j))
   ob=mesh(f'V11_{family}_trouser_piping_{side}',vs,fs,mats['accent'],pants)
   # Keep the single-sided cloth strip visible from the outside, with reliable winding.
   bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
  # Tailored cuff edging follows a cross-section of the actual sleeve.
  tree,*_=surface(tunic)
  for side in ['L','R']:
   b=rig.data.bones[f'ValveBiped.Bip01_{side}_Forearm'];a=rig.matrix_world@b.head_local;e=rig.matrix_world@rig.data.bones[f'ValveBiped.Bip01_{side}_Hand'].head_local;axis=(e-a).normalized();u=Vector((0,-1,0));u=(u-axis*u.dot(axis)).normalized();v=axis.cross(u);vs=[];fs=[]
   for j in range(49):
    ang=2*math.pi*j/48;d=u*math.cos(ang)+v*math.sin(ang)
    for t in [.80,.815]:
     center=a+(e-a)*t;h,no,idx,dist=tree.ray_cast(center,d,6)
     if h is None:raise RuntimeError(('cuff missing',side,j))
     vs.append(tuple(h+d*.035))
    if j:fs.append((2*j-2,2*j-1,2*j+1,2*j))
   mesh(f'V11_{family}_cuff_piping_{side}',vs,fs,mats['accent'],tunic)
  # Preserve and fit the author's actual long MP armband, rather than replacing it with a short ring.
  if family=='FG':
   with bpy.data.libraries.load(str(ROOT/'groenner_output/AGroenner_workbench.blend'),link=False) as (a,b):
    matches=[n for n in a.objects if n.lower()=='mp_armband'];assert len(matches)==1,matches;b.objects=matches
   arm=b.objects[0];s.collection.objects.link(arm);arm.name='V11_FG_LONG_MP_ARMBAND';arm.parent=None;arm.hide_render=False;arm.hide_set(False)
   # Original body and current human share model coordinates. Refit radially against sleeve, keeping silhouette and UV artwork.
   points=[arm.matrix_world@v.co for v in arm.data.vertices];armtree=BVHTree.FromPolygons(points,[tuple(p.vertices) for p in arm.data.polygons]);mean=sum(points,Vector())/len(points);side='L' if mean.x>0 else 'R';bone=rig.data.bones[f'ValveBiped.Bip01_{side}_UpperArm'];a=rig.matrix_world@bone.head_local;e=rig.matrix_world@rig.data.bones[f'ValveBiped.Bip01_{side}_Forearm'].head_local;axis=e-a;gaps=[]
   for vert,p in zip(arm.data.vertices,points):
    t=max(0,min(1,(p-a).dot(axis)/axis.length_squared));center=a+axis*t;d=p-center;d-=axis.normalized()*d.dot(axis.normalized());d.normalize();hit,no,idx,dist=tree.ray_cast(center,d,8)
    if hit is None:raise RuntimeError(('armband sleeve missing',vert.index))
    outside,*_=armtree.ray_cast(center+d*12,-d,24)
    thickness=max(0,min(.09,(outside-p).dot(d))) if outside else 0
    offset=.16-thickness
    vert.co=arm.matrix_world.inverted()@(hit+d*offset);gaps.append(offset)
   attach(arm,tunic);report['additions'].append(arm.name);report['mp_armband']={'source':'author AGroenner MP_Armband mesh and UV/material','vertices':len(arm.data.vertices),'radial_offset_range':[min(gaps),max(gaps)],'original_shell_thickness_preserved_up_to':.09,'note':'Long shoulder-to-upper-arm original shape; not a narrow band. Radial fitting is not full collision proof.'}
  for ob in bpy.data.objects:
   if ob.name.startswith('V10_RANK_'):
    vis=ob.get('family')==family and ob.get('rank_id')==(9 if role=='parade' else 6);ob.hide_render=not vis;ob.hide_set(not vis);ob['source_bodygroup']=f'epaulette_{ob.get("rank_id",0):02d}';ob['source_bodygroup_pair']=True
  text=bpy.data.texts.new('V11_SWITCH_RANK.py');text.write('import bpy\nFAMILY='+repr(family)+'\nRANK=6\nassert 0 <= RANK <= 16\nfor o in bpy.data.objects:\n if o.name.startswith("V10_RANK_"):\n  show=o.get("family")==FAMILY and o.get("rank_id")==RANK\n  o.hide_render=not show\n  o.hide_set(not show)\n')
  s['V11_department']=family;s['V11_stage']='Departmental working copy; removed throat cord artifacts. Source export candidates separate, compilation/runtime not verified.'
  report['bone_count']=len(rig.data.bones);report['rank_objects']=len([o for o in bpy.data.objects if o.name.startswith('V10_RANK_')]);report['render_rank']=9 if role=='parade' else 6
  # Weight audit covers body and new details; source faces/shapekeys are untouched.
  qa={'unweighted':0,'more_than_3_weights':0,'bad_sums':0,'new_zero_area':0,'new_missing_uv':[]}
  for ob in bpy.data.objects:
   if ob.type!='MESH' or ob.name=='Studio floor':continue
   for vert in ob.data.vertices:
    ws=[g.weight for g in vert.groups if g.weight>1e-7];qa['unweighted']+=not bool(ws);qa['more_than_3_weights']+=len(ws)>3;qa['bad_sums']+=bool(ws) and abs(sum(ws)-1)>1e-5
   if ob.name in report['additions']:
    ob.data.calc_loop_triangles();qa['new_zero_area']+=sum(t.area<1e-10 for t in ob.data.loop_triangles)
    if not ob.data.uv_layers:qa['new_missing_uv'].append(ob.name)
  report['qa']=qa
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(O/(tag+'.blend')),compress=True)
  (O/(tag+'_build.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2))
  s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_simplify=True;s.cycles.texture_limit='1024';s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
  cam=s.camera;cam.data.type='ORTHO'
  shots=[('full',(75,-230,92),(0,0,37),86,850,1150),('upper',(25,-160,80),(0,0,59),34,1100,1100)]
  if family=='FG':shots.append(('mp_side',(-140,-130,84),(-7,0,57),26,1100,1000))
  if family=='ARMY' and role=='office':shots.append(('neck_clean',(0,-100,64.5),(0,-1,62.7),6.5,900,700))
  for name,pos,target,scale,w,h in shots:
   cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(O/(tag+'_'+name+'.png'));bpy.ops.render.render(write_still=True);print('V11_RENDER',tag,name,flush=True)
  print('V11_VARIANT_COMPLETE',tag,json.dumps(qa),flush=True)
print('V11_DEPARTMENTS_COMPLETE',flush=True)
