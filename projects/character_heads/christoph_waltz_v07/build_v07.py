from pathlib import Path
import bpy,numpy as np,json,hashlib,math
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;S=P.parent/'christoph_waltz_v06/delivery/Christoph_Waltz_Landa_HEAD_WIP_v06.blend'
bpy.ops.wm.open_mainfile(filepath=str(S));scene=bpy.context.scene;scene.frame_set(1);head=bpy.data.objects['CW_Head_Cage_WIP'];rig=bpy.data.objects['CW_WIP_Rig / controls'];G=np.load(P.parent/'christoph_waltz_v05/work/V04_GEOMETRY.npz');mask=G['protected'];q=np.array([v.co[:] for v in head.data.shape_keys.key_blocks['Basis'].data]);x,y,z=q.T

def g(a,c,w):return np.exp(-((a-c)/w)**2)
def smooth(a):a=np.clip(a,0,1);return a*a*(3-2*a)
# Explicit volume decisions: shorten excessive high posterior reach, retain the
# more successful parietal breadth rather than reverting to the rejected v04.
d=np.zeros_like(q);d[:,1]-=.62*g(y,9.7,3.0)*g(z,17.3,4.6)*smooth((y-5)/3)
d[:,2]+=.12*g(y,1.0,4.8)*g(z,21.5,1.7)-.12*g(y,6.3,2.9)*g(z,20.4,2.0)
d[:,0]-=.12*np.tanh(x/2)*g(z,16.3,1.8)*g(y,-.2,2.8)
# Upper ear tilt and more compact attached lobule, with continuously faded roots.
ear=smooth((abs(x)-6.25)/1.0)*g(y,1.5,2.0)*smooth((z-8.0)/1.1)*(1-smooth((z-14.6)/1.0))
d[:,1]+=.13*ear*g(z,13.8,1.2);d[:,0]-=np.sign(x)*.09*ear*g(z,9.5,1.0)
d*=G['fade'][:,None];d[mask]=0;v=q+d
edges=np.array([e.vertices[:] for e in head.data.edges]);src=np.r_[edges[:,0],edges[:,1]];dst=np.r_[edges[:,1],edges[:,0]];degree=np.bincount(src,minlength=len(q))
w=.20*ear*g(z,11.8,1.5)*g(y,1.3,1.0)+.10*g(y,9.5,2.3)*g(z,15,4);w*=G['fade'];w[mask]=0
for _ in range(18):
 sums=np.zeros_like(v);np.add.at(sums,src,v[dst]);v+=(sums/np.maximum(degree,1)[:,None]-v)*w[:,None]
ear_report={'status':'REJECTED_NOT_APPLIED','reason':'front-surface relief projection produced cartilage foldovers on actual close render; only original local tilt/lobule/relaxation retained'}
d=v-q;d[mask]=0
report={'status':'V07_EDITABLE_CANDIDATE_REQUIRES_VISUAL_REVIEW','source_v06_sha256':hashlib.sha256(S.read_bytes()).hexdigest(),'protected_vertices':int(mask.sum()),'keys':{},'cranial_correction':'reduced high posterior excess, local crown/temple refinement; uncalibrated artistic interpretation, not measured bone','ear_correction':'upper attachment tilt, compact lobule, local concha/root relaxation; no claim of final actor-specific cartilage','native_gmod_tested':False,'ear_relief_review':ear_report}
for key in head.data.shape_keys.key_blocks:
 before=np.array([a.co[:] for a in key.data]);after=before+d
 for a,p in zip(key.data,after):a.co=p
 err=float(np.max(np.linalg.norm((after-before)[mask],axis=1)));assert err==0;report['keys'][key.name]={'protected_max_delta_cm':err}
