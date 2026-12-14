import bpy,math,json,hashlib,sys
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[1];O=R/'design/v15';O.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
tags=args or ['male04_'+f+'_'+role for f in ['fg','orpo','army','sec'] for role in ['office','parade']]+['male07_fg_parade','male09_fg_parade']
def sha(x):return hashlib.sha256(repr(x).encode()).hexdigest()
def gs(o):return sha(([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],list(map(tuple,o.matrix_world)),[[tuple(d.uv) for d in u.data] for u in o.data.uv_layers],[[(g.group,g.weight) for g in v.groups] for v in o.data.vertices],[m.name if m else None for m in o.data.materials],[p.material_index for p in o.data.polygons]))
for tag in tags:
 ident,family,role=tag.split('_');source=f'design/v14/{family}_{role}.blend';bpy.ops.wm.open_mainfile(filepath=str(R/source));s=bpy.context.scene;rig=bpy.data.objects['male_04_rig'];report={'variant':tag,'source':source,'compiled':False,'identity':ident}
 unchanged={ob.name:gs(ob) for ob in bpy.data.objects if ob.type=='MESH' and ob.name!='Studio floor' and not ob.hide_render and ob.name not in ['V08_CAP_DEVICE_RIM','V08_CAP_DEVICE_ENAMEL']}
 if ident!='male04':
  n=ident[-2:];name=f'{n}_male_{n}'
  with bpy.data.libraries.load(str(R/'output/Groenner_SMD_workbench.blend'),link=False) as (a,b):
   assert name in a.objects,(name,[x for x in a.objects if 'male_0' in x][:20]);b.objects=[name]
  head=b.objects[0];s.collection.objects.link(head);head.hide_render=False;head.hide_set(False);sr=next(m.object for m in head.modifiers if m.type=='ARMATURE');world=head.matrix_world.copy();old=[world@v.co for v in head.data.vertices];nativebones={b.name:sr.matrix_world@b.matrix_local for b in sr.data.bones};targetbones={b.name:rig.matrix_world@b.matrix_local for b in rig.data.bones};changes=[]
  head.data=head.data.copy();weights={g.index:g.name for g in head.vertex_groups}
  for v,p in zip(head.data.vertices,old):
   q=Vector((0,0,0));tot=0
   for g in v.groups:
    if g.weight<1e-8:continue
    name=weights[g.group];assert name in nativebones and name in targetbones
    q+=(targetbones[name]@nativebones[name].inverted()@p)*g.weight;tot+=g.weight
   assert abs(tot-1)<1e-4;v.co=q/tot;changes.append((v.co-p).length)
  head.parent=None;head.matrix_world=Matrix.Identity(4)
  for m in head.modifiers:
   if m.type=='ARMATURE':m.object=rig
  original=bpy.data.objects['04_male_04'];bpy.data.objects.remove(original,do_unlink=True);unchanged.pop('04_male_04');head.name=f'{n}_male_{n}';head['source_smd']=f'male_{n}.smd';head['V15_identity']=ident;head['V15_bind_conversion']='Per-vertex weighted native bind -> common male04 garment bind. Original VTA retained separately; not integrated.'
  report['head']={'source':'output/Groenner_SMD_workbench.blend/'+head.name,'original_smd':f'decompiled/male{n}_dec/male_{n}.smd','vertices':len(head.data.vertices),'bind_conversion_max_vertex_distance':max(changes),'native_rig_not_reused':True,'common_body_and_gloves_retained':True,'native_hand_bind_not_used':True,'facial_flex_integrated':False}
  # Recenter original procedural preview iris after explicit bind conversion, preserving original face UV textures.
  for slotno,slot in enumerate(head.material_slots):
   if not slot.material or 'eyeball' not in slot.material.name.lower():continue
   ids={i for p in head.data.polygons if p.material_index==slotno for i in p.vertices};coords=[head.data.vertices[i].co for i in ids];center=(Vector(tuple(min(v[k] for v in coords) for k in range(3)))+Vector(tuple(max(v[k] for v in coords) for k in range(3))))/2;ma=slot.material.copy();slot.material=ma
   for node in ma.node_tree.nodes:
    if node.type=='MATH' and node.operation=='SUBTRACT' and node.inputs[0].is_linked:
     link=node.inputs[0].links[0]
     if link.from_node.type=='SEPXYZ' and link.from_socket.name in ['X','Z']:node.inputs[1].default_value=center[0 if link.from_socket.name=='X' else 2]
  # Native dependency armature is no longer part of this variant.
  if sr!=rig:bpy.data.objects.remove(sr,do_unlink=True)
  head.data.update();s['V15_head_object']=head.name
 else:s['V15_head_object']='04_male_04'
 rim=bpy.data.objects['V08_CAP_DEVICE_RIM'];enamel=bpy.data.objects['V08_CAP_DEVICE_ENAMEL'];front={o.name:[tuple(o.matrix_world@o.data.vertices[i].co) for i in range(4)] for o in [rim,enamel]};cap=bpy.data.objects['V07_CAP_CROWN_AND_BAND'];tree=BVHTree.FromPolygons([cap.matrix_world@v.co for v in cap.data.vertices],[tuple(p.vertices) for p in cap.data.polygons]);gaps=[];hits=[]
 # Sample the complete diamond support area, not just one central point.
 A,B,C,D=[Vector(p) for p in front[rim.name]]
 for j in range(13):
  for i in range(13):
   u=i/12;v=j/12;p=A*(1-u)*(1-v)+B*u*(1-v)+D*(1-u)*v+C*u*v
   hit,*_=tree.ray_cast(Vector((p.x,-20,p.z)),Vector((0,1,0)),40)
   if hit is not None:gaps.append(hit.y-p.y);hits.append(tuple(hit))
 assert len(gaps)>130,len(gaps)
 depth=max(.12,max(gaps)+.025)
 # Preserve the accepted front face EXACTLY, add thickness only backwards into the supporting cloth.
 for ob,thickness in [(rim,depth),(enamel,.065)]:
  inv=ob.matrix_world.inverted()
  for i in range(4):ob.data.vertices[i+4].co=inv@(Vector(front[ob.name][i])+Vector((0,thickness,0)))
  ob.data.update();assert [tuple(ob.matrix_world@ob.data.vertices[i].co) for i in range(4)]==front[ob.name]
  ob['V15_mount']='Accepted front preserved; thickened rear solid support penetrates cloth by >=0.025 model units at sampled rear support points.' if ob==rim else 'Accepted enamel face preserved; thicker inset backing.'
 report['badge']={'front_exactly_preserved':True,'rim_y_depth_units':depth,'enamel_y_depth_units':.065,'support_samples':len(gaps),'original_front_to_cap_y_gap_range':[min(gaps),max(gaps)],'rear_overlap_min_units':depth-max(gaps),'new_vertices_added':0,'original_rig_weights_and_uv_retained':True}
 for n,h in unchanged.items():assert gs(bpy.data.objects[n])==h,n
 report['other_visible_meshes_exactly_preserved']=len(unchanged);report['bones']=len(rig.data.bones);report['rank_objects']=sum(o.name.startswith('V10_RANK_') for o in bpy.data.objects);s['V15_identity']=ident;s['design_stage']='V15: thick supported cap diamond with exact accepted front. Distinct male07/09 heads explicitly rebound to common garment rig. New exports separate; not compiled.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/(tag+'.blend')),compress=True);(O/(tag+'_qa.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2))
 cam=s.camera
 def render(shot,pos,target,scale,w,h):
  cam.data.type='ORTHO';cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=str(O/f'{tag}_{shot}.png');bpy.ops.render.render(write_still=True);print('V15_RENDER',tag,shot,flush=True)
 if ident=='male04':
  if family=='fg':
   render('badge',(17,-80,77),(0,-3.5,72.15),3.2,1100,950)
   if role=='parade':render('badge_side',(60,-85,75),(0,-3.5,72.15),3.2,1100,950)
 else:
  render('upper',(25,-160,80),(0,0,59),34,1100,1100);render('full',(75,-230,92),(0,0,37),86,900,1250)
 print('V15_MASTER_COMPLETE',tag,json.dumps(report['badge']),flush=True)
print('V15_MASTERS_COMPLETE',flush=True)
