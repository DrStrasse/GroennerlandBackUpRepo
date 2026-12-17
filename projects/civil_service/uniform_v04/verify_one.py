from pathlib import Path
import bpy,json,sys,zipfile,hashlib,io,os,math
from mathutils import Vector,Euler
R=Path(__file__).resolve().parent;S=R/'source';sys.path.insert(0,str(S));from smd_io_v26 import read_smd
ident=os.environ['QA_MODEL'];pack=next(p for p in json.loads((R/'PACKS.json').read_text()) if p['model']==ident);row=next(p for p in json.loads((S/'ROSTER.json').read_text()) if p['id']==ident);mount=next(p for p in json.loads((R/'CAP_MOUNT_QA.json').read_text()) if p['sex']==row['sex'])
def world(d):
 out={}
 def at(i):
  if i not in out:
   v=d['frames'][0][i];m=Euler(v[3:6],'XYZ').to_matrix().to_4x4();m.translation=Vector(v[:3]);par=d['nodes'][i][1];out[i]=at(par)@m if par>=0 else m
  return out[i]
 for i in d['nodes']:at(i)
 return {d['nodes'][i][0]:out[i] for i in d['nodes']}
def hashmesh(o,uv=True):
 me=o.data;me.calc_loop_triangles();values=([tuple(v.co) for v in me.vertices],[tuple(p.vertices) for p in me.polygons],[(g.name,g.index) for g in o.vertex_groups],[[(g.group,g.weight) for g in v.groups] for v in me.vertices],[tuple(n.vector) for n in me.corner_normals],list(o.matrix_world))
 if uv:values+=([[tuple(u.uv) for u in lay.data] for lay in me.uv_layers],)
 return hashlib.sha256(repr(values).encode()).hexdigest()
def matrules(o):
 out=[]
 for slot in o.material_slots:
  m=slot.material
  if not m:out.append(None);continue
  nodes=[]
  if m.use_nodes:
   for n in m.node_tree.nodes:
    inputs=[]
    for i in n.inputs:
     if not hasattr(i,'default_value'):continue
     v=i.default_value
     if isinstance(v,(float,int,bool,str)):inputs.append((i.name,v))
     else:
      try:inputs.append((i.name,tuple(v)))
      except TypeError:pass
    image=hashlib.sha256(n.image.packed_file.data).hexdigest() if n.type=='TEX_IMAGE' and n.image and n.image.packed_file else None
    nodes.append((n.name,n.type,inputs,image))
   links=[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links]
  else:links=[]
  out.append((m.name,nodes,links))
 return hashlib.sha256(repr(out).encode()).hexdigest()
oldzip=R/'baseline_v03/modelpacks'/(ident+'_uniform_v03.zip');newzip=R/'modelpacks'/pack['archive'];assert hashlib.sha256(newzip.read_bytes()).hexdigest()==pack['sha256']
with zipfile.ZipFile(oldzip) as old,zipfile.ZipFile(newzip) as new:
 assert new.testzip() is None;assert set(old.namelist()).issubset(new.namelist());unchanged_entries=[];changed_smd=[];smd_count=0
 for name in old.namelist():
  if name.endswith('.blend'):continue
  previous=old.read(name);current=new.read(name)
  if name.startswith('draft/') and name.endswith('.smd'):
   smd_count+=1;assert current.split(b'\ntriangles\n',1)[0]==previous.split(b'\ntriangles\n',1)[0],(ident,name,'native header')
  allowed=name.startswith('draft/') and ('_party_' in name or name.endswith('_hat_party.smd'))
  if allowed:
   changed_smd.append(name)
   if not name.endswith('_hat_party.smd'):
    text=current.decode();assert 'party_print_'+ident in text;assert '_emblem_silver\n' not in text and '_emblem_inlay\n' not in text
  else:assert current==previous,(ident,name,'unauthorized source change');unchanged_entries.append(name)
 entry=next(n for n in old.namelist() if n.endswith('.blend'));tmp=R/'checks'/(ident+'_old.blend');tmp.write_bytes(old.read(entry));newtemp=R/'checks'/(ident+'_new.blend');newtemp.write_bytes(new.read(entry))
 for style in ['band1','band2']:
  name='party_print_'+ident+'_'+style;assert new.read('textures/'+name+'.png')==(R/'textures'/(name+'.png')).read_bytes();assert new.read('materials/models/gr/uniform_v04/'+name+'.vtf')==(R/'materials/models/gr/uniform_v04'/(name+'.vtf')).read_bytes()
