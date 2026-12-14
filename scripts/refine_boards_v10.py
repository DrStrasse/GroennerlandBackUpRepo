import bpy,math,bmesh,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=Path('/home/user/design/v10');O.mkdir(exist_ok=True);s=bpy.context.scene
# Reuse the tested low-level mesh helpers only; do not execute the old builder or clear this scene.
code=Path('/home/user/scripts/build_rank_library_v08.py').read_text();exec(code[code.index('class Mesh:'):code.index('\noutline=')])
materials=list(bpy.data.materials);silver=bpy.data.materials['V08_SILVER'];goldsign=bpy.data.materials['V08_GOLD_DEVICE']
def material(name,color,metal,rough):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
cloth={};pipe={}
for f in ['ARMY','FG','ORPO','SEC']:
 old=bpy.data.materials['V08_'+f+'_FIELD'];cloth[f]=material('V10_CLOTH_'+f,tuple(old.diffuse_color[:3]),0,.90)
 old=bpy.data.materials['V08_'+f+'_STRIPE'];pipe[f]=material('V10_PIPE_'+f,tuple(old.diffuse_color[:3]),0,.82)
# Less mirror-like stamped insignia; no changes to the originals used by ranks0–8.
goldbadge=material('V10_SATIN_GOLD_DEVICE',(.55,.34,.075),.76,.40);silverbadge=material('V10_SATIN_SILVER_DEVICE',(.45,.49,.48),.72,.40)
for m in [*cloth.values(),*pipe.values(),goldbadge,silverbadge]:materials.append(m)
MI={m.name:i for i,m in enumerate(materials)}
origverts=Mesh.verts;origface=Mesh.face
# Region and device-ID attributes survive fitting and permit separate contact checks.
def verts(self,vs,anchor=None):
 vs=list(vs);a=origverts(self,vs,anchor);self.vid.extend([self.gid]*len(vs));return a
def face(self,f,m,smooth=False):origface(self,f,m,smooth);self.tags.append(self.part);self.fid.append(self.gid)
Mesh.verts=verts;Mesh.face=face

def make_object(M,name):
 me=bpy.data.meshes.new(name);me.from_pydata(M.v,[],M.f);me.update();o=bpy.data.objects.new(name,me);s.collection.objects.link(o)
 for m in materials:me.materials.append(m)
 for p,mi,sm in zip(me.polygons,M.mi,M.sm):p.material_index=mi;p.use_smooth=sm
 for name,values,domain,typ in [('V10_region',M.tags,'FACE','INT'),('V10_device_id',M.fid,'FACE','INT'),('V10_point_device',M.vid,'POINT','INT')]:
  a=me.attributes.new(name,typ,domain)
  for d,v in zip(a.data,values):d.value=v
 for name,values,typ in [('V08_anchor_t',[a[0] if a else 0 for a in M.anchor],'FLOAT'),('V08_anchor_s',[a[1] if a else 0 for a in M.anchor],'FLOAT'),('V08_rigid_device',[a is not None for a in M.anchor],'BOOLEAN')]:
  a=me.attributes.new(name,typ,'POINT')
  for d,v in zip(a.data,values):d.value=v
 uv=me.uv_layers.new(name='V10_Parametric')
 for p in me.polygons:
  for li in p.loop_indices:v=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=((v.x+.9)/1.8,-v.y/4.85)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update();return o

def cord(M,pts,r,mat,flatten=.76,segments=6):
 path=[Vector(p) for p in pts];a=len(M.v)
 for i,p in enumerate(path):
  tangent=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized();u=tangent.cross(Vector((0,0,1))).normalized();v=tangent.cross(u).normalized()
  M.verts([tuple(p+r*(u*math.cos(2*math.pi*j/segments)+v*math.sin(2*math.pi*j/segments)*flatten)) for j in range(segments)])
 for i in range(len(path)-1):
  for j in range(segments):k=(j+1)%segments;M.face((a+i*segments+j,a+(i+1)*segments+j,a+(i+1)*segments+k,a+i*segments+k),mat,True)
 M.face([a+j for j in reversed(range(segments))],mat);M.face([a+(len(path)-1)*segments+j for j in range(segments)],mat)

keys=[(.035,.18),(.10,.31),(.25,.53),(.45,.66),(.70,.74),(1.20,.76),(4.48,.76),(4.65,.69),(4.78,.47),(4.83,.22)]
def half(t):
 for (a,x),(b,y) in zip(keys,keys[1:]):
  if t<=b:return x+(y-x)*(t-a)/(b-a)
 return keys[-1][1]
