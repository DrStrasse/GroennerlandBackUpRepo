"""Women's hats copied from unchanged approved male archetypes, then ONLY similarity-fit.
No anisotropic scaling, no skull-hull per-vertex clamping, no crown/visor pinching.
Male source assets are read-only donors; women's native heads/original hairstyles immutable.
"""
from pathlib import Path
import os,sys,json,copy,math,hashlib
import numpy as np
import gc
import collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_pack_v13');B=R/'women_published_V12';M=R/'men_readonly_sources';O=R/os.environ.get('HAT_OUT','women_hat_refit_v13');O.mkdir(exist_ok=True);sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd,weights
mods=json.loads((B/'MODELS.json').read_text());men=json.loads((M/'MODELS.json').read_text());rows=[];profiles={};cache={}
def points(d):return np.array([list(map(float,v[1:4])) for ma,tr in d['triangles'] for v in tr])
def tree(d):
 p=points(d);return BVHTree.FromPolygons(p.tolist(),np.arange(len(p)).reshape(-1,3).tolist(),all_triangles=True)
def eye(q):
 import re
 a=re.findall(r'eyeball\s+"[^"]+"\s+"[^"]+"\s+([-\d.eE]+)\s+([-\d.eE]+)\s+([-\d.eE]+)',q.read_text(),re.I);return np.mean(np.array(a,float),axis=0)
def head_surface(root,m,cap=False):
 f=(root/m['qc']).parent;d=read_smd(f/'../common/head.smd');d['triangles']=[(ma,tr) for ma,tr in d['triangles'] if not any(k in ma.lower() for k in ['eyeball','mouth','eyelash'])]
 if cap:d['triangles']+=read_smd(f/'../common/fix05_bare_scalp.smd')['triangles']
 return d
def midpoint(a,b):
 q=(np.array(list(map(float,a[1:9])))+np.array(list(map(float,b[1:9]))))/2;n=q[3:6];n/=max(np.linalg.norm(n),1e-12);ww=collections.defaultdict(float)
 for v in [a,b]:
  for bi,w in weights(v):ww[bi]+=w*.5
 pairs=sorted(ww.items(),key=lambda x:-x[1]);return [str(pairs[0][0])]+[f'{x:.7f}' for x in q]+[str(len(pairs))]+[x for bi,w in pairs for x in [str(bi),f'{w:.8f}']]
def densify_hair(d,zmin):
 out=copy.deepcopy(d);out['triangles']=[]
 for ma,tr in d['triangles']:
  todo=[(tr,0)]
  while todo:
   t,depth=todo.pop();p=np.array([list(map(float,v[1:4])) for v in t]);length=np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1);i=int(np.argmax(length));j=(i+1)%3;k=(i+2)%3
   if p[:,2].max()>zmin and length[i]>.55 and depth<8:
    v=midpoint(t[i],t[j]);todo.extend([([t[i],v,t[k]],depth+1),([v,t[j],t[k]],depth+1)])
   else:out['triangles'].append((ma,copy.deepcopy(t)))
 return out
