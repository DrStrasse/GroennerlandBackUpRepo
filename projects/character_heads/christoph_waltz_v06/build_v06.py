from pathlib import Path
import bpy,numpy as np,json,hashlib,math
from mathutils import Vector
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent;S=P.parent/'christoph_waltz_v05/delivery/Christoph_Waltz_Landa_HEAD_WIP_v05.blend'
bpy.ops.wm.open_mainfile(filepath=str(S));scene=bpy.context.scene;scene.frame_set(1)
head=bpy.data.objects['CW_Head_Cage_WIP'];G=np.load(P.parent/'christoph_waltz_v05/work/V04_GEOMETRY.npz');protected=G['protected'];q=np.array([v.co[:] for v in head.data.shape_keys.key_blocks['Basis'].data]);x,y,z=q.T
# Local, explicit corrections of v05, not a new global spherical envelope.
d=np.zeros_like(q)
def gauss(a,c,w):return np.exp(-((a-c)/w)**2)
d[:,1]+=-.42*gauss(y,10.1,2.7)*gauss(z,13.4,2.4)+.26*gauss(y,6.8,2.5)*gauss(z,9.5,2.5)
d[:,2]+=-.22*gauss(y,5.2,4.5)*gauss(z,21.7,2.5)+.10*gauss(y,-1.5,3.2)*gauss(z,20.1,2.0)
d[:,0]+=np.tanh(x/2)*(.12*gauss(z,18.5,2.5)*gauss(y,3,4)-.14*gauss(z,15.6,1.8)*gauss(y,-.4,2.5))
d*=G['fade'][:,None];d[protected]=0
# Local Laplacian relaxation only at occipital transition and pinna roots.
edges=np.array([e.vertices[:] for e in head.data.edges]);src=np.r_[edges[:,0],edges[:,1]];dst=np.r_[edges[:,1],edges[:,0]];degree=np.bincount(src,minlength=len(q));v=q+d
w=.22*gauss(z,13.1,2.7)*gauss(y,9.,2.8)+.10*gauss(abs(x),6.5,.55)*gauss(z,12.1,2)*gauss(y,.9,1.4)
w*=G['fade'];w[protected]=0
for _ in range(12):
 sums=np.zeros_like(v);np.add.at(sums,src,v[dst]);avg=sums/np.maximum(degree,1)[:,None];v+=(avg-v)*w[:,None]
d=v-q;d[protected]=0
report={'status':'V06_CANDIDATE_REQUIRES_RENDER_REVIEW','source_v05_sha256':hashlib.sha256(S.read_bytes()).hexdigest(),'skull_changes':['local reduction of low posterior corner','softened nuchal transition','less flattened posterior crown and refined upper-temple/parietal relation','local pinna-root transition relaxation'],'protected_face_vertices':int(protected.sum()),'shape_keys':{},'skull_correction_art_directed_not_measured_bone':True,'native_gmod_tested':False}
for key in head.data.shape_keys.key_blocks:
 before=np.array([a.co[:] for a in key.data]);after=before+d
 for a,p in zip(key.data,after):a.co=p
 err=float(np.max(np.linalg.norm((after-before)[protected],axis=1)));assert err==0;report['shape_keys'][key.name]={'protected_max_delta_cm':err}
for a,p in zip(head.data.vertices,v):a.co=p
head.data.update();np.savez_compressed(P/'work/V06_SKULL_DELTA.npz',delta=d)
oldcap=next(o for o in scene.objects if o.name.startswith('Hair / separate'));base=np.array([a.co[:] for a in oldcap.data.vertices]);kd=KDTree(len(q))
for i,p in enumerate(q):kd.insert(Vector(p),i)
kd.balance()
for i,p in enumerate(base):_,idx,_=kd.find(Vector(p));base[i]+=d[idx]
base=base.reshape(29,128,3)
# Continuous disk parameterisation of the inherited reference-guided scalp.
def sample(t,a):
 rr=np.clip(t*28,0,29.5);r=min(int(rr),27);fr=rr-r;cc=(a%(2*math.pi))/(2*math.pi)*128;c=int(cc)%128;fc=cc-int(cc)
 return (base[r,c]*(1-fc)+base[r,(c+1)%128]*fc)*(1-fr)+(base[r+1,c]*(1-fc)+base[r+1,(c+1)%128]*fc)*fr
