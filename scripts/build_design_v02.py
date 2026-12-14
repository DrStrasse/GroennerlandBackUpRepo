import bpy,math,json
from mathutils import Vector
from pathlib import Path
O=Path('/home/user/design/v02');O.mkdir(parents=True,exist_ok=True);s=bpy.context.scene
# V01 remains untouched. Delete only superseded concept hardware in this copy.
for o in list(bpy.data.objects):
 if any(t in o.name for t in ['human_knee_shell','human_front_plate','human_plate_carrier','human_carrier_strap','human_low_profile_pouch','human_data_terminal','human_terminal_screen','human_unit_id','human_plate_id']):bpy.data.objects.remove(o,do_unlink=True)
col=bpy.data.collections.new('V02_CARRIER_AND_KNEE_SYSTEM');s.collection.children.link(col)
manifest=[]
def mat(n,c,metal=0,rough=.65,texture=False):
 m=bpy.data.materials.new('V02_'+n);m.use_nodes=True;m.diffuse_color=(*c,1);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if texture:
  no=m.node_tree.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=110;no.inputs['Detail'].default_value=2;b=m.node_tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.17;b.inputs['Distance'].default_value=.025;m.node_tree.links.new(no.outputs['Fac'],b.inputs['Height']);m.node_tree.links.new(b.outputs['Normal'],p.inputs['Normal'])
 return m
cloth=mat('woven_carrier',(.09,.125,.102),0,.88,True);web=mat('webbing',(.045,.063,.052),0,.86,True);foam=mat('foam_backing',(.024,.034,.031),0,.92,True);ceramic=mat('moulded_composite',(.17,.215,.178),.14,.53);rubber=mat('edge_elastomer',(.037,.048,.04),0,.8);metal=mat('buckle_metal',(.19,.23,.205),.78,.34);thread=mat('stitch',(.27,.32,.26),0,.95);ink=mat('stencil',(.61,.68,.58));screen=mat('screen',(.09,.28,.32),.3,.25)
def obj(n,mesh,ma):
 o=bpy.data.objects.new('V02_'+n,mesh);col.objects.link(o);o.data.materials.append(ma);o['stage']='static design prototype; not skinned';manifest.append(o.name);return o
def bevel(o,w=.08):
 b=o.modifiers.new('Rounded manufactured edges','BEVEL');b.width=w;b.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def box(n,loc,dim,ma,w=.08):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.name='V02_'+n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(ma);manifest.append(o.name);o['stage']='static design prototype; not skinned';return bevel(o,w)
def line(n,pts,ma,r=.035):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=r;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts):p.co=(*co,1)
 return obj(n,cu,ma)
def ribbon(n,pts,width,ma,axis='X',thick=.09):
 v=[];delta=Vector((width/2,0,0) if axis=='X' else (0,0,width/2))
 for p in pts:v.extend([Vector(p)-delta,Vector(p)+delta])
 f=[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(pts)-1)];me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=obj(n,me,ma);so=o.modifiers.new('Webbing thickness','SOLIDIFY');so.thickness=thick;bevel(o,.035);return o

def shell(n,outline,center,ma,thick=.18,bulge=.6,curve=.6):
 # Nested front rings create a compound-curved cup, not a beveled cube.
 cx,cy,cz=center;rx=max(abs(x) for x,z in outline);rz=max(abs(z) for x,z in outline);verts=[];scales=[1,.91,.55]
 for scale in scales:
  for x,z in outline:
   xx=x*scale;zz=z*scale;yy=cy+curve*(xx/rx)**2+curve*.48*(zz/rz)**2-bulge*(1-scale*scale)
   verts.append((cx+xx,yy,cz+zz))
 N=len(outline);verts.append((cx,cy-bulge,cz));f=[]
 for j in range(2):
  for i in range(N):a=j*N+i;b=j*N+(i+1)%N;f.append((a,b,b+N,a+N))
 for i in range(N):f.append((2*N+i,2*N+(i+1)%N,3*N))
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],f);me.update();o=obj(n,me,ma);so=o.modifiers.new('Shell wall thickness','SOLIDIFY');so.thickness=thick;so.offset=0;bevel(o,.07)
 for p in me.polygons:p.use_smooth=True
 return o

