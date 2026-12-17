"""Read-only actual-source approval previews; no release installation or original edits."""
from pathlib import Path
import bpy,sys,json,math,re,colorsys
from mathutils import Vector
Q=Path(__file__).resolve().parent;V=Q/'visuals';V.mkdir(exist_ok=True);DRAFT=Q/'draft';DRAFT.mkdir(exist_ok=True)
sys.path.insert(0,str(Q));from smd_io_v26 import read_smd
M=json.loads((Q/'material_map.json').read_text());C=json.loads((Q/'holster_components.json').read_text());facecomp={f:c['component'] for c in C for f in c['faces']}
for row in M.values():
 if row.get('image'):row['image']=str(Q/row['image'])
def lin(rgb):return tuple(((v/12.92) if v<=.04045 else ((v+.055)/1.055)**2.4) for v in rgb)
def color(s):return tuple(int(s[i:i+2],16)/255 for i in [0,2,4])
def solid(name,hex,rough=.65,metal=0,grain=False):
 mat=bpy.data.materials.new(name);mat.use_nodes=True;p=mat.node_tree.nodes.get('Principled BSDF');c=lin(color(hex));p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if grain:
  tx=mat.node_tree.nodes.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=95;tx.inputs['Detail'].default_value=2;tc=mat.node_tree.nodes.new('ShaderNodeTexCoord');mat.node_tree.links.new(tc.outputs['Generated'],tx.inputs['Vector']);bump=mat.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.14;bump.inputs['Distance'].default_value=.007;mat.node_tree.links.new(tx.outputs['Fac'],bump.inputs['Height']);mat.node_tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
 return mat
