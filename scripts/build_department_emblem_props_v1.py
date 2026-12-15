"""Trace supplied RGBA emblem art into actual watertight, bevelled relief props.
Independent project. Never reads/writes character release sources.
Host deps: numpy/Pillow/OpenCV/scipy + shapely/mapbox_earcut (in /var/tmp/emblem_deps).
"""
from pathlib import Path
import sys,json,hashlib,struct,math,collections,shutil,os
sys.path.insert(0,'/var/tmp/emblem_deps')
import numpy as np,cv2,mapbox_earcut
from PIL import Image
from scipy.ndimage import binary_fill_holes
from shapely.geometry import Polygon,MultiPolygon,GeometryCollection
from shapely.ops import unary_union
R=Path('/home/user');Q=Path('/var/tmp/gr_emblems_v1');Q.mkdir(exist_ok=True);P=Q/'packages';P.mkdir(exist_ok=True);GEOM=Q/'geometry';GEOM.mkdir(exist_ok=True)
SPECS=[('fg','FG_LOGO.png','Feldgendarmerie',(91,70,31)),('orpo','ORPO_LOGO.png','Ordnung Polizei',(29,57,72)),('gestapo','GESTAPO_LOGO.png','Geheime Staat Polizei',(48,51,62)),('komitet','KOMITET_LOGO.png','Komitet',(67,70,77))]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def put(p,s):p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(s) if isinstance(s,bytes) else p.write_text(s)
def parts(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g]
 return [p for a in g.geoms for p in parts(a)]
