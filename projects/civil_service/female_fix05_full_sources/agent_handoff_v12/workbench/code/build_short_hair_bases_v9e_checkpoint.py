"""Hawke/Wraith only: donor-profile skull closure + thin textured short-hair shell.
01/02/04/06/07 are read-only references. No native face/head/hair/belt write.
This replaces the rejected analytic egg/dome with actual native01/02 head surfaces.
"""
from pathlib import Path
import sys,json,copy,hashlib,collections,struct,subprocess,os
sys.path.insert(0,'/var/tmp/gr_female_fix05/python311_deps')
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';O=R/'short_base_v9';O.mkdir(exist_ok=True);sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd,weights
scope=json.loads((P/'SHORT_HAIR_BASE_V9_USER_SCOPE.json').read_text());assert scope['approved_models']==['female_hawke','female_wraith']
ns={'__file__':str(P/'fit_headwear_dual.py')};exec((P/'fit_headwear_dual.py').read_text().split('mods=')[0],ns);remake_normals=ns['remake_normals'];reports=[]
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def tree(p):return BVHTree.FromPolygons(p.reshape(-1,3).tolist(),np.arange(p.size//3).reshape(-1,3).tolist(),all_triangles=True)
def vtf(im):
 levels=[im.convert('RGBA')]
 while levels[-1].width>1 or levels[-1].height>1:levels.append(levels[-1].resize((max(1,levels[-1].width//2),max(1,levels[-1].height//2)),Image.Resampling.BOX))
 w,h=im.size;hd=bytearray(80);hd[:4]=b'VTF\0';struct.pack_into('<III',hd,4,7,2,80);struct.pack_into('<HHIHH',hd,16,w,h,0x2000,1,0);struct.pack_into('<fI',hd,48,1.,0);hd[56]=len(levels);struct.pack_into('<I',hd,57,0xffffffff);struct.pack_into('<H',hd,63,1);return bytes(hd)+b''.join(i.tobytes() for i in reversed(levels))
def mkvertex(p,n,uv,ww):
 ww=sorted(((i,w) for i,w in ww.items() if w>1e-9),key=lambda a:-a[1]);s=sum(w for i,w in ww);return [str(ww[0][0])]+[f'{x:.7f}' for x in (*p,*n,*uv)]+[str(len(ww))]+[x for i,w in ww for x in [str(i),f'{w/s:.8f}']]
def mid(a,b):
 q=(np.array(list(map(float,a[1:9])))+np.array(list(map(float,b[1:9]))))/2;n=q[3:6];n/=max(np.linalg.norm(n),1e-12);return mkvertex(q[:3],n,q[6:8],{0:1.})
for ident,mat,donor,donormat,scale,eye in [
 ('female_hawke','hawke_face','female_01','joey_facemap',[.96,.79,.94],[0.,-2.88,64.47]),
 ('female_wraith','kit_facemap_diff','female_02','kanisha_cylmap',[.93,.89,.90],[-.06,-3.38,64.435])]:
 src=B/'modelsrc'/ident/'common/head.smd';d=read_smd(src);srcsha=sha(src);bone=next(i for i,(n,p) in d['nodes'].items() if n=='ValveBiped.Bip01_Head1');donpath=B/'modelsrc'/donor/'common/head.smd';dd=read_smd(donpath);dsha=sha(donpath);dontris=[t for m,t in dd['triangles'] if m==donormat];ds=np.array([[list(map(float,v[1:4])) for v in t] for t in dontris]);eyepts=np.array([list(map(float,v[1:4])) for m,t in dd['triangles'] if 'eyeball' in m for v in t]);deye=eyepts.mean(0);deye[0]=0.;deye[2]=64.97;scale=np.array(scale);eye=np.array(eye)
 def transform(a):return (a-deye)*scale+eye
 donorpos=transform(ds);dbt=tree(donorpos);center=np.array([eye[0],-.15,64.7]);hit,_,_,_=dbt.ray_cast(Vector(center),Vector((0,0,1)),10);assert hit is not None;apex=np.array(hit)
 # Respect the already fitted ORIGINAL no-external-hair hats, without editing hats.
 hat_trees=[];hat_fingerprints=set();hat_adjustments=[]
 for dep in ['fg','orpo','gestapo','komitet','army','party']:
  for hat in ['peaked','cap','beret']:
   hd=read_smd(R/'candidate/modelsrc'/ident/dep/('hat_'+hat+'.smd'))
   hp=np.array([[list(map(float,v[1:4])) for v in tr] for ma,tr in hd['triangles'] if 'cloth' in ma])
   if not hp.size:continue
   hsh=hashlib.sha256(hp.tobytes()).hexdigest()
   if hsh in hat_fingerprints:continue
   hat_fingerprints.add(hsh);hat_trees.append(tree(hp))
 def hat_distance(dr):
  limit=15.
  for ht in hat_trees:
   hh,hn,_,hd=ht.ray_cast(Vector(center),Vector(dr),15.)
   if hh is not None and hh.z>66.6 and hd>1.0:limit=min(limit,hd)
  return limit
 def under_hats(q,margin):
  if q[2]<66.75:return q
  vec=q-center;le=np.linalg.norm(vec);dr=vec/max(le,1e-12);limit=hat_distance(dr)-margin
  if le>limit:hat_adjustments.append(float(le-limit));q=center+dr*limit
  return q
 # Reconstruct exactly the actual owner cranial seam, not an oval invented boundary.
 tri=[t for m,t in d['triangles'] if m==mat];vv=[v for t in tri for v in t];p=np.array([list(map(float,v[1:4])) for v in vv]);u,iv=np.unique(np.round(p,5),axis=0,return_inverse=True);ed=collections.Counter(tuple(sorted((int(t[k]),int(t[(k+1)%3])))) for t in iv.reshape(-1,3) for k in range(3));adj=collections.defaultdict(set)
 for (a,b),n in ed.items():
  if n==1:adj[a].add(b);adj[b].add(a)
 seen=set();comps=[]
 for a in adj:
  if a in seen:continue
  stack=[a];comp=[]
  while stack:
   x=stack.pop()
   if x in seen:continue
   seen.add(x);comp.append(x);stack+=list(adj[x]-seen)
  comps.append(comp)
 comp=max((c for c in comps if u[c,2].max()>66.5),key=len);assert all(len(adj[x])==2 for x in comp);loop=[min(comp)];prev=None;cur=loop[0]
 while True:
  nxt=next(x for x in adj[cur] if x!=prev)
  if nxt==loop[0]:break
  loop.append(nxt);prev,cur=cur,nxt
 reps={int(i):[] for i in loop}
 for j,i in enumerate(iv):
  if int(i) in reps:reps[int(i)].append(vv[j])
 seam=[];sn=[];sw=[]
 for k,a in enumerate(loop):
  b=loop[(k+1)%len(loop)];pa=np.array(list(map(float,reps[a][0][1:4])));pb=np.array(list(map(float,reps[b][0][1:4])));n=max(1,int(np.ceil(np.linalg.norm(pb-pa)/.24)));na=np.mean([list(map(float,v[4:7])) for v in reps[a]],axis=0);nb=np.mean([list(map(float,v[4:7])) for v in reps[b]],axis=0)
  for j in range(n):
   t=j/n;seam.append(pa*(1-t)+pb*t);no=na*(1-t)+nb*t;sn.append(no/max(np.linalg.norm(no),1e-12));ww=collections.defaultdict(float)
   for i,w in weights(reps[a][0]):ww[i]+=(1-t)*w
   for i,w in weights(reps[b][0]):ww[i]+=t*w
   sw.append(dict(ww))
 seam=np.array(seam);sn=np.array(sn);N=len(seam);levels=26;pos=[];uv=[];ws=[];v0=seam-center;rad=np.linalg.norm(v0,axis=1);theta=np.arctan2(v0[:,1],v0[:,0]);phi0=np.arctan2(v0[:,2],np.linalg.norm(v0[:,:2],axis=1));segments=np.linalg.norm(np.roll(seam,-1,axis=0)-seam,axis=1);arc=np.r_[0,np.cumsum(segments)];us=arc[:-1]/arc[-1]
 for r in range(levels):
  t=r/levels;phi=phi0+(np.pi/2-phi0)*t;directions=np.column_stack([np.cos(phi)*np.cos(theta),np.cos(phi)*np.sin(theta),np.sin(phi)]);blend=float(smooth(t/.20))
  for j,vec in enumerate(directions):
   h,_,_,dist=dbt.ray_cast(Vector(center),Vector(vec),15);assert h is not None,(ident,'donor profile ray miss');length=rad[j]*(1-blend)+max(.1,dist-.055)*blend;q=center+vec*length
   if r==0:q=seam[j]
   elif t>.2:q=under_hats(q,.20)
   pos.append(q);uv.append([us[j],t]);mix=float(smooth(t/.30));ww={i:w*(1-mix) for i,w in sw[j].items()};ww[bone]=ww.get(bone,0)+mix;ws.append(ww)
 apex=under_hats(apex,.20)
 apexidx=len(pos);pos.append(apex);uv.append([.5,1]);ws.append({bone:1});pos=np.array(pos);faces=[]
 for r in range(levels-1):
  for j in range(N):a=r*N+j;b=r*N+(j+1)%N;c=(r+1)*N+j;e=(r+1)*N+(j+1)%N;faces.extend([(a,b,e),(a,e,c)])
 for j in range(N):faces.append(((levels-1)*N+j,(levels-1)*N+(j+1)%N,apexidx))
 faces=np.array(faces);a=pos[faces];cross=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);ref=a.mean(1)-center
 if np.median(np.einsum('ij,ij->i',cross,ref))<0:faces=faces[:,[0,2,1]];a=pos[faces];cross=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
 norm=np.zeros_like(pos)
 for k in range(3):np.add.at(norm,faces[:,k],cross)
 norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-12);norm[:N]=sn
 cap=copy.deepcopy(d);cap['triangles']=[];skinmat=ident+'_v9_skull_skin';hairmat=ident+'_v9_short_hair'
 for face in faces:
  tuv=np.array([uv[i] for i in face])
  if np.ptp(tuv[:,0])>.5:tuv[tuv[:,0]<.5,0]+=1
  cap['triangles'].append((skinmat,[mkvertex(pos[i],norm[i],tuv[k],ws[i]) for k,i in enumerate(face)]))
 unionpos=np.concatenate([p.reshape(-1,3,3),pos[faces]],axis=0);ubt=tree(unionpos)
 # Real native short-hair UV/strand texture, isolated from donor face/ear pixels.
 tex=B/'addon/materials/models/lt_c/sci_fi/humans/citizens'/(donormat+'.vtf');decoded=R/'short_base_textures'/(('joey' if donor=='female_01' else 'kanisha')+'.png');decoded.parent.mkdir(exist_ok=True)
 if not decoded.exists():subprocess.run(['/usr/local/bin/python',str(P.parent/'uniform_v04_modular/decode_texture.py'),str(tex),str(decoded)],check=True)
 image=Image.open(decoded);alpha=np.array(Image.open(R/'short_base_textures'/(donor+'_hair_alpha.png')));rgb=np.array(image.convert('RGB'),float);hh,ww=alpha.shape
 def amask(v):
  uu,vv=map(float,v[7:9]);return alpha[int(((1-vv)%1)*hh)%hh,int((uu%1)*ww)%ww]
 dense=[]
 for tri in dontris:
  ps=np.array([list(map(float,v[1:4])) for v in tri]);midv=[mid(tri[0],tri[1]),mid(tri[1],tri[2]),mid(tri[2],tri[0])];centeruv=np.mean([list(map(float,v[7:9])) for v in tri],axis=0);tmp=tri[0].copy();tmp[7:9]=list(map(str,centeruv))
  if max(amask(v) for v in [*tri,*midv,tmp])<6 or ps[:,2].max()<61.9:continue
  todo=[(tri,0)]
  while todo:
   tr,depth=todo.pop();pp=np.array([list(map(float,v[1:4])) for v in tr]);lens=np.linalg.norm(np.roll(pp,-1,axis=0)-pp,axis=1);i=int(np.argmax(lens));j=(i+1)%3;k=(i+2)%3
   if lens[i]>.42 and depth<9:
    mv=mid(tr[i],tr[j]);todo.extend([([tr[i],mv,tr[k]],depth+1),([mv,tr[j],tr[k]],depth+1)])
   else:dense.append((hairmat,copy.deepcopy(tr)))
 hair=copy.deepcopy(d);hair['triangles']=dense;original=copy.deepcopy(hair);cache={};maxoff=0.
 for _,tr in hair['triangles']:
  for v in tr:
   key=tuple(v[1:4]);orig=transform(np.array(list(map(float,key))))
   if key not in cache:
    vec=orig-center;le=np.linalg.norm(vec);dr=vec/max(le,1e-12);origin=center.copy();travel=0.;outer=0.
    # The original partial head and new closure overlap at the native seam.
    # Use the OUTERMOST exit, never the first internal seam intersection.
    for raystep in range(12):
     h,_,_,dist=ubt.ray_cast(Vector(origin),Vector(dr),15-travel)
     if h is None:break
     travel+=dist;outer=travel;origin=np.array(h)+dr*.002;travel+=.002
    q=center+dr*max(le+.045,outer+.065)
    # Thin layer, NOT a new inflated skull. A small swept crown follows native01/02.
    if q[2]>67.0:q+=dr*(.026*float(smooth((q[2]-67.0)/1.2)))
    q=under_hats(q,.075)
    cache[key]=q;maxoff=max(maxoff,float(np.linalg.norm(q-orig)))
   v[0]=str(bone);v[1:4]=[f'{x:.7f}' for x in cache[key]];v[9:]=['1',str(bone),'1.00000000']
 # Expose the owner's actual ear rather than retaining donor-scalp overlap.
 # Ellipse is measured in OWNER coordinates; this affects the new shell only.
 ear_y,ear_z,ear_ry,ear_rz=(.32,64.02,.71,.91) if ident=='female_hawke' else (.68,64.02,.62,.69)
 keep=[];keep_original=[]
 for ti,(material,tr) in enumerate(hair['triangles']):
  q=np.mean([list(map(float,v[1:4])) for v in tr],axis=0)
  ear=((q[1]-ear_y)/ear_ry)**2+((q[2]-ear_z)/ear_rz)**2
  if ident=='female_hawke' and abs(q[0])>2.88 and ear<1.:continue
  keep.append((material,tr));keep_original.append(original['triangles'][ti])
 hair['triangles']=keep;original['triangles']=keep_original
 remake_normals(hair,original)
 # Colour-grade only the NEW copied hair atlas; keep real strand/highlight detail.
 lum=rgb@np.array([.2126,.7152,.0722])
 if ident=='female_hawke':col=lum[...,None]*np.array([.78,.79,.82])+np.array([3,3,4])
 else:
  tint=np.clip(lum/110,0,1)**.55;col=np.array([75,64,44])+tint[...,None]*np.array([160,151,126])
 rgba=np.dstack([np.uint8(np.clip(col,0,255)),alpha]);outimage=Image.fromarray(rgba).resize((1024,512),Image.Resampling.LANCZOS);matfolder=O/'addon/materials/models/gr/female_fix05/short_base_v9';matfolder.mkdir(parents=True,exist_ok=True);runtime='models/gr/female_fix05/short_base_v9/'
 (matfolder/(hairmat+'.vtf')).write_bytes(vtf(outimage));outimage.save(O/(ident+'_short_hair_atlas.png'))
 (matfolder/(hairmat+'.vmt')).write_text('"VertexLitGeneric"\n{\n "$model" "1"\n "$basetexture" "'+runtime+hairmat+'"\n "$bumpmap" "models/lt_c/sci_fi/humans/citizens/'+donormat+'_n"\n "$alphatest" "1"\n "$alphatestreference" "0.42"\n "$phong" "1"\n "$phongboost" "0.12"\n "$phongexponent" "16"\n}\n')
 # Underlayer is owner skin, not donor skin. Most is hidden by short hair.
 oldskin=R/'candidate/addon/materials/models/gr/female_fix05/scalps'/(ident+'_bare_scalp.vtf');assert oldskin.exists();(matfolder/(skinmat+'.vtf')).write_bytes(oldskin.read_bytes());(matfolder/(skinmat+'.vmt')).write_text('"VertexLitGeneric"\n{\n "$model" "1"\n "$basetexture" "'+runtime+skinmat+'"\n "$phong" "0"\n}\n')
 out=copy.deepcopy(d);out['triangles']=cap['triangles']+hair['triangles'];dest=O/'modelsrc'/ident/'common/fix05_short_hair_base.smd';dest.parent.mkdir(parents=True,exist_ok=True);write_smd(dest,out)
 assert sha(src)==srcsha and sha(donpath)==dsha
 reports.append({'model':ident,'only_additive_base_option_changed':True,'source_head_sha256':srcsha,'reference_native_head':donor,'reference_head_sha256':dsha,'donor_to_owner_scale_xyz':scale.tolist(),'native_surface_guided_cranium_not_analytic_ellipsoid':True,'skin_closure_triangles':len(cap['triangles']),'thin_short_hair_shell_triangles':len(hair['triangles']),'new_top_z_su':float(max(float(v[3]) for _,tr in out['triangles'] for v in tr)),'old_rejected_scalp_top_z':69.35 if ident=='female_hawke' else 69.10,'max_hair_conformation_to_owner_original_su':maxoff,'new_base_fitted_under_original_hats_all_6_departments':True,'hat_fit_max_radial_adjustment_su':max(hat_adjustments,default=0),'distinct_hat_envelopes':len(hat_trees),'texture':'real read-only native01/02 hair strand atlas, isolated alpha excluding donor face; owner-appropriate charcoal/blond colour grade, original UVs and normal map','owner_head_face_original_hairstyles_and_reference_heads_unchanged':True,'status':'TRIAL_REQUIRES_FOUR_VIEW_REVIEW','file':str(dest)});print('SHORT_HAIR_BASE_BUILT',ident,len(out['triangles']),reports[-1]['new_top_z_su'],flush=True)
(P/'SHORT_BASE_V9_BUILD.json').write_text(json.dumps(reports,indent=2));print('TWO_OWNER_SHORT_BASES_READY_FOR_VISUAL_REVIEW',flush=True)
