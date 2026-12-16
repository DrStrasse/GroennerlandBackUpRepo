import bpy,bmesh,json,math,hashlib
from pathlib import Path
from mathutils import Vector
Q=Path('/var/tmp/gr_rail_v07_3');R=Q/'release';trace=json.loads((Q/'emblem/trace.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(R/'native_scene/railway_cab_mounted_controls_v07_3.blend'))
S=bpy.context.scene;M={m.name:m for m in bpy.data.materials};COL=None;ROOT=None
created=[];removed=[]
def extrude_polygon(name,poly,scale,cx,cy,cz,crop,xb,xf,material):
 # Original image X -> frontal viewer's right (+Y), original image Y -> down (-Z).
 w,h=crop[2:];coords=poly['vertices'];n=len(coords)
 vs=[(xx,cy+(p[0]-(w-1)/2)*scale,cz+((h-1)/2-p[1])*scale) for xx in [xb,xf] for p in coords]
 fs=[]
 for tr in poly['triangles']:
  a,b,c=tr
  if (Vector(vs[b])-Vector(vs[a])).cross(Vector(vs[c])-Vector(vs[a])).x<0:b,c=c,b
  fs.extend([(a+n,b+n,c+n),(c,b,a)])
 off=0
 for ring in poly['rings']:
  count=len(ring)
  for j in range(count):
   a=off+j;b=off+(j+1)%count;fs.append((a,b,b+n,a+n))
  off+=count
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(name,me);COL.objects.link(ob);ob.parent=ROOT;me.materials.append(M[material]);created.append({'collection':COL.name,'name':ob.name,'vertices':len(vs),'base_x_m':xb,'front_x_m':xf,'source_crop_px':crop,'outline_source':'actual provided JPG; 0.55px contour simplification'})
 return ob
for key in ['gr_m1_locomotive_blockout','FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW']:
 COL=bpy.data.collections[key];ROOT=next(o for o in COL.objects if o.type=='EMPTY')
 if key not in S.collection.children:S.collection.children.link(COL)
 for o in list(COL.objects):
  if o.name.startswith(('v073_front_letter_','front_central_blade','front_blade_inset')):
   removed.append({'collection':key,'name':o.name});bpy.data.objects.remove(o,do_unlink=True)
 mask=next(o for o in COL.objects if o.name.startswith('armoured_front_power_mask'))
 # Exact original frontal mask X; both contours and letters seat 1mm into its planar front.
 face_x=19.9927997589
 for part,height,z in [('crest',2.60,6.25),('letters',.68,4.53)]:
  row=trace['regions'][part];scale=height/(row['crop_px'][3]-1)
  for i,p in enumerate(row['outer_relief']):extrude_polygon('v073_front_'+part+'_silver_contour_'+str(i),p,scale,face_x,0,z,row['crop_px'],face_x-.001,face_x+.030,'lettering')
  for i,p in enumerate(row['dark_inlay']):extrude_polygon('v073_front_'+part+'_black_relief_'+str(i),p,scale,face_x,0,z,row['crop_px'],face_x+.028,face_x+.042,'black')
 # Exact surface-contact rays at emblem/letter region centres; no detached spacers.
 for z in [4.53,5.2,6.25,7.45]:
  inv=mask.matrix_world.inverted();hit,pt,no,fi=mask.ray_cast(inv@Vector((25,0,z)),inv.to_3x3()@Vector((-1,0,0)))
  assert hit and abs((mask.matrix_world@pt).x-face_x)<.00001,(key,z,hit,list(pt))
# Remove lettering from other train-car/container props as well; railway infrastructure is out of this marking scope.
extra_train_text=[]
for c in bpy.data.collections:
 if not c.name.startswith(('gr_freight','gr_cargo')):continue
 for o in list(c.objects):
  if o.type=='FONT':extra_train_text.append({'collection':c.name,'object':o.name,'body':o.data.body});bpy.data.objects.remove(o,do_unlink=True)
# Audit: active train assets contain no FONT objects. G R are now original outlined relief meshes.
for c in bpy.data.collections:
 if c.name in ['gr_m1_locomotive_blockout','FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW'] or c.name.startswith(('gr_freight','gr_cargo')):assert not any(o.type=='FONT' for o in c.objects),c.name
bpy.context.view_layer.update()
qa={'revision':'v07.3','source_attachment':trace['source_filename'],'source_attachment_sha256':trace['sha256'],'source_px':trace['source_size_px'],'contour_tolerance_px':trace['contour_tolerance_px'],'mask_iou':{k:v['mask_iou'] for k,v in trace['regions'].items()},'not_generated_or_substituted_art':True,'front_face_normal':[1,0,0],'front_face_x_m':19.9927997589,'crest_height_m':2.60,'crest_center_m':[19.9927997589,0,6.25],'letters_height_m':.68,'letters_center_m':[19.9927997589,0,4.53],'silver_base_embed_in_armour_m':.001,'dark_layer_embed_in_silver_m':.002,'red_background_removed':True,'all_train_FONT_objects_removed_GR_is_reference_mesh':True,'extra_train_text_removed':extra_train_text,'created':created,'removed':removed,'native_compiler_executed':False,'game_executed':False}
(R/'metadata/EXACT_FRONT_RELIEF_V07_3.json').write_text(json.dumps(qa,indent=2));bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'native_scene/railway_compile_v07_3.blend'),compress=True)
print('EXACT_REFERENCE_FRONT_RELIEF_SAVED',len(created),'objects; other train text removed:',extra_train_text,flush=True)
