"""Owner-specific corrections from individually READ V8 four-view sheets.
No global beret lift. Original heads, Hair0..3, belts, accessory meshes untouched.
"""
from pathlib import Path
import os,json,copy,numpy as np
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';H=R/'head_dual_v8';ns={'__file__':str(P/'fit_headwear_dual.py')};exec((P/'fit_headwear_dual.py').read_text().split('mods=')[0],ns);read_smd=ns['read_smd'];write_smd=ns['write_smd'];normals=ns['remake_normals'];smooth=ns['smooth'];rows=[]
patches={'female_01':([-1.3,2.85,67.5],[2.4,1.3,1.4],[0.,.40,.12]),'female_03':([-3.,-.75,67.6],[1.05,1.9,1.5],[-.40,0.,.10]),'female_fang':([-.2,2.75,66.9],[2.1,1.3,1.9],[0.,.47,.12])}
for ident,(c,r,delta) in patches.items():
 ns['ident']=ident
 for dep in ['fg','party']:
  folder=B/'modelsrc'/ident/dep;root=H/'modelsrc'/ident/dep
  for role in ['base','hair']:
   name='hat_beret'+('_hair' if role=='hair' else '')+'.smd';path=root/name;d=read_smd(path);orig=copy.deepcopy(d);vs=[v for _,t in d['triangles'] for v in t];p=np.array([list(map(float,v[1:4])) for v in vs]);w=np.maximum(0,1-np.sum(((p-np.array(c))/np.array(r))**2,axis=1))**2;q=p+w[:,None]*np.array(delta)
   for j,v in enumerate(vs):v[1:4]=[f'{x:.7f}' for x in q[j]]
   normals(d,orig);path.unlink();write_smd(path,d);rows.append({'model':ident,'department':dep,'file':name,'local_center':c,'support_radii':r,'local_peak_delta_su':delta,'max_actual_displacement_su':float(np.linalg.norm(q-p,axis=1).max()),'global_beret_lift':0.})
  if ident=='female_01':
   for role in ['base','hair']:
    name='hat_cap'+('_hair' if role=='hair' else '')+'.smd';path=root/name;src=read_smd(folder/'hat_cap.smd');d=copy.deepcopy(src);vs=[v for _,t in d['triangles'] for v in t];p=np.array([list(map(float,v[1:4])) for v in vs]);q=ns['map_base'](p,ns['PROFILES'][ident],'hat_cap',role=='hair');q[:,2]+=.10
    # Return the cap to a coherent owner-specific seating, not a kinked front band.
    # No post-fit local band lifts: native horizontal decorative bands stay coherent.
    for j,v in enumerate(vs):v[1:4]=[f'{x:.7f}' for x in q[j]];v[9:]=['1',str(next(i for i,(n,_) in d['nodes'].items() if n=='ValveBiped.Bip01_Head1')),'1.00000000']
    normals(d,src);path.unlink();write_smd(path,d);rows.append({'model':ident,'department':dep,'file':name,'source':'unwarped compact FIX04 cap owner map','cap_translation_z_su':.10,'cap_extra_rear_translation_su':0.,'front_band_local_warp_removed':True,'needs_visual_review':True})
(P/'HEADWEAR_DUAL_V8_VISUAL_PATCHES.json').write_text(json.dumps(rows,indent=2));print('INDIVIDUAL_VISUAL_PATCHES_APPLIED',len(rows),flush=True)