def crop_ponytail_opening(d,headbone,cx,ymin,zmax,halfwidth=1.35):
 # Polygon subtraction of a small open-bottom rear notch, never a skull-hull warp.
 def cut(poly,axis,bound,le):
  out=[]
  for i,a in enumerate(poly):
   b=poly[(i+1)%len(poly)];va=float(a[axis]) if isinstance(axis,int) else float(np.dot(a[:3],axis));vb=float(b[axis]) if isinstance(axis,int) else float(np.dot(b[:3],axis));ina=(va<=bound) if le else (va>=bound);inb=(vb<=bound) if le else (vb>=bound)
   if ina:out.append(a)
   if ina!=inb:
    t=(bound-va)/(vb-va);out.append(a+(b-a)*t)
  return out
 output=[];affected=0
 for ma,tr in d['triangles']:
  arr=np.array([list(map(float,v[1:9])) for v in tr]);lo=arr[:,:3].min(0);hi=arr[:,:3].max(0)
  if hi[0]<cx-halfwidth or lo[0]>cx+halfwidth or hi[1]<ymin or lo[2]>zmax:output.append((ma,tr));continue
  poly=list(arr);parts=[]
  planes=[(1,ymin,False)];zc=zmax-1.05
  for theta in np.linspace(0,np.pi,9):
   normal=np.array([np.cos(theta)/halfwidth,0.,np.sin(theta)/1.05]);planes.append((normal,1+normal[0]*cx+normal[2]*zc,True))
  for axis,bound,inside_le in planes:
   if not poly:break
   outside=cut(poly,axis,bound,not inside_le)
   if len(outside)>=3:parts.append(outside)
   poly=cut(poly,axis,bound,inside_le)
  affected+=1
  for part in parts:
   for j in range(1,len(part)-1):
    xyz=[part[0],part[j],part[j+1]]
    if np.linalg.norm(np.cross(xyz[1][:3]-xyz[0][:3],xyz[2][:3]-xyz[0][:3]))<1e-10:continue
    tt=[]
    for v in xyz:
     n=v[3:6]/max(np.linalg.norm(v[3:6]),1e-12);tt.append([str(headbone)]+[f'{x:.7f}' for x in (*v[:3],*n,*v[6:8])]+['1',str(headbone),'1.00000000'])
    output.append((ma,tt))
 d['triangles']=output;return affected
angles=np.linspace(-np.pi,np.pi,72,endpoint=False)
def band_profile(d,z,eye_hint=None,first=False):
 a=points(d);sel=a[np.abs(a[:,2]-z)<.6];assert len(sel)>10;cen=np.r_[(np.quantile(sel[:,:2],.02,axis=0)+np.quantile(sel[:,:2],.98,axis=0))/2,z];bt=tree(d)
 if first and eye_hint is not None:
  cen=np.array([eye_hint[0],eye_hint[1]+2.8,z]);card=[]
  for dr in [np.array([1.,0,0]),np.array([-1.,0,0]),np.array([0,1.,0]),np.array([0,-1.,0])]:
   h,_,_,_=bt.ray_cast(Vector(cen),Vector(dr),15);card.append(np.array(h) if h is not None else None)
  if all(h is not None for h in card):cen[0]=(card[0][0]+card[1][0])/2;cen[1]=(card[2][1]+card[3][1])/2
 rad=[]
 for theta in angles:
  dr=np.array([np.sin(theta),np.cos(theta),0.]);start=cen.copy();travel=0.;last=0.
  for step in range(16):
   h,no,ix,di=bt.ray_cast(Vector(start),Vector(dr),15-travel)
   if h is None:break
   travel+=di;last=travel
   if first:break
   start=np.array(h)+dr*.002;travel+=.002
  rad.append(last if last else np.nan)
 return cen,np.array(rad)
source_m=next(m for m in men if m['model']=='male_04' and m['department']=='fg');malehead=head_surface(M,source_m);maleeye=eye(M/source_m['qc'])
settings={'female_rochelle':{'tilt':6.},'female_zoey':{'tilt':3.},'female_06':{'tilt':2.}}
if (P/'WOMEN_V13_OWNER_TUNING.json').exists():
 for k,v in json.loads((P/'WOMEN_V13_OWNER_TUNING.json').read_text()).items():settings.setdefault(k,{}).update(v)
