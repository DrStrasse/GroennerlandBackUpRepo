import bpy,math,bmesh,json
from pathlib import Path
from mathutils import Vector
O=Path('/home/user/design/v09');O.mkdir(exist_ok=True);s=bpy.context.scene
# V08 source is read only. Replace only the thin non-device metal cords on ranks9–16.
cache={};qa=[]
for o in list(bpy.data.objects):
 if not o.name.startswith('V08_LIB_'):continue
 rank=o['rank_id'];family=o['family'];o.name=o.name.replace('V08_LIB_','V09_LIB_')
 if rank<9:continue
 if rank in cache:o.data=cache[rank];continue
 me=o.data.copy();o.data=me;bm=bmesh.new();bm.from_mesh(me);rigid=bm.verts.layers.int.get('V08_rigid_device')
 # Blender boolean point attributes may be read directly by vertex index before bmesh edits.
 anchored={v.index for v in me.vertices if me.attributes['V08_rigid_device'].data[v.index].value};bm.verts.ensure_lookup_table()
 metal='V08_GOLD_BRAID' if rank>=13 else 'V08_SILVER'
 faces=[p for p in bm.faces if me.materials[p.material_index].name==metal and all(v.index not in anchored for v in p.verts)]
 doomed={v for p in faces for v in p.verts};bmesh.ops.delete(bm,geom=faces,context='FACES');isolated=[v for v in doomed if v.is_valid and not v.link_faces]
 if isolated:bmesh.ops.delete(bm,geom=isolated,context='VERTS')
 bm.to_mesh(me);bm.free()
 # Raise stars/emblem as complete rigid pieces; extend their hidden mounting stems to the original backing.
 for v in me.vertices:
  if me.attributes['V08_rigid_device'].data[v.index].value and v.co.z>=.18:v.co.z+=.11
 # 3 genuine interlaced broad bundles, each comprising 7 parallel round cords.
 # cos(theta) across the board and sin(2theta) in height give alternating over/under at every crossing.
 bm=bmesh.new();bm.from_mesh(me);matindex=next(i for i,m in enumerate(me.materials) if m.name==metal)
 braidname='V09_BRAID_GOLD' if rank>=13 else 'V09_BRAID_SILVER'
 braidmat=bpy.data.materials.get(braidname)
 if braidmat is None:braidmat=me.materials[matindex].copy();braidmat.name=braidname
 me.materials.append(braidmat);matindex=len(me.materials)-1
 samples=181;segments=6;strandcount=3;cords=7;radius=.032;pitch=.050;amplitude=.49;start=.73;length=3.82;cycles=2.0
 minimum=999;maximum=-999
 for strand in range(strandcount):
  phase=2*math.pi*strand/strandcount;paths=[]
  for j in range(samples):
   u=j/(samples-1);theta=cycles*2*math.pi*u+phase;t=start+length*u;z=amplitude*math.cos(theta);h=.250+.085*math.sin(2*theta)
   # Tuck the terminal cord ends into the backing rather than leaving exposed cut spaghetti ends.
   fade=min(1.0,min(u,1-u)*length/.30);fade=fade*fade*(3-2*fade);h=.05+(h-.05)*fade
   # Offset the seven cords across the horizontal normal of the band, not as seven identical overlapping tubes.
   tangent=Vector((length,-amplitude*cycles*2*math.pi*math.sin(theta),.170*cycles*2*math.pi*math.cos(2*theta))).normalized();lateral=Vector((-tangent.y,tangent.x,0)).normalized()
   paths.append((Vector((t,z,h)),lateral))
  for cord in range(cords):
   pts=[p+lat*((cord-3)*pitch) for p,lat in paths];rings=[]
   for j,p in enumerate(pts):
    tangent=(pts[min(j+1,samples-1)]-pts[max(j-1,0)]).normalized();a=tangent.cross(Vector((0,0,1))).normalized();b=tangent.cross(a).normalized();ring=[]
    for k in range(segments):
     q=p+radius*(a*math.cos(2*math.pi*k/segments)+b*math.sin(2*math.pi*k/segments));minimum=min(minimum,q.z);maximum=max(maximum,q.z);ring.append(bm.verts.new((q.y,-q.x,q.z)))
    rings.append(ring)
   for j in range(samples-1):
    for k in range(segments):
     f=bm.faces.new((rings[j][k],rings[j+1][k],rings[j+1][(k+1)%segments],rings[j][(k+1)%segments]));f.material_index=matindex;f.smooth=True
   for ring in [list(reversed(rings[0])),rings[-1]]:f=bm.faces.new(ring);f.material_index=matindex
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 # Newly created vertices have the default false rigid-device flag; their support is fitted continuously.
 uv=me.uv_layers.active
 for p in me.polygons:
  for li in p.loop_indices:v=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=((v.x+.9)/1.8,-v.y/4.85)
 cache[rank]=me;qa.append({'rank':rank,'bundles':3,'cords_per_bundle':7,'single_cord_diameter_units':radius*2,'bundle_width_units':6*pitch+2*radius,'braid_lateral_envelope_units':2*amplitude+6*pitch+2*radius,'board_width_units':1.64,'height_min':minimum,'height_max':maximum,'device_mount_raise':.11,'vertices':len(me.vertices)})
# Fine metallic thread texture, distinct from the silhouette-defining real cords.
for name in ['V09_BRAID_SILVER','V09_BRAID_GOLD']:
 m=bpy.data.materials.get(name)
 if not m:continue
 m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.43
 tex=n.new('ShaderNodeTexNoise');tex.name='V09_Fine_metallic_thread';tex.inputs['Scale'].default_value=260;tex.inputs['Detail'].default_value=2
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.20;bump.inputs['Distance'].default_value=.008;l.new(tex.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
for o in bpy.data.objects:
 if o.name.startswith('V09_LIB_'):show=o.get('family')=='ARMY';o.hide_render=not show;o.hide_set(not show)
for text in bpy.data.texts:
 if 'V08_LIB_' in text.as_string():text.from_string(text.as_string().replace('V08_LIB_','V09_LIB_'))
s['v09_braid']='3 interlaced broad bundles x7 geometric cords. Replaces rejected thin wire loops on9–16. Colors/rank devices retained; device mount raised .11units to clear new braid. Rank16 emblem still provisional.'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/'Rank_library_v09.blend'),compress=True)
(O/'braid_construction.json').write_text(json.dumps(qa,indent=2));print('V09_BRAID_LIBRARY_READY',len(cache),flush=True)
