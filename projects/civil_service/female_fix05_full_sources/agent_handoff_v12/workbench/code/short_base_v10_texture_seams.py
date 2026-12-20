"""Small-band colour equalization along actual coincident UV mesh seams.
Keeps fine native strand detail; never blurs the whole atlas or touches alpha/face assets.
"""
from pathlib import Path
import sys,collections
import numpy as np
from scipy import ndimage as ndi

def equalize_hair_seams(color,alpha,smd):
 sys.path.insert(0,'/var/tmp/gr_female_fix05/baseline_FIX04/tools');from smd_io_v26 import read_smd
 d=read_smd(smd);h,w=alpha.shape;edges=collections.defaultdict(list)
 for ma,tr in d['triangles']:
  if not ma.endswith('short_hair'):continue
  for k in range(3):
   a,b=tr[k],tr[(k+1)%3];pa=tuple(np.round(list(map(float,a[1:4])),5));pb=tuple(np.round(list(map(float,b[1:4])),5));ua=np.array(list(map(float,a[7:9])));ub=np.array(list(map(float,b[7:9])))
   if pa>pb:pa,pb=pb,pa;ua,ub=ub,ua
   edges[(pa,pb)].append((ua,ub))
 pairs=[];seam_edges=0
 def pixel(uv):return int(((1-uv[1])%1)*h)%h,int((uv[0]%1)*w)%w
 for key,rows in edges.items():
  if len(rows)!=2:continue
  (a,b),(c,e)=rows
  if max(np.linalg.norm(a-c),np.linalg.norm(b-e))<.002:continue
  seam_edges+=1;n=max(3,int(max(np.linalg.norm((b-a)*[w,h]),np.linalg.norm((e-c)*[w,h]))*1.5))
  for t in np.linspace(0,1,min(n,256)):
   ya,xa=pixel(a*(1-t)+b*t);yb,xb=pixel(c*(1-t)+e*t)
   if alpha[ya,xa]>.65 and alpha[yb,xb]>.65 and (ya,xa)!=(yb,xb):pairs.append(((ya,xa),(yb,xb)))
 # Texture wrapping is itself a seam even if both mesh UVs are integer-equivalent.
 for y in range(h):
  if alpha[y,0]>.65 and alpha[y,-1]>.65:pairs.append(((y,0),(y,w-1)))
 acc=np.zeros_like(color);weight=np.zeros((h,w),float);before=[]
 for a,b in pairs:
  aa=color[a];bb=color[b];target=(aa+bb)/2;before.append(float(np.linalg.norm(aa-bb)))
  for idx,old in [(a,aa),(b,bb)]:acc[idx]+=target-old;weight[idx]+=1
 if not pairs:return color,{'paired_UV_edges':seam_edges,'matched_colour_samples':0}
 sigma=max(2,w/256);den=ndi.gaussian_filter(weight,sigma,mode='wrap');near=ndi.distance_transform_edt(weight==0);fade=np.exp(-.5*(near/(sigma*1.35))**2);correction=np.stack([ndi.gaussian_filter(acc[:,:,k],sigma,mode='wrap')/np.maximum(den,1e-12) for k in range(3)],axis=2);result=color+correction*fade[:,:,None]*(alpha>.2)[:,:,None];after=[float(np.linalg.norm(result[a]-result[b])) for a,b in pairs]
 return np.clip(result,0,255),{'paired_UV_edges':seam_edges,'matched_colour_samples':len(pairs),'mean_paired_RGB_distance_before':float(np.mean(before)),'mean_paired_RGB_distance_after':float(np.mean(after)),'correction_band_sigma_pixels':sigma,'full_atlas_blur_applied':False}
