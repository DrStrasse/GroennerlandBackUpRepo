"""Three separate actual eyeglass mesh proposals, not installed in model/QC.
Uses accepted male_04 head as a read-only fitting reference. Native game not run.
"""
import bpy,sys,math,re,struct,zlib,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path('/home/user');B=Path('/var/tmp/gr36/final/v35');O=Path('/var/tmp/gr37/glasses');O.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,header
HEAD=B/'modelsrc/h/m04/army/svc/head.smd';D=read_smd(HEAD);headbone=next(i for i,(n,p) in D['nodes'].items() if n=='ValveBiped.Bip01_Head1');mats={p.stem:p for p in (B/'addon/materials').rglob('*.vmt')}
def texmat(name):
 mat=bpy.data.materials.new(name);mat.use_nodes=True;p=mat.node_tree.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.62
 if '_eye_' in name:
  # Render-only neutral iris approximation: Source EyeRefract is not Blender.
  nt=mat.node_tree;g=nt.nodes.new('ShaderNodeNewGeometry');sub=nt.nodes.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';sub.inputs[1].default_value=(-1.265 if name.endswith('_r') else 1.206,0,67.873);nt.links.new(g.outputs['Position'],sub.inputs[0]);mul=nt.nodes.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(1,0,1);nt.links.new(sub.outputs['Vector'],mul.inputs[0]);length=nt.nodes.new('ShaderNodeVectorMath');length.operation='LENGTH';nt.links.new(mul.outputs['Vector'],length.inputs[0]);ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1]);ramp.color_ramp.elements[0].position=0;ramp.color_ramp.elements[0].color=(.002,.002,.002,1)
  for v,c in [(.11,(.003,.003,.003,1)),(.13,(.12,.075,.035,1)),(.25,(.16,.11,.06,1)),(.27,(.65,.65,.59,1))]:ramp.color_ramp.elements.new(v).color=c
  nt.links.new(length.outputs['Value'],ramp.inputs[0]);nt.links.new(ramp.outputs['Color'],p.inputs['Base Color']);return mat
 png=O/(name+'.png');assert png.is_file(),'Decode exact VTF before running Blender'
 tx=mat.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(png),check_existing=True);tx.interpolation='Linear';mat.node_tree.links.new(tx.outputs['Color'],p.inputs['Base Color']);return mat

def reference_head():
 ps=[];fs=[];uv=[];names=[];mi=[]
 for mat,vs in D['triangles']:
  if mat not in names:names.append(mat)
  fs.append(tuple(range(len(ps),len(ps)+3)));ps.extend(tuple(map(float,v[1:4])) for v in vs);uv.extend(tuple(map(float,v[7:9])) for v in vs);mi.append(names.index(mat))
 me=bpy.data.meshes.new('Unchanged male04 reference');me.from_pydata(ps,[],fs);me.update();ob=bpy.data.objects.new('REFERENCE_HEAD_DO_NOT_EXPORT',me);bpy.context.collection.objects.link(ob);layer=me.uv_layers.new()
 for loop in me.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
 for n in names:me.materials.append(texmat(n))
 for p,i in zip(me.polygons,mi):p.material_index=i;p.use_smooth=True
 return ob,BVHTree.FromPolygons([Vector(p) for p in ps],fs,all_triangles=True)

def solid(name,color,metal=.0,rough=.35):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m

def tube(name,pts,r,mat,closed=False):
 vs=[];fs=[];pts=[Vector(p) for p in pts];sides=8
 for i,p in enumerate(pts):
  direction=(pts[(i+1)%len(pts)]-pts[(i-1)%len(pts)]) if closed else pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)];direction.normalize();ref=Vector((0,0,1)) if abs(direction.z)<.9 else Vector((1,0,0));u=direction.cross(ref).normalized();v=direction.cross(u).normalized()
  for j in range(sides):a=2*math.pi*j/sides;vs.append(tuple(p+r*(u*math.cos(a)+v*math.sin(a))))
 for i in range(len(pts) if closed else len(pts)-1):
  k=(i+1)%len(pts)
  for j in range(sides):q=(j+1)%sides;fs.append((i*sides+j,k*sides+j,k*sides+q,i*sides+q))
 if not closed:fs.extend([tuple(reversed(range(sides))),tuple((len(pts)-1)*sides+j for j in range(sides))])
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(mat)
 for p in me.polygons:p.use_smooth=True
 return ob

def surface(name,pts,mat):
 me=bpy.data.meshes.new(name);me.from_pydata(pts,[],[tuple(range(len(pts)))]);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(mat);mod=ob.modifiers.new('Real lens thickness','SOLIDIFY');mod.thickness=.015;return ob

def light(target):
 s=bpy.context.scene;s.world=bpy.data.worlds.new('Neutral studio');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.18,.21,1)
 for pos,energy,size in [((8,-15,15),4000,9),((-10,-8,5),2100,8),((0,8,12),3200,8)]:
  ld=bpy.data.lights.new('Large softbox','AREA');ld.energy=energy;ld.size=size;ob=bpy.data.objects.new('Softbox',ld);s.collection.objects.link(ob);ob.location=Vector(target)+Vector(pos);ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
 cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=14;cam.location=Vector(target)+Vector((9,-26,4));cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=820;s.render.resolution_y=820;s.render.resolution_percentage=100;s.view_settings.view_transform='Standard';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;return cam

