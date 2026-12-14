import bpy,math,json,bmesh,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=Path('/home/user/design/v07');O.mkdir(exist_ok=True)
s=bpy.context.scene;role=Path(bpy.data.filepath).stem;PAR='parade' in role;rig=bpy.data.objects['male_04_rig']
# Blender cannot append a library from its current filepath: establish the separate V07 work copy first.
if PAR:
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/(role+'.blend')),compress=True)
# Each human keeps its own V06 uniform. Both caps use exactly the same accepted parade geometry.
for o in list(bpy.data.objects):
 if o.name=='04_cap_black_male04' or o.name.startswith(('V05_cap_','V05_parade_cap_','V06_cap_device')):bpy.data.objects.remove(o,do_unlink=True)
before=set(bpy.data.objects)
with bpy.data.libraries.load('/home/user/design/v06/human_parade.blend',link=False) as (a,b):b.objects=['04_cap_black_male04','V06_cap_device_rim','V06_cap_device_enamel']
template,device,enamel=b.objects;loaded=set(bpy.data.objects)-before
col=bpy.data.collections.new('V07_STANDARDIZED_CAP');s.collection.children.link(col)
def mat(name,c,metal,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
black=mat('V07_visor_black_leather',(.009,.012,.012),.025,.42)
trim=mat('V07_parade_satin_band' if PAR else 'V07_office_black_band',(.31,.35,.33) if PAR else (.012,.019,.016),.72 if PAR else .03,.43 if PAR else .57)
cloth=template.data.materials[0];band=next(m for m in template.data.materials if m.name.startswith('V06_collar'))
new=[]
def bind(o):
 for mod in list(o.modifiers):o.modifiers.remove(mod)
 o.vertex_groups.clear();g=o.vertex_groups.new(name='ValveBiped.Bip01_Head1');g.add(list(range(len(o.data.vertices))),1,'REPLACE');m=o.modifiers.new('Rigid head attachment','ARMATURE');m.object=rig
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.hide_set(False);o.hide_render=False;new.append(o);return o

def duplicate_component(name,ids):
 o=template.copy();o.data=template.data.copy();o.name=name
 bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in ids],context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update();return bind(o)
adj={v.index:set() for v in template.data.vertices}
for e in template.data.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
seen=set();parts=[]
for v in template.data.vertices:
 if v.index in seen:continue
 st=[v.index];seen.add(v.index);ids=set()
 while st:
  i=st.pop();ids.add(i)
  for j in adj[i]-seen:st.append(j);seen.add(j)
 parts.append(ids)
assert len(parts)==2,'Expected actual disconnected crown and visor'
visor_ids=min(parts,key=len);crown_ids=max(parts,key=len)
assert max(template.data.vertices[i].co.z for i in visor_ids)<71.1
visor=duplicate_component('V07_CAP_VISOR_BLACK',visor_ids);visor.data.materials.clear();visor.data.materials.append(black)
for p in visor.data.polygons:p.material_index=0
crown=duplicate_component('V07_CAP_CROWN_AND_BAND',crown_ids);crown.data.materials.clear();crown.data.materials.append(cloth);crown.data.materials.append(band)
# The source was already cut exactly at this boundary. No centroid guess on visor triangles.
for p in crown.data.polygons:
 z=sum(crown.data.vertices[i].co.z for i in p.vertices)/len(p.vertices);p.material_index=0 if z>71.499999 else 1
for ref,name in [(device,'V07_CAP_DEVICE_RIM'),(enamel,'V07_CAP_DEVICE_ENAMEL')]:
 o=ref.copy();o.data=ref.data.copy();o.name=name;bind(o)
# Only the crown is a valid support. Exclude visor, head, icons and the overhanging outer crown skirt.
vs=[crown.matrix_world@v.co for v in crown.data.vertices];tree=BVHTree.FromPolygons(vs,[list(p.vertices) for p in crown.data.polygons])
def support_radius(a,z):
 v=Vector((math.sin(a),-math.cos(a),0));c=Vector((0,.6,z));first,n,i,d=tree.ray_cast(c,v,12)
 if first is None:raise RuntimeError(('missing cap band',a,z))
 # Two closely spaced skin layers occur in the frontal band. Far-away second hits are overhangs, not band.
 h,n,i,d=tree.ray_cast(first+v*.0008,v,12)
 if h is not None and (h-first).length<.20:first=h
 return (first-c).length