# Hairline: asymmetric front fringe and shallow recession, not an even drawn arc.
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
headbvh=BVHTree.FromObject(head,bpy.context.evaluated_depsgraph_get())
def surf(u,v):
 t=min(math.hypot(u,v),1.03);a=math.atan2(u,-v)
 def ag(center,width):return math.exp(-((math.atan2(math.sin(a-center),math.cos(a-center)))/width)**2)
 edge=1+.035*ag(-.45,.5)-.052*ag(.70,.27)-.026*ag(-1.0,.22)+.0025*math.sin(31*a)+.0015*math.sin(53*a)
 p=sample(t*edge,a)
 normal=p-np.array([0,2.8,13.5]);normal/=max(np.linalg.norm(normal),1e-8)
 # Flatten old helmet crown, give swept side a restrained asymmetric lift.
 lift=(.20*math.exp(-((u+.35)/.5)**2-((v+.50)/.48)**2)-.22*math.exp(-(t/.65)**2))*max(0,1-t**4)
 partx=.28-.10*(v+.6)
 lift-=.038*math.exp(-((u-partx)/.024)**2)*max(0,1-t**6)
 p+=normal*lift
 if t>.93:
  hit,nn,idx,dist=headbvh.find_nearest(Vector(p))
  if hit is not None:
   nn=np.array(nn);hp=np.array(hit)
   if np.dot(nn,normal)<0:nn=-nn
   blend=min(1,((t-.93)/.07)**2)
   p=p*(1-blend)+(hp+nn*.028)*blend
 return p,normal
# Retire old procedurally engraved cap and perfectly parallel comb lines in v06 only.
parent=oldcap.parent;parent_type=oldcap.parent_type;parent_bone=oldcap.parent_bone;matworld=oldcap.matrix_world.copy();parent_inverse=oldcap.matrix_parent_inverse.copy()
for ob in list(scene.objects):
 if ob.name.startswith('Hair /'):bpy.data.objects.remove(ob,do_unlink=True)
col=bpy.data.collections.new('V06 / editable swept hair volumes');scene.collection.children.link(col)
def material(name,color):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=.65
 if 'Anisotropic IOR Level' in bs.inputs:bs.inputs['Anisotropic IOR Level'].default_value=.60
 tex=m.node_tree.nodes.new('ShaderNodeTexCoord');stretch=m.node_tree.nodes.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(4,240,1);m.node_tree.links.new(tex.outputs['UV'],stretch.inputs[0])
 n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=2;m.node_tree.links.new(stretch.outputs['Vector'],n.inputs['Vector'])
 b=m.node_tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.28;b.inputs['Distance'].default_value=.028;m.node_tree.links.new(n.outputs['Fac'],b.inputs['Height']);m.node_tree.links.new(b.outputs['Normal'],bs.inputs['Normal'])
 ramp=m.node_tree.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.16;ramp.color_ramp.elements[0].color=tuple(a*.48 for a in color)+(1,);ramp.color_ramp.elements[1].position=.85;ramp.color_ramp.elements[1].color=tuple(a*1.20 for a in color)+(1,);m.node_tree.links.new(n.outputs['Fac'],ramp.inputs[0]);m.node_tree.links.new(ramp.outputs['Color'],bs.inputs['Base Color'])
 return m
