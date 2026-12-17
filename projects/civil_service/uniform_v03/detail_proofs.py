from pathlib import Path
import bpy,json,zipfile,sys
from mathutils import Vector,Euler
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));from smd_io_v26 import read_smd
roster={r['id']:r for r in json.loads((R/'ROSTER.json').read_text())};capqa={r['variant']:r for r in json.loads((R/'CAP_EMBLEM_QA.json').read_text())};views=[]
def world(d):
 out={}
 def at(i):
  if i not in out:
   v=d['frames'][0][i];m=Euler(v[3:6],'XYZ').to_matrix().to_4x4();m.translation=Vector(v[:3]);p=d['nodes'][i][1];out[i]=at(p)@m if p>=0 else m
  return out[i]
 for i in d['nodes']:at(i)
 return {d['nodes'][i][0]:out[i] for i in d['nodes']}
def render(s,name,target,offset,scale):
 cam=s.camera;cam.location=target+offset;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x=s.render.resolution_y=720;s.cycles.samples=16;s.cycles.use_denoising=False;s.render.filepath=str(R/'visuals'/(name+'.png'));bpy.ops.render.render(write_still=True);views.append(name+'.png')
for ident in ['female_01','male_04']:
 row=roster[ident];p=R/'modelpacks'/(ident+'_uniform_v03.zip')
 with zipfile.ZipFile(p) as z:temp=R/'detail_current.blend';temp.write_bytes(z.read(next(n for n in z.namelist() if n.endswith('.blend'))))
 bpy.ops.wm.open_mainfile(filepath=str(temp));s=bpy.context.scene;cols=[bpy.data.collections[n] for n in s['variant_collections']];targetworld=world(read_smd(R/row['head']));baseworld=world(read_smd(R/'assets'/('male04_head.smd' if row['sex']=='male' else 'female01_head.smd')));T=targetworld['ValveBiped.Bip01_Head1']@baseworld['ValveBiped.Bip01_Head1'].inverted();ref=capqa[row['sex']+'_party']['changed_only_state_pin'];front=(T.to_3x3()@Vector(ref['basis_front'])).normalized();right=(T.to_3x3()@Vector(ref['basis_right'])).normalized();origin=T@Vector(ref['origin'])
 for c in cols:c.hide_render=c.hide_viewport=(c.name!='party_trousers_A_band2')
 for label,offset in [('front',front*25),('oblique',front*25+right*14),('edge',front*7+right*25)]:render(s,ident+'_straight_cap_pin_macro_'+label,origin,offset,1.9)
 a=targetworld['ValveBiped.Bip01_R_UpperArm'].translation;e=targetworld['ValveBiped.Bip01_R_Forearm'].translation
 for dept in ['fg','gestapo','komitet']:
  for c in cols:c.hide_render=c.hide_viewport=(c.name!=dept+'_trousers')
  render(s,ident+'_'+dept+'_restored_tall_band_detail',a.lerp(e,.4),Vector((-70,-60,5)),22)
 temp.unlink()
(R/'DETAIL_PROOFS.json').write_text(json.dumps({'source':'Already packaged per-character scenes; no edits made','renders':views},indent=2));print('DETAIL_PROOFS_COMPLETE',flush=True)
