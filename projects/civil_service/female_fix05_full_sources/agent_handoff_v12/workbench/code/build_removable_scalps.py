"""User-approved ADDITIVE bare-scalp meshes for Hawke/Wraith only.
Original head/face/hair files are read-only. Seal the actual largest native cranial
boundary, retaining exact seam positions and transferred boundary skin weights.
"""
from pathlib import Path
import sys,json,collections,copy,hashlib,subprocess,struct
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';O=R/'scalp_sources';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd,weights
approval=json.loads((P/'SCALP_ADDITION_USER_APPROVAL.json').read_text());assert approval['approved'];reports=[]
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def vtf(im):
 levels=[im.convert('RGBA')]
 while levels[-1].width>1 or levels[-1].height>1:levels.append(levels[-1].resize((max(1,levels[-1].width//2),max(1,levels[-1].height//2)),Image.Resampling.BOX))
 w,h=im.size;hd=bytearray(80);hd[:4]=b'VTF\0';struct.pack_into('<III',hd,4,7,2,80);struct.pack_into('<HHIHH',hd,16,w,h,0,1,0);struct.pack_into('<fI',hd,48,1.,0);hd[56]=len(levels);struct.pack_into('<I',hd,57,0xffffffff);struct.pack_into('<H',hd,63,1);return bytes(hd)+b''.join(i.tobytes() for i in reversed(levels))
for ident,mat,top,back in [('female_hawke','hawke_face',69.35,1.05),('female_wraith','kit_facemap_diff',69.10,1.15)]:
 path=B/'modelsrc'/ident/'common/head.smd';sourcehash=hashlib.sha256(path.read_bytes()).hexdigest();d=read_smd(path);headbone=next(i for i,(n,p) in d['nodes'].items() if n=='ValveBiped.Bip01_Head1');tri=[t for m,t in d['triangles'] if m==mat];vv=[v for t in tri for v in t];p=np.array([list(map(float,v[1:4])) for v in vv]);u,iv=np.unique(np.round(p,5),axis=0,return_inverse=True);counter=collections.Counter(tuple(sorted(e)) for t in iv.reshape(-1,3) for e in [(int(t[0]),int(t[1])),(int(t[1]),int(t[2])),(int(t[2]),int(t[0]))]);adj=collections.defaultdict(set)
 for (a,b),n in counter.items():
  if n==1:adj[a].add(b);adj[b].add(a)
 visited=set();components=[]
 for v in adj:
  if v in visited:continue
  stack=[v];comp=[]
  while stack:
   x=stack.pop()
   if x in visited:continue
   visited.add(x);comp.append(x);stack.extend(adj[x]-visited)
  components.append(comp)
 comp=max((c for c in components if u[c,2].max()>66.5),key=len);assert all(len(adj[x])==2 for x in comp);start=min(comp);loop=[start];last=None;cur=start
 while True:
  nxt=next(x for x in adj[cur] if x!=last)
  if nxt==start:break
  loop.append(nxt);last,cur=cur,nxt
 assert len(loop)==len(comp)
 reps={i:[] for i in loop}
 for j,i in enumerate(iv):
  if int(i) in reps:reps[int(i)].append(vv[j])
 # Source skin atlas, sampled at the ACTUAL cranial boundary UV coordinates.
 tone=next(r for r in json.loads((P/'LEG_TONE_TRIAL.json').read_text()) if r['model']==ident);tex=B/tone['sampled_sources'][0]['texture'];decoded=O/'decoded'/f'{ident}_face.png';decoded.parent.mkdir(parents=True,exist_ok=True)
 if not decoded.exists():subprocess.run([sys.executable,str(P.parent/'uniform_v04_modular/decode_texture.py'),str(tex),str(decoded)],check=True)
 image=np.array(Image.open(decoded).convert('RGB'));basecolor=np.array(tone['face_diffuse_median_RGB'],float);seam=[];sn=[];sw=[];colors=[]
 for k,a in enumerate(loop):
  b=loop[(k+1)%len(loop)];pa=u[a];pb=u[b];length=np.linalg.norm(pb-pa);n=max(1,int(np.ceil(length/.24)));va=reps[a];vb=reps[b];na=np.mean([list(map(float,v[4:7])) for v in va],axis=0);nb=np.mean([list(map(float,v[4:7])) for v in vb],axis=0)
  def color(vs):
   cc=[]
   for v in vs:
    x,y=map(float,v[7:9]);c=image[int(((1-y)%1)*image.shape[0])%image.shape[0],int((x%1)*image.shape[1])%image.shape[1]].astype(float)
    if c.mean()>40 and c[0]>c[2]*1.02:cc.append(c)
   return np.median(cc,axis=0) if cc else basecolor.copy()
  ca=color(va);cb=color(vb);wa=weights(va[0]);wb=weights(vb[0])
  for j in range(n):
   t=j/n;seam.append(pa*(1-t)+pb*t);no=na*(1-t)+nb*t;sn.append(no/max(np.linalg.norm(no),1e-12));ww=collections.defaultdict(float)
   for bone,w in wa:ww[bone]+=(1-t)*w
   for bone,w in wb:ww[bone]+=t*w
   sw.append(dict(ww));colors.append(ca*(1-t)+cb*t)
 seam=np.array(seam);sn=np.array(sn);colors=np.array(colors);N=len(seam);segments=np.linalg.norm(np.roll(seam,-1,axis=0)-seam,axis=1);arc=np.r_[0,np.cumsum(segments)];us=arc[:-1]/arc[-1];center=np.array([float(np.median(seam[:,0])),-.55]);pos=[];UV=[];ws=[];levels=18
 # Follow an owner-sized cranial ellipsoid rather than collapsing every seam point
 # straight into the apex: the native opening drops down to the nape and ears.
 center=np.array([float((seam[:,0].min()+seam[:,0].max())/2),-.25])
 front_radius=3.8 if ident=='female_hawke' else 4.25
 yr=np.where(seam[:,1]<center[1],front_radius,3.0)
 theta=np.arctan2((seam[:,1]-center[1])/yr,(seam[:,0]-center[0])/3.0)
 for r in range(levels):
  t=r/levels;angle=t*np.pi/2;z=seam[:,2]+(top-seam[:,2])*np.sin(angle)
  radius=np.sqrt(np.maximum(0,1-(np.maximum(z-65.0,0)/(top-65.0))**2))
  target=center+np.column_stack([3.0*np.cos(theta),yr*np.sin(theta)])*radius[:,None]
  xy=center+(seam[:,:2]-center)*np.cos(angle)
  blend=smooth(t/.22);xy=xy*(1-blend)+target*blend
  for j in range(N):
   pos.append([*xy[j],z[j]]);UV.append([us[j],t]);mix=float(smooth(t/.35));w={bone:v*(1-mix) for bone,v in sw[j].items()};w[headbone]=w.get(headbone,0)+mix;ws.append(w)
 apex=len(pos);pos.append([center[0],center[1],top]);UV.append([.5,1.]);ws.append({headbone:1.});pos=np.array(pos);faces=[]
 for r in range(levels-1):
  for j in range(N):a=r*N+j;b=r*N+(j+1)%N;c=(r+1)*N+j;e=(r+1)*N+(j+1)%N;faces.extend([(a,b,e),(a,e,c)])
 for j in range(N):faces.append(((levels-1)*N+j,(levels-1)*N+(j+1)%N,apex))
 # Fair the interior meridians without moving the exact native seam or its tangent ring.
 surface=pos[:-1].reshape(levels,N,3).copy()
 for iteration in range(32):
  for r in range(2,levels):
   blend=.65*float(smooth((r/levels-.05)/.30));surface[r]+=blend*((np.roll(surface[r],1,axis=0)+2*surface[r]+np.roll(surface[r],-1,axis=0))/4-surface[r])
 for iteration in range(6):
  oldsurface=surface.copy()
  for r in range(2,levels-1):surface[r]+=.18*((oldsurface[r-1]+2*oldsurface[r]+oldsurface[r+1])/4-oldsurface[r])
 pos[:-1]=surface.reshape(-1,3)
 faces=np.array(faces);a=pos[faces];cross=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);ref=a.mean(1)-np.array([center[0],center[1],64.5])
 if np.median(np.einsum('ij,ij->i',cross,ref))<0:faces=faces[:,[0,2,1]];a=pos[faces];cross=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
 assert np.linalg.norm(cross,axis=1).min()>1e-8;norm=np.zeros_like(pos)
 for k in range(3):np.add.at(norm,faces[:,k],cross)
 norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-12)
 for r in range(2):blend=float(smooth(r));norm[r*N:(r+1)*N]=norm[r*N:(r+1)*N]*blend+sn*(1-blend)
 norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-12)
 material=ident+'_bare_scalp';out=copy.deepcopy(d);out['triangles']=[]
 for face in faces:
  pts=[];uv=np.array([UV[i] for i in face])
  if np.ptp(uv[:,0])>.5:uv[uv[:,0]<.5,0]+=1
  for k,i in enumerate(face):
   w=[(bone,v) for bone,v in sorted(ws[i].items(),key=lambda q:-q[1]) if v>1e-8];total=sum(v for _,v in w);w=[(bone,v/total) for bone,v in w];suffix=[str(len(w))]+[x for bone,v in w for x in [str(bone),f'{v:.8f}']];pts.append([str(w[0][0])]+[f'{x:.7f}' for x in (*pos[i],*norm[i],*uv[k])]+suffix)
  out['triangles'].append((material,pts))
 dest=O/'modelsrc'/ident/'common/fix05_bare_scalp.smd';dest.parent.mkdir(parents=True,exist_ok=True);write_smd(dest,out)
 # Circumferential atlas: exact source seam colours fade to measured upper-forehead skin.
 print('SCALP_TONE_DIAGNOSTIC',ident,'face_median',basecolor.tolist(),'upper_seam_median',np.median(colors[seam[:,2]>66],axis=0).tolist(),flush=True)
 basecolor=np.median(colors[seam[:,2]>66],axis=0)
 width=512;height=256;texture=np.zeros((height,width,3),float);samples=np.arange(width)/width;cols=np.column_stack([np.interp(samples,np.r_[us,1.],np.r_[colors[:,ch],colors[0,ch]]) for ch in range(3)])
 for y in range(height):
  t=1-y/(height-1);mix=float(smooth(t/.14));texture[y]=cols*(1-mix)+basecolor*mix
 rng=np.random.default_rng(5 if ident=='female_hawke' else 6);texture=np.uint8(np.clip(texture+rng.normal(0,.35,texture.shape[:2])[...,None],0,255));runtime='models/gr/female_fix05/scalps/'+material;folder=O/'addon/materials'/Path(runtime).parent;folder.mkdir(parents=True,exist_ok=True);(folder/(material+'.vtf')).write_bytes(vtf(Image.fromarray(texture)));(folder/(material+'.vmt')).write_text('"VertexLitGeneric"\n{\n "$model" "1"\n "$basetexture" "'+runtime+'"\n "$phong" "0"\n}\n')
 edgecount=collections.Counter(tuple(sorted((int(face[k]),int(face[(k+1)%3])))) for face in faces for k in range(3));boundary=[e for e,c in edgecount.items() if c==1];assert len(boundary)==N;assert all(i<N for edge in boundary for i in edge);assert hashlib.sha256(path.read_bytes()).hexdigest()==sourcehash
 reports.append({'model':ident,'original_head_sha256':sourcehash,'original_cranial_boundary_vertices':len(loop),'new_refined_seam_vertices':N,'triangles':len(faces),'new_apex_z_su':top,'boundary_positions_exact_to_original_edges':True,'surface_topology':'single disk with only the intended native cranial seam boundary','original_head_face_hair_unchanged':True,'source_boundary_weights_transferred_then_smoothly_blended_to_native_Head1':True,'texture':'separate owner-specific skin material: actual source seam UV colours fading to upper-forehead seam median; original face texture unchanged','crown_diffuse_RGB':basecolor.tolist(),'native_flex_and_game_seam_acceptance':False,'file':str(dest)});print('ADDITIVE_BARE_SCALP_BUILT',ident,len(faces),'tris','seam',N,flush=True)
(P/'REMOVABLE_SCALPS_BUILD.json').write_text(json.dumps(reports,indent=2));print('SEPARATE_SCALPS_READY_FOR_VISUAL_REVIEW',flush=True)