N=160;angle=math.radians(67);zlo,zhi=71.06,71.26;verts=[];uv=[]
for layer in range(2):
 for row,z in enumerate([zlo,zhi]):
  for i in range(N+1):
   a=-angle+2*angle*i/N;v=Vector((math.sin(a),-math.cos(a),0));r=support_radius(a,z)+(.052 if layer==0 else .018);c=Vector((0,.6,z));verts.append(tuple(c+v*r));uv.append((i/N,row))
L=2*(N+1);faces=[]
for i in range(N):
 a=i;b=i+1;c=i+1+N+1;d=i+N+1;faces.extend([(a,b,c,d),(d+L,c+L,b+L,a+L),(a,a+L,b+L,b),(d,c,c+L,d+L)])
faces.extend([(0,N+1,N+1+L,L),(N,N+L,2*N+1+L,2*N+1)])
me=bpy.data.meshes.new('V07_planar_band');me.from_pydata(verts,[],faces);me.update();strap=bpy.data.objects.new('V07_CAP_FLAT_FRONT_STRAP',me);col.objects.link(strap);me.materials.append(trim)
uvl=me.uv_layers.new(name='V07_Strap_UV')
for p in me.polygons:
 p.use_smooth=True
 for li in p.loop_indices:uvl.data[li].uv=uv[me.loops[li].vertex_index]
bind(strap)
# Two actual fastening studs at the ends, not a strip terminating in empty space.
for side in [-1,1]:
 a=side*angle;z=(zlo+zhi)/2;v=Vector((math.sin(a),-math.cos(a),0));pos=Vector((0,.6,z))+v*(support_radius(a,z)+.045)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=pos);o=bpy.context.object;o.name='V07_CAP_STRAP_STUD_'+str(side);o.scale=(.135,.135,.075);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(trim)
 for p in o.data.polygons:p.use_smooth=True
 bind(o)
# References/dependency rigs were only read, never kept as an extra model or saved into source.
for o in loaded:
 if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
for o in new:
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.dissolve_degenerate(bm,dist=1e-7,edges=list(bm.edges));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
# Remove orphaned imported text/material/image dependencies, retaining only current model resources.
used={slot.material for o in bpy.data.objects if o.type=='MESH' for slot in o.material_slots if slot.material}
for m in list(bpy.data.materials):
 if m not in used:bpy.data.materials.remove(m,do_unlink=True)
images={n.image for m in used if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image}
for im in list(bpy.data.images):
 if im not in images:bpy.data.images.remove(im,do_unlink=True)
bpy.ops.outliner.orphans_purge(do_recursive=True)
s['v07_cap']='Identical V06 parade crown/visor dimensions in both uniforms. Actual visor loose component isolated and wholly black. Rebuilt flat front band on crown only, z71.06..71.26, two anchored studs.'
s['design_stage']='V07 cap-only correction; uniform, awards, belt and original rig unchanged from V06.'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/(role+'.blend')),compress=True)
# Exact world-space shape fingerprint proves equal geometry between office and parade, not just similar camera scale.
points=[tuple(round(x,6) for x in (o.matrix_world@v.co)) for o in new for v in o.data.vertices];bounds=[(min(p[k] for p in points),max(p[k] for p in points)) for k in range(3)]
shape=hashlib.sha256(json.dumps(points).encode()).hexdigest();zero=0
for o in new:o.data.calc_loop_triangles();zero+=sum(t.area<1e-10 for t in o.data.loop_triangles)
report={'role':role,'cap_reference':'V06 human_parade','cap_objects':[o.name for o in new],'cap_bounds':bounds,'cap_dimensions':[b-a for a,b in bounds],'cap_shape_sha256':shape,'visor_vertices':len(visor.data.vertices),'visor_polygons':len(visor.data.polygons),'visor_materials':[m.name for m in visor.data.materials],'non_black_visor_faces':sum(p.material_index!=0 for p in visor.data.polygons),'flat_strap_z':[zlo,zhi],'flat_strap_height':zhi-zlo,'strap_end_angle_degrees':67,'minimum_vertical_gap_above_visor':zlo-max((visor.matrix_world@v.co).z for v in visor.data.vertices),'cap_zero_area_triangles':zero,'cap_unweighted_vertices':sum(not v.groups for o in new for v in o.data.vertices),'note':'No Source/GMod roundtrip. Head accessories rigid to original Head1. Other V06 parts unchanged.'}
(O/(role+'_cap_qa.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2));print('V07_CAP_FIXED',json.dumps(report),flush=True)
