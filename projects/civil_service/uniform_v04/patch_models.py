from pathlib import Path
import bpy,json,zipfile,sys,hashlib,shutil,math,subprocess,statistics,gzip
from mathutils import Vector,Euler
R=Path(__file__).resolve().parent;S=R/'source';sys.path.insert(0,str(S));from smd_io_v26 import read_smd,header
mount={r['sex']:r for r in json.loads((R/'CAP_MOUNT_QA.json').read_text())};roster={r['id']:r for r in json.loads((S/'ROSTER.json').read_text())};packs=json.loads((S/'PACKS.json').read_text());(R/'modelpacks').mkdir(exist_ok=True);(R/'visuals').mkdir(exist_ok=True);(R/'checks').mkdir(exist_ok=True);results=json.loads((R/'PACKS.json').read_text()) if (R/'PACKS.json').exists() and not __import__('os').environ.get('ONLY_MODEL') else []
done={p['model'] for p in results if (R/'modelpacks'/p['archive']).exists() and hashlib.sha256((R/'modelpacks'/p['archive']).read_bytes()).hexdigest()==p['sha256']}
results=[p for p in results if p['model'] in done]
def world(d):
 out={}
 def at(i):
  if i not in out:
   v=d['frames'][0][i];m=Euler(v[3:6],'XYZ').to_matrix().to_4x4();m.translation=Vector(v[:3]);p=d['nodes'][i][1];out[i]=at(p)@m if p>=0 else m
  return out[i]
 for i in d['nodes']:at(i)
 return {d['nodes'][i][0]:out[i] for i in d['nodes']}
def fingerprint(o,with_material=True):
 me=o.data;h=hashlib.sha256();h.update(repr((tuple(o.matrix_world),[(tuple(v.co),[(g.group,g.weight) for g in v.groups]) for v in me.vertices],[(tuple(p.vertices),p.material_index) for p in me.polygons],[[tuple(u.uv) for u in lay.data] for lay in me.uv_layers],[(m.type,tuple(m.offset) if m.type=='ARRAY' else '') for m in o.modifiers])).encode())
 if with_material:h.update(str([m.name if m else None for m in o.data.materials]).encode())
 return h.hexdigest()
def render(s,name,target,offset,scale,dim=(600,600)):
 cam=s.camera;cam.location=target+offset;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=dim;s.cycles.samples=12;s.cycles.use_denoising=False;s.render.filepath=str(R/'visuals'/(name+'.png'));bpy.ops.render.render(write_still=True)
def export(path,objects,rig,d):
 ids={n:i for i,(n,par) in d['nodes'].items()};dg=bpy.context.evaluated_depsgraph_get();count=0
 with path.open('w') as f:
  f.write('\n'.join(header(d))+'\ntriangles\n')
  for o in objects:
   ev=o.evaluated_get(dg);me=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg);me.calc_loop_triangles();uv=me.uv_layers.active;gn={g.index:g.name for g in o.vertex_groups}
   for t in me.loop_triangles:
    # Material override slots survive mesh deduplication, as in the delivered Blend.
    mat=o.material_slots[t.material_index].material;f.write(mat.name.replace(' ','_')+'\n');count+=1
    for vi,li in zip(t.vertices,t.loops):
     v=me.vertices[vi];p=o.matrix_world@v.co;n=(o.matrix_world.to_3x3()@me.corner_normals[li].vector).normalized();u=uv.data[li].uv;ww=[(ids[gn[g.group]],g.weight) for g in v.groups if gn[g.group] in ids and g.weight>1e-7];ww=sorted(ww,key=lambda x:-x[1])[:3];total=sum(w for i,w in ww);assert total>0;f.write(str(ww[0][0])+' '+' '.join(f'{x:.6f}' for x in (*p,*n,*u))+' '+str(len(ww))+' '+' '.join(str(i)+' '+f'{w/total:.8f}' for i,w in ww)+'\n')
   ev.to_mesh_clear()
  f.write('end\n')
 return count