for ident in sorted(set(m['model'] for m in mods)):
 if os.environ.get('MODELS') and ident not in os.environ['MODELS'].split(','):continue
 own=next(m for m in mods if m['model']==ident and m['department']=='fg');head=head_surface(B,own,ident=='female_hawke');own_eye=eye(B/own['qc']);hg=next((g for g in own['bodygroups'] if g['name']=='Hair'),None);external=hg is not None and hg['states'][0]['file'] is not None;cfg=settings.get(ident,{});profiles[ident]={}
 for typ,bandz in [('peaked',70.30),('cap',70.0),('beret',69.45)]:
  cache.clear();gc.collect()
  if os.environ.get('HAT_TYPES') and typ not in os.environ['HAT_TYPES'].split(','):continue
  reference_head=malehead;reference_eye=maleeye;reference_root=M;reference_ident='male_04';reference_tilt=0.
  if typ=='cap':
   reference_root=B;reference_ident='female_06';rm=next(m for m in mods if m['model']=='female_06' and m['department']=='fg');reference_head=head_surface(B,rm);reference_eye=eye(B/rm['qc']);bandz=float(reference_eye[2]+2.2);reference_tilt=2.
  mc,mr=band_profile(reference_head,bandz);targetz=own_eye[2]+bandz-reference_eye[2]+cfg.get(typ+'_dz',cfg.get('dz',0));hc,hr=band_profile(head,targetz,own_eye,cfg.get('profile_first_surface',False));good=np.isfinite(hr)&np.isfinite(mr)&(mr>1.0);assert good.sum()>60;scale=float(np.quantile(hr[good]/mr[good],.88));scale=float(np.clip(scale,.82,1.12))*cfg.get(typ+'_scale',cfg.get('scale',1.));hc[0]+=cfg.get('dx',0.);hc[1]+=cfg.get(typ+'_dy',cfg.get('dy',0.));hc[2]=own_eye[2]+(bandz-reference_eye[2])*scale+cfg.get(typ+'_dz',cfg.get('dz',0));tilt=math.radians(cfg.get(typ+'_tilt',cfg.get('tilt',0.))-reference_tilt);rot=np.array([[1,0,0],[0,np.cos(tilt),-np.sin(tilt)],[0,np.sin(tilt),np.cos(tilt)]]);
  if cfg.get('front_pivot',0.):
   pivot=np.array([0.,-float(cfg['front_pivot']),0.]);hc+=pivot-rot@pivot
  profiles[ident][typ]={'uniform_scale':scale,'tilt_deg':math.degrees(tilt),'reference_band_center':mc.tolist(),'target_band_center':hc.tolist(),'original_head_band_ratio_p10_p90':np.quantile(hr[good]/mr[good],[.1,.9]).tolist(),'external_hair':external}
  for own_dep in [m for m in mods if m['model']==ident]:
   dep=own_dep['department'];donordep=dep if dep!='army' or typ=='cap' else 'fg';pool=mods if typ=='cap' else men;dm=next(m for m in pool if m['model']==reference_ident and m['department']==donordep);sp=(reference_root/dm['qc']).parent/f'hat_{typ}.smd';key=str(sp)
   if key not in cache:cache[key]=read_smd(sp)
   source=cache[key];template=read_smd((B/own_dep['qc']).parent/f'hat_{typ}.smd');headbone=next(i for i,(n,pa) in template['nodes'].items() if n=='ValveBiped.Bip01_Head1')
   for role in ['base','hair']:
    s=scale*(1.035 if role=='hair' and external else 1.);d=copy.deepcopy(template);d['triangles']=copy.deepcopy(source['triangles']);vv=[v for ma,tr in d['triangles'] for v in tr];old=points(source);new=(old-mc)@rot.T*s+hc
    for i,v in enumerate(vv):
     normal=rot@np.array(list(map(float,v[4:7])));normal/=max(np.linalg.norm(normal),1e-12);v[0]=str(headbone);v[1:7]=[f'{x:.7f}' for x in (*new[i],*normal)];v[9:]=['1',str(headbone),'1.00000000']
    if dep=='army':d['triangles']=[('army_f_cloth_upper' if ma=='hat_fg_cloth' else ma,tr) for ma,tr in d['triangles']]
    notch_faces=0
    if cfg.get('ponytail_opening',False):notch_faces=crop_ponytail_opening(d,headbone,own_eye[0],own_eye[1]+6.0,own_eye[2]+3.0)
    fn=f'hat_{typ}'+('_hair' if role=='hair' else '')+'.smd';out=O/'modelsrc'/ident/dep/fn;out.parent.mkdir(parents=True,exist_ok=True);write_smd(out,d);rows.append({'model':ident,'department':dep,'hat':typ,'role':role,'uniform_scale':s,'rotation_degrees':math.degrees(tilt),'donor':reference_root.name+'/'+sp.relative_to(reference_root).as_posix(),'donor_sha256':hashlib.sha256(sp.read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'triangles':len(d['triangles']),'singular_value_ratio':1.,'uniform_edge_length_ratio':s,'UV_artwork_preserved_from_donor':True,'local_ponytail_notch_affected_faces':notch_faces,'crown_and_visor_coordinates_not_warped':True,'department_cloth_remap_only':dep=='army','all_weights_native_female_Head1':True,'male_source_edited':False,'status':'REQUIRES_PER_OWNER_VISUAL_REVIEW'})
  print('RIGID_HAT_PROFILE',ident,typ,profiles[ident][typ],flush=True)
 # Refit ONLY separate external-hair copies against new hat inner surfaces. Original Hair0 unchanged.
 if external and not os.environ.get('SKIP_HAIR'):
  for own_dep in [m for m in mods if m['model']==ident]:
   dep=own_dep['department'];f=(B/own_dep['qc']).parent;hairgroup=next(g for g in own_dep['bodygroups'] if g['name']=='Hair')
   for hi,typ in enumerate(['peaked','cap','beret'],1):
    original=densify_hair(read_smd(f/hairgroup['states'][0]['file']),own_eye[2]+1.5);d=copy.deepcopy(original);hat=read_smd(O/'modelsrc'/ident/dep/f'hat_{typ}_hair.smd');bt=tree(hat);eye_z=own_eye[2];c=np.array([own_eye[0],-.35,eye_z+2.8]);mapped={}
    for ma,tr in d['triangles']:
     for v in tr:
      key=tuple(v[1:4]);p=np.array(list(map(float,key)))
      if key not in mapped:
       q=p.copy();t=np.clip((p[2]-(eye_z+1.8))/1.0,0,1);blend=t*t*(3-2*t);ray=p-c;le=np.linalg.norm(ray)
       if blend>0 and le>1e-7:
        h,no,idx,dist=bt.ray_cast(Vector(c),Vector(ray/le),18)
        if h is not None and le>dist-.12:q=p+(c+ray/le*max(.1,dist-.12)-p)*blend
        roof,_,_,_=bt.ray_cast(Vector((q[0],q[1],80)),Vector((0,0,-1)),20)
        if roof is not None and q[2]>roof.z-.12:q[2]+=(roof.z-.12-q[2])*blend
       mapped[key]=q
      v[1:4]=[f'{x:.7f}' for x in mapped[key]]
    # Actual copied hair smooth/hard groups preserved by the established normal recomputation.
    ns={};code=(P/'fit_headwear_dual.py').read_text();start=code.index('def remake_normals(');end=code.index('\nmods=',start);exec(code[start:end],{'np':np},ns);ns['remake_normals'](d,original);out=O/'modelsrc'/ident/dep/f'fix05_hair_hat{hi}.smd';write_smd(out,d)
reportfile=R/'WOMEN_V13_RIGID_HAT_BUILD.json'
if os.environ.get('MODELS') and reportfile.exists():
 old=json.loads(reportfile.read_text());keys={(r['model'],r['department'],r['hat'],r['role']) for r in rows};rows=[r for r in old['hats'] if (r['model'],r['department'],r['hat'],r['role']) not in keys]+rows;merged=old['owner_profiles']
 for ident,values in profiles.items():merged.setdefault(ident,{}).update(values)
 profiles=merged
report={'owner_profiles':profiles,'hats':rows,'native_heads_original_hairstyles_belts_holsters_and_men_edited':False,'status':'ISOLATED_NOT_INSTALLED_PENDING_VISUALS'};reportfile.write_text(json.dumps(report,indent=2));(P/'WOMEN_V13_RIGID_HAT_BUILD.json').write_text(json.dumps({'owner_profiles':profiles,'hat_files':len(rows),'full_transient_report':str(reportfile),'status':report['status']},indent=2));print('WOMEN_RIGID_HAT_COPIES_BUILT',len(rows),flush=True)