def backing(M):
 M.part=1;M.gid=0;n,m=56,10;ts=[keys[0][0]+(keys[-1][0]-keys[0][0])*i/n for i in range(n+1)]
 a=M.verts([(t,half(t)*M.widthfactor*(2*j/m-1),h) for h in [0,.065] for t in ts for j in range(m+1)]);N=(n+1)*(m+1)
 for i in range(n):
  for j in range(m):k=a+i*(m+1)+j;M.face((k,k+m+1,k+m+2,k+1),cloth['ARMY'],True);M.face((k+N+1,k+N+m+2,k+N+m+1,k+N),cloth['ARMY'])
 edge=list(range(m+1))+[i*(m+1)+m for i in range(1,n+1)]+[n*(m+1)+j for j in range(m-1,-1,-1)]+[i*(m+1) for i in range(n-1,0,-1)]
 for k,q in zip(edge,edge[1:]+edge[:1]):M.face((a+k,a+q,a+N+q,a+N+k),cloth['ARMY'])
 # Narrow colored cloth piping, not a second metal frame.
 M.part=7;M.tube([(ts[i],half(ts[i])*M.widthfactor-.016,.057) for i in range(n+1)]+[(ts[i],-half(ts[i])*M.widthfactor+.016,.057) for i in reversed(range(n+1))],.016,pipe['ARMY'],closed=True)
 # Sew-in tab at the shoulder seam, integral to the cloth backing.
 M.part=8;M.slab([(4.48,-.45),(4.83,-.45),(4.83,.45),(4.48,.45)],-.012,.012,cloth['ARMY'])

def braid(M,general):
 M.part=2;M.gid=0;mat=bpy.data.materials['V09_BRAID_GOLD' if general else 'V09_BRAID_SILVER'];bundles=3 if general else 2;A=.49 if general else .30;pitch=.050 if general else .046;wires=7 if general else 11
 for strand in range(bundles):
  phase=2*math.pi*strand/bundles;paths=[]
  for j in range(181):
   u=j/180;theta=4*math.pi*u+phase;t=.94+3.65*u;z=A*math.cos(theta);h=.187+.065*(math.sin(2*theta) if general else math.sin(theta));fade=min(1,min(u,1-u)*3.65/.20);fade=fade*fade*(3-2*fade);h=.040+(h-.040)*fade
   tangent=Vector((3.65,-A*4*math.pi*math.sin(theta),0)).normalized();lat=Vector((-tangent.y,tangent.x,0));paths.append((Vector((t,z,h)),lat))
  for wire in range(wires):cord(M,[tuple(p+lat*((wire-(wires-1)/2)*pitch)) for p,lat in paths],.032,mat)
 # A real U-shaped terminal surrounding the button hole. Ends run under the first knot.
 M.part=3
 for k in range(7):
  r=.258+k*.047;pts=[]
  for j in range(15):u=j/14;pts.append((1.36-(1.36-.64)*u,r*(.68+.32*u),.04+.115*u))
  for j in range(1,49):a=math.pi*j/48;pts.append((.64-r*math.sin(a),r*math.cos(a),.155))
  for j in range(1,15):u=j/14;pts.append((.64+(1.36-.64)*u,-r*(1-.32*u),.155-.115*u))
  cord(M,pts,.026,mat,flatten=.77)

def button(M,general):
 M.part=6;M.gid=0;mat=goldbadge if general else silverbadge;A=(.64,0)
 M.circle(.64,0,.070,.025,.195,mat,A,n=16)
 rings=[(.232,.183),(.252,.197),(.243,.222),(.208,.246),(.015,.257)];a=len(M.v);n=32
 for r,h in rings:M.verts([(.64+r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),h) for i in range(n)],A)
 M.face([a+i for i in reversed(range(n))],mat)
 for j in range(len(rings)-1):
  for i in range(n):k=(i+1)%n;M.face((a+j*n+i,a+j*n+k,a+(j+1)*n+k,a+(j+1)*n+i),mat,True)
 M.face([a+(len(rings)-1)*n+i for i in range(n)],mat,True)

def support_tree(M):return BVHTree.FromPolygons([Vector(p) for p in M.v],[f for f,tag in zip(M.f,M.tags) if tag in [2,3]])
def seat(tree,t,z,outline):
 # Conservative footprint raster, not one height chosen for every badge.
 xmin=min(p[0] for p in outline);xmax=max(p[0] for p in outline);ymin=min(p[1] for p in outline);ymax=max(p[1] for p in outline);values=[]
 def inside(x,y):
  hit=False
  for i,(a,b) in enumerate(outline):c,d=outline[(i+1)%len(outline)];hit ^= ((b>y)!=(d>y)) and x<(c-a)*(y-b)/(d-b+1e-20)+a
  return hit
 for i in range(31):
  for j in range(31):
   a=xmin+(xmax-xmin)*i/30;b=ymin+(ymax-ymin)*j/30
   if not inside(a,b):continue
   p,*_=tree.ray_cast(Vector((z+b,-t-a,2)),Vector((0,0,-1)),3)
   if p is not None:values.append(p.z)
 return max(values,default=.19)+.018

