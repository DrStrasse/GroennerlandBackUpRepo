import bpy,json
from pathlib import Path
O=Path('/home/user/design/v03');T=O/'textures';T.mkdir(exist_ok=True);s=bpy.context.scene
# A separate bake branch. Engineering file retains individually editable parts and facial correctives.
source=[o for o in bpy.data.objects if o.type=='MESH' and o.get('v03_bound') and o.name!='army_male_04_stahlhelm_04_male'];clones=[]
for o in source:
 c=o.copy();c.data=o.data.copy();c.name='BAKE_'+o.name;s.collection.objects.link(c)
 if c.data.shape_keys:c.shape_key_clear()
 for mod in list(c.modifiers):c.modifiers.remove(mod)
 c.animation_data_clear();clones.append(c)
bpy.ops.object.select_all(action='DESELECT')
for o in clones:o.select_set(True)
bpy.context.view_layer.objects.active=clones[0];bpy.ops.object.join();atlas=bpy.context.object;atlas.name='V03_EQUIPMENT_ATLAS_PROOF_NOT_FINAL_LOWPOLY'
for o in source:bpy.data.objects.remove(o,do_unlink=True)
# UV proof on current detailed geometry, not a decimated game mesh.
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.006);bpy.ops.object.mode_set(mode='OBJECT');atlas.data.uv_layers.active.name='EquipmentAtlasUV'
materials=set(m for m in atlas.data.materials if m and m.use_nodes)
s.render.engine='CYCLES';s.cycles.samples=4;s.render.threads_mode='FIXED';s.render.threads=2;s.render.bake.margin=8;s.render.bake.use_selected_to_active=False;s.render.bake.use_clear=True
s.render.bake.use_pass_direct=False;s.render.bake.use_pass_indirect=False;s.render.bake.use_pass_color=True
maps={};tempnodes=[]
for label,btype,color in [('basecolor','DIFFUSE',True),('normal_OpenGL','NORMAL',False),('roughness','EMIT',False),('metallic','EMIT',False)]:
 im=bpy.data.images.new('V03_equipment_'+label,width=2048,height=2048,alpha=False);im.colorspace_settings.name='sRGB' if color else 'Non-Color';backups=[]
 for m in materials:
  nodes=m.node_tree.nodes;links=m.node_tree.links;tx=nodes.new('ShaderNodeTexImage');tx.image=im;nodes.active=tx;tempnodes.append((m,tx));out=next(n for n in nodes if n.type=='OUTPUT_MATERIAL');p=nodes.get('Principled BSDF')
  if label in ['roughness','metallic']:
   orig=out.inputs['Surface'].links[0].from_socket if out.inputs['Surface'].is_linked else None;em=nodes.new('ShaderNodeEmission');v=p.inputs['Roughness' if label=='roughness' else 'Metallic'].default_value if p else .5;em.inputs['Color'].default_value=(v,v,v,1);em.inputs['Strength'].default_value=1;links.new(em.outputs[0],out.inputs['Surface']);backups.append((m,out,orig,em))
 bpy.context.view_layer.objects.active=atlas;bpy.ops.object.bake(type=btype)
 im.filepath_raw=str(T/(label+'.png'));im.file_format='PNG';im.save();im.pack();maps[label]=im
 for m,out,orig,em in backups:
  if orig:m.node_tree.links.new(orig,out.inputs['Surface'])
  m.node_tree.nodes.remove(em)
 print('V03_BAKED',label,flush=True)
# Replace materials only on bake branch; retain bind weights from the copied objects.
m=bpy.data.materials.new('V03_ATLAS_PREVIEW');m.use_nodes=True;nodes=m.node_tree.nodes;links=m.node_tree.links;p=nodes.get('Principled BSDF');uv=nodes.new('ShaderNodeUVMap');uv.uv_map='EquipmentAtlasUV'
for label,inputname in [('basecolor','Base Color'),('roughness','Roughness'),('metallic','Metallic')]:
 tx=nodes.new('ShaderNodeTexImage');tx.image=maps[label];links.new(uv.outputs[0],tx.inputs['Vector']);links.new(tx.outputs['Color'],p.inputs[inputname])
nt=nodes.new('ShaderNodeTexImage');nt.image=maps['normal_OpenGL'];links.new(uv.outputs[0],nt.inputs['Vector']);normal=nodes.new('ShaderNodeNormalMap');normal.uv_map='EquipmentAtlasUV';links.new(nt.outputs['Color'],normal.inputs['Color']);links.new(normal.outputs[0],p.inputs['Normal']);atlas.data.materials.clear();atlas.data.materials.append(m)
for f in atlas.data.polygons:f.material_index=0
arm=atlas.modifiers.new('Skeletal weights retained','ARMATURE');arm.object=bpy.data.objects['army_male_04_rig'];arm.use_deform_preserve_volume=False
s['bake_status']='2048 atlas proof on detailed geometry. BaseColor, tangent OpenGL normal, roughness, metallic. NOT final high-to-low bake; strap facial corrective keys absent from this atlas branch.'
bpy.ops.wm.save_as_mainfile(filepath=str(O/'human_atlas_proof_v03.blend'),compress=True)
summary={'status':'done','resolution':[2048,2048],'maps':list(maps),'vertices':len(atlas.data.vertices),'triangles':sum(len(p.vertices)-2 for p in atlas.data.polygons),'uv':'EquipmentAtlasUV','scope':'new equipment only; current detailed mesh, not final lowpoly','normal_convention':'OpenGL tangent; Source conversion and VTF/VMT still needed','limits':['Not high-poly to low-poly selected-to-active baking.','No Source compilation or GMod validation.','Atlas proof branch omits chin-strap facial corrective shape keys; engineering scene preserves them.']}
(O/'bake_report.json').write_text(json.dumps(summary,indent=2));print('V03_BAKE_DONE',flush=True)
