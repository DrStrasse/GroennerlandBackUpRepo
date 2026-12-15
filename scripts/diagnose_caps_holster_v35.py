"""Neutral actual-source diagnostic renders; internal before fitting."""
from pathlib import Path
import sys,json,colorsys
# Read-only head import and neutral lighting reused, exact decoded face RGB.
prefix=Path('/home/user/scripts/preview_officer_glasses.py').read_text().split('\nrecords=[]')[0]
prefix=prefix.replace("if '_eye_' in name:","if '_eye' in name:")
prefix=prefix.replace("(-1.265 if name.endswith('_r') else 1.206,0,67.873)","EYES['right' if '_r' in name else 'left']")
prefix=prefix.replace("png=O/(name+'.png')","png=Path('/var/tmp/gr38/glasses_fit')/(name+'.png')")
exec(compile(prefix,'preview_officer_glasses_head_functions','exec'))
# Read-only SMD/material importer, with original smooth normals.
code=Path('/home/user/scripts/preview_v35_final.py').read_text().split("\nif MODE in ['all','mount']:")[0]
code=code.replace('ps=[];fs=[];uv=[];mats=[];idx=[]','ps=[];fs=[];uv=[];mats=[];idx=[];ns=[]').replace("for m,vs in d['triangles']:","for m,vs in d['triangles']:\n  ns.extend(tuple(map(float,v[4:7])) for v in vs)").replace('poly.use_smooth=False','poly.use_smooth=True\n me.normals_split_custom_set(ns)')
# Import only load(), avoiding renderer variable initialization and accidental renders.
start=code.index('def load(');end=code.index('\ndef render(');exec(compile(code[start:end],'actual_smd_material_import','exec'))
B=Path('/var/tmp/gr42/release/v35');BASE=B;W=Path('/var/tmp/gr43/trial_overlay');O=Path('/var/tmp/gr43/diagnostics');O.mkdir(parents=True,exist_ok=True);vmtmap={p.stem:p for p in (B/'addon/materials').rglob('*.vmt')}
def path(rel):return B/rel
for who in ['m04','m07','m09']:
 HEAD=B/('modelsrc/h/'+who+'/army/svc/head.smd');D=read_smd(HEAD);qc=(HEAD.parent/'model.qc').read_text();EYES={s:(float(x),0,float(z)) for s,x,y,z in re.findall(r'eyeball "eye_(right|left)" "[^"]+" ([^ ]+) ([^ ]+) ([^ ]+)',qc)}
 bpy.ops.wm.read_factory_settings(use_empty=True);reference_head();load('modelsrc/h/'+who+'/army/svc/cap_of.smd');cam=light((0,0,68.5));cam.data.ortho_scale=18;s=bpy.context.scene;s.cycles.samples=12;s.render.resolution_x=650;s.render.resolution_y=650;s.render.filepath=str(O/(who+'_cap_before.jpg'));bpy.ops.render.render(write_still=True)
 cam.location=Vector((20,-12,71));cam.rotation_euler=(Vector((0,0,68.5))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(O/(who+'_cap_side_before.jpg'));bpy.ops.render.render(write_still=True)
# False-color isolated components are an internal diagnostic, not a proposed color.
bpy.ops.wm.read_factory_settings(use_empty=True);d=read_smd(B/'modelsrc/h/m04/army/svc/holster.smd');groups=json.loads(Path('/var/tmp/gr43/components.json').read_text())['holster']
for row in groups:
 ps=[];fs=[];ns=[]
 for ti in row['face_ids']:
  m,vs=d['triangles'][ti];fs.append(tuple(range(len(ps),len(ps)+3)));ps.extend(tuple(map(float,v[1:4])) for v in vs);ns.extend(tuple(map(float,v[4:7])) for v in vs)
 me=bpy.data.meshes.new('component_'+str(row['id']));me.from_pydata(ps,[],fs);me.update();ob=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(ob);me.materials.append(solid(me.name,colorsys.hsv_to_rgb(row['id']/13,.75,.7),0,.6))
 for p in me.polygons:p.use_smooth=True
 me.normals_split_custom_set(ns)
cam=light((-8.8,0,40));cam.data.ortho_scale=13;s=bpy.context.scene;s.cycles.samples=12;s.render.resolution_x=650;s.render.resolution_y=650
for name,off in [('front',(-25,-25,10)),('side',(-30,0,4)),('rear',(8,-30,5))]:
 cam.location=Vector((-8.8,0,40))+Vector(off);cam.rotation_euler=(Vector((-8.8,0,40))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(O/('holster_components_'+name+'.jpg'));bpy.ops.render.render(write_still=True)
print('CAP_HOLSTER_SOURCE_DIAGNOSTICS_DONE',flush=True)
