import bpy,math,json,bmesh
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=Path('/home/user/design/v08');s=bpy.context.scene;role=Path(bpy.data.filepath).stem;rig=bpy.data.objects['male_04_rig'];MM=1/25.4
for p in rig.pose.bones:p.rotation_euler=(0,0,0)
bpy.context.view_layer.update()
# Retain original V07 body, clothing, visor and crown verbatim.
untouched={o.name:[tuple(v.co) for v in o.data.vertices] for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith(('V07_CAP_DEVICE','V06_shoulder_'))}
col=bpy.data.collections.new('V08_RIGID_CAP_DIAMOND');s.collection.children.link(col)
def bind(o,bone):
 o.vertex_groups.clear();g=o.vertex_groups.new(name=bone);g.add(list(range(len(o.data.vertices))),1,'REPLACE')
 for m in list(o.modifiers):o.modifiers.remove(m)
 m=o.modifiers.new('Rigid attachment to original skeleton','ARMATURE');m.object=rig
crown=bpy.data.objects['V07_CAP_CROWN_AND_BAND'];tree=BVHTree.FromPolygons([crown.matrix_world@v.co for v in crown.data.vertices],[tuple(p.vertices) for p in crown.data.polygons])
def cy(x,z):
 hit,*_=tree.ray_cast(Vector((x,-20,z)),Vector((0,1,0)),30)
 if hit is None:raise RuntimeError(('missing cap support',x,z))
 return hit.y
zc=72.25-2.5*MM
# One rigid plane for the entire plate. Only this single plane placement is fitted, never separate badge vertices.
slope=max(-.6,min(.6,(cy(0,zc+.10)-cy(0,zc-.10))/.20))
r=.66/math.sqrt(2);samples=[]
for iz in range(31):
 z=zc-r+2*r*iz/30;half=r-abs(z-zc)
 for ix in range(11):
  x=-half+2*half*ix/10;samples.append((x,z,cy(x,z)))
plane_y=min(y-slope*(z-zc) for x,z,y in samples)-.055
oldrim=bpy.data.objects['V07_CAP_DEVICE_RIM'];oldenamel=bpy.data.objects['V07_CAP_DEVICE_ENAMEL'];rimmat=oldrim.data.materials[0];enamelmat=oldenamel.data.materials[0]
for o in [oldrim,oldenamel]:bpy.data.objects.remove(o,do_unlink=True)
newcap=[]
for name,size,off,depth,material in [('RIM',.66,0,.035,rimmat),('ENAMEL',.43,-.018,.018,enamelmat)]:
 a=size/math.sqrt(2);outline=[(0,zc-a),(a,zc),(0,zc+a),(-a,zc)];vs=[(x,plane_y+slope*(z-zc)+off+thick,z) for thick in [0,depth] for x,z in outline]
 faces=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
 me=bpy.data.meshes.new('V08_flat_diamond_'+name);me.from_pydata(vs,[],faces);me.materials.append(material);me.update();uv=me.uv_layers.new(name='V08_Diamond_UV')
 for p in me.polygons:
  for li in p.loop_indices:v=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(.5+v.x/(2*a),.5+(v.z-zc)/(2*a))
 o=bpy.data.objects.new('V08_CAP_DEVICE_'+name,me);col.objects.link(o);bind(o,'ValveBiped.Bip01_Head1');o['rigid_single_plane']=True;o['lowered_mm']=2.5;newcap.append(o)
# Build a support height interpolant from the accepted dense V07 boards, not through pockets or accessories.
supports={}
for side in [-1,1]:
 o=bpy.data.objects['V06_shoulder_board_'+str(side)];supports[side]=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
def support(t,z,side):
 x=side*(3.65+t);y=1.83+z
 hit,*_=supports[side].ray_cast(Vector((x,y,85)),Vector((0,0,-1)),45)
 if hit is None:
  # New board contour is slightly wider at the outer end; clamp to accepted support perimeter.
  u=min(1,max(0,t/4.85));half=.82*(1-.12*u);y=1.83+max(-half+.0001,min(half-.0001,z));x=side*(3.65+max(.0001,min(4.8499,t)))
  hit,*_=supports[side].ray_cast(Vector((x,y,85)),Vector((0,0,-1)),45)
 if hit is None:raise RuntimeError(('missing shoulder',side,t,z))
 # Old top lies at cloth+.15. New board bottom placed at cloth+.05.
 return hit.z-.10