def polygons(mask,epsilon):
 contours,hierarchy=cv2.findContours(mask.astype('uint8'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE);out=[]
 if hierarchy is None:return out
 for i,c in enumerate(contours):
  if hierarchy[0,i,3]!=-1 or abs(cv2.contourArea(c))<2.:continue
  ext=c[:,0,:].astype(float);holes=[];j=hierarchy[0,i,2]
  while j!=-1:
   hole=contours[j][:,0,:].astype(float)
   if len(hole)>=3 and abs(cv2.contourArea(contours[j]))>=1:holes.append(hole)
   j=hierarchy[0,j,0]
  if len(ext)<3:continue
  poly=Polygon(ext,holes)
  if not poly.is_valid:poly=poly.buffer(0)
  poly=poly.simplify(epsilon,preserve_topology=True)
  # Separate zero-width pixel-corner contacts before extruding closed solids.
  poly=poly.buffer(-.02,join_style=2,mitre_limit=2)
  out.extend(p for p in parts(poly) if p.area>2.)
 return out

def triangulate(poly):
 rings=[np.asarray(poly.exterior.coords[:-1],dtype=np.float64)]+[np.asarray(r.coords[:-1],dtype=np.float64) for r in poly.interiors];rings=[r for r in rings if len(r)>=3];ps=np.concatenate(rings);ends=np.cumsum([len(r) for r in rings]).astype(np.uint32);faces=mapbox_earcut.triangulate_float64(ps,ends).reshape(-1,3);return ps,faces

def mesh_layers(layers,unit,w,h,epsilon):
 # Positions stored as x=depth, y=image horizontal, z=height above lower edge.
 tris=[];stats=[]
 def xyz(p,x):return np.array([x,(p[0]-(w-1)/2)*unit,(h-1-p[1])*unit])
 def add(a,b,c,mat,expected=None):
  n=np.cross(b-a,c-a);area=np.linalg.norm(n)
  if area<1e-10:return
  if expected is not None and n@expected<0:b,c=c,b;n=-n
  n=n/np.linalg.norm(n);vs=[]
  for v in [a,b,c]:
   px=v[1]/unit+(w-1)/2;py=h-1-v[2]/unit;vs.append([*v,*n,(px+.5)/w,1-(py+.5)/h])
  tris.append((mat,vs))
 for layername,polys,back,front,bevel in layers:
  n0=len(tris)
  for poly in polys:
   # A closed extrusion for every connected artwork element, front edge bevel.
   inset=poly.buffer(-bevel,join_style=2,mitre_limit=2)
   if inset.is_empty:inset=poly;bevel0=0.
   else:bevel0=bevel*unit
   lowfront=front-bevel0
   ps,fs=triangulate(poly)
   for face in fs:add(*[xyz(ps[j],back) for j in face],'edge',np.array([-1.,0,0]))
   for insetpart in parts(inset):
    ps,fs=triangulate(insetpart)
    for face in fs:add(*[xyz(ps[j],front) for j in face],'enamel',np.array([1.,0,0]))
   if bevel0:
    ring=poly.difference(inset)
    for rp in parts(ring):
     ps,fs=triangulate(rp)
     for face in fs:
      vs=[xyz(ps[j],lowfront if poly.boundary.distance(__import__('shapely').geometry.Point(ps[j]))<1e-6 else front) for j in face];add(*vs,'enamel',np.array([1.,0,0]))
   for ring in [poly.exterior,*poly.interiors]:
    points=np.asarray(ring.coords[:-1]);ccw=ring.is_ccw
    # Exterior outward points away from filled polygon; hole side inward.
    for k,p in enumerate(points):
     q=points[(k+1)%len(points)];delta=q-p;mid=(p+q)/2;right=np.array([delta[1],-delta[0]]);right/=max(np.linalg.norm(right),1e-12)
     from shapely.geometry import Point
     outside=right if not poly.contains(Point(mid+right*.05)) else -right
     expected=np.array([0,outside[0],-outside[1]]);a=xyz(p,back);b=xyz(q,back);c=xyz(q,lowfront);d=xyz(p,lowfront);add(a,b,c,'edge',expected);add(a,c,d,'edge',expected)
  stats.append({'layer':layername,'closed_components':len(polys),'triangles':len(tris)-n0,'back_SU':back,'front_SU':front,'bevel_pixels':bevel})
 return tris,stats

def write_smd(p,tris,key,scale=1):
 lines=['version 1','nodes','0 "emblem_root" -1','end','skeleton','time 0','0 0 0 0 0 0 0','end','triangles']
 for mat,vs in tris:
  lines.append(key+'_'+mat)
  for v in vs:
   a=np.array(v,float).copy();a[:3]*=scale;lines.append('0 '+' '.join(f'{x:.8f}' for x in a)+' 1 0 1.00000000')
 lines.append('end');put(p,'\n'.join(lines)+'\n')

def manifold_stats(tris):
 edges=collections.Counter();areas=[]
 for m,vs in tris:
  ps=[tuple(np.round(v[:3],6)) for v in vs]
  for a,b in zip(ps,ps[1:]+ps[:1]):edges[tuple(sorted((a,b)))]+=1
  areas.append(float(np.linalg.norm(np.cross(np.array(vs[1][:3])-vs[0][:3],np.array(vs[2][:3])-vs[0][:3]))/2))
 return {'triangles':len(tris),'open_edges':sum(v==1 for v in edges.values()),'overfull_edges':sum(v>2 for v in edges.values()),'min_triangle_area_SU2':min(areas),'vertices_bounds_min':np.min([v[:3] for m,vs in tris for v in vs],axis=0).tolist(),'vertices_bounds_max':np.max([v[:3] for m,vs in tris for v in vs],axis=0).tolist()}

def repair_tjunctions(tris):
 # Earcut may legally span collinear outline vertices. Split these cap edges to
 # make triangle topology meet matching side segments without geometric cracks.
 for attempt in range(3):
  edges=collections.Counter();points={}
  for m,vs in tris:
   ks=[tuple(np.round(v[:3],6)) for v in vs]
   for k,v in zip(ks,vs):points[k]=np.array(v[:3])
   for a,b in zip(ks,ks[1:]+ks[:1]):edges[tuple(sorted((a,b)))]+=1
  bad=[e for e,n in edges.items() if n==1]
  if not bad:return tris
  candidates=np.array([points[k] for k in {p for e in bad for p in e}]);split={}
  for edge in bad:
   a,b=map(points.get,edge);v=b-a;vv=v@v
   if vv<1e-16:continue
   t=((candidates-a)@v)/vv;dist=np.linalg.norm(candidates-a-t[:,None]*v,axis=1);ok=(t>1e-7)&(t<1-1e-7)&(dist<2e-6)
   if ok.any():split[edge]=candidates[ok][np.argsort(t[ok])]
  if not split:return tris
  new=[]
  for m,vs in tris:
   boundary=[];touched=False
   for i in range(3):
    a=np.array(vs[i]);b=np.array(vs[(i+1)%3]);boundary.append(a);ka,kb=tuple(np.round(a[:3],6)),tuple(np.round(b[:3],6));edge=tuple(sorted((ka,kb)))
    if edge not in split:continue
    touched=True;pts=split[edge];pts=pts if ka==edge[0] else pts[::-1];v=b[:3]-a[:3]
    for q in pts:
     t=((q-a[:3])@v)/(v@v);p=a*(1-t)+b*t;p[:3]=q;boundary.append(p)
   if not touched:new.append((m,vs));continue
   center=np.mean(vs,axis=0)
   for a,b in zip(boundary,boundary[1:]+boundary[:1]):
    if np.linalg.norm(np.cross(a[:3]-center[:3],b[:3]-center[:3]))>1e-10:new.append((m,[center.tolist(),a.tolist(),b.tolist()]))
  tris=new
 return tris

def vtf(path,img):
 img=img.convert('RGBA');w,h=img.size;levels=[]
 while True:
  levels.append(img.tobytes())
  if img.size==(1,1):break
  img=img.resize((max(1,img.width//2),max(1,img.height//2)),Image.Resampling.LANCZOS)
 head=bytearray(80);head[:4]=b'VTF\0';struct.pack_into('<IIIHHIHH',head,4,7,2,80,w,h,0,1,0);struct.pack_into('<fff',head,32,.2,.2,.2);struct.pack_into('<fI',head,48,1.,0);head[56]=len(levels);struct.pack_into('<I',head,57,0xffffffff);struct.pack_into('<H',head,63,1);put(path,bytes(head)+b''.join(reversed(levels)))

report={'project':'Groennerland Department Emblem Props','version':'v1','chosen_form':'Solid relief following original RGBA silhouette; NO added plaque; original logo black fields retained as dark enamel','chosen_heights_cm':[100,200],'Source_units_per_metre':100/2.54,'character_release_modified':False,'compiler_executed':False,'game_executed':False,'departments':[]}
for key,file,title,edgecolor in SPECS:
 src=R/'uploads'/file;rgba=np.array(Image.open(src).convert('RGBA'));visible=(rgba[:,:,3]>128)&(rgba[:,:,:3].max(2)>38);ys,xs=np.where(rgba[:,:,3]>128);box=(int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1));crop=rgba[box[1]:box[3],box[0]:box[2]].copy();h,w=crop.shape[:2];rgb=crop[:,:,:3].astype(float);alpha=crop[:,:,3]>128;ink=alpha&(rgb.max(2)>38);unit=(100/2.54)/(h-1);maskbase=alpha
 # Trace original alpha silhouette and all coloured/silver strokes. No font replacement.
 accents=ink&(((rgb[:,:,0]>180)&(rgb[:,:,1]<90))|((rgb[:,:,1]>80)&(rgb[:,:,1]>rgb[:,:,0]*1.35)&(rgb[:,:,1]>rgb[:,:,2]*1.1))|((rgb[:,:,0]>180)&(rgb[:,:,1]>65)&(rgb[:,:,2]<100)))
 white=ink&((rgb.max(2)-rgb.min(2))<22)&(rgb.min(2)>190)
 globe=np.zeros_like(alpha)
 if key in ['gestapo','komitet']:
  yy,xx=np.indices(alpha.shape);roi=((xx+box[0]-462)**2+(yy+box[1]-832)**2)<183**2;gray=ink&roi&((rgb.max(2)-rgb.min(2))<20)&(rgb.max(2)>80);globe=binary_fill_holes(gray);accents|=gray
 layerspec=[('original_silhouette_body',maskbase,0.,18/25.4,1.15),('cast_raised_artwork',ink,17.7/25.4,24/25.4,.35)]
 if globe.any():layerspec.append(('traced_globe_foundation',globe,17.7/25.4,27/25.4,.35))
 if accents.any():layerspec.append(('raised_enamel_symbols',accents,23.7/25.4,(32 if globe.any() else 29)/25.4,.28))
 if white.any():layerspec.append(('raised_original_white_lettering',white,23.7/25.4,30/25.4,.2))
 folder=P/('gr_emblem_'+key);assert not folder.exists();folder.mkdir();mdl=folder/'modelsrc';mdl.mkdir();materials=folder/'materials/models/gr/emblems'/key;materials.mkdir(parents=True)
 art=Image.fromarray(crop);bg=Image.new('RGBA',art.size,(3,4,6,255));bg.alpha_composite(art);bg.putalpha(255);bg=bg.resize((1024,2048),Image.Resampling.LANCZOS);vtf(materials/(key+'_enamel.vtf'),bg);put(folder/'reference'/file,src.read_bytes());put(GEOM/(key+'_art.png'),bg.tobytes() if False else b'') if False else None;bg.save(GEOM/(key+'_art.png'))
 rng=np.random.default_rng(813);metal=np.clip(np.array(edgecolor)[None,None,:]+rng.normal(0,1.5,(64,64,1)),0,255).astype('uint8');edge=Image.fromarray(metal).convert('RGBA');vtf(materials/(key+'_edge.vtf'),edge);edge.save(GEOM/(key+'_edge.png'))
 for mat,boost,exponent in [('enamel',.22,38),('edge',.6,65)]:
  put(materials/(key+'_'+mat+'.vmt'),'"VertexLitGeneric"\n{\n    "$basetexture" "models/gr/emblems/'+key+'/'+key+'_'+mat+'"\n    "$surfaceprop" "metal"\n    "$phong" "1"\n    "$phongboost" "'+str(boost)+'"\n    "$phongexponent" "'+str(exponent)+'"\n    "$phongfresnelranges" "[0.15 0.35 0.8]"\n}\n')
 lodreports=[];meshes=[]
 for lod,eps in enumerate([.85,2.0,3.5]):
  layers=[(name,polygons(mask,eps),back,front,bevel if lod==0 else bevel*.65) for name,mask,back,front,bevel in layerspec];tris,stat=mesh_layers(layers,unit,w,h,eps);tris=repair_tjunctions(tris);audit=manifold_stats(tris);audit.update(lod=lod,layers=stat);assert audit['triangles']<50000, audit;assert audit['open_edges']==0 and audit['overfull_edges']==0,audit
  # Preserve every layer mesh as a closed solid. Overlaps between solids are deliberate.
  lodreports.append(audit);meshes.append(tris);print(key,'LOD',lod,audit['triangles'],'open',audit['open_edges'],'overfull',audit['overfull_edges'],flush=True)
 # Convex collision is deliberately coarse; not a hollow per-letter collision mesh.
 basepoly=unary_union(polygons(maskbase,1.)).convex_hull.simplify(2.,preserve_topology=True);physlayers=[('convex_collision',[basepoly],0,32/25.4,0)];physics,_=mesh_layers(physlayers,unit,w,h,0)
 sizes=[]
 for cm,scale,mass in [(100,1,12),(200,2,72)]:
  stem=f'emblem_{key}_{cm}cm';refs=[]
  for lod,tris in enumerate(meshes):
   fn=stem+('_ref' if lod==0 else '_lod'+str(lod))+'.smd';write_smd(mdl/fn,tris,key,scale);refs.append(fn)
  phys=stem+'_physics.smd';write_smd(mdl/phys,physics,key,scale)
  qc='\n'.join(['// User-supplied art; complete relief prop; native compilation pending.',f'$modelname "gr/emblems/{key}/{stem}.mdl"',f'$cdmaterials "models/gr/emblems/{key}/"','$surfaceprop "metal"','$contents "solid"','$staticprop',f'$body "emblem" "{refs[0]}"','$sequence "idle" "idle.smd" fps 1',f'$illumposition 0 0 {cm/2.54/2:.7f}','$lod 35','{',f'    replacemodel "{refs[0]}" "{refs[1]}"','}','$lod 70','{',f'    replacemodel "{refs[0]}" "{refs[2]}"','}',f'$collisionmodel "{phys}"','{',f'    $mass {mass}','    $inertia 1','    $damping 0','    $rotdamping 0','}',''])
  put(mdl/(stem+'.qc'),qc);sizes.append({'height_cm':cm,'scale':scale,'qc':'modelsrc/'+stem+'.qc','model':'models/gr/emblems/'+key+'/'+stem+'.mdl','source_files':refs+[phys],'mass_kg':mass,'height_SU':cm/2.54,'depth_mm':max(x[3] for x in layerspec)*25.4*scale})
 put(mdl/'idle.smd','version 1\nnodes\n0 "emblem_root" -1\nend\nskeleton\ntime 0\n0 0 0 0 0 0 0\nend\n');put(folder/'addon.json',json.dumps({'title':'Groennerland — '+title+' Emblem Props','type':'model','tags':['build'],'ignore':['modelsrc/*','reference/*','tools/*','*.py','*.md','*.json']},ensure_ascii=False,indent=2)+'\n')
 spawn='"TableToKeyValues"\n{\n    "name" "Groennerland - '+title+'"\n    "icon" "icon16/shield.png"\n    "contents"\n    {\n'
 for i,size in enumerate(sizes,1):spawn+='        "'+str(i)+'"\n        {\n            "type" "model"\n            "model" "'+size['model']+'"\n        }\n'
 spawn+='    }\n}\n';put(folder/'settings/spawnlist'/('gr_emblems_'+key+'.txt'),spawn)
 row={'id':key,'title':title,'source_image':file,'source_image_sha256':sha(src),'alpha_crop_xyxy':box,'artwork_redrawn':False,'original_letters_preserved_not_retyped':True,'black_fields':'Original alpha silhouette contains black artwork fields; retained as dark enamel, not an extra rectangle','physical_form':'One cast body follows exact original alpha outline, raised artwork and front bevels; solid back','geometry_LODs':lodreports,'physics':manifold_stats(physics),'collision':'Single convex silhouette-envelope hull; intentionally approximate, no per-letter hollows','sizes':sizes};put(folder/'EMBLEM_SOURCE_REPORT.json',json.dumps(row,ensure_ascii=False,indent=2)+'\n');put(folder/'build_index.json',json.dumps({'department':key,'variants':sizes,'native_compilation_completed':False},indent=2)+'\n');put(GEOM/(key+'.json'),json.dumps({'department':key,'unit':unit,'width':w,'height':h,'lods':lodreports,'source_root':str(mdl),'textures':{'enamel':str(GEOM/(key+'_art.png')),'edge':str(GEOM/(key+'_edge.png'))},'variants':sizes},indent=2)+'\n');report['departments'].append(row)
put(Q/'EMBLEM_PROJECT_REPORT.json',json.dumps(report,ensure_ascii=False,indent=2)+'\n');print('DEPARTMENT_EMBLEM_GEOMETRY_READY',flush=True)
