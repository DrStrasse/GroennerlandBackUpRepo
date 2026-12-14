import bpy,math,json,bmesh
from mathutils import Vector
from pathlib import Path
O=Path('/home/user/design/v08');O.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
 if c.name!='Collection':bpy.data.collections.remove(c)
s=bpy.context.scene
L=4.85;MM=1/25.4
COLORS={'ARMY':('Пехота',(.65,.45,.045),(.027,.045,.034)),'FG':('Полевая жандармерия',(.48,.017,.023),(.027,.045,.034)),'ORPO':('Полиция Порядка',(.09,.34,.58),(.025,.048,.045)),'SEC':('Комитет / Гестапо',(.015,.045,.18),(.010,.016,.024))}
def mat(name,c,metal=0,rough=.7):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
silver=mat('V08_SILVER',(.43,.48,.46),.78,.36);gold=mat('V08_GOLD_BRAID',(.48,.285,.052),.72,.42);goldsign=mat('V08_GOLD_DEVICE',(.78,.56,.14),.82,.30);silverfield=mat('V08_SILVER_WOVEN_FIELD',(.22,.27,.25),.32,.7);goldfield=mat('V08_GOLD_WOVEN_FIELD',(.23,.14,.035),.35,.72);black=mat('V08_BLACK_FASTENER',(.012,.018,.016),.1,.52)
materials=[silver,gold,goldsign,silverfield,goldfield,black]
for key,(label,color,field) in COLORS.items():materials += [mat('V08_'+key+'_STRIPE',color),mat('V08_'+key+'_FIELD',field)]
MI={m.name:i for i,m in enumerate(materials)}
class Mesh:
 def __init__(self):self.v=[];self.f=[];self.mi=[];self.sm=[];self.anchor=[]
 def verts(self,vs,anchor=None):
  a=len(self.v);self.v.extend((p[1],-p[0],p[2]) for p in vs);self.anchor.extend([anchor]*len(vs));return a
 def face(self,f,material,smooth=False):self.f.append(tuple(f));self.mi.append(MI[material.name]);self.sm.append(smooth)
 def slab(self,outline,h0,h1,material,anchor=None):
  n=len(outline);a=self.verts([(t,z,h) for h in [h0,h1] for t,z in outline],anchor)
  self.face([a+i for i in reversed(range(n))],material);self.face([a+n+i for i in range(n)],material)
  for i in range(n):j=(i+1)%n;self.face((a+i,a+j,a+n+j,a+n+i),material)
 def ring(self,outer,inner,h0,h1,material,anchor=None):
  n=len(outer);assert n==len(inner);a=self.verts([(t,z,h) for h in [h0,h1] for loop in [outer,inner] for t,z in loop],anchor)
  for i in range(n):
   j=(i+1)%n
   for f in [(a+i,a+j,a+n+j,a+n+i),(a+2*n+i,a+3*n+i,a+3*n+j,a+2*n+j),(a+i,a+2*n+i,a+2*n+j,a+j),(a+n+j,a+3*n+j,a+3*n+i,a+n+i)]:self.face(f,material)
 def circle(self,t,z,r,h0,h1,material,anchor=None,n=16):self.slab([(t+r*math.cos(2*math.pi*i/n),z+r*math.sin(2*math.pi*i/n)) for i in range(n)],h0,h1,material,anchor)
 def tube(self,pts,r,material,n=6,closed=False):
  path=[Vector(p) for p in pts];a=len(self.v)
  for i,p in enumerate(path):
   tangent=(path[(i+1)%len(path)]-path[(i-1)%len(path)] if closed else path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized();up=Vector((0,0,1));u=tangent.cross(up).normalized();v=tangent.cross(u).normalized();self.verts([tuple(p+r*(u*math.cos(2*math.pi*j/n)+v*math.sin(2*math.pi*j/n))) for j in range(n)])
  steps=len(path) if closed else len(path)-1
  for i in range(steps):
   nxt=(i+1)%len(path)
   for j in range(n):k=(j+1)%n;self.face((a+i*n+j,a+nxt*n+j,a+nxt*n+k,a+i*n+k),material,True)
  if not closed:self.face([a+j for j in reversed(range(n))],material);self.face([a+(len(path)-1)*n+j for j in range(n)],material)
 def device(self,t,z,r,material,kind='star',braid=False):
  anchor=(t,z);bottom=.30 if braid else .165;top=bottom+.075
  self.circle(t,z,.07,.119,bottom+.02,material,anchor,n=10)
  if kind=='diamond':outline=[(t+r,z),(t,z+r*.85),(t-r,z),(t,z-r*.85)]
  else:outline=[(t+(r if i%2==0 else r*.45)*math.cos(math.pi*i/5),z+(r if i%2==0 else r*.45)*math.sin(math.pi*i/5)) for i in range(10)]
  n=len(outline);a=self.verts([(x,y,bottom) for x,y in outline]+[(x,y,top) for x,y in outline]+[(t,z,top+.045)],anchor)
  self.face([a+i for i in reversed(range(n))],material)
  for i in range(n):j=(i+1)%n;self.face((a+i,a+j,a+n+j,a+n+i),material);self.face((a+n+i,a+n+j,a+2*n),material)
 def emblem(self,t=2.65,z=0):
  A=(t,z);h=.30;outer=[];inner=[];N=48
  # Twelve-tooth gear and an open planetary ring; no red background or unrelated insignia.
  for i in range(N):
   a=2*math.pi*i/N;r=.64 if i%4 in [1,2] else .55;outer.append((t+r*math.cos(a),z+r*math.sin(a)));inner.append((t+.40*math.cos(a),z+.40*math.sin(a)))
  self.ring(outer,inner,h,h+.045,goldsign,A)
  self.ring([(t+.385*math.cos(2*math.pi*i/40),z+.385*math.sin(2*math.pi*i/40)) for i in range(40)],[(t+.34*math.cos(2*math.pi*i/40),z+.34*math.sin(2*math.pi*i/40)) for i in range(40)],h+.012,h+.07,goldsign,A)
  lands=[ [(-.88,-.4),(-.7,-.67),(-.45,-.72),(-.18,-.51),(-.29,-.31),(-.42,-.3),(-.37,-.1),(-.15,.02),(-.22,.12),(-.49,.02),(-.55,-.14),(-.76,-.18)], [(-.3,.10),(-.17,.20),(-.23,.4),(-.31,.48),(-.32,.66),(-.45,.83),(-.5,.56),(-.6,.33),(-.48,.14)], [(.12,-.6),(.27,-.76),(.55,-.65),(.74,-.51),(.91,-.27),(.72,-.2),(.49,-.27),(.32,-.14),(.14,-.28),(.06,-.43)],[(.12,-.14),(.45,-.09),(.58,.1),(.42,.45),(.25,.66),(.12,.42),(.0,.13),(.07,-.1)]]
  for land in lands:self.slab([(t+y*.335,z+x*.335) for x,y in land],h+.01,h+.08,goldsign,A)
  # Sword: round pommel towards the collar, crossguard, tapering blade towards the shoulder.
  self.slab([(t-.95,z-.06),(t-.95,z+.06),(t-.46,z+.09),(t+1.00,z),(t-.46,z-.09)],h+.03,h+.11,goldsign,A)
  self.slab([(t-.55,z-.40),(t-.55,z+.40),(t-.43,z+.40),(t-.38,z),(t-.43,z-.40)],h+.04,h+.13,goldsign,A)
  self.circle(t-1.02,z,.11,h+.03,h+.13,goldsign,A,n=18)
  # Hidden mounting stems from the shoulder field hold the assembled openwork badge.
  for dt in [-.30,.25]:self.circle(t+dt,z,.065,.12,h+.04,goldsign,A,n=8)
 def object(self,name):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update();o=bpy.data.objects.new(name,me);s.collection.objects.link(o)
  for m in materials:me.materials.append(m)
  for p,mi,sm in zip(me.polygons,self.mi,self.sm):p.material_index=mi;p.use_smooth=sm
  # Device anchors permit rigid, unwarped stars/emblems when fitting onto the curved real shoulder.
  at=me.attributes.new('V08_anchor_t','FLOAT','POINT');az=me.attributes.new('V08_anchor_s','FLOAT','POINT');ar=me.attributes.new('V08_rigid_device','BOOLEAN','POINT')
  for i,a in enumerate(self.anchor):
   if a is not None:at.data[i].value=a[0];az.data[i].value=a[1];ar.data[i].value=True
  uv=me.uv_layers.new(name='V08_Parametric')
  for p in me.polygons:
   for li in p.loop_indices:v=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=((v.x+.9)/1.8,-v.y/L)
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.dissolve_degenerate(bm,dist=1e-7,edges=list(bm.edges));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update();return o
outline=[(0,-.48),(.24,-.70),(L-.15,-.82),(L,-.65),(L,.65),(L-.15,.82),(.24,.70),(0,.48)]
records=[]
for row,(family,(label,color,field)) in enumerate(COLORS.items()):
 for rank in range(17):
  M=Mesh();braid=rank>=9;general=rank>=13;fieldmat=bpy.data.materials['V08_'+family+'_FIELD'];stripe=bpy.data.materials['V08_'+family+'_STRIPE']
  # Densely sampled field: preserves support on the actual curved garment, not a floating flat slab.
  fieldmaterial=goldfield if general else silverfield if braid else fieldmat
  nt,ns=40,8;half=lambda t: .48+(.70-.48)*t/.24 if t<.24 else .70+(.82-.70)*(t-.24)/(L-.39) if t<L-.15 else .82+(.65-.82)*(t-(L-.15))/.15
  a=M.verts([(L*i/nt,half(L*i/nt)*(2*j/ns-1),h) for h in [0,.12] for i in range(nt+1) for j in range(ns+1)])
  nn=(nt+1)*(ns+1)
  for i in range(nt):
   for j in range(ns):
    k=a+i*(ns+1)+j;M.face((k,k+ns+1,k+ns+2,k+1),fieldmaterial);M.face((k+nn+1,k+nn+ns+2,k+nn+ns+1,k+nn),fieldmaterial)
  border=list(range(ns+1))+[i*(ns+1)+ns for i in range(1,nt+1)]+[nt*(ns+1)+j for j in range(ns-1,-1,-1)]+[i*(ns+1) for i in range(nt-1,0,-1)]
  for k,q in zip(border,border[1:]+border[:1]):M.face((a+k,a+q,a+nn+q,a+nn+k),fieldmaterial)
  # No rank devices on 0: only the common unobtrusive structural fastener.
  M.circle(.39,0,.12,.12,.17,goldsign if general else silver if braid else black,(.39,0),n=14)
  if rank in [1,2,3]:
   w=.14 if rank==1 else .14+5.5*MM;centers={1:[3.45],2:[2.75,3.55],3:[2.20,3.02,3.84]}[rank]
   for t in centers:M.slab([(t-w/2,-.70),(t+w/2,-.70),(t+w/2,.70),(t-w/2,.70)],.121,.153,stripe)
  if rank in [4,5,6]:
   M.slab([(.95,-.19),(4.40,-.19),(4.40,.19),(.95,.19)],.121,.15,stripe)
   centers={4:[3.35],5:[2.65,3.65],6:[1.95,3.0,4.05]}[rank]
   for t in centers:M.device(t,0,.22,silver)
  if rank==7:
   for z in [-.35,.35]:M.device(3.65,z,.22,silver)
  if rank==8:
   for t,z in [(3.8,-.35),(3.8,.35),(3.05,0)]:M.device(t,z,.22,silver)
  if braid:
   metal=gold if general else silver
   # Real paired interlacing strands: at crossings one passes above the other.
   for phase in [0,math.pi]:
    pts=[]
    for j in range(145):
     u=j/144;a=u*math.pi*7+phase;pts.append((.72+u*3.76,.51*math.sin(a),.205+.035*math.cos(a)))
    M.tube(pts,.045,metal,n=6)
   # Closed edge cord keeps the shoulder piece readable as a framed woven board.
   pts=[]
   for i,p in enumerate(outline):
    q=outline[(i+1)%len(outline)]
    for j in range(10):u=j/10;pts.append((p[0]*(1-u)+q[0]*u,p[1]*(1-u)+q[1]*u,.17))
   M.tube(pts,.036,metal,n=6,closed=True)
  if rank==9:
   for t in [2.45,3.65]:
    for z in [-.35,.35]:M.device(t,z,.22,silver,braid=True)
  if rank==10:M.device(2.75,0,.31,silver,braid=True)
  if rank==11:
   for z in [-.36,.36]:M.device(3.65,z,.31,silver,braid=True)
  if rank==12:
   for t,z in [(3.75,-.36),(3.75,.36),(2.70,0)]:M.device(t,z,.31,silver,braid=True)
  if rank in [13,14,15]:
   for t in {13:[2.9],14:[2.15,3.55],15:[1.65,2.85,4.05]}[rank]:M.device(t,0,.40,goldsign,'diamond',True)
  if rank==16:M.emblem()
  o=M.object(f'V08_LIB_{family}_{rank:02d}');o['family']=family;o['rank_id']=rank;o['braid']=braid;o['general']=general;o['source_scale_mm_per_unit']=25.4;o['prototype']='Shoulder insignia only; agency uniform not created by switching this part.'
  # Catalog arrangement: nine columns, two rows, common coordinates in each family render.
  col=rank%9;line=rank//9;o.location=(col*2.25,-line*6.2,0);o.hide_render=True;o.hide_set(True)
  records.append({'family':family,'rank':rank,'object':o.name,'vertices':len(o.data.vertices),'triangles':sum(len(p.vertices)-2 for p in o.data.polygons),'braided':braid,'general_gold':general,'stripe_width_mm':(.14*25.4 if rank==1 else .14*25.4+5.5 if rank in [2,3] else .38*25.4 if rank in [4,5,6] else 0)})
# Compact self-contained studio for true Blender catalog renders.
world=bpy.data.worlds.new('V08_Studio_World');s.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.12,.15,.14,1);world.node_tree.nodes['Background'].inputs[1].default_value=.45
for name,loc,power,size in [('Key',(-5,5,16),1400,9),('Fill',(17,-7,12),1000,10)]:
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((9,-4,0))-o.location).to_track_quat('-Z','Y').to_euler()
camdata=bpy.data.cameras.new('Catalog_camera');cam=bpy.data.objects.new('Catalog_camera',camdata);s.collection.objects.link(cam);s.camera=cam;camdata.type='ORTHO';cam.location=(9,-5.25,40);cam.rotation_euler=(0,0,0);cam.rotation_euler=(Vector((9,-5.25,0))-cam.location).to_track_quat('-Z','Y').to_euler();camdata.ortho_scale=20.9
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=3600;s.render.resolution_y=2200;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
s['v08_rules']='Braid from 9, department stripe colors from 1, general diamonds 13-15. Rank16 gold sword/globe/gear relief; simplified continent geometry.'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/'Rank_library_v08.blend'),compress=True)
(O/'rank_geometry_index.json').write_text(json.dumps(records,ensure_ascii=False,indent=2));print('V08_RANK_LIBRARY_READY',len(records),flush=True)
