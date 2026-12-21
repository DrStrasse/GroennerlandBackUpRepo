"""Actual project-rank0..16 source previews, both shoulders, each owner/department.
Textured deterministic normal-based emission lighting for legibility/fast source review,
not gameplay or native lighting acceptance. Garment cropping is render-only.
"""
from pathlib import Path
import bpy,os,sys,json,math,re
import numpy as np
from mathutils import Vector
P=Path(__file__).resolve().parent;code=(P/'render_headwear_dual.py').read_text().split('\ndept=')[0].replace("R=Path('/var/tmp/gr_female_fix05')","R=Path('/var/tmp/gr_pack_v13')").replace("B=R/'baseline_FIX04'","B=R/'women_published_V12'");exec(compile(code,'rank_source_preview_helpers','exec'));D=R/os.environ.get('RANK_REVIEW_DIR','rank_previews_v13');D.mkdir(exist_ok=True);mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['department']!='party'];native_material=mat;cache={}
def mat(name):
 m=native_material(name)
 if m.get('rank_preview_shader'):return m
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');link=next((l for l in nt.links if l.to_node==bs and l.to_socket.name=='Base Color'),None);source=link.from_socket if link else None;color=bs.inputs['Base Color'].default_value[:];out=nt.nodes.get('Material Output');em=nt.nodes.new('ShaderNodeEmission');geo=nt.nodes.new('ShaderNodeNewGeometry');dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(.25,-.40,.88);nt.links.new(geo.outputs['Normal'],dot.inputs[0]);mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY_ADD';mul.inputs[1].default_value=.45;mul.inputs[2].default_value=.55;nt.links.new(dot.outputs['Value'],mul.inputs[0]);mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.inputs[1].default_value=color;nt.links.new(mul.outputs[0],mix.inputs[2])
 if source:nt.links.new(source,mix.inputs[1])
 nt.links.new(mix.outputs[0],em.inputs['Color']);nt.links.new(em.outputs[0],out.inputs['Surface']);m['rank_preview_shader']=True;return m

def add(path,dy,crop=False,bounds=None):
 key=str(path)
 if key not in cache:
  d=read_smd(path);verts=[];norm=[];uv=[];faces=[];mis=[];names=[]
  for ma,tr in d['triangles']:
   pp=np.array([list(map(float,v[1:4])) for v in tr])
   if crop and (pp[:,2].max()<bounds[0]-.2 or pp[:,2].min()>bounds[1]+.25 or pp[:,1].max()<bounds[2]-.2 or pp[:,1].min()>bounds[3]+.2 or np.abs(pp[:,0]).max()<2.5):continue
   if ma not in names:names.append(ma)
   start=len(verts);faces.append((start,start+1,start+2));mis.append(names.index(ma))
   for v in tr:verts.append(tuple(map(float,v[1:4])));norm.append(tuple(map(float,v[4:7])));uv.append(tuple(map(float,v[7:9])))
  me=bpy.data.meshes.new(path.stem);me.from_pydata(verts,[],faces);me.update();lay=me.uv_layers.new();lay.data.foreach_set('uv',[x for t in uv for x in t]);me.polygons.foreach_set('material_index',mis);me.polygons.foreach_set('use_smooth',[True]*len(faces));me.normals_split_custom_set(norm)
  for name in names:me.materials.append(mat(name))
  cache[key]=me
 ob=bpy.data.objects.new(path.stem,cache[key]);bpy.context.collection.objects.link(ob);ob.location.y=dy
for m in mods:
 if os.environ.get('MODELS') and m['model'] not in os.environ['MODELS'].split(','):continue
 if os.environ.get('DEPTS') and m['department'] not in os.environ['DEPTS'].split(','):continue
 dest=D/f"{m['model']}_{m['department']}_ranks_00_16_both_shoulders.jpg"
 if dest.exists():continue
 bpy.ops.wm.read_factory_settings(use_empty=True);cache={};K=B;qcpath=B/m['qc'];f=qcpath.parent;mats={p.relative_to(B/'addon/materials').as_posix().lower():p for p in (B/'addon/materials').rglob('*') if p.is_file()};allp=[]
 for grade in [0,16]:allp.extend([list(map(float,v[1:4])) for ma,tr in read_smd(f/f'project_f_rank_{grade:02d}.smd')['triangles'] for v in tr])
 p=np.array(allp);bounds=[float(p[:,2].min()),float(p[:,2].max()),float(p[:,1].min()),float(p[:,1].max())];midz=(bounds[0]+bounds[1])/2;midy=(bounds[2]+bounds[3])/2;spacing=max(3.8,bounds[3]-bounds[2]+(bounds[1]-bounds[0])*.20+1.1)
 for grade in range(17):
  y=(8-grade)*spacing;add(f/'upper_long.smd',y,True,bounds);add(f/f'project_f_rank_{grade:02d}.smd',y)
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=2;scene.cycles.max_bounces=0;scene.cycles.use_denoising=False;scene.render.resolution_x=1000;scene.render.resolution_y=3300;scene.render.resolution_percentage=100;scene.world=bpy.data.worlds.new('Flat');scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.08,.10,.12,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.8;target=Vector((0,midy,midz));cam=bpy.data.cameras.new('Actual0..16 ranks both shoulders');cam.type='ORTHO';cam.ortho_scale=max(19.5*3300/1000,spacing*18);ob=bpy.data.objects.new('Ranks source review',cam);scene.collection.objects.link(ob);scene.camera=ob;ob.location=target+Vector((0,-.16,1)).normalized()*160;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler();scene.view_settings.view_transform='Standard';scene.render.image_settings.file_format='JPEG';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.quality=92;scene.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('ALL17_RANK_SOURCE_PREVIEW',m['model'],m['department'],flush=True)