with bpy.data.libraries.load(str(O/'Rank_library_v08.blend'),link=False) as (a,b):b.objects=[n for n in a.objects if n.startswith('V08_LIB_')]
variants=bpy.data.collections.new('V08_RANK_VARIANTS — show one family and rank');s.collection.children.link(variants)
fitrecords=[]
for source in b.objects:
 family=source['family'];rank=source['rank_id'];sub=bpy.data.collections.new(f'V08_{family}_{rank:02d}_PAIR');variants.children.link(sub)
 for side in [-1,1]:
  o=source.copy();o.data=source.data.copy();o.name=f'V08_RANK_{family}_{rank:02d}_'+('L' if side==1 else 'R');sub.objects.link(o);o.location=(0,0,0);o.rotation_euler=(0,0,0);o.scale=(1,1,1)
  me=o.data;at=me.attributes['V08_anchor_t'];az=me.attributes['V08_anchor_s'];ar=me.attributes['V08_rigid_device'];anchorcache={}
  for v in me.vertices:
   t,z,h=-v.co.y,v.co.x,v.co.z
   if ar.data[v.index].value:
    ta,za=at.data[v.index].value,az.data[v.index].value;key=(ta,za)
    if key not in anchorcache:
     d=.04;lo=max(0,ta-d);hi=min(4.85,ta+d);dt=(support(hi,za,side)-support(lo,za,side))/(hi-lo);ds=(support(ta,za+d,side)-support(ta,za-d,side))/(2*d);center=Vector((side*(3.65+ta),1.83+za,support(ta,za,side)));et=Vector((side,0,dt)).normalized();ez=Vector((0,1,ds));ez=(ez-ez.dot(et)*et).normalized();normal=et.cross(ez)*side;anchorcache[key]=(center,et,ez,normal)
    center,et,ez,normal=anchorcache[key];v.co=center+et*(t-ta)+ez*(z-za)+normal*h
   else:v.co=(side*(3.65+t),1.83+z,support(t,z,side)+h)
  # Left/right mappings reverse parity; recompute consistent outward normals after fitting.
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
  # Smooth the cloth/woven field only; keep the thin board perimeter and metal facets crisp.
  for p in me.polygons:
   if me.materials[p.material_index].name.endswith('_FIELD') and p.normal.z>.35:p.use_smooth=True
  for attr in ['V08_anchor_t','V08_anchor_s','V08_rigid_device']:me.attributes.remove(me.attributes[attr])
  bind(o,'ValveBiped.Bip01_'+('L' if side==1 else 'R')+'_Clavicle');default=family=='ARMY' and rank==9;o.hide_render=not default;o.hide_set(not default);o['paired_insignia']=True
  fitrecords.append({'object':o.name,'family':family,'rank':rank,'side':side,'vertices':len(me.vertices),'triangles':sum(len(p.vertices)-2 for p in me.polygons)})
 bpy.data.objects.remove(source,do_unlink=True)
for o in list(bpy.data.objects):
 if o.name.startswith('V06_shoulder_'):bpy.data.objects.remove(o,do_unlink=True)
# All original body, cloth, visor, band, ribbons and belt vertices must remain exact.
unchanged=all(name in bpy.data.objects and [tuple(v.co) for v in bpy.data.objects[name].data.vertices]==vs for name,vs in untouched.items());assert unchanged
script=bpy.data.texts.new('V08_SWITCH_RANK.py');script.write('''# Run in Blender Text Editor. Both shoulders change together.\nimport bpy\nFAMILY = "ARMY" # ARMY / FG / ORPO / SEC (Committee and Gestapo)\nRANK = 9        # 0..16\nfor obj in bpy.data.objects:\n    if obj.name.startswith("V08_RANK_"):\n        visible = obj.get("family") == FAMILY and obj.get("rank_id") == RANK\n        obj.hide_render = not visible\n        obj.hide_set(not visible)\n''')
s['design_stage']='V08: rigid cap diamond lowered 2.5 mm; rank variants0-16 four shared color families. Source skeleton unchanged. No Source/GMod runtime acceptance.';s['v08_default_rank']='ARMY 09, study display only; not canonical personal rank';s['rank16_notice']='Provisional manually reconstructed sword/globe/gear relief; missing user attachment not imported; exact artwork match not claimed.'
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/(role+'.blend')),compress=True)
gaps=[y-(plane_y+slope*(z-zc)+.035) for x,z,y in samples]
report={'role':role,'cap_lowering_mm':2.5,'unit_assumption':'25.4mm per Source-like model unit, not independently calibrated','diamond_center_z':zc,'diamond_plane_y_center':plane_y,'diamond_slope_dy_dz':slope,'minimum_back_clearance_units':min(gaps),'maximum_back_clearance_units':max(gaps),'cap_is_single_plane_per_layer':True,'old_other_geometry_exactly_unchanged':unchanged,'rank_pairs':68,'family_colorways':4,'departments':5,'rank0_to16_all_present':all(len([r for r in fitrecords if r['family']==f and r['rank']==i])==2 for f in ['ARMY','FG','ORPO','SEC'] for i in range(17)),'rank16_exact_emblem':False,'rank16_note':'Manual provisional geometry, source attachment unavailable. Continent outline simplified.','variants':fitrecords}
(O/(role+'_v08_build.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2));print('V08_UNIFORM_BUILT',role,len(fitrecords),'UNCHANGED',unchanged,'CAP_GAPS',min(gaps),max(gaps),flush=True)
