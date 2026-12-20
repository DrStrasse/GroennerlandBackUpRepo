"""Vectorized all-owner 17-rank builder, genuine FIX02 / Army V35 provenance.
09..12 retain original boards and patterns, with EXPLICIT same-project star restoration.
Every owner is fitted to her own clean shoulder frame and actual tunic triangles.
"""
from pathlib import Path
import sys,os,json,copy,collections,hashlib
import numpy as np
from mathutils import Vector
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';O=R/'rank_full'
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,header,weights
ns={'__file__':str(P/'build_ranks_v2.py')};exec((P/'build_ranks_v2.py').read_text().split('plan=')[0],ns);frame=ns['frame'];points=ns['points'];bvh=ns['bvh']
plan={(r['family'],r['grade']):{int(i):v for i,v in r['triangle_lift_su'].items()} for r in json.loads((P/'RANK_RELIEF_CLEARANCE_PLAN.json').read_text())};reports=[]
models=[m['model'] for m in json.loads((B/'MODELS.json').read_text()) if m['department']=='fg'];models=os.environ.get('MODELS',','.join(models)).split(',')

def fix_normals(pos,origpos,orignormal):
 p=pos.reshape(-1,3,3);s=origpos.reshape(-1,3,3);nf=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);sf=np.cross(s[:,1]-s[:,0],s[:,2]-s[:,0]);desired=np.repeat(nf,3,axis=0);sourceface=np.repeat(sf,3,axis=0);sign=np.sign(np.einsum('ij,ij->i',sourceface,orignormal));sign[sign==0]=1;desired*=sign[:,None];_,inv=np.unique(np.round(np.column_stack([origpos,orignormal]),5),axis=0,return_inverse=True);acc=np.zeros((inv.max()+1,3));np.add.at(acc,inv,desired);n=acc[inv];bad=np.linalg.norm(n,axis=1)<1e-12;n[bad]=orignormal[bad];n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-12);dn=desired/np.maximum(np.linalg.norm(desired,axis=1)[:,None],1e-12);bad=(np.einsum('ij,ij->i',n,dn)<.05)&(np.linalg.norm(desired,axis=1)>1e-12);n[bad]=dn[bad];return n

def skin_array(tris,indices,hits):
 tri=np.array([[list(map(float,v[1:4])) for v in tris[i]] for i in indices]);a=tri[:,0];ab=tri[:,1]-a;ac=tri[:,2]-a;h=hits-a;dot=lambda x,y:np.einsum('ij,ij->i',x,y);aa=dot(ab,ab);bb=dot(ab,ac);cc=dot(ac,ac);ha=dot(h,ab);hb=dot(h,ac);den=aa*cc-bb*bb;den[np.abs(den)<1e-12]=1.;w1=(cc*ha-bb*hb)/den;w2=(aa*hb-bb*ha)/den;bw=np.maximum(np.column_stack([1-w1-w2,w1,w2]),0);bw/=bw.sum(1)[:,None];out=[]
 for j,i in enumerate(indices):
  ww=collections.defaultdict(float)
  for k,v in enumerate(tris[i]):
   for bone,w in weights(v):ww[bone]+=float(bw[j,k])*w
  pairs=sorted(ww.items(),key=lambda a:-a[1])[:3];total=sum(w for _,w in pairs);pairs=[(i,w/total) for i,w in pairs if w/total>1e-8];out.append(pairs)
 return out

