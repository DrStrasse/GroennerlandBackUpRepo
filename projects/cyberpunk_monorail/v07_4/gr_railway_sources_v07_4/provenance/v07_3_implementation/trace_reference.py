from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,'/var/tmp/gr_emblem_deps')
import numpy as np,cv2,mapbox_earcut as earcut
from PIL import Image
from shapely.geometry import Polygon
from shapely import constrained_delaunay_triangles
Q=Path('/var/tmp/gr_rail_v07_3');src=Path('/home/user/uploads/Groennerland Reich.jpg');im=np.array(Image.open(src).convert('RGB'));rgb=im.astype(float);r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
foreground=((r-np.maximum(g,b)<85)|(r<100)).astype('uint8')*255
# Exact crops measured from connected components of the actual attached image, never substitute art.
regions={'crest':(26,300,650,876),'letters':(167,1338,368,166)}
def polygons(mask,inset=0):
 contours,hierarchy=cv2.findContours(mask,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE);rows=[]
 for idx,c in enumerate(contours):
  if hierarchy[0][idx][3]>=0 or cv2.contourArea(c)<2:continue
  rings=[cv2.approxPolyDP(c,.55,True).reshape(-1,2).astype(float)]
  child=hierarchy[0][idx][2]
  while child>=0:
   h=contours[child]
   if cv2.contourArea(h)>=8:rings.append(cv2.approxPolyDP(h,.55,True).reshape(-1,2).astype(float))
   child=hierarchy[0][child][0]
  shape=Polygon(rings[0],rings[1:])
  if not shape.is_valid:shape=shape.buffer(0)
  if inset:shape=shape.buffer(-inset,quad_segs=1,join_style=2)
  pieces=[shape] if shape.geom_type=='Polygon' else [g for g in shape.geoms if g.geom_type=='Polygon']
  for piece in pieces:
   if piece.area<2:continue
   rr=[np.array(piece.exterior.coords[:-1],dtype=float)]+[np.array(h.coords[:-1],dtype=float) for h in piece.interiors]
   coords=np.concatenate(rr).astype(np.float64)
   lookup={tuple(p):i for i,p in enumerate(coords)}
   tris=[]
   for t in constrained_delaunay_triangles(piece).geoms:
    tris.append([lookup[tuple(p)] for p in list(t.exterior.coords)[:3]])
   rows.append({'rings':[x.tolist() for x in rr],'vertices':coords.tolist(),'triangles':tris})

 return rows
out={'source_filename':src.name,'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'source_size_px':[im.shape[1],im.shape[0]],'contour_tolerance_px':.55,'regions':{}}
for name,(x,y,w,h) in regions.items():
 col=im[y:y+h,x:x+w];mask=foreground[y:y+h,x:x+w].copy()
 if name=='crest':
  cs,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);cv2.drawContours(mask,cs,-1,255,cv2.FILLED)
 black=(col.max(axis=2)<110).astype('uint8')*255
 out['regions'][name]={'crop_px':[x,y,w,h],'outer_relief':polygons(mask),'dark_inlay':polygons(black,inset=.05)}
 rgba=np.dstack([col,np.where(mask,255,0).astype('uint8')]);Image.fromarray(rgba).save(Q/'emblem'/f'{name}_original_crop.png')
 # Measure contour extraction against original classified mask, excluding intended <=.55px boundary simplification.
 rec=np.zeros_like(mask)
 for row in out['regions'][name]['outer_relief']:
  cv2.fillPoly(rec,[np.array(z,dtype=np.int32) for z in row['rings']],255)
 union=np.count_nonzero((rec>0)|(mask>0));intersection=np.count_nonzero((rec>0)&(mask>0));out['regions'][name]['mask_iou']=intersection/union
(Q/'emblem/trace.json').write_text(json.dumps(out,separators=(',',':')))
print(json.dumps({'source_sha256':out['sha256'],'regions':{k:{'outer_polygons':len(v['outer_relief']),'dark_polygons':len(v['dark_inlay']),'mask_iou':v['mask_iou'],'triangles_2d':sum(len(z['triangles']) for a in ['outer_relief','dark_inlay'] for z in v[a])} for k,v in out['regions'].items()}},indent=2))
