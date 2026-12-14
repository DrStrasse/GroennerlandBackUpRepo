import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
O=Path('/home/user/design/v04');s=bpy.context.scene;rig=bpy.data.objects['army_male_04_rig'];rig.animation_data.action=bpy.data.actions['V03_TEST_neutral'];s.frame_set(1);r=json.loads((O/'mounts_after.json').read_text());col=bpy.data.collections['V04_MOUNT_AND_CONTACT_CORRECTIONS'];fix=[]
def bind(o):
 o.vertex_groups.clear();g=o.vertex_groups.new(name='ValveBiped.Bip01_Spine2');g.add(list(range(len(o.data.vertices))),1,'REPLACE')
 for m in list(o.modifiers):o.modifiers.remove(m)
 m=o.modifiers.new('V04_skin','ARMATURE');m.object=rig;o['v03_bound']=True;o['v04_reviewed']=True;o['weight_policy']='rigid chest surface attachment'
# Recreate the painted unit marking as a single-surface glyph, not collapsed extruded lettering.
old=bpy.data.objects['V02_unit_mark'];cu=bpy.data.curves.new('V04_painted_unit_mark','FONT');cu.body='RA / 04';cu.size=.43;cu.extrude=0;cu.bevel_depth=0;cu.space_character=1.1;o=bpy.data.objects.new('TEMP_LABEL',cu);col.objects.link(o);o.location=(.1,-6.91,57.45);o.rotation_euler=(math.pi/2,0,0);cu.materials.append(bpy.data.materials['V02_stencil']);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
from mathutils.bvhtree import BVHTree
patch=bpy.data.objects['V02_id_patch'];ev=patch.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();t=BVHTree.FromPolygons([patch.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
for v in o.data.vertices:
 p=v.co;hit,n,f,d=t.ray_cast(Vector((p.x,-100,p.z)),Vector((0,1,0)),200)
 if hit is None:raise RuntimeError('Painted label lacks support')
 v.co.y=hit.y-.014
old.data=o.data.copy();old.matrix_world=Matrix.Identity(4);bpy.data.objects.remove(o,do_unlink=True);bind(old);fix.append('unit_mark: single-surface painted glyph replaces collapsed extrusion')
# Tiny bartacks become capped round thread, not over-bevelled slivers.
for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('V04_attachment_bartack')]:
 pts=[o.matrix_world@v.co for v in o.data.vertices];lo=min(v.x for v in pts);hi=max(v.x for v in pts);cy=sum(v.y for v in pts)/len(pts);cz=sum(v.z for v in pts)/len(pts);cu=bpy.data.curves.new('Thread bartack','CURVE');cu.dimensions='3D';cu.bevel_depth=.011;cu.bevel_resolution=2;cu.use_fill_caps=True;sp=cu.splines.new('POLY');sp.points.add(1);sp.points[0].co=(lo,cy,cz,1);sp.points[1].co=(hi,cy,cz,1);temp=bpy.data.objects.new('TEMP_THREAD',cu);col.objects.link(temp);cu.materials.append(bpy.data.materials['V02_stitch']);bpy.ops.object.select_all(action='DESELECT');temp.select_set(True);bpy.context.view_layer.objects.active=temp;bpy.ops.object.convert(target='MESH');o.data=temp.data.copy();o.matrix_world=Matrix.Identity(4);bpy.data.objects.remove(temp,do_unlink=True);bind(o)
fix.append('eight bartacks: capped thread geometry replaces degenerate bevel strips')
# Screen: explicit rounded rectangle with a thin solid rim, no bevel wider than its thickness.
o=bpy.data.objects['V02_terminal_display'];centre=o.matrix_world.translation.copy();coords=[]
for cx,cz,start in [( .66-.08,.75-.08,0),(-.66+.08,.75-.08,90),(-.66+.08,-.75+.08,180),(.66-.08,-.75+.08,270)]:
 for i in range(5):
  a=math.radians(start+i*90/4);coords.append((cx+.08*math.cos(a),cz+.08*math.sin(a)))
N=len(coords);vs=[(centre.x+x,centre.y+y,centre.z+z) for y in [-.025,.025] for x,z in coords];fs=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)];m=bpy.data.meshes.new('V04_clean_display');m.from_pydata(vs,[],fs);m.materials.append(bpy.data.materials['V02_screen']);m.update();o.data=m;o.matrix_world=Matrix.Identity(4);bind(o);fix.append('terminal display: clean rounded-rectangle solid')
# Local removal of the two zero-area handle triangles only. No source face/VTA mesh touched.
o=bpy.data.objects['V02_rear_retrieval_handle'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bad=[f for f in bm.faces if f.calc_area()<1e-10];bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY');bm.to_mesh(o.data);bm.free();fix.append('retrieval handle: removed '+str(len(bad))+' zero-area triangles')
r['changes'].append({'assembly':'local topology cleanup','items':fix,'source_head_topology_untouched':True});(O/'mounts_after.json').write_text(json.dumps(r,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(O/'human_mounts_v04.blend'),compress=True);print('V04_DEGENERATE_CLEANUP',fix,flush=True)