for a,p in zip(head.data.vertices,v):a.co=p
head.data.update();bpy.context.view_layer.update();headbvh=BVHTree.FromObject(head,bpy.context.evaluated_depsgraph_get())
cap=next(o for o in scene.objects if o.name.startswith('Hair / v06 fitted'));base=np.array([a.co[:] for a in cap.data.vertices]);kd=KDTree(len(q))
for i,p in enumerate(q):kd.insert(Vector(p),i)
kd.balance()
for i,p in enumerate(base):_,idx,_=kd.find(Vector(p));base[i]+=d[idx]
base=base.reshape(73,192,3)
# Continuous scalp disk. New macro-flow is carried by volume + coherent texture,
# not separate regularly spaced thick ribbons.
def sample(t,a):
 rr=np.clip(t*72,0,73);ri=min(int(rr),71);fr=rr-ri;cc=(a%(2*math.pi))/(2*math.pi)*192;ci=int(cc)%192;fc=cc-int(cc)
 return (base[ri,ci]*(1-fc)+base[ri,(ci+1)%192]*fc)*(1-fr)+(base[ri+1,ci]*(1-fc)+base[ri+1,(ci+1)%192]*fc)*fr

def surf(u,v):
 t=min(1.015,math.hypot(u,v));a=math.atan2(u,-v);p=sample(t,a);normal=p-np.array([0,2.7,13.4]);normal/=max(np.linalg.norm(normal),1e-9)
 # A swept front wave rather than an evenly inflated dome. Shallow side/rear mass.
 lift=.27*math.exp(-((u+.34)/.44)**2-((v+.57)/.33)**2)-.14*math.exp(-((u-.54)/.35)**2-((v+.12)/.53)**2)
 lift+=.035*math.sin(17*v+6*u+3*u*u)*math.exp(-((v+.45)/.43)**2)*max(0,1-t*t)
 p+=normal*lift
 # Irregular fringe and more exposed receding side, without moving accepted face.
 fringe=math.exp(-((a+.45)/.45)**2);recess=math.exp(-((a-.70)/.30)**2)
 p[2]+=(-.22*fringe+.20*recess)*t**7
 if t>.95:
  hit,nn,idx,dist=headbvh.find_nearest(Vector(p));nn=np.array(nn);hp=np.array(hit)
  if np.dot(nn,normal)<0:nn=-nn
  blend=min(1,((t-.95)/.06)**2);p=p*(1-blend)+(hp+nn*.032)*blend
 return p,normal
world=cap.matrix_world.copy()
for ob in list(scene.objects):
 if ob.name.startswith('Hair /'):bpy.data.objects.remove(ob,do_unlink=True)
for col in list(bpy.data.collections):
 if col.name.startswith('V06 /') and not col.objects:bpy.data.collections.remove(col)
col=bpy.data.collections.new('V07 / editable hair silhouette and fibres');scene.collection.children.link(col)
# Own generated directional atlas: no downloaded hairstyle or generative image.
image=bpy.data.images.load(str(P/'textures/Hair_v07_directional_RGBA.png'),check_existing=True);image.pack();mat=bpy.data.materials.new('Hair v07 / coherent directional strands');mat.use_nodes=True;nodes=mat.node_tree.nodes;links=mat.node_tree.links;bs=nodes.get('Principled BSDF');tex=nodes.new('ShaderNodeTexImage');tex.image=image;tex.interpolation='Linear';links.new(tex.outputs['Color'],bs.inputs['Base Color']);links.new(tex.outputs['Alpha'],bs.inputs['Alpha']);bs.inputs['Roughness'].default_value=.57
if 'Specular IOR Level' in bs.inputs:bs.inputs['Specular IOR Level'].default_value=.24
if 'Anisotropic IOR Level' in bs.inputs:bs.inputs['Anisotropic IOR Level'].default_value=.36
bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=.028;links.new(tex.outputs['Color'],bump.inputs['Height']);links.new(bump.outputs['Normal'],bs.inputs['Normal'])
verts=[];uvs=[];faces=[];nr=88;na=256
for r in range(nr+1):
 t=.001+.999*r/nr
 for j in range(na):
  a=j/na*2*math.pi;u=t*math.sin(a);v=-t*math.cos(a);p,n=surf(u,v);verts.append(p);uvs.append(((u+1)/2,(v+1)/2))
