"""Female-only emblem source correction: original designs, deskew FG print,
longitudinally aligned lateral projection with original print footprint. No geometry or skinning edits.
"""
from pathlib import Path
import sys,os,json,re,shutil,struct,hashlib
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix03');B=Path('/var/tmp/gr_uniform_fix02/kit');K=R/'kit';K.parent.mkdir(exist_ok=True)
if not K.exists():shutil.copytree(B,K,copy_function=os.link,ignore=shutil.ignore_patterns('__pycache__'))
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,header,weights
sys.path.insert(0,str(P.parent/'uniform_fix02'));from skinning import world,pose_matrices
D=K/'addon/materials/models/gr/uniform_fix03/female_bands';D.mkdir(parents=True,exist_ok=True);(P/'artwork').mkdir(exist_ok=True)
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data.encode() if isinstance(data,str) else data)
def vtf(im):
 levels=[im.convert('RGBA')]
 while levels[-1].width>1 or levels[-1].height>1:levels.append(levels[-1].resize((max(1,levels[-1].width//2),max(1,levels[-1].height//2)),Image.Resampling.BOX))
 hd=bytearray(80);hd[:4]=b'VTF\0';struct.pack_into('<III',hd,4,7,2,80);struct.pack_into('<HHIHH',hd,16,im.width,im.height,0,1,0);struct.pack_into('<fI',hd,48,1.,0);hd[56]=len(levels);struct.pack_into('<I',hd,57,0xffffffff);struct.pack_into('<H',hd,63,1);return bytes(hd)+b''.join(i.tobytes() for i in reversed(levels))
art={};artreports=[]
for dep in ['fg','orpo','gestapo','komitet','party']:
 im=Image.open(P/'research'/('party_a.png' if dep=='party' else dep+'.png')).convert('RGB');a=np.asarray(im);mask=((a[:,:,1].astype(float)>a[:,:,0]*.45)|(a[:,:,2].astype(float)>a[:,:,0]*.45)|((a[:,:,0]<80)&(abs(a[:,:,0].astype(float)-a[:,:,1])<15)&(abs(a[:,:,0].astype(float)-a[:,:,2])<15)))
 if dep=='orpo':mask=((a[:,:,0]>a[:,:,1]*.25)|(a[:,:,2]>a[:,:,1]*.65)|(a[:,:,1]<70))
 if dep!='party':mask[:210]=False;mask[620:]=False;mask[:,:640]=False;mask[:,970:]=False
 yy,xx=np.where(mask);box=(int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1);rgba=im.convert('RGBA');rgba.putalpha(Image.fromarray(mask.astype('uint8')*255));logo=rgba.crop(box);angle=0.
 if dep=='fg':
  x=[];y=[]
  for col in range(710,865):
   ys=np.where((a[500:590,col,1]>130)&(a[500:590,col,0]>180))[0]
   if len(ys):x.append(col);y.append(500+ys.max())
  slope,intercept=np.polyfit(x,y,1);angle=float(np.degrees(np.arctan(slope)));logo=logo.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True);logo=logo.crop(logo.getbbox())
 # Preserve the source art's aspect ratio. No re-drawing, no independently scaled axes.
 # One common physical pixel scale; original female stretching is not baked into art.
 max_width=2.08 if dep=='party' else 2.12;max_height=1.65 if dep=='party' else 2.85
 aspect=logo.width/logo.height;height=min(max_height,max_width/aspect);width=height*aspect;target_h=600;target_w=round(target_h*aspect)
 if target_w>820:target_w=820;target_h=round(target_w/aspect)
 logo=logo.resize((target_w,target_h),Image.Resampling.LANCZOS)
 if dep=='party':bg=Image.new('RGB',(1024,1024),im.getpixel((4,4)))
 else:
  bg=Image.new('RGB',(1024,1024));tile=im.crop((0,0,512,1024));bg.paste(tile,(0,0));bg.paste(tile,(512,0))
 print_layer=Image.new('RGBA',(1024,1024));print_layer.paste(logo,((1024-logo.width)//2,(1024-logo.height)//2));print_layer.save(P/'artwork'/(dep+'_print_only.png'))
 bg.paste(logo,((1024-logo.width)//2,(1024-logo.height)//2),logo);bg.save(P/'artwork'/(dep+'_female_upright.png'));put(D/(dep+'_female_upright.vtf'),vtf(bg));runtime='models/gr/uniform_fix03/female_bands/'+dep+'_female_upright';put(D/(dep+'_female_upright.vmt'),'"VertexLitGeneric"\n{\n "$basetexture" "'+runtime+'"\n "$model" "1"\n "$phong" "0"\n}\n')
 # Match the original print's physical footprint; remove oblique/sheared chart,
 # do not shrink symbols to a small badge or bake a single camera view.
 if dep!='party':
  width=(box[2]-box[0])*6.52/1024;height=(box[3]-box[1])*14.04/1024
 else:height=3.55
 art[dep]={'physical_height':height,'physical_width':width,'u_per_su':logo.width/1024/width,'v_per_su':logo.height/1024/height};artreports.append({'department':dep,'source_box':box,'source_deskew_degrees_CCW':angle,'upright_art_aspect':aspect,'physical_emblem_width_height_su':[width,height],'separate_female_material':runtime})
reports=[]
for ident in os.environ.get('MODELS','female_01').split(','):
 for dep in os.environ.get('DEPTS','fg,party').split(','):
  name='band2.smd' if dep=='party' else 'armband.smd';src=B/'modelsrc'/ident/dep/name;d=read_smd(src);w=world(d);origin=w['ValveBiped.Bip01_R_UpperArm'][:3,3];ax=w['ValveBiped.Bip01_R_Forearm'][:3,3]-origin;ax/=np.linalg.norm(ax);lat=np.array([-1.,0.,0]);lat-=ax*np.dot(lat,ax);lat/=np.linalg.norm(lat);front=np.cross(ax,lat)
  if front[1]>0:front=-front
  # Existing art centre locates the department's intended outer placement; UV's
  # skew/shear is not carried over. PARTY body colour is never treated as printed art.
  vs=[v for m,tr in d['triangles'] if dep!='party' or m=='u_26a0d5b390e83407' for v in tr];points=np.array([list(map(float,v[1:4])) for v in vs]);uv=np.array([list(map(float,v[7:9])) for v in vs]);oldcenter=np.array([.785,.60] if dep!='party' else [.5,.5]);dist=np.sum((uv-oldcenter)**2,axis=1);ids=np.argsort(dist)[:max(12,len(vs)//250)];center=points[ids].mean(0);t0=float((center-origin)@ax)
  # Explicitly align print to the sleeve longitudinal axis in the lateral view.
  # Planar lateral mapping preserves artwork proportion, unlike the old stretched
  # male-cylinder chart. Back hemisphere is sent to a print-free fabric margin.
  horizontal=front.copy();near=(abs(uv[:,0]-oldcenter[0])<.1)&(abs(uv[:,1]-oldcenter[1])<.12);coef=np.linalg.lstsq(np.c_[uv[near]-oldcenter,np.ones(sum(near))],(points[near]-center)@horizontal,rcond=None)[0]
  if coef[0]<0:horizontal=-horizontal
  # Centre on the true outer sleeve meridian to avoid wrapping design round its edge.
  center=origin+ax*t0;uscale=art[dep]['u_per_su'];vscale=art[dep]['v_per_su'];out=[];front_count=0
  for mat,tr in d['triangles']:
   for v in tr:
    p=np.array(list(map(float,v[1:4])));r=p-origin;t=float(r@ax);outer=float(r@lat);u=.5+float((p-center)@horizontal)*uscale;vv=.5-(t-t0)*vscale
    if outer<0:u=.02;vv=.02
    else:front_count+=1
    u=float(np.clip(u,.015,.985));vv=float(np.clip(vv,.015,.985));v[7:9]=[f'{u:.8f}',f'{vv:.8f}']
   out.append((dep+'_female_upright' if dep!='party' or mat=='u_26a0d5b390e83407' else mat,tr))
  # Small residual skin-induced print shear is measured over THREE poses,
  # rather than rotated by eye in just the submitted screenshot.
  selected=[v for m,tr in out if m==dep+'_female_upright' for v in tr if abs(float(v[7])-.5)<.16 and abs(float(v[8])-.5)<.21]
  corrections=[]
  if len(selected)>15:
   uu=np.array([list(map(float,v[7:9])) for v in selected]);design=np.c_[uu-.5,np.ones(len(uu))]
   for pose in ['rest','elbow','raised']:
    transforms=pose_matrices(d,pose);projected=[]
    for v in selected:
     point=np.r_[list(map(float,v[1:4])),1.];q=sum((transforms[i]@point)[:3]*ww for i,ww in weights(v));projected.append([-q[1],q[2]+.08*q[0]])
    jac=np.linalg.lstsq(design,np.array(projected),rcond=None)[0];corrections.append([float(jac[1,0]/jac[0,0]),float(jac[0,1]/jac[1,1])])
   correction=np.clip(np.mean(corrections,axis=0),-.3,.3)
   for mat,tr in out:
    if mat!=dep+'_female_upright':continue
    for v in tr:
     u,vv=map(float,v[7:9])
     if u<=.015001 and vv<=.015001:continue
     v[7:9]=[f'{np.clip(u+correction[0]*(vv-.5),.015,.985):.8f}',f'{np.clip(vv+correction[1]*(u-.5),.015,.985):.8f}']
  else:correction=np.zeros(2)
  d['triangles']=out;ls=header(d)+['triangles']
  for m,tr in out:ls+=[m]+[' '.join(v) for v in tr]
  put(K/'modelsrc'/ident/dep/name,'\n'.join(ls+['end'])+'\n');qc=next((K/'modelsrc'/ident/dep).glob('*.qc'));text=qc.read_text();cd='$cdmaterials "models/gr/uniform_fix03/female_bands/"'
  if cd not in text:put(qc,text+'\n'+cd+'\n')
  reports.append({'model':ident,'department':dep,'centre_along_upperarm_su':t0,'UV_scale_per_su':[uscale,vscale],'horizontal_in_native_bind':horizontal.tolist(),'vertical_in_native_bind':(-ax).tolist(),'geometry_and_weights_not_edited':True,'three_pose_residual_UV_shear_correction':correction.tolist(),'per_pose_shear_samples':corrections,'front_vertex_corners':front_count,'status':'UV_TRIAL_PENDING_POSED_RENDER'})
(P/'FEMALE_UPRIGHT_TRIAL.json').write_text(json.dumps({'artwork':artreports,'meshes':reports,'native_tested':False},indent=2));print('UPRIGHT_FEMALE_UV_TRIAL',len(reports),flush=True)
