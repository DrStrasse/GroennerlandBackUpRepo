"""Bake actual V9 hair strands onto one continuous spherical hair UV sheet.
Depth resolves overlapping source scalp islands; normals are transformed between tangent frames.
Only new Hawke/Wraith short-base materials are written. Native assets are read-only.
"""
from pathlib import Path
import sys,json,struct
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';I=R/'short_base_v9';T=R/'short_base_v10b_checkpoint';O=R/'short_base_v10c';O.mkdir(exist_ok=True);M=O/'addon/materials/models/gr/female_fix05/short_base_v10';M.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd
# Reuse only the established VTF writer definition, not the texture builder's top-level work.
s=(P/'refine_short_base_v10_textures.py').read_text();exec(s[s.index('def vtf('):s.index('from short_base_v10_texture_seams')])
W,H,HH=2048,1024,896;PHIMIN=-1.30;PHIMAX=np.pi/2;rows=[]
def bilinear(a,u,v):
 h,w=a.shape[:2];coords=[((1-v)%1)*h-.5,(u%1)*w-.5]
 return np.stack([ndi.map_coordinates(a[:,:,k],coords,order=1,mode='grid-wrap',prefilter=False) for k in range(a.shape[2])],axis=1)
for ident in ['female_hawke','female_wraith']:
 name=ident+'_v10_short_base';src=np.array(Image.open(T/(name+'_diffuse.png')),float);nm=np.array(Image.open(T/(name+'_normal.png')).convert('RGB'),float)/127.5-1;d=read_smd(I/'modelsrc'/ident/'common/fix05_short_hair_base.smd');center=np.array([0 if ident=='female_hawke' else -.06,-.15,64.7]);color=np.zeros((HH,W,4),float);normal=np.zeros((HH,W,3),float);normal[:,:,2]=1.;depth=np.full((HH,W),-1.);origuv=np.full((HH,W,2),np.nan);raster=0
 for ma,tr in d['triangles']:
  if not ma.endswith('short_hair'):continue
  pp=np.array([list(map(float,v[1:4])) for v in tr]);nn=np.array([list(map(float,v[4:7])) for v in tr]);uv=np.array([list(map(float,v[7:9])) for v in tr]);vec=pp-center;radii=np.linalg.norm(vec,axis=1);theta=np.arctan2(vec[:,0],vec[:,1]);phi=np.arctan2(vec[:,2],np.linalg.norm(vec[:,:2],axis=1));sphere=np.column_stack([.5+theta/(2*np.pi),1-(phi-PHIMIN)/(PHIMAX-PHIMIN)])
  if np.ptp(sphere[:,0])>.5:sphere[sphere[:,0]<.5,0]+=1
  if np.ptp(sphere[:,0])>.45:continue # pole fan will be filled from the nearest valid strand sample
  olduv=uv.copy();oldv=uv[:,1];olduv[:,1]=1-((1-oldv)%1)*.875
  edges=pp[1:]-pp[0];duv=uv[1:]-uv[0];det=duv[0,0]*duv[1,1]-duv[1,0]*duv[0,1]
  if abs(det)<1e-12:continue
  tangent=(edges[0]*duv[1,1]-edges[1]*duv[0,1])/det;bitangent=(-edges[0]*duv[1,0]+edges[1]*duv[0,0])/det
  for offset in ([0,-1] if sphere[:,0].max()>1 else [0]):
   sp=sphere.copy();sp[:,0]+=offset;sp*=np.array([W,HH]);xmin=max(0,int(np.floor(sp[:,0].min())));xmax=min(W-1,int(np.ceil(sp[:,0].max())));ymin=max(0,int(np.floor(sp[:,1].min())));ymax=min(HH-1,int(np.ceil(sp[:,1].max())))
   if xmax<xmin or ymax<ymin:continue
   xx,yy=np.meshgrid(np.arange(xmin,xmax+1)+.5,np.arange(ymin,ymax+1)+.5);den=(sp[1,1]-sp[2,1])*(sp[0,0]-sp[2,0])+(sp[2,0]-sp[1,0])*(sp[0,1]-sp[2,1])
   if abs(den)<1e-9:continue
   b0=((sp[1,1]-sp[2,1])*(xx-sp[2,0])+(sp[2,0]-sp[1,0])*(yy-sp[2,1]))/den;b1=((sp[2,1]-sp[0,1])*(xx-sp[2,0])+(sp[0,0]-sp[2,0])*(yy-sp[2,1]))/den;b2=1-b0-b1;inside=(b0>=-1e-5)&(b1>=-1e-5)&(b2>=-1e-5)
   if not inside.any():continue
   yi,xi=np.nonzero(inside);weights=np.column_stack([b0[inside],b1[inside],b2[inside]]);gy=yi+ymin;gx=xi+xmin;coord=weights@olduv;rgba=bilinear(src,coord[:,0],coord[:,1]);rr=weights@radii;valid=(rgba[:,3]>2)&(rr>depth[gy,gx]+1e-5)
   if not valid.any():continue
   weights=weights[valid];gy=gy[valid];gx=gx[valid];coord=coord[valid];rgba=rgba[valid];rr=rr[valid];bump=bilinear(nm,coord[:,0],coord[:,1]);n=weights@nn;n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-9);t=tangent[None,:]-n*np.sum(n*tangent,axis=1)[:,None];t/=np.maximum(np.linalg.norm(t,axis=1)[:,None],1e-9);b=bitangent[None,:]-n*np.sum(n*bitangent,axis=1)[:,None]-t*np.sum(t*bitangent,axis=1)[:,None];b/=np.maximum(np.linalg.norm(b,axis=1)[:,None],1e-9);world=t*bump[:,0:1]+b*bump[:,1:2]+n*bump[:,2:3]
   ang=((gx+.5)/W-.5)*2*np.pi;tn=np.column_stack([np.cos(ang),-np.sin(ang),np.zeros(len(gx))]);tn-=n*np.sum(tn*n,axis=1)[:,None];tn/=np.maximum(np.linalg.norm(tn,axis=1)[:,None],1e-9);bn=-np.cross(n,tn);newnm=np.column_stack([np.sum(world*tn,axis=1),np.sum(world*bn,axis=1),np.sum(world*n,axis=1)]);newnm/=np.maximum(np.linalg.norm(newnm,axis=1)[:,None],1e-9)
   color[gy,gx]=rgba;normal[gy,gx]=newnm;depth[gy,gx]=rr;origuv[gy,gx]=weights@uv;raster+=len(gy)
 mask=depth>0;closed=ndi.binary_closing(mask,iterations=1);holes=ndi.binary_fill_holes(closed)&~mask;labs,num=ndi.label(holes);sizes=np.bincount(labs.ravel());small=np.flatnonzero(sizes<30);small=small[small>0];fill=np.isin(labs,small);fill[:16]|=~mask[:16];nearest=ndi.distance_transform_edt(~mask,return_distances=False,return_indices=True)
 color[fill]=color[nearest[0][fill],nearest[1][fill]];normal[fill]=normal[nearest[0][fill],nearest[1][fill]];mask|=fill
 # Local low-frequency colour correction at SOURCE-ISLAND jumps, not blanket texture blur.
 discontinuity=np.zeros((HH,W),bool)
 for ax in [0,1]:
  diff=origuv-np.roll(origuv,1,axis=ax);diff-=np.round(diff);jump=np.linalg.norm(diff,axis=2)>.025;discontinuity|=jump&mask&np.roll(mask,1,axis=ax)
 near=ndi.distance_transform_edt(~discontinuity);blend=np.exp(-.5*(near/9.)**2)*.72;low=np.stack([ndi.gaussian_filter(color[:,:,k],3.,mode='wrap') for k in range(3)],axis=2);smoother=np.stack([ndi.gaussian_filter(low[:,:,k],9.,mode='wrap') for k in range(3)],axis=2);color[:,:,:3]+=(smoother-low)*blend[:,:,None]
 # Carry hair colours underneath transparency for stable mips, retaining the alpha silhouette.
 opaque=color[:,:,3]>80;nearest=ndi.distance_transform_edt(~opaque,return_distances=False,return_indices=True);color[:,:,:3][~opaque]=color[nearest[0][~opaque],nearest[1][~opaque],:3]
 atlas=np.array(Image.open(T/(name+'_diffuse.png')));atlas[:HH]=np.uint8(np.clip(color,0,255));normal_atlas=np.zeros((H,W,3),float);normal_atlas[:,:,2]=1.;normal_atlas[:HH]=normal;normal_img=Image.fromarray(np.uint8(np.clip((normal_atlas+1)*127.5,0,255))).resize((1024,512),Image.Resampling.BILINEAR);im=Image.fromarray(atlas);im.save(O/(name+'_diffuse.png'));normal_img.save(O/(name+'_normal.png'));(M/(name+'.vtf')).write_bytes(vtf(im));(M/(name+'_n.vtf')).write_bytes(vtf(normal_img,True));(M/(name+'.vmt')).write_bytes((T/'addon/materials/models/gr/female_fix05/short_base_v10'/(name+'.vmt')).read_bytes());np.savez_compressed(O/(ident+'_baked_hair_support.npz'),alpha=atlas[:HH,:,3],depth=depth)
 rows.append({'model':ident,'continuous_UV_projection':'single spherical sheet; seam placed at face meridian; source overlapping islands depth-resolved','native_source_triangles_baked':sum(ma.endswith('short_hair') for ma,tr in d['triangles']),'rasterized_samples':raster,'source_island_jump_pixels_locally_corrected':int(discontinuity.sum()),'normal_maps_transformed_between_tangent_frames':True,'uncovered_alpha_support_pixels':int((~mask).sum()),'small_raster_holes_filled':int(fill.sum()),'status':'TRIAL_REQUIRES_GEOMETRY_AND_RENDER_REVIEW'});print('CONTINUOUS_HAIR_UV_BAKED',ident,rows[-1],flush=True)
(P/'SHORT_BASE_V10_CONTINUOUS_UV_BAKE.json').write_text(json.dumps(rows,indent=2))