for r in range(nr):
 for j in range(na):a=r*na+j;b=r*na+(j+1)%na;faces.append((a,a+na,b+na,b))
me=bpy.data.meshes.new('Hair v07 sculpted scalp volume');me.from_pydata(verts,[],faces);me.update();me.materials.append(mat);uv=me.uv_layers.new(name='Coherent disk flow')
for poly in me.polygons:
 poly.use_smooth=True
 for li in poly.loop_indices:uv.data[li].uv=uvs[me.loops[li].vertex_index]
ob=bpy.data.objects.new('Hair / v07 swept silhouette with directional strand atlas',me);col.objects.link(ob)
def bind(ob):
 ob.parent=rig;ob.parent_type='BONE';ob.parent_bone='Head';bpy.context.view_layer.update();ob.matrix_world=world
bind(ob)
# Fine 3D accent fibres continue the photographed style's flow and break the edge.
fmats=[]
for i,color in enumerate([(.042,.023,.010),(.057,.032,.014),(.033,.017,.007)]):
 m=bpy.data.materials.new('Hair v07 / accent '+str(i));m.diffuse_color=(*color,1);m.use_nodes=True;bb=m.node_tree.nodes.get('Principled BSDF');bb.inputs['Base Color'].default_value=(*color,1);bb.inputs['Roughness'].default_value=.64;fmats.append(m)
cu=bpy.data.curves.new('Hair v07 sparse silhouette fibres','CURVE');cu.dimensions='3D';cu.bevel_depth=.005;cu.bevel_resolution=0
for m in fmats:cu.materials.append(m)
rng=np.random.default_rng(707)
for k in range(620):
 side=-1 if rng.random()<.60 else 1;vv=rng.uniform(-.93,.85);partx=.27-.13*(vv+.6);p0=np.array([partx+side*rng.uniform(.005,.06),vv]);ev=np.clip(vv+.24+.07*(1-vv*vv)+rng.normal(0,.018),-.98,.98);p3=np.array([side*np.sqrt(max(.005,1-ev*ev)),ev]);p1=p0+np.array([side*.29,-.08 if vv<-.4 else .10]);p2=p3+np.array([-side*.24,-.16]);sp=cu.splines.new('POLY');sp.points.add(35);sp.material_index=int(rng.choice([0,1,2],p=[.50,.12,.38]));start=rng.uniform(.02,.12);end=rng.uniform(.93,1)
 for j,pt in enumerate(sp.points):
  t=start+(end-start)*j/35;xy=(1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3;rr=np.linalg.norm(xy)
  if rr>1:xy/=rr
  p,n=surf(*xy);p+=n*(.013+.006*math.sin(t*8+k));pt.co=(*p,1);pt.radius=.03+.72*math.sin(math.pi*j/35)**.5
fib=bpy.data.objects.new('Hair / v07 flow and fine edge accents',cu);col.objects.link(fib);bind(fib)
# Preserve all textures and source geometry; no old hair objects hidden in final scene.
head['revision']='v07 cranium and ear refinement, rebuilt swept hair silhouette and coherent strand atlas';head['likeness_user_approved']=False
for im in bpy.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
report.update(max_head_displacement_cm=float(np.linalg.norm(d,axis=1).max()),hair_volume_vertices=len(verts),hair_accent_fibres=len(cu.splines),thick_regular_ribbons_removed=True,source_v06_unchanged=hashlib.sha256(S.read_bytes()).hexdigest()==report['source_v06_sha256'])
np.savez_compressed(P/'work/V07_HEAD_DELTA.npz',delta=d,ear_weight=ear);scene.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'delivery/Christoph_Waltz_Landa_HEAD_WIP_v07.blend'));(P/'work/BUILD_VALIDATION.json').write_text(json.dumps(report,indent=2));print('V07_BUILT',json.dumps(report),flush=True)