def star(M,tree,t,z,r,diamond=False):
 outline=([(r,0),(0,r*.86),(-r,0),(0,-r*.86)] if diamond else [((r if i%2==0 else r*.45)*math.cos(math.pi*i/5),(r if i%2==0 else r*.45)*math.sin(math.pi*i/5)) for i in range(10)])
 h=seat(tree,t,z,outline);A=(t,z);M.gid+=1;M.part=4;n=len(outline);a=M.verts([(t+x,z+y,hh) for hh in [h,h+.033] for x,y in outline]+[(t,z,h+.066)],A)
 M.face([a+i for i in reversed(range(n))],goldbadge if diamond else silverbadge)
 for i in range(n):j=(i+1)%n;M.face((a+i,a+j,a+n+j,a+n+i),goldbadge if diamond else silverbadge);M.face((a+n+i,a+n+j,a+2*n),goldbadge if diamond else silverbadge)
 M.part=5
 for d in [-.065,.065]:M.circle(t+d,z,.024,.032,h+.014,goldbadge if diamond else silverbadge,A,n=8)
 return {'group':M.gid,'center':[t,z],'radius':r,'seat':h,'top':h+.066}

def emblem(M,tree):
 t,z=2.80,0;scale=.78;outline=[(-1.14*scale,-.65*scale),(1.06*scale,-.65*scale),(1.06*scale,.65*scale),(-1.14*scale,.65*scale)];h=seat(tree,t,z,outline);M.gid=1;M.part=4;start=len(M.v);M.emblem()
 for i in range(start,len(M.v)):
  x,y,zz=M.v[i];a=-y;is_stem=zz<.30
  M.v[i]=(x*scale,-(t+(a-2.65)*scale),.031 if is_stem else h+(zz-.30)*.52);M.anchor[i]=(t,z)
 # Remove the helper's old mounting stems (their top vertices belong to the surface); regenerate explicit two supports below the badge.
 # The old lower points remain embedded in the backing; count them as mount region for honest QA.
 for k in range(len(M.f)):
  if any(i>=start and M.v[i][2]<.04 for i in M.f[k]):M.tags[k]=5
 M.part=5
 for dt in [-.28,.28]:M.circle(t+dt,z,.028,.030,h+.024,goldbadge,(t,z),n=10)
 # All emblem surface polygons use the satin gold, not the old bright preview material.
 for k,f in enumerate(M.f):
  if any(i>=start for i in f):M.mi[k]=MI[goldbadge.name]
 return {'group':1,'center':[t,z],'scale':scale,'seat':h,'top':h+.13*.52,'provisional_original_artwork':True}

originals=[o for o in bpy.data.objects if o.name.startswith('V09_LIB_')];cache={};report=[]
for old in originals:
 rank=old['rank_id'];fam=old['family']
 if rank<9:old.name=old.name.replace('V09_LIB_','V10_LIB_');continue
 if rank not in cache:
  M=Mesh();M.tags=[];M.fid=[];M.vid=[];M.part=1;M.gid=0;M.widthfactor=1.0 if rank>=13 else .90;backing(M);braid(M,rank>=13);button(M,rank>=13);tree=support_tree(M);M.gid=0;positions=[]
  layout={9:[(2.05,-.30,.22),(2.05,.30,.22),(3.48,-.30,.22),(3.48,.30,.22)],10:[(2.85,0,.31)],11:[(3.08,0,.31),(4.03,0,.31)],12:[(2.62,0,.31),(3.92,-.30,.29),(3.92,.30,.29)],13:[(2.85,0,.40)],14:[(2.10,0,.40),(3.62,0,.40)],15:[(1.80,0,.40),(2.93,0,.40),(4.06,0,.40)]}
  if rank==16:positions=[emblem(M,tree)]
  else:
   for t,z,r in layout[rank]:positions.append(star(M,tree,t,z,r,rank>=13))
  o=make_object(M,'V10_LIB_'+fam+f'_{rank:02d}');cache[rank]=o;report.append({'rank':rank,'underlay_thickness_units':.065,'braid_bundles':3 if rank>=13 else 2,'button_center_t':.64,'button_diameter_units':.504,'devices':positions})
 else:o=cache[rank].copy();o.data=cache[rank].data;s.collection.objects.link(o);o.name='V10_LIB_'+fam+f'_{rank:02d}'
 for key in old.keys():o[key]=old[key]
 for i,m in enumerate(o.data.materials):
  if m==cloth['ARMY']:o.material_slots[i].link='OBJECT';o.material_slots[i].material=cloth[fam]
  if m==pipe['ARMY']:o.material_slots[i].link='OBJECT';o.material_slots[i].material=pipe[fam]
 o.location=old.location;o['v10_design']='Historical construction-inspired adaptation, not exact Wehrmacht reproduction';o.hide_render=fam!='ARMY';o.hide_set(fam!='ARMY');bpy.data.objects.remove(old,do_unlink=True)
for t in bpy.data.texts:
 if 'V09_LIB_' in t.as_string():t.from_string(t.as_string().replace('V09_LIB_','V10_LIB_'));t.name='V10_CATALOG_SWITCH.py'
s['v10_notice']='Author rank canon preserved. Thin cloth underlay, button loop, satin devices seated from sampled braid surface. Officer braid stylized 2-bundle, generals3-bundle; historical loop count not claimed.'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/'Rank_library_v10.blend'),compress=True)
(O/'layout_and_seating.json').write_text(json.dumps(report,indent=2));print('V10_LIBRARY_READY',len(cache),flush=True)