def buckle(n,x,y,z,w=1.2,h=.8):
 # Open frame with a visible crossbar, not a solid square.
 box(n+'_left',(x-w/2,y,z),(.16,.3,h),metal,.04);box(n+'_right',(x+w/2,y,z),(.16,.3,h),metal,.04)
 for dz in [-h/2,h/2]:box(n+'_cross',(x,y,z+dz),(w,.3,.16),metal,.04)
 box(n+'_pin',(x,y-.08,z),(.12,.22,h*.75),rubber,.03)
def text(n,body,loc,size,ma=ink):
 cu=bpy.data.curves.new(n,'FONT');cu.body=body;cu.size=size;cu.extrude=.002;cu.space_character=1.1;o=obj(n,cu,ma);o.location=loc;o.rotation_euler=(math.pi/2,0,0);return o

def ellipse_strap(n,x,y,z,rx,ry,width,ma):
 pts=[(x+rx*math.cos(t),y+ry*math.sin(t),z) for t in [2*math.pi*i/64 for i in range(65)]];return ribbon(n,pts,width,ma,'Z',.1)

# ANATOMICAL KNEE ASSEMBLIES: padded substrate + curved cup + rails + two independent straps.
knee_outline=[(-1.15,3.0),(1.15,3.0),(2.05,1.75),(2.2,.15),(1.65,-2.1),(.85,-2.9),(-.85,-2.9),(-1.65,-2.1),(-2.2,.15),(-2.05,1.75)]
for side in [-1,1]:
 x=side*4.45;z=21.15;n='knee_'+('L' if side>0 else 'R')
 # Leg centre is behind anterior trouser surface, so straps wrap around the leg.
 for zz,rx,ry in [(23.35,3.28,4.95),(18.8,3.43,4.45)]:
  ellipse_strap(n+'_elastic_band',x,1.05,zz,rx,ry,.78,web)
  # paired rows of stitching along the front half of the strap
  for dz in [-.24,.24]:
   pts=[(x+rx*math.cos(t),1.05+(ry+.06)*math.sin(t),zz+dz) for t in [math.pi+math.pi*i/28 for i in range(29)]];line(n+'_band_stitch',pts,thread,.015)
 shell(n+'_soft_backing',[(a*1.14,b*1.1) for a,b in knee_outline],(x,-3.35,z),foam,.32,.25,.55)
 shell(n+'_edge_gasket',[(a*1.045,b*1.035) for a,b in knee_outline],(x,-3.71,z),rubber,.2,.64,.56)
 shell(n+'_anatomical_cup',knee_outline,(x,-3.91,z),ceramic,.23,.75,.56)
 # Low ridges follow the cup, spaced so the kneecap remains a continuous convex surface.
 for dx in [-1.05,1.05]:
  pts=[]
  for dz in [-1.3,-.7,0,.7,1.3]:
   yy=-3.91+.56*(dx/2.2)**2+.56*.48*(dz/3)**2-.75*(1-(abs(dz)/4)**2)-.10
   pts.append((x+dx,yy,z+dz))
  line(n+'_moulded_rib',pts,rubber,.075)
 for dz in [-1.75,1.75]:
  for dx in [-1.72,1.72]:
   # Strap anchor bridge joins lateral cup to wrapping webbing.
   box(n+'_anchor_lug',(x+dx,-3.53,z+dz),(.48,.42,.86),rubber,.1)
   box(n+'_anchor_pin',(x+dx,-3.78,z+dz),(.17,.14,.24),metal,.05)
 # Outer adjusters, with the strap tail folded back onto the band.
 for zz in [23.35,18.8]:
  xx=x+side*2.8;buckle(n+'_adjuster',xx,-1.65,zz,.85,.85)
  box(n+'_strap_tail',(xx,-1.43,zz-.8),(.7,.16,1.3),web,.03)
 text(n+'_part_mark','K-02',(x-.65,-4.72,z-.35),.27)