mats=[material('Hair v06 / chestnut '+str(i),c) for i,c in enumerate([(.029,.014,.006),(.033,.017,.008),(.038,.020,.010),(.031,.016,.007),(.043,.025,.012)])]
def meshob(name,verts,faces,mi=None):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],[tuple(reversed(f)) for f in faces]);me.update();ob=bpy.data.objects.new(name,me);col.objects.link(ob)
 for m in mats:me.materials.append(m)
 for i,p in enumerate(me.polygons):p.use_smooth=True;p.material_index=mi[i] if mi is not None else 0
 uv=me.uv_layers.new(name='Directional strand flow')
 for poly in me.polygons:
  for li in poly.loop_indices:
   vi=me.loops[li].vertex_index
   uv.data[li].uv=(((vi//9)%34)/33,(vi%9)/8) if mi is not None else ((vi//192)/72,(vi%192)/192)
 ob.parent=parent;ob.parent_type=parent_type;ob.parent_bone=parent_bone;ob.matrix_parent_inverse=parent_inverse;ob.matrix_world=matworld
 return ob
verts=[];faces=[];nr=72;na=192
for r in range(nr+1):
 t=.002+(1-.002)*r/nr
 for j in range(na):
  a=j/na*2*math.pi;p,n=surf(t*math.sin(a),-t*math.cos(a));verts.append(p)
for r in range(nr):
 for j in range(na):a=r*na+j;b=r*na+(j+1)%na;faces.append((a,b,b+na,a+na))
cap=meshob('Hair / v06 fitted volume and asymmetric hairline',verts,faces)
# Coherent layered locks from the off-centre part towards the sides and rear.
# Ribbons are low convex solid-looking mesh strips, not stand-alone round tubes.
rng=np.random.default_rng(604);verts=[];faces=[];mi=[];lockcount=0;paths=[]
for side,count in [(-1,30),(1,23)]:
 for k in range(count):
  vv=-.91+1.71*(k+.5+.17*math.sin(k*2.7))/count;partx=.28-.10*(vv+.6);p0=np.array([partx+side*.009,vv]);endv=np.clip(vv+.22+.11*(1-vv*vv),-.96,.95);endx=side*math.sqrt(max(.01,1-endv**2));p3=np.array([endx,endv]);p1=p0+np.array([side*.28,-.08 if vv<-.4 else .10]);p2=p3+np.array([-side*.28,-.17]);paths.append((p0,p1,p2,p3,side,k,count))
for p0,p1,p2,p3,side,k,count in paths:
 start=len(verts);steps=34;cross=9;shade=int(rng.choice([0,1,2,3,4],p=[.16,.38,.16,.25,.05]));width=(.032 if side<0 else .035)*(1+.24*math.sin(k*1.8));peak=(.050 if side<0 else .034)*(1+.30*math.sin(k*2.2));isfront=k<5
 if isfront:peak+=.07;width*=1.12
 for j in range(steps):
  t=j/(steps-1);uv=(1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3;deriv=3*(1-t)**2*(p1-p0)+6*(1-t)*t*(p2-p1)+3*t*t*(p3-p2);across=np.array([-deriv[1],deriv[0]]);across/=max(np.linalg.norm(across),1e-8)
  envelope=.14+.86*math.sin(math.pi*t)**.40
  for c in range(cross):
   s=2*c/(cross-1)-1;xy=uv+across*s*width*envelope;tt=np.linalg.norm(xy)
   if tt>1:xy/=tt
   p,n=surf(*xy);height=peak*max(0,1-s*s)**1.4*math.sin(math.pi*t)**.7;height+=.008*math.sin(c*2.4+k)*math.sin(math.pi*t);p+=n*(height-.012);verts.append(p)
 for j in range(steps-1):
  for c in range(cross-1):a=start+j*cross+c;faces.append((a,a+1,a+1+cross,a+cross));mi.append(shade)
 lockcount+=1
locks=meshob('Hair / v06 layered side-swept locks',verts,faces,mi)
# Short finer fibres following the same flow, broken in length and colour.
cu=bpy.data.curves.new('Hair v06 flow accents','CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=.007;cu.bevel_resolution=0
for m in mats:cu.materials.append(m)
for p0,p1,p2,p3,side,k,count in paths:
 width=(.032 if side<0 else .035)*(1+.24*math.sin(k*1.8));peak=(.050 if side<0 else .034)*(1+.30*math.sin(k*2.2))
 if k<5:peak+=.07;width*=1.12
 for strand in range(28):
  offset=-.98+1.96*(strand+.3+rng.uniform(-.2,.2))/28;sp=cu.splines.new('POLY');steps=32;sp.points.add(steps-1);sp.material_index=int(rng.choice([0,1,2,3,4],p=[.24,.27,.15,.27,.07]));begin=rng.uniform(.01,.11);end=rng.uniform(.91,.997)
  for j in range(steps):
   t=begin+(end-begin)*j/(steps-1);xy=(1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3;deriv=3*(1-t)**2*(p1-p0)+6*(1-t)*t*(p2-p1)+3*t*t*(p3-p2);across=np.array([-deriv[1],deriv[0]]);across/=max(np.linalg.norm(across),1e-8)
   envelope=.14+.86*math.sin(math.pi*t)**.40;s=offset+.025*math.sin(t*8+strand*1.7);xy+=across*s*width*envelope;tt=np.linalg.norm(xy)
   if tt>1:xy/=tt
   p,n=surf(*xy);height=peak*max(0,1-s*s)**1.4*math.sin(math.pi*t)**.7-.012
   p+=n*(height+.009+.0015*math.sin(t*19+strand));sp.points[j].co=(*p,1);sp.points[j].radius=.06+.70*math.sin(math.pi*j/(steps-1))**.40
fib=bpy.data.objects.new('Hair / v06 restrained flow fibres',cu);col.objects.link(fib);fib.parent=parent;fib.parent_type=parent_type;fib.parent_bone=parent_bone;fib.matrix_parent_inverse=parent_inverse;fib.matrix_world=matworld
# No bright painted centre stripe: the part is the narrow separation between lock roots.
report['first_hair_candidate_rejected']='regular plastic ribs and zipper part; reduced heights and added directional breakup before delivery'
report.update(hair_lock_count=lockcount,hair_volume_vertices=len(cap.data.vertices),hair_lock_vertices=len(locks.data.vertices),hair_fibre_splines=len(cu.splines),max_skull_displacement_cm=float(np.linalg.norm(d,axis=1).max()),hair_type='editable fitted shell + convex swept lock meshes + sparse flow fibres; no hair texture photo added',source_v05_unchanged=hashlib.sha256(S.read_bytes()).hexdigest()==report['source_v05_sha256'])
head['revision']='v06 local cranial/pinna-root refinement; accepted face preserved';head['likeness_user_approved']=False
for im in bpy.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
import sys
sys.path.insert(0,str(P))
from finish_hair import finish_hair
finish_hair()
scene.frame_set(1);scene.render.image_settings.file_format='PNG';bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'delivery/Christoph_Waltz_Landa_HEAD_WIP_v06.blend'))
(P/'work/BUILD_VALIDATION.json').write_text(json.dumps(report,indent=2));print('V06_BUILT',json.dumps(report),flush=True)