def export_smd(objects,dest):
 ls=header(D,frames={0:D['frames'][0]})+['triangles'];deps=bpy.context.evaluated_depsgraph_get();triangles=0
 for ob in objects:
  ev=ob.evaluated_get(deps);me=ev.to_mesh();me.calc_loop_triangles()
  for tri in me.loop_triangles:
   ls.append('glass_lens' if 'lens' in ob.name else 'glass_frame');triangles+=1
   for vi in tri.vertices:
    v=me.vertices[vi];p=ob.matrix_world@v.co;n=ob.matrix_world.to_3x3()@v.normal;n.normalize();ls.append(str(headbone)+' '+' '.join(f'{x:.9f}' for x in [*p,*n,.5,.5])+f' 1 {headbone} 1.000000000')
  ev.to_mesh_clear()
 ls.append('end');dest.write_text('\n'.join(ls)+'\n');return triangles

records=[]
for key,label,shape,color,radius in [('01_oval','Thin oval metal','oval',(.19,.20,.22),.027),('02_round','Round gunmetal','round',(.11,.095,.075),.030),('03_dark','Dark rounded rectangular','rect',(.012,.015,.021),.060)]:
 bpy.ops.wm.read_factory_settings(use_empty=True);head,bvh=reference_head();metal=solid('Frame proposal',color,.8 if shape!='rect' else .05,.28 if shape!='rect' else .35);padmat=solid('Nose pad translucent grey',(.27,.29,.3),0,.42);glass=solid('Clear optical lens',(.95,.98,1),0,.025);pr=glass.node_tree.nodes.get('Principled BSDF');pr.inputs['Transmission Weight'].default_value=1;pr.inputs['IOR'].default_value=1.45;pieces=[];gaps=[]
 def support(x,z):
  hit,normal,ii,dist=bvh.ray_cast(Vector((x,-20,z)),Vector((0,1,0)),40);return hit.y if hit else None
 def facepoint(x,z):
  y=-5.2+.55*(abs(x)-1.43);h=support(x,z)
  if h is not None:y=min(y,h-.10-radius)
  if h is not None:gaps.append(h-y-radius)
  return (x,y,z)
 for side in [-1,1]:
  pts=[];rx=.95 if shape=='round' else 1.01;rz=.94 if shape=='round' else .67;N=72
  for j in range(N):
   a=2*math.pi*j/N;c=math.cos(a);s=math.sin(a)
   if shape=='rect':c=math.copysign(abs(c)**.52,c);s=math.copysign(abs(s)**.52,s)
   pts.append(facepoint(side*1.43+rx*c,67.93+rz*s))
  pieces.append(tube('rim_'+str(side),pts,radius,metal,True));pieces.append(surface('lens_'+str(side),pts,glass))
  outer=facepoint(side*(1.43+rx),68.03);temple=[outer,(side*2.80,-3.65,68.06),(side*3.04,-2.5,68.05),(side*3.20,-.9,67.97),(side*3.26,.8,67.82),(side*3.20,1.65,67.60),(side*3.12,1.95,67.10)];pieces.append(tube('temple_'+str(side),temple,radius*1.15,metal))
  pads=[(side*.43,-5.55,68.07),(side*.40,-5.50,67.83)];pieces.append(tube('nosepad_'+str(side),pads,.065,padmat))
 bridge=[(-.48,-5.80,68.15),(-.34,-5.87,68.35),(0,-5.91,68.43),(.34,-5.87,68.35),(.48,-5.80,68.15)];pieces.append(tube('bridge',bridge,radius,metal));cam=light((0,0,66.8));s=bpy.context.scene;s.render.filepath=str(O/(key+'.jpg'));bpy.ops.render.render(write_still=True)
 # Side view is also separate and uses exactly the same actual geometry.
 cam.location=Vector((20,-12,69));cam.rotation_euler=(Vector((0,0,66.8))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(O/(key+'_side.jpg'));bpy.ops.render.render(write_still=True)
 cam.location=Vector((9,-26,70.8));cam.rotation_euler=(Vector((0,0,66.8))-cam.location).to_track_quat('-Z','Y').to_euler();triangles=export_smd(pieces,O/(key+'.smd'))
 for image in bpy.data.images:
  if image.source=='FILE':image.pack()
 bpy.ops.wm.save_as_mainfile(filepath=str(O/(key+'.blend')),compress=True);records.append({'id':key,'label':label,'reference':'Accepted male_04 head, unchanged','candidate_triangles':triangles,'perimeter_front_ray_min_gap':min(gaps),'fit_status':'Preliminary perimeter front-ray check only; nose pads/temples/whole-volume/flexes need review','installed_in_model':False,'QC_changed':False,'approved':False});print('GLASSES_PROPOSAL_RENDERED',key,triangles,flush=True)
(O/'PROPOSALS.json').write_text(json.dumps({'proposals':records,'reference_head_sha256':hashlib.sha256(HEAD.read_bytes()).hexdigest(),'accepted_archive_modified':False,'compiled':False,'game_executed':False},indent=2)+'\n')