def source_mat(name):
 mat=bpy.data.materials.get('src_'+name)
 if mat:return mat
 row=M.get(name);mat=solid('src_'+name,'53685C');p=mat.node_tree.nodes.get('Principled BSDF')
 if row and row.get('image'):
  tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(row['image'],check_existing=True);mat.node_tree.links.new(tex.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.8
 elif row and row['eye']:
  p.inputs['Base Color'].default_value=(*lin((.78,.78,.73)),1);p.inputs['Roughness'].default_value=.28
  # Simplified preview-only iris, positioned from the real QC eyeball centres (not a Source EyeRefract claim).
  male=name.startswith('m04_');right=('_r' in name if male else 'eyeball_r' in name);cx=(-1.265005 if right else 1.205995) if male else (-1.261 if right else 1.189);cz=(67.870012 if right else 67.876008) if male else (64.974013 if right else 64.972014)
  geo=mat.node_tree.nodes.new('ShaderNodeNewGeometry');sub=mat.node_tree.nodes.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';sub.inputs[1].default_value=(cx,0,cz);mat.node_tree.links.new(geo.outputs['Position'],sub.inputs[0]);mul=mat.node_tree.nodes.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(1,0,1);mat.node_tree.links.new(sub.outputs['Vector'],mul.inputs[0]);length=mat.node_tree.nodes.new('ShaderNodeVectorMath');length.operation='LENGTH';mat.node_tree.links.new(mul.outputs['Vector'],length.inputs[0]);ramp=mat.node_tree.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.105;ramp.color_ramp.elements[0].color=(.003,.005,.006,1);ramp.color_ramp.elements[1].position=.32;ramp.color_ramp.elements[1].color=(.60,.62,.59,1);r=ramp.color_ramp.elements.new(.13);r.color=(.055,.12,.14,1);r=ramp.color_ramp.elements.new(.28);r.color=(.06,.12,.14,1);r=ramp.color_ramp.elements.new(.30);r.color=(.01,.025,.028,1);mat.node_tree.links.new(length.outputs['Value'],ramp.inputs[0]);mat.node_tree.links.new(ramp.outputs['Color'],p.inputs['Base Color'])
 elif 'metal' in name:p.inputs['Base Color'].default_value=(*lin((.66,.58,.37)),1);p.inputs['Metallic'].default_value=.75;p.inputs['Roughness'].default_value=.35
 return mat
def import_smd(path,override=None,component_palette=None,affine=None):
 d=read_smd(path);vs=[];fs=[];ns=[];uv=[];mi=[];mats=[]
 for fi,(name,verts) in enumerate(d['triangles']):
  mat=component_palette[facecomp[fi]] if component_palette else override if override else source_mat(name)
  if mat not in mats:mats.append(mat)
  face=[]
  for v in verts:
   p=Vector([float(x) for x in v[1:4]]);n=Vector([float(x) for x in v[4:7]]).normalized()
   if affine:
    p=Vector((p.x*affine[0],p.y*affine[1],p.z+affine[2]));n=Vector((n.x/affine[0],n.y/affine[1],n.z)).normalized()
   face.append(len(vs));vs.append(p);ns.append(n);uv.append(tuple(float(x) for x in v[7:9]))
  fs.append(face);mi.append(mats.index(mat))
 me=bpy.data.meshes.new(path.stem);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(path.stem,me);bpy.context.collection.objects.link(o);layer=me.uv_layers.new()
 for loop in me.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
 for m in mats:me.materials.append(m)
 for p,i in zip(me.polygons,mi):p.material_index=i;p.use_smooth=True
 me.normals_split_custom_set(ns);return o

def scene(target,offset,scale,width=780,height=820):
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.world=bpy.data.worlds.new('Neutral studio');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.19,.22,.25,1);s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65
 for pos,power,size in [((-18,-27,30),25000,23),((24,-12,9),13000,20),((-4,22,20),24000,17)]:
  light=bpy.data.lights.new('Softbox','AREA');light.energy=power;light.shape='DISK';light.size=size;o=bpy.data.objects.new('Softbox',light);s.collection.objects.link(o);o.location=Vector(target)+Vector(pos);o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 cam=bpy.data.objects.new('Approval camera',bpy.data.cameras.new('Approval camera'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.data.clip_start=.01;cam.data.clip_end=1000;cam.location=Vector(target)+Vector(offset);cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=width;s.render.resolution_y=height;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX';s.render.film_transparent=False
 return s

def render(name):
 s=bpy.context.scene;s.render.filepath=str(V/(name+'.png'));bpy.ops.render.render(write_still=True);print('APPROVAL_RENDERED',name,flush=True)

def holster_palette(style):
 # Component-only material candidates. Every original coordinate, normal, UV and weight remains intact.
 colors={'A':('9A6842','67442F','525A5C'),'B':('563B2D','352A24','676B6A'),'C':('56615D','333C39','7A807D')};body,strap,metal=colors[style];base=solid('holster_'+style+'_leather',body,.53,grain=True);flap=solid('holster_'+style+'_flap',body,.48,grain=True);straps=solid('holster_'+style+'_mount_straps',strap,.60,grain=True);hardware=solid('holster_'+style+'_hardware',metal,.33,.72)
 return {i:(base if i in [1,7] else flap if i==0 else hardware if i in [9,10,11,12] else straps) for i in range(13)}

def save_hat_sources(sex,style,head_path):
 # Draft geometry only, with original target header and Head1-name mapping; no installation/QC edits.
 d=read_smd(head_path);bone=next(i for i,(n,p) in d['nodes'].items() if n=='ValveBiped.Bip01_Head1');raw=head_path.read_text();head=raw.split('triangles\n')[0];meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.get('is_hat')];p=DRAFT/(sex+'_'+style+'.smd');dg=bpy.context.evaluated_depsgraph_get()
 with p.open('w') as f:
  f.write(head+'triangles\n')
  for ob in meshes:
   e=ob.evaluated_get(dg);me=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg);me.calc_loop_triangles();uv=me.uv_layers.active;normals=me.corner_normals;nm=ob.matrix_world.to_3x3().inverted().transposed()
   for tri in me.loop_triangles:
    mat=me.materials[tri.material_index].name if me.materials else 'preview_cloth';f.write(re.sub('[^a-zA-Z0-9_]','_',mat)+'\n')
    for vi,li in zip(tri.vertices,tri.loops):
     v=ob.matrix_world@me.vertices[vi].co;n=(nm@normals[li].vector).normalized();u=uv.data[li].uv if uv else (v.x/12,v.y/12);f.write(str(bone)+' '+' '.join(f'{x:.6f}' for x in (*v,*n,*u))+f' 1 {bone} 1\n')
   e.to_mesh_clear()
  f.write('end\n')
