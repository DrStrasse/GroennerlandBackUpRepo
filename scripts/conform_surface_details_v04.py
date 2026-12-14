import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
O=Path('/home/user/design/v04');s=bpy.context.scene;rig=bpy.data.objects['army_male_04_rig'];rig.animation_data.action=bpy.data.actions['V03_TEST_neutral'];s.frame_set(1);bpy.context.view_layer.update();r=json.loads((O/'mounts_after.json').read_text())
def tree(objects):
 if isinstance(objects,str):objects=[bpy.data.objects[objects]]
 vs=[];fs=[];dg=bpy.context.evaluated_depsgraph_get()
 for o in objects:
  e=o.evaluated_get(dg);me=e.to_mesh();base=len(vs);vs.extend(o.matrix_world@v.co for v in me.vertices);fs.extend(tuple(i+base for i in p.vertices) for p in me.polygons);e.to_mesh_clear()
 return BVHTree.FromPolygons(vs,fs)
def bind(o):
 o.vertex_groups.clear();vg=o.vertex_groups.new(name='ValveBiped.Bip01_Spine2');vg.add(list(range(len(o.data.vertices))),1,'REPLACE')
 for m in list(o.modifiers):o.modifiers.remove(m)
 m=o.modifiers.new('V04_skin','ARMATURE');m.object=rig;o['v03_bound']=True;o['weight_policy']='rigid chest surface attachment';o['v04_reviewed']=True
# A bevelled flat box cannot conform as a patch: the large central face cuts through a convex plate.
# Replace it with a densely sampled, rounded-rectangle curved slab.
t=tree('V02_front_multicurve_insert');vs=[];nx=20;nz=8
for layer in [0,1]:
 for j in range(nz+1):
  z=57.175+1.05*j/nz;dist=min(z-57.175,58.225-z);rad=.11;cut=rad-math.sqrt(max(0,rad*rad-(rad-min(rad,dist))**2))
  for i in range(nx+1):
   x=-.2+cut+(3.7-2*cut)*i/nx;hit,n,f,d=t.ray_cast(Vector((x,-100,z)),Vector((0,1,0)),200)
   if hit is None:raise RuntimeError('Patch support missed')
   vs.append((x,hit.y-(.025 if layer==0 else .11),z))
N=(nx+1)*(nz+1);fs=[]
for j in range(nz):
 for i in range(nx):
  a=j*(nx+1)+i;b=a+1;c=b+nx+1;d=a+nx+1;fs.extend([(a,d,c,b),(N+a,N+b,N+c,N+d)])
perimeter=list(range(nx+1))+[j*(nx+1)+nx for j in range(1,nz+1)]+[nz*(nx+1)+i for i in range(nx-1,-1,-1)]+[j*(nx+1) for j in range(nz-1,0,-1)]
for i,a in enumerate(perimeter):b=perimeter[(i+1)%len(perimeter)];fs.append((a,b,N+b,N+a))
o=bpy.data.objects['V02_id_patch'];me=bpy.data.meshes.new('V04_curved_patch_grid');me.from_pydata(vs,[],fs);me.materials.append(bpy.data.materials['V02_webbing']);me.update();o.data=me;o.matrix_world=Matrix.Identity(4);bind(o)
# Rebuild modular loops with their two ends actually meeting the plate or its textile border.
t=tree([bpy.data.objects['V02_front_multicurve_insert'],bpy.data.objects['V02_front_textile_envelope']])
for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('V02_modular_web_loop')]:
 pts=[o.matrix_world@v.co for v in o.data.vertices];cx=(min(p.x for p in pts)+max(p.x for p in pts))/2;cz=(min(p.z for p in pts)+max(p.z for p in pts))/2;verts=[]
 for i in range(9):
  x=cx-.74+1.48*i/8;u=abs((x-cx)/.74);arch=.11*(1-u*u)
  for z in [cz-.21,cz+.21]:
   hit,n,f,d=t.ray_cast(Vector((x,-100,z)),Vector((0,1,0)),200)
   if hit is None:raise RuntimeError('Webbing support missed')
   verts.append((x,hit.y-.05-arch,z))
 f=[(i*2,i*2+1,i*2+3,i*2+2) for i in range(8)];me=bpy.data.meshes.new('Supported modular loop');me.from_pydata(verts,[],f);me.materials.append(bpy.data.materials['V02_webbing']);me.update();o.data=me;o.matrix_world=Matrix.Identity(4)
 for mod in list(o.modifiers):o.modifiers.remove(mod)
 mod=o.modifiers.new('Web thickness','SOLIDIFY');mod.thickness=.07;mod.offset=0;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name);bind(o)
bpy.context.view_layer.update()
def conform(o,t,gap=.013,preserve=.012):
 coords=[o.matrix_world@v.co for v in o.data.vertices];ymax=max(p.y for p in coords);inv=o.matrix_world.inverted();miss=0
 for v,p in zip(o.data.vertices,coords):
  hit,n,f,d=t.ray_cast(Vector((p.x,-100,p.z)),Vector((0,1,0)),200)
  if hit is None:miss+=1;continue
  q=Vector((p.x,hit.y-gap-min(preserve,ymax-p.y),p.z));v.co=inv@q
 return miss
miss={'unit_mark':conform(bpy.data.objects['V02_unit_mark'],tree('V02_id_patch'),.014,.004)}
# Stitch geometry is projected to its actual fabric, never left on the old construction plane.
ct=tree('V02_front_textile_envelope');stitches=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('V02_carrier_stitch')];miss['carrier_stitch_vertices']=sum(conform(o,ct,.012,.015) for o in stitches)
loops=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('V02_modular_web_loop')];lt=tree(loops+[bpy.data.objects['V02_front_multicurve_insert']]);bars=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('V02_web_bartack')];miss['bartack_vertices']=sum(conform(o,lt,.012,.012) for o in bars)
r['changes'].append({'assembly':'ID patch, stitches and modular loops','reason':'render review exposed plate cutting through an insufficiently subdivided patch and stitches remaining on the former construction plane','fix':'dense curved patch grid; re-projected lettering and all perimeter stitches; modular loops rebuilt with supported ends','projection_misses':miss})
# No topology edit is silently accepted with missing weights.
checks=[]
for o in bpy.data.objects:
 if o.type!='MESH' or o.name=='Studio floor' or o.hide_render or o.name.startswith('PHYS_'):continue
 sums=[sum(g.weight for g in v.groups) for v in o.data.vertices];checks.append({'object':o.name,'vertices':len(o.data.vertices),'unweighted':sum(v<1e-6 for v in sums),'bad_weight_sums':sum(abs(v-1)>1e-5 for v in sums),'max_influences':max((len([g for g in v.groups if g.weight>1e-7]) for v in o.data.vertices),default=0),'finite':all(all(math.isfinite(x) for x in v.co) for v in o.data.vertices),'rig':next((m.object.name for m in o.modifiers if m.type=='ARMATURE' and m.object),None)})
r['weights']=checks;r['weight_summary']={'objects':len(checks),'unweighted':sum(a['unweighted'] for a in checks),'bad_sums':sum(a['bad_weight_sums'] for a in checks),'max_influences':max(a['max_influences'] for a in checks)};(O/'mounts_after.json').write_text(json.dumps(r,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(O/'human_mounts_v04.blend'),compress=True);print('SURFACE_DETAILS_FINISHED',miss,flush=True)