for family in os.environ.get('FAMILIES','fg,army').split(','):
 D=R/'donor_FIX02/modelsrc/male_04/fg' if family=='fg' else R/'donor_V35/v35/modelsrc/h/m04/army/svc';blank=read_smd(D/'rank_00.smd');sf={s:frame(points(blank,s),s) for s in [-1,1]};sb={s:bvh(blank,s)[0] for s in [-1,1]};grades=[];allkeys=[]
 for grade in range(17):
  repaired=R/'rank_star_restored'/family/f'rank_{grade:02d}.smd';path=repaired if repaired.exists() else D/f'rank_{grade:02d}.smd';d=read_smd(path);vv=[v for _,tr in d['triangles'] for v in tr];pos=np.array([list(map(float,v[1:4])) for v in vv]);normal=np.array([list(map(float,v[4:7])) for v in vv]);lift=np.repeat([0. if repaired.exists() else plan.get((family,grade),{}).get(i,0.) for i in range(len(d['triangles']))],3);keys=np.column_stack([pos,lift]);start=len(allkeys);allkeys.extend(keys.tolist());grades.append({'grade':grade,'d':d,'vv':vv,'pos':pos,'norm':normal,'start':start,'end':len(allkeys),'source':str(path),'restored_stars':repaired.exists()})
 uniq,inv=np.unique(np.array(allkeys),axis=0,return_inverse=True);side=np.where(uniq[:,0]>0,1,-1);locals=np.zeros((len(uniq),3));height=np.zeros(len(uniq))
 for s in [-1,1]:
  idx=np.where(side==s)[0];c,M,ext=sf[s];locals[idx]=(uniq[idx,:3]-c)@M
  for j in idx:
   flat=c+M@np.array([locals[j,0],locals[j,1],0.]);hit,_,_,_=sb[s].ray_cast(Vector(flat-M[:,2]*4),Vector(M[:,2]),8);floor=float(np.dot(np.array(hit)-c,M[:,2])) if hit is not None else -.12;height[j]=max(0.,locals[j,2]-floor)+uniq[j,3]
 print('RANK_SOURCE_PARAMETERIZATION',family,len(uniq),'unique source positions',flush=True)
 for ident in models:
  folder=B/'modelsrc'/ident/family;u=read_smd(folder/'upper_long.smd');native=read_smd(folder/'rank_approved_V04_blank.smd');tf={s:frame(points(native,s),s) for s in [-1,1]};new=np.zeros((len(uniq),3));ws=[None]*len(uniq);stat={}
  for s in [-1,1]:
   idx=np.where(side==s)[0];c,M,ext=sf[s];tc,TM,te=tf[s];sc=np.array([np.clip(te[0]/ext[0],.65,1.05),np.clip(te[1]/ext[1],.85,1.12),1.]);base=tc+np.column_stack([locals[idx,0]*sc[0],locals[idx,1]*sc[1],np.zeros(len(idx))])@TM.T;tb,tris=bvh(u,s);hits=[];ixs=[];miss=0
   for p in base:
    h,n,ix,dist=tb.ray_cast(Vector(p+TM[:,2]*5),Vector(-TM[:,2]),10)
    if h is None:h,n,ix,dist=tb.find_nearest(Vector(p));miss+=1
    hits.append(h);ixs.append(ix)
   hits=np.array(hits);new[idx]=base+(((hits-base)@TM[:,2])+.065+height[idx])[:,None]*TM[:,2];pairs=skin_array(tris,ixs,hits)
   for j,w in zip(idx,pairs):ws[j]=w
   stat[str(s)]={'unique_points':len(idx),'ray_misses_with_nearest_fallback':miss,'local_frame_extent_scale':sc.tolist()}
  deps=['fg','orpo','gestapo','komitet'] if family=='fg' else ['army'];headers={dep:header(u if dep==family else read_smd(B/'modelsrc'/ident/dep/'upper_long.smd')) for dep in deps}
  for g in grades:
   vv=g['vv'];ii=inv[g['start']:g['end']];pos=new[ii];normal=fix_normals(pos,g['pos'],g['norm']);vlines=[]
   for j,v in enumerate(vv):
    pairs=ws[ii[j]];suffix=' '.join([str(len(pairs))]+[x for i,w in pairs for x in [str(i),f'{w:.8f}']]);vlines.append(str(pairs[0][0])+' '+' '.join(f'{x:.7f}' for x in (*pos[j],*normal[j]))+' '+' '.join(v[7:9])+' '+suffix)
   deps=['fg','orpo','gestapo','komitet'] if family=='fg' else ['army']
   for dep in deps:
    # Native skeleton/header of this owner, not a copied male skeleton or foreign woman's head rig.
    lines=headers[dep]+['triangles'];prefix={'orpo':'m04_orpo_s','gestapo':'m04_sec_s','komitet':'m04_sec_s'}.get(dep)
    for i,(mat,tr) in enumerate(g['d']['triangles']):lines.append(mat.replace('m04_fg_s',prefix) if prefix else mat);lines.extend(vlines[i*3:i*3+3])
    dest=O/'modelsrc'/ident/dep/f'project_f_rank_{g["grade"]:02d}.smd';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text('\n'.join(lines+['end'])+'\n')
   print('RANK_FULL_FIT',ident,family,g['grade'],flush=True)
  reports.append({'model':ident,'family':family,'grades':17,'own_target_frames_and_tunic':True,'source':str(D),'same_project_star_detail_restoration_grades':[9,10,11,12],'UV_unchanged_except_explicit_restored_symbols_using_actual_target_palette':True,'mirrored_artwork':False,'max_bone_influences':3,'stats':stat,'native_acceptance':False});(P/'RANK_FULL_FIT.json').write_text(json.dumps(reports,indent=2))
