from pathlib import Path
import bpy,json,zipfile,hashlib,shutil
from mathutils import Vector
R=Path(__file__).resolve().parent;packs=json.loads((R/'PACKS.json').read_text());fixed=[]
for pack in packs:
 ident=pack['model'];p=R/'modelpacks'/pack['archive']
 with zipfile.ZipFile(p) as z:
  entry=next(n for n in z.namelist() if n.endswith('.blend'));temp=R/'alpha_work.blend';temp.write_bytes(z.read(entry))
 bpy.ops.wm.open_mainfile(filepath=str(temp));s=bpy.context.scene;count=0
 for m in bpy.data.materials:
  if not m.name.startswith('head_') or not m.use_nodes:continue
  if 'hair' in m.name or 'lash' in m.name:continue
  for node in m.node_tree.nodes:
   if node.type=='TEX_IMAGE' and node.image:node.image.alpha_mode='NONE';count+=1
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True)
 replacement=p.with_suffix('.zip.new')
 with zipfile.ZipFile(p) as src,zipfile.ZipFile(replacement,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as dst:
  for info in src.infolist():
   if info.filename==entry:dst.write(temp,entry)
   else:
    with src.open(info) as inp,dst.open(info.filename,'w',force_zip64=True) as out:shutil.copyfileobj(inp,out)
 with zipfile.ZipFile(replacement) as z:assert z.testzip() is None
 replacement.replace(p);temp.unlink();pack['bytes']=p.stat().st_size;pack['sha256']=hashlib.sha256(p.read_bytes()).hexdigest();pack['head_preview_ignores_phong_alpha_mask']=True;fixed.append({'model':ident,'material_nodes':count,'head_geometry_uv_and_original_sources_unchanged':True});(R/'PACKS.json').write_text(json.dumps(packs,indent=2))
 if ident in ['female_07','female_wraith']:
  cols=[bpy.data.collections[n] for n in s['variant_collections']];rig=next(o for o in s.objects if o.type=='ARMATURE')
  for c in cols:
   if c.name.endswith('_skirt') and not c.name.startswith('party'):continue
   for cc in cols:cc.hide_render=cc.hide_viewport=(cc!=c)
   target=Vector((0,0,36));cam=s.camera;cam.location=target+Vector((21,-130,15));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=84;s.cycles.samples=12;s.cycles.use_denoising=False;s.render.resolution_x=520;s.render.resolution_y=700;s.render.filepath=str(R/'visuals'/(ident+'_'+c.name+'_full.png'));bpy.ops.render.render(write_still=True)
   if c.name=='party_trousers_A':
    a=rig.data.bones['ValveBiped.Bip01_R_UpperArm'].head_local;e=rig.data.bones['ValveBiped.Bip01_R_Forearm'].head_local;target=a.lerp(e,.64);cam.location=target+Vector((-100,-18,8));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=17;s.render.resolution_x=s.render.resolution_y=720;s.render.filepath=str(R/'visuals'/(ident+'_party_trousers_A_outer_shoulder.png'));bpy.ops.render.render(write_still=True)
 print('PREVIEW_ALPHA_FIXED',ident,flush=True)
(R/'PREVIEW_SHADER_FIX.json').write_text(json.dumps({'method':'Ignore Source phong-mask alpha for opaque preview face textures; retain true hair/lash alpha; no source pixels changed','models':fixed},indent=2));print('PREVIEW_ALPHA_FIX_COMPLETE',flush=True)