bpy.ops.wm.open_mainfile(filepath=str(tmp));oldobjects={};oldcaps={};oldbands={};oldcollections={n:sorted(o.name for o in bpy.data.collections[n].objects) for n in bpy.context.scene['variant_collections']}
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 if o.name.startswith('Exact_state_crest_'):continue
 if o.name.startswith('v05_state_crest'):oldcaps[o.name]=([v.co.copy() for v in o.data.vertices],matrules(o));continue
 if o.name.startswith('RIGHT_arm_cloth_band'):oldbands[o.name]=hashmesh(o,False);continue
 oldobjects[o.name]=(hashmesh(o),matrules(o))
bpy.ops.wm.open_mainfile(filepath=str(newtemp));s=bpy.context.scene;cols=[bpy.data.collections[n] for n in s['variant_collections']];assert len(cols)==pack['variant_count'];assert sum(not c.hide_render for c in cols)==1 and not bpy.data.collections['fg_trousers'].hide_render
assert all((hashmesh(bpy.data.objects[n]),matrules(bpy.data.objects[n]))==h for n,h in oldobjects.items()),ident
assert all(hashmesh(bpy.data.objects[n],False)==h for n,h in oldbands.items()),ident
W=world(read_smd(S/row['head']));base=world(read_smd(S/'assets'/('male04_head.smd' if row['sex']=='male' else 'female01_head.smd')));T=W['ValveBiped.Bip01_Head1']@base['ValveBiped.Bip01_Head1'].inverted();origin=T@Vector(mount['old_origin']);delta=T.to_3x3()@Vector(mount['delta']);scale=mount['scale_change'];maxerr=0
for name,(verts,materialhash) in oldcaps.items():
 o=bpy.data.objects[name];assert matrules(o)==materialhash
 for v,old in zip(o.data.vertices,verts):maxerr=max(maxerr,(v.co-(origin+(old-origin)*scale+delta)).length)
assert maxerr<1e-5
for c in cols:
 objects=list(c.objects);assert not any(o.name.startswith(('Exact_state_crest_','Breast_pocket_','Pocket_button_','Lower_horizontal_welt_')) for o in objects);assert sum(o.name.startswith('Closure_button_') for o in objects)==6;assert sum(o.name.startswith('Raised_front_closure') for o in objects)==1
 if c.name.startswith('party'):
  band=next(o for o in objects if o.name.startswith('RIGHT_arm_cloth_band'));assert len(band.data.materials)==2;assert band.data.uv_layers.active.name=='Printed_state_UV';m=band.material_slots[1].material;bsdf=m.node_tree.nodes.get('Principled BSDF');assert bsdf.inputs['Metallic'].default_value==0 and bsdf.inputs['Alpha'].default_value==1 and not bsdf.inputs['Alpha'].is_linked
  tx=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE');assert tx.image.packed_file and tx.image.size[:]==(2048,1024);assert m['emblem_is_printed_diffuse'];expected=[n for n in oldcollections[c.name] if not n.startswith('Exact_state_crest_')];assert sorted(o.name for o in objects)==expected
 else:assert sorted(o.name for o in objects)==oldcollections[c.name]
# Re-render the delivered scene, not the pre-save scene, for every model.
option='party_trousers_A_band2'
for c in cols:c.hide_render=c.hide_viewport=(c.name!=option)
a=W['ValveBiped.Bip01_R_UpperArm'].translation;e=W['ValveBiped.Bip01_R_Forearm'].translation;target=a.lerp(e,.64);cam=s.camera;cam.location=target+Vector((-100,-18,8));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=13;s.render.resolution_x=s.render.resolution_y=520;s.cycles.samples=12;s.cycles.use_denoising=False;s.render.filepath=str(R/'visuals'/(ident+'_delivered_print.png'));bpy.ops.render.render(write_still=True)
tmp.unlink();newtemp.unlink();record={'model':ident,'configurations':len(cols),'archive_crc_sha256':'PASS','all_unmodified_original_entries_byte_identical':len(unchanged_entries),'native_smd_headers':smd_count,'only_allowed_party_smds_reexported':len(changed_smd),'untouched_objects_geometry_normals_UV_weights_materials':len(oldobjects),'party_band_geometry_and_normals_unchanged':True,'no_separate_band_emblem_geometry':True,'opaque_nonmetallic_printed_diffuse':True,'cap_rigid_uniform_scale_and_translation_error_su':maxerr,'all200_previous_outfit_choices_preserved':True,'game_accepted':False};(R/'checks'/(ident+'.json')).write_text(json.dumps(record,indent=2));print('VERIFIED_MODEL',ident,flush=True)