for pack in packs:
 ident=pack['model'];row=roster[ident]
 if ident in done:continue
 if __import__('os').environ.get('ONLY_MODEL') and ident!=__import__('os').environ['ONLY_MODEL']:continue
 src=R/'baseline_v03/modelpacks'/pack['archive'];work=R/(ident+'_work.blend')
 with zipfile.ZipFile(src) as z:entry=next(n for n in z.namelist() if n.endswith('.blend'));work.write_bytes(z.read(entry))
 bpy.ops.wm.open_mainfile(filepath=str(work));s=bpy.context.scene;rig=next(o for o in s.objects if o.type=='ARMATURE');d=read_smd(S/row['head']);W=world(d);base=world(read_smd(S/'assets'/('male04_head.smd' if row['sex']=='male' else 'female01_head.smd')));T=W['ValveBiped.Bip01_Head1']@base['ValveBiped.Bip01_Head1'].inverted();delta=T.to_3x3()@Vector(mount[row['sex']]['delta']);origin_world=T@Vector(mount[row['sex']]['old_origin']);capscale=mount[row['sex']]['scale_change'];cols=[bpy.data.collections[n] for n in s['variant_collections']];preserved={};old_band_geometry={};oldcap={};deleted=[];matcache={};modded_meshes=set();uv_meshes=set();partycols=[]
 for c in cols:
  for o in c.objects:
   if o.type!='MESH':continue
   if o.name.startswith('Exact_state_crest_'):continue
   if o.name.startswith('v05_state_crest'):oldcap[o.name]=[v.co.copy() for v in o.data.vertices];continue
   if o.name.startswith('RIGHT_arm_cloth_band') and c.name.startswith('party'):old_band_geometry[o.name]=[tuple(v.co) for v in o.data.vertices];continue
   preserved[o.name]=fingerprint(o)
 for c in cols:
  if not c.name.startswith('party'):continue
  partycols.append(c.name);style=c.name.rsplit('_',1)[1]
  for o in list(c.objects):
   if o.name.startswith('Exact_state_crest_'):deleted.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
   elif o.name.startswith('v05_state_crest'):
    if o.data.as_pointer() not in modded_meshes:
     for v in o.data.vertices:v.co=origin_world+(v.co-origin_world)*capscale+delta
     o.data.update();modded_meshes.add(o.data.as_pointer())
    o['mount_v04']='Rigid close fit: uniform scale0.86 from V03 plus translation, contour and plane preserved'
  band=next(o for o in c.objects if o.name.startswith('RIGHT_arm_cloth_band'));band.data=band.data.copy();me=band.data
  if style not in matcache:
   a=W['ValveBiped.Bip01_R_UpperArm'].translation;e=W['ValveBiped.Bip01_R_Forearm'].translation;axis=(e-a).normalized();forward=Vector((0,-1,0));forward=(forward-axis*forward.dot(axis)).normalized();u=axis.cross(forward).normalized();direction=Vector(band['state_emblem_radial_direction']) if style=='band2' else forward;center_u=.5+math.atan2(direction.dot(u),direction.dot(forward))/math.tau;stations=[(v.co-a).dot(axis) for v in me.vertices];height=max(stations)-min(stations);radii=[(v.co-a-axis*(v.co-a).dot(axis)).length for v in me.vertices];circumference=2*math.pi*statistics.median(radii);hh=height*.79 if style=='band2' else 1.9;region=json.loads((S/'references/state_symbol_trace_from_train.json').read_text())['regions']['crest'];cw,ch=region['crop_px'][2:];name='party_print_'+ident+'_'+style;layout={'name':name,'center_u':.5,'center_v':.5,'width_u':hh*(cw-1)/(ch-1)/height,'height_v':hh/height,'height_su':hh,'circumference_su':circumference,'model':ident,'band_style':style}
   subprocess.run(['/usr/local/bin/python',str(R/'paint_band_texture.py')],input=json.dumps(layout),text=True,check=True,capture_output=True)
   material=band.material_slots[0].material.copy();material.name=name;image=bpy.data.images.load(str(R/'textures'/(name+'.png')),check_existing=True);image.alpha_mode='NONE';image.pack();tex=material.node_tree.nodes.new('ShaderNodeTexImage');tex.image=image;tex.interpolation='Linear';tex.extension='REPEAT';material.node_tree.links.new(tex.outputs['Color'],material.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);material['emblem_is_printed_diffuse']=True;matcache[style]=material
  base_material=band.material_slots[0].material
  a=W['ValveBiped.Bip01_R_UpperArm'].translation;e=W['ValveBiped.Bip01_R_Forearm'].translation;axis=(e-a).normalized();forward=Vector((0,-1,0));forward=(forward-axis*forward.dot(axis)).normalized();direction=Vector(band['state_emblem_radial_direction']) if style=='band2' else forward;tangent=axis.cross(direction).normalized();stations=[(v.co-a).dot(axis) for v in me.vertices];height=max(stations)-min(stations);center=a+axis*((min(stations)+max(stations))/2)
  # Direct planar UV projection of the drawing onto the outer cloth surface.
  # Restrict the image material to that hemisphere, so no back-side duplicate.
  near=[v.co for v in me.vertices if abs((v.co-center).dot(axis))<height*.22];us=[(p-center).dot(tangent) for p in near];center+=tangent*((min(us)+max(us))/2)
  uv=me.uv_layers.new(name='Printed_state_UV');me.uv_layers.active=uv;uv.active_render=True
  for loop in me.loops:
   point=me.vertices[loop.vertex_index].co-center;uv.data[loop.index].uv=(.5+point.dot(tangent)/height,.5-point.dot(axis)/height)
  me.materials.clear();me.materials.append(base_material);me.materials.append(matcache[style])
  for i,slot in enumerate(band.material_slots):slot.link='OBJECT';slot.material=base_material if i==0 else matcache[style]
  for poly in me.polygons:
   midpoint=sum((me.vertices[i].co for i in poly.vertices),Vector())/len(poly.vertices);t=(midpoint-a).dot(axis);rad=midpoint-(a+axis*t);poly.material_index=1 if rad.dot(direction)>0 else 0
  band['state_mark_v04']='Opaque clean printed texture on existing band UV; no relief geometry';band['party_band_style']=style
 # Exact scope checks before saving. Only party cap pins, party band material
 # and UV seam, and removed party reliefs may differ.
 assert all(fingerprint(bpy.data.objects[n])==h for n,h in preserved.items())
 assert all([tuple(v.co) for v in bpy.data.objects[n].data.vertices]==old for n,old in old_band_geometry.items())
 caperror=max((v.co-(origin_world+(old-origin_world)*capscale+delta)).length for n,vs in oldcap.items() for v,old in zip(bpy.data.objects[n].data.vertices,vs));assert caperror<1e-5
 for c in cols:
  assert not any(o.name.startswith(('Exact_state_crest_','Breast_pocket_','Pocket_button_','Lower_horizontal_welt_')) for o in c.objects)
  assert sum(o.name.startswith('Closure_button_') for o in c.objects)==6
 for c in cols:c.hide_render=c.hide_viewport=(c.name!='fg_trousers')
 s['stage']='V04: close-fitting rigid cap pin and clean printed party band. No other design edits.';bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(work),compress=True)
 new=R/'modelpacks'/(ident+'_uniform_v04.zip');changed_smd=0
 with zipfile.ZipFile(src) as z,zipfile.ZipFile(new,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as out:
  for info in z.infolist():
   if info.filename==entry:out.write(work,entry)
   elif info.filename.startswith('draft/') and ('_party_' in info.filename or info.filename.endswith('_hat_party.smd')):
    family=info.filename.endswith('_hat_party.smd')
    if family:c=next(c for c in cols if c.name.startswith('party'))
    else:
     key=Path(info.filename).stem[len(ident)+1:];c=next(c for c in cols if c.name==key)
    for cc in cols:cc.hide_render=cc.hide_viewport=(cc!=c)
    items=[o for o in c.objects if o.type=='MESH' and (bool(o.get('is_hat')) if family else not o.get('is_hat') and not o.name.startswith('Original_head_unremeshed'))]
    bpy.context.view_layer.update();temp=R/'export_current.smd';export(temp,items,rig,d);out.write(temp,info.filename);temp.unlink();changed_smd+=1
   else:
    with z.open(info) as inp,out.open(info.filename,'w',force_zip64=True) as dest:shutil.copyfileobj(inp,dest)
  for style in ['band1','band2']:
   name='party_print_'+ident+'_'+style;out.write(R/'textures'/(name+'.png'),'textures/'+name+'.png')
   for ext in ['.vmt','.vtf']:out.write(R/'materials/models/gr/uniform_v04'/(name+ext),'materials/models/gr/uniform_v04/'+name+ext)
 with zipfile.ZipFile(new) as z:assert z.testzip() is None
 result={'model':ident,'sex':row['sex'],'variant_count':len(cols),'archive':new.name,'bytes':new.stat().st_size,'sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'changed_party_smds':changed_smd,'removed_relief_objects':len(deleted),'unchanged_other_objects':len(preserved),'all_other_geometry_materials_weights_uv_unchanged':True,'party_band_vertices_unchanged':True,'rigid_cap_mount_max_error_su':caperror,'cap_uniform_scale_relative_to_v03':capscale,'party_print_textures':list(m.name for m in matcache.values())};results.append(result);(R/'PACKS.json').write_text(json.dumps(results,indent=2));work.unlink()
 # Source-review images; final QA will reopen the archive and check again.
 for style in ['band1','band2']:
  option='party_trousers_A_'+style
  for c in cols:c.hide_render=c.hide_viewport=(c.name!=option)
  a=W['ValveBiped.Bip01_R_UpperArm'].translation;e=W['ValveBiped.Bip01_R_Forearm'].translation;offset=Vector((-100,-18,8)) if style=='band2' else Vector((-25,-100,4));render(s,ident+'_'+style+'_printed_band',a.lerp(e,.64),offset,13)
 for c in cols:c.hide_render=c.hide_viewport=(c.name!='party_trousers_A_band2')
 ref=mount[row['sex']];origin=T@Vector(ref['new_origin']);front=(T.to_3x3()@Vector(ref['basis_front'])).normalized();right=(T.to_3x3()@Vector(ref['basis_right'])).normalized()
 for label,offset in [('front',front*25),('oblique',front*25+right*14),('edge',front*7+right*25)]:render(s,ident+'_cap_close_'+label,origin,offset,1.9)
 if ident in ['male_04','female_01']:
  render(s,ident+'_uniform_front',Vector((0,0,36)),Vector((21,-130,15)),84,(520,700))
  if row['sex']=='female':
   for c in cols:c.hide_render=c.hide_viewport=(c.name!='party_skirt_B_band2')
   render(s,ident+'_skirt_B',Vector((0,0,36)),Vector((21,-130,15)),84,(520,700))
 print('PATCHED_MODEL',ident,len(cols),changed_smd,flush=True)
print('PATCH_COMPLETE',len(results),flush=True)
