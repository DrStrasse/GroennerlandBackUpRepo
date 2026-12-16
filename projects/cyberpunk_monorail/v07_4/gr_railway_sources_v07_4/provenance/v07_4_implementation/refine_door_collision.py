import os,json,re
from pathlib import Path
Q=Path('/var/tmp/gr_rail_v07_4');R=Q/'gr_railway_sources_v07_4';os.environ['RAIL_SOURCE_OUT']=str(R);os.environ['RAIL_SOURCE_BLEND']=str(R/'native_scene/railway_compile_v07_4.blend');helper=(Q/'gr_railway_sources_v07_3/tools/export_source.py').read_text();exec(compile(helper[:helper.index('\nfor c in selected:\n if c.name==')],str(R/'tools/export_source.py'),'exec'))
from mathutils import Matrix
f=json.loads((R/'metadata/DOOR_FOUNDATION_V07_4.json').read_text());models=json.loads((R/'metadata/models.json').read_text());placements=json.loads((R/'metadata/SEPARATE_DOOR_PLACEMENT_V07_4.json').read_text());assets={r['collection']:r for r in f['assets']}
def trans(l,st):
 if st!='open':return Matrix.Identity(4)
 p=Vector(l['pivot_m']);return Matrix.Translation(Vector(l['open_translation_m']))@Matrix.Translation(p)@Matrix.Rotation(math.radians(l['open_rotation_z_deg']),4,'Z')@Matrix.Translation(-p)
def save(p,h,ts):
 with p.open('w') as out:
  out.write(h+'triangles\n')
  for mat,vs in ts:
   out.write(mat+'\n')
   for v in vs:out.write('0 '+' '.join(f'{x:.6f}' for x in v)+' 1 0 1\n')
  out.write('end\n')
for r in models:
 st=r.get('door_state')
 if st not in ['closed','open','separate']:continue
 a=assets[r['source_collection']];p=(R/r['qc']).parent/'collision.smd';s=p.read_text();h,tri=s.split('triangles\n',1);lines=tri.splitlines()[:-1];ts=[]
 if st=='separate':
  pl=next(x for x in placements if x['model']==r['name']);leaves=[l for l in a['leaves'] if l['key']==pl['bone']]
 else:
  leaves=a['leaves'];assert all(len(bpy.data.objects[l['collision_panel']].data.vertices)==8 for l in leaves)
  body=lines[:-12*4*len(leaves)]
  for i in range(0,len(body),4):ts.append((body[i],[[float(x) for x in body[i+j].split()[1:9]] for j in [1,2,3]]))
 for l in leaves:
  m=Matrix.Translation(-Vector(l['pivot_m'])) if st=='separate' else trans(l,st);points=[m@p for n in l['objects'] for p in objpoints(bpy.data.objects[n])];ts.extend(hull(points))
 save(p,h,ts)
# Make native source armatures genuinely pose their rigid door meshes; rest axes match exported XYZ pivots.
for a in f['assets']:
 c=bpy.data.collections[a['collection']];arm=next(o for o in c.objects if o.type=='ARMATURE');bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 for b in arm.data.edit_bones:b.tail=b.head+Vector((0,.35,0));b.roll=0
 bpy.ops.object.mode_set(mode='OBJECT');arm.select_set(False)
 for l in a['leaves']:
  for name in l['objects']:
   o=bpy.data.objects[name];mod=o.modifiers.new('V074 rigid door bone','ARMATURE');mod.object=arm
bpy.ops.wm.save_as_mainfile(filepath=str(R/'native_scene/railway_compile_v07_4.blend'));print('REFINED_COLLISION_WITH_MOVING_SEALS_AND_HANDLES; NATIVE_RIG_FUNCTIONAL',flush=True)