# FRONT CARRIER: textile envelope, edge binding and compound-curved replaceable insert.
outline=[(-4.2,6.9),(4.2,6.9),(6.0,4.5),(6,-5.7),(4.8,-7),(-4.8,-7),(-6,-5.7),(-6,4.5)]
shell('front_textile_envelope',[(x*1.06,z*1.06) for x,z in outline],(0,-5.58,53.5),cloth,.35,.27,.9)
shell('front_bound_edge',outline,(0,-5.95,53.5),rubber,.15,.3,.9)
plate_outline=[(-3.7,5.7),(3.7,5.7),(5.15,3.8),(5.15,-4.4),(4.15,-5.5),(-4.15,-5.5),(-5.15,-4.4),(-5.15,3.8)]
shell('front_multicurve_insert',plate_outline,(0,-6.3,54.0),ceramic,.32,.56,.82)
# Textile retention tabs cross the plate corners; no decorative exposed bolt pattern on the strike face.
for side in [-1,1]:
 ribbon('upper_retention_tab_'+str(side),[(side*4.7,-5.25,59.2),(side*4.15,-6.2,58.7),(side*3.8,-6.5,58.1)],.75,web)
 ribbon('lower_retention_tab_'+str(side),[(side*5.3,-5.3,49),(side*4.5,-6.0,49.7),(side*4.0,-6.35,50.0)],.7,web)
 # Shoulder strap paths wrap over the shoulder to the back bag.
 pts=[(side*4.9,-5.1,58.5),(side*5.3,-4.9,60.7),(side*5.5,-2.5,63.0),(side*5.5,.2,63.7),(side*5.4,3.3,63.0),(side*4.9,6.1,60.0),(side*4.7,6.7,57.4)]
 ribbon('padded_shoulder_'+str(side),pts,1.7,foam,thick=.25)
 ribbon('load_strap_'+str(side),[(x,y-.08,z+.18) for x,y,z in pts],1.0,web,thick=.12)
 buckle('shoulder_adjuster_'+str(side),side*5.15,-5.27,60.3,1.15,1.05)
 # Quick release with fabric pull, front lower shoulder.
 box('quick_release_body_'+str(side),(side*4.8,-5.55,58.7),(1.05,.5,1.0),rubber,.12)
 line('release_pull_'+str(side),[(side*4.8,-5.85,58.4),(side*4.9,-6.0,57.7),(side*4.4,-6.0,57.5)],web,.10)
 # Actual wraparound side sections, front-back connection below arm openings.
 for zz in [49.2,51.0]:
  pts=[(side*5.6,-4.5,zz),(side*6.9,-2.8,zz),(side*7.4,.1,zz),(side*6.9,3.7,zz),(side*5.5,6.4,zz)]
  ribbon('side_cummerbund_'+str(side),pts,1.25,web,'Z',.15)
 buckle('side_adjuster_'+str(side),side*6.9,-2.5,50.15,.85,1.6)
# Rear plate bag as a shaped low-profile unit; rear-facing shell mirrors the front design.
back=shell('rear_plate_bag',[(x*.92,z*.9) for x,z in outline],(0,-6.85,53.5),cloth,.45,.15,.6)
# Mirror Y, so its curved face points backwards.
for v in back.data.vertices:v.co.y=-v.co.y
# Drain tab and retrieval handle integrated into the rear assembly.
ribbon('rear_retrieval_handle',[(-2.2,7.0,59.6),(-2.2,7.8,61.1),(2.2,7.8,61.1),(2.2,7.0,59.6)],.65,web,thick=.2)
# Three rows of narrow MOLLE-style loops on the lower carrier, with visible stitch divisions.
for zz in [49.3,50.4,51.5]:
 for i in range(6):
  x=-4.4+i*1.76;yy=-6.75+.65*(x/5.2)**2
  ribbon('modular_web_loop',[(x-.74,yy+.1,zz),(x-.6,yy-.15,zz),(x+.6,yy-.15,zz),(x+.74,yy+.1,zz)],.42,web,'Z',.08)
  for dx in [-.67,.67]:line('web_bartack',[(x+dx,yy-.18,zz-.15),(x+dx,yy-.18,zz+.15)],thread,.023)
# Side-mounted compact pouches with flap, attachment backing, stitching and buckle.
for side in [-1,1]:
 x=side*4.1;yy=-6.6
 box('pouch_backing_'+str(side),(x,yy,47.4),(2.6,.3,3.7),web,.13)
 box('utility_pouch_'+str(side),(x,yy-.85,47.4),(2.35,1.6,3.2),cloth,.28)
 box('pouch_flap_'+str(side),(x,yy-1.73,48.25),(2.38,.2,1.28),cloth,.16)
 ribbon('pouch_closure_'+str(side),[(x,yy-1.9,48.7),(x,yy-1.94,47.0)],.43,web,thick=.08)
 buckle('pouch_clasp_'+str(side),x,yy-2.02,47.2,.6,.57)
 for dx in [-.96,.96]:line('pouch_seam',[(x+dx,yy-1.73,46.2),(x+dx,yy-1.73,47.7)],thread,.018)
# Terminal is attached to a rigid dock, with bumper, inset screen and controls.
box('terminal_mount',(-2.5,-6.79,55.7),(2.5,.35,3.5),web,.1)
box('terminal_bumper',(-2.5,-7.13,55.7),(2.1,.65,3.05),rubber,.24)
box('terminal_case',(-2.5,-7.49,55.85),(1.7,.22,2.5),metal,.14)
box('terminal_display',(-2.5,-7.63,56.16),(1.32,.05,1.5),screen,.06)
for x in [-2.92,-2.5,-2.08]:box('terminal_key',(x,-7.65,55.09),(.22,.09,.2),rubber,.04)
text('terminal_label','LINK',(-3,-7.7,57.0),.20)
# Routed cable ends on the shoulder, retained by three clips; no unsupported free cable.
pts=[(-3.45,-6.5,57.1),(-4,-6.2,58),(-4.6,-5.6,59.1),(-5.0,-5.2,60.7),(-5.2,-3.3,62.5)]
line('terminal_data_cable',pts,rubber,.085)
for p in [pts[1],pts[2],pts[3]]:box('cable_keeper',p,(.40,.32,.30),web,.06)
# Stencilled identification is recessed into a textile patch rather than floating text.
box('id_patch',(1.65,-6.81,57.7),(3.7,.16,1.05),web,.08)
text('unit_mark','RA / 04',(.1,-6.91,57.45),.43)
text('plate_mark','P-02 / FRONT',(-.6,-6.93,53.5),.25)
# Fine dashed perimeter stitching, following the carrier's actual curved edge.
for i in range(len(outline)):
 a=Vector(outline[i]);b=Vector(outline[(i+1)%len(outline)]);steps=max(2,int((b-a).length/.32))
 for j in range(steps):
  p=a.lerp(b,j/steps)*1.025;q=a.lerp(b,(j+.42)/steps)*1.025
  def xyz(v):return (v.x,-5.84+.9*(v.x/6.36)**2,53.5+v.y)
  line('carrier_stitch', [xyz(p),xyz(q)],thread,.017)
# Split boots from trouser material by existing polygon position, no geometry removal.
for o in bpy.data.objects:
 if o.type=='MESH' and 'wehrmachtbody' in o.name:
  o.data=o.data.copy();o.data.materials.append(rubber);idx=len(o.data.materials)-1
  for p in o.data.polygons:
   if max(o.data.vertices[v].co.z for v in p.vertices)<11.1:p.material_index=idx
s['design_stage']='V02 detailed static prototype: sculpted knee cups, straps and carrier hardware. New parts not rigged.'
s['design_changes']='Replaces V01 cubes and flat plate; source base uniform cut retained. Human field only.'
# Group node inventory is persisted separately for transparent handoff.
(O/'new_geometry.json').write_text(json.dumps({'objects':manifest,'stage':'static prototype, no skin weights','source':'design/v01/human_field.blend'},indent=2))
s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=str(O/'human_field_v02.blend'),compress=True)
cam=s.camera;cam.data.type='ORTHO'
shots=[('full',(88,-230,87),(0,0,36),85,(900,1200)),('knees',(43,-145,47),(0,0,21),27,(1200,1100)),('carrier',(48,-170,83),(0,0,54.5),28,(1200,1100)),('back',(-100,210,90),(0,0,48),54,(900,1100))]
for name,pos,target,scale,res in shots:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True);print('V02_RENDERED',name,flush=True)
print('V02_DONE',flush=True)
