"""Standalone Blender 4.5 exporter. Static rigid Source props, no third-party addon."""
import bpy,bmesh,math,json,re,sys,os
from pathlib import Path
from mathutils import Vector
ASSET_ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('RAIL_SOURCE_OUT',str(ASSET_ROOT)));OUT.mkdir(parents=True,exist_ok=True)
BLEND=os.environ.get('RAIL_SOURCE_BLEND',str(ASSET_ROOT/'native_scene/railway_compile_v07_3.blend'))
bpy.ops.wm.open_mainfile(filepath=BLEND)
SU=1/.0254;MATPATH='models/groennerland/railway_v07';HEADER='version 1\nnodes\n0 "root" -1\nend\nskeleton\ntime 0\n0 0 0 0 0 0 0\nend\n'
selected=[c for c in bpy.data.collections if c.name.startswith('gr_') or c.name=='FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW']
if os.environ.get('RAIL_EXPORT_ONLY'):
 selected=[c for c in selected if c.name in os.environ['RAIL_EXPORT_ONLY'].split(',')]
for c in selected:
 if c.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(c)
 c.hide_viewport=False;c.hide_render=False
 for o in c.objects:o.hide_viewport=False
bpy.context.view_layer.update()
DG=bpy.context.evaluated_depsgraph_get();material_defs={};manifest=[]
def safe(s):return re.sub('[^a-zA-Z0-9_]','_',s).lower()
def shader(m):
 name=safe(m.name)
 if name in material_defs:return name
 p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 row={'source_name':m.name,'color_linear':list(p.inputs['Base Color'].default_value),'emission_color_linear':list(p.inputs['Emission Color'].default_value),'emission_strength':p.inputs['Emission Strength'].default_value,'roughness':p.inputs['Roughness'].default_value,'metallic':p.inputs['Metallic'].default_value,'transparent':m.name=='glass','noise':any(n.type=='TEX_NOISE' for n in m.node_tree.nodes),'image':None}
 tex=next((n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image),None)
 if tex:
  im=tex.image;rel='texture_sources/'+name+'.png';dest=OUT/rel;dest.parent.mkdir(exist_ok=True)
  im.filepath_raw=str(dest);im.file_format='PNG';im.save();row['image']=rel
 material_defs[name]=row;return name

RAIL_QA={}
def reduce_guideway(me,o,level):
 # Render-only sweep resampling. The native high-resolution mesh remains the collision source.
 if not o.name.startswith(('load_bearing_monorail_beam','top_steel_running_cap','lateral_guide_wear_strip','protected_service_conduit')):return me,None
 width=8 if o.name.startswith('load_bearing_monorail_beam') else 4
 assert len(me.vertices)%width==0,o.name
 n=len(me.vertices)//width
 if n<2:return me,None
 pts=[[me.vertices[i*width+j].co.copy() for j in range(width)] for i in range(n)]
 def dist(p,a,b):
  d=b-a;t=max(0,min(1,(p-a).dot(d)/max(d.length_squared,1e-20)));return (p-(a+d*t)).length
 linear_error=max(dist(pts[i][j],pts[0][j],pts[-1][j]) for i in range(n) for j in range(width))
 linear=linear_error<.00001
 if linear:keep=[0,n-1]
 else:keep=sorted(set([0,1,n-2,n-1]+list(range(0,n,[4,8,16][level]))))
 err=0.0
 for a,b in zip(keep,keep[1:]):
  for i in range(a,b+1):
   for j in range(width):err=max(err,dist(pts[i][j],pts[a][j],pts[b][j]))
 limit=[.0015,.006,.025][level]
 assert err<=limit,(o.name,level,err,limit)
 verts=[tuple(p) for i in keep for p in pts[i]];faces=[tuple(reversed(range(width))),tuple(range((len(keep)-1)*width,len(keep)*width))]
 for i in range(len(keep)-1):
  faces.extend((i*width+j,i*width+(j+1)%width,(i+1)*width+(j+1)%width,(i+1)*width+j) for j in range(width))
 tmp=bpy.data.meshes.new('SOURCE_RENDER_REDUCTION_ONLY');tmp.from_pydata(verts,[],faces);tmp.update()
 assert not me.uv_layers and all(p.material_index==0 for p in me.polygons),o.name
 for mat in me.materials:tmp.materials.append(mat)
 RAIL_QA[o.name+':LOD'+str(level)]={'object':o.name,'lod':level,'old_stations':n,'new_stations':len(keep),'linear':linear,'max_profile_error_m':err,'error_limit_m':limit,'end_profile_vertices_unchanged':True,'near_end_tangent_stations_retained':not linear or linear_error<.00001,'collision_source_unchanged':True}
 return tmp,tmp

def triangles(o,lod=0,rail_lod=0):
 disabled=[]
 if lod:
  for mod in o.modifiers:
   if mod.type in ('BEVEL','WEIGHTED_NORMAL') and mod.show_viewport:mod.show_viewport=False;disabled.append(mod)
 if disabled:bpy.context.view_layer.update()
 e=o.evaluated_get(DG);me=e.to_mesh(preserve_all_data_layers=True,depsgraph=DG)
 if me is None:return []
 me,temporary=reduce_guideway(me,o,rail_lod)
 me.calc_loop_triangles();mw=o.matrix_world;nm=mw.to_3x3().inverted().transposed();co=[mw@v.co for v in me.vertices]
 materials=[shader(m) if m else 'black' for m in me.materials]
 isdisplay=bool(materials) and materials[0].startswith('packed_preview_')
 localmin=[min(v.co[i] for v in me.vertices) for i in range(3)] if isdisplay else None
 localspan=[max(v.co[i] for v in me.vertices)-localmin[i] for i in range(3)] if isdisplay else None
 result=[];uvlayer=me.uv_layers.active;normals=me.corner_normals
 for t in me.loop_triangles:
  mat=materials[t.material_index] if materials else 'black';n=t.normal;axis=max(range(3),key=lambda i:abs(n[i]));axes=[i for i in range(3) if i!=axis];vs=[]
  for vi,li in zip(t.vertices,t.loops):
   v=co[vi];normal=(nm@normals[li].vector).normalized()
   if isdisplay:
    v0=me.vertices[vi].co
    if 'console' in mat:uv=[(v0[i]-localmin[i])/max(localspan[i],1e-8) for i in (0,1)]
    else:uv=[1-(v0[1]-localmin[1])/max(localspan[1],1e-8),(v0[2]-localmin[2])/max(localspan[2],1e-8)]
   elif uvlayer:uv=list(uvlayer.data[li].uv)
   else:uv=[v[axes[0]]/2,v[axes[1]]/2] # metric box projection, 2m repeat
   vals=tuple(round(float(x),6) for x in (*[p*SU for p in v],*normal,*uv))
   vs.append(vals)
  a,b,c=[Vector(v[:3]) for v in vs]
  if (b-a).cross(c-a).length<1e-7:continue
  result.append((mat,vs))
 e.to_mesh_clear()
 if temporary is not None:bpy.data.meshes.remove(temporary)
 for mod in disabled:mod.show_viewport=True
 if disabled:bpy.context.view_layer.update()
 return result

def write_smd(p,tris):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='\n') as f:
  f.write(HEADER+'triangles\n')
  for mat,vs in tris:
   f.write(mat+'\n')
   for v in vs:f.write('0 '+' '.join(format(x,'.6f') for x in v)+' 1 0 1\n')
  f.write('end\n')
 return len(tris)

def hull(points):
 # Each island remains disconnected; smooth radial normals prevent VPhysics splitting it.
 points=[Vector(p) for p in points];centroid=sum(points,Vector())/len(points)
 # Inset each convex shell by 0.01% so touching source meshes are not welded into a concave island.
 points=[centroid+(p-centroid)*.9999 for p in points]
 bm=bmesh.new()
 for p in points:bm.verts.new(p)
 try:
  bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bmesh.ops.triangulate(bm,faces=list(bm.faces))
  center=sum((v.co for v in bm.verts),Vector())/len(bm.verts);out=[]
  for f in bm.faces:
   vs=[]
   for v in f.verts:
    normal=(v.co-center).normalized();vs.append(tuple(round(float(x),6) for x in (*[a*SU for a in v.co],*normal,0,0)))
   if len(vs)==3:out.append(('black',vs))
  return out
 finally:bm.free()

def box_hull(lo,hi):return hull([(x,y,z) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])])

def objpoints(o):
 if o.type=='MESH':return [o.matrix_world@v.co for v in o.data.vertices]
 return [o.matrix_world@Vector(p) for p in o.bound_box]

def collisions(c):
 tris=[];names=[];seen_hulls=set();objects=[o for o in c.all_objects if o.type=='MESH']
 loco=c.name.startswith(('gr_m1','FIT_ONLY_LOCO'));track=c.name.startswith('gr_track_') and any(o.name.startswith('load_bearing_monorail_beam') for o in objects);switch=c.name.startswith('gr_transfer_switch_')
 def add(points,name):
  points=list(points);key=tuple(sorted(set(tuple(round(float(v),5) for v in p) for p in points)))
  if key in seen_hulls:return
  seen_hulls.add(key)
  t=hull(points)
  if t:tris.extend(t);names.append(name)
 if track or switch:
  # Segmented convex upper web and lower flange follow the approved curve. No giant chord hull.
  for o in objects:
   if not o.name.startswith('load_bearing_monorail_beam'):continue
   verts=[o.matrix_world@v.co for v in o.data.vertices];stations=[verts[i:i+8] for i in range(0,len(verts),8)]
   for i in range(0,len(stations)-1,12):
    pair=[list(stations[i]),list(stations[min(i+12,len(stations)-1)])]
    # Slight overlap avoids exact coincident vertices merging neighbouring convex shells.
    a=sum(pair[0],Vector())/8;b=sum(pair[1],Vector())/8;tangent=(b-a).normalized()*.006
    pair=[[p-tangent for p in pair[0]],[p+tangent for p in pair[1]]]
    add([p[j] for p in pair for j in [0,1,2,7]],o.name+':web:'+str(i))
    add([p[j] for p in pair for j in [3,4,5,6]],o.name+':flange:'+str(i))
  if switch:
   for o in objects:
    if o.name.startswith(('switch_fixed_torsion_frame','switch_support_column','switch_support_foot')):add(objpoints(o),o.name)
 elif loco:
  keep={'load_frame_upper','continuous_faceted_power_hull','armoured_front_power_mask','cab_floor','cab_door_flanking_front','cab_door_flanking_rear','door_upper_lintel','cab_lower_armour','cab_flat_integrated_roof','cab_back_lower_armour','cab_end_upper_armour','cab_forward_bulkhead','cab_loadbearing_lower_box','rear_cross_platform','cab_exterior_entry_landing','cab_entry_threshold','cab_entry_front_jamb_closure','sliding_door_parked_open','operator_bridge_front_floor','bridge_left_notch_wing','bridge_right_notch_wing','internal_turn_landing','bridge_console_front_spine','bridge_console_top','front_crash_cheek','beam_clear_plow_jaw','front_central_blade','station_sloped_control_deck','v073_s0_bolted_console_wedge','v073_s1_bolted_console_wedge','seat_back_shell','seat_pan_frame','cab_back_glazing','cab_side_inset_glazing'}
  prefixes=('long_skirt_','walkway_structural_deck','continuous_guardrail','door_reinforced_jamb','cab_sloped_shoulder_','bogie_power_cassette')
  for o in objects:
   base=re.sub(r'\.\d+$','',o.name)
   if base in keep or base.startswith(prefixes):add(objpoints(o),o.name)
  # Continuous thin ramp collision over visible stair grating. Keeps access traversable.
  for name,start,rd,run,rise in [('rear',(-21.07,-3.24,2.20),(1,0),1.96,1.12),('forward',(-14.99,-3.24,2.20),(-1,0),1.96,1.12),('internal_lower',(-18.55,-2.05,3.32),(0,1),1.15,.885),('internal_upper',(-17.95,-.35,4.205),(1,0),1.15,.885)]:
   a=Vector(start);d=Vector((*rd,0));n=Vector((-d.y,d.x,0));pts=[]
   for s,z in [(0,0),(run,rise)]:
    for side in [-.5,.5]:
     for drop in [0,-.12]:pts.append(a+d*s+n*side+Vector((0,0,z+drop)))
   add(pts,'stair_ramp_'+name)
 elif c.name=='gr_cargo_container_24m_v06':
  pts=[p for o in objects for p in objpoints(o)];lo=[min(p[i] for p in pts) for i in range(3)];hi=[max(p[i] for p in pts) for i in range(3)]
  add([(x,y,z) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])],'closed_container_envelope')
 else:
  for o in objects:
   base=re.sub(r'\.\d+$','',o.name);pts=objpoints(o);lo=[min(p[i] for p in pts) for i in range(3)];hi=[max(p[i] for p in pts) for i in range(3)];dims=[hi[i]-lo[i] for i in range(3)]
   if (math.prod(dims)>.06 and max(dims)>.45 and not any(k in base for k in ('pipe','line','rib','stiffener','strip','grab','marker','lock','anchor','hinge','handle','warning','conduit','guide','tire','spring','cap','bearing','wear'))) or base in ['wagon_floor','wagon_roof_plate','platform_deck']:
    add(pts,o.name)
 # Single small utility props must always have at least one valid hull.
 if not names:add([p for o in objects for p in objpoints(o)],'utility_envelope')
 return tris,names

for c in selected:
 if c.name=='gr_m1_locomotive_blockout':name='gr_locomotive_straight_v07'
 elif c.name=='FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW':name='gr_locomotive_r600_fit_static_v07'
 else:name=c.name.replace('_blockout','').replace('_v06','')+'_v07'
 name=name.lower()
 print('EXPORT',name,flush=True);p=OUT/'modelsrc'/name;p.mkdir(parents=True,exist_ok=True)
 objects=sorted([o for o in c.all_objects if o.type in ('MESH','FONT','CURVE')],key=lambda o:o.name)
 # Partition at complete object boundaries, using actual split-normal/UV unique vertices.
 chunks=[];chunk=[];seen=set();cache={};tot=0;bounds=[Vector((1e9,)*3),Vector((-1e9,)*3)]
 for ob in objects:
  ts=triangles(ob);keys={(mat,v) for mat,vs in ts for v in vs}
  if len(seen|keys)>22000 and chunk:chunks.append(chunk);chunk=[];seen=set()
  assert len(keys)<=22000,(ob.name,len(keys))
  chunk.append(ob);seen.update(keys);cache[ob.name]=ts;tot+=len(ts)
  for _,vs in ts:
   for v in vs:
    for i in range(3):bounds[0][i]=min(bounds[0][i],v[i]/SU);bounds[1][i]=max(bounds[1][i],v[i]/SU)
 if chunk:chunks.append(chunk)
 assert len(chunks)<=32,(name,len(chunks))
 counts=[];parts=[]
 for i,chunk in enumerate(chunks):
  stem='part_%02d'%i;parts.append(stem);ts=[t for ob in chunk for t in cache[ob.name]];counts.append(write_smd(p/(stem+'.smd'),ts))
  disabled=[]
  for ob in chunk:
   for mod in ob.modifiers:
    if mod.type in ('BEVEL','WEIGHTED_NORMAL') and mod.show_viewport:mod.show_viewport=False;disabled.append(mod)
  bpy.context.view_layer.update()
  for level in (1,2):
   lod=[]
   for ob in chunk:
    pts=[ob.matrix_world@Vector(v) for v in ob.bound_box];size=max(max(v[i] for v in pts)-min(v[i] for v in pts) for i in range(3))
    if level==2 and (size<.35 or ob.type=='FONT' or any(k in ob.name for k in ('bolt','fastener','nonslip','keycap','clamp','louvre','rotor_blade','bearing_bar'))):continue
    lod.extend(triangles(ob,0,level))
   if not lod:lod=triangles(chunk[0],0,level)
   write_smd(p/(stem+'_lod%d.smd'%level),lod)
  for mod in disabled:mod.show_viewport=True
  bpy.context.view_layer.update()
 cache.clear()
 coll,cnames=collisions(c);assert len(cnames)<=128,(name,'too many convex hulls',len(cnames));write_smd(p/'collision.smd',coll)
 (p/'idle.smd').write_text(HEADER)
 isvehicle='locomotive' in name or 'freight_' in name
 mass=400000 if 'locomotive' in name else 55000 if 'wagon' in name else 23000 if 'platform' in name else 5000
 qc=['// Source-only release. StudioMDL / in-game acceptance is pending.','$modelname "groennerland/railway_v07/'+name+'.mdl"','$upaxis Z','$surfaceprop "metal"' if 'track_' not in name else '$surfaceprop "concrete"','$cdmaterials "'+MATPATH+'"','$maxverts 60000 30000']
 if not isvehicle:qc.append('$staticprop')
 for i,part in enumerate(parts):qc.append('$body "part_%02d" "%s.smd"'%(i,part))
 qc+=['$sequence "idle" "idle.smd" fps 1']
 for lev,dist in [(1,2400),(2,6000)]:
  qc+=['$lod %s'%dist,'{']+['    replacemodel "%s.smd" "%s_lod%d.smd"'%(part,part,lev) for part in parts]+['}']
 ports=None
 root=next((o for o in c.objects if o.type=='EMPTY' and 'ports' in o),None)
 if root:ports=json.loads(root['ports'])
 if c.name.startswith('gr_transfer_switch_'):
  sw=json.loads((ASSET_ROOT/'metadata/design_v06/SWITCH_ROUTES.json').read_text());kind,state=c.name[len('gr_transfer_switch_'):-len('_v06')].split('_')
  def pp(p,active):return {'position':p[:3],'yaw':p[3],'pitch':p[4],'curvature':p[5],'active':active}
  ports={'in':pp([0,0,0,0,0,0],True)}
  if kind=='Y':ports.update({'out_left':pp(sw['L']['points'][-1],state=='left'),'out_right':pp(sw['R']['points'][-1],state=='right')})
  else:ports.update({'out_straight':pp([180,0,0,0,0,0],state=='straight'),'out_diverge':pp(sw[kind]['points'][-1],state=='diverge')})
 if ports:
  for label,v in ports.items():
   xyz=[x*SU for x in v['position']];qc.append('$attachment "%s" "root" %.6f %.6f %.6f rotate %.6f %.6f 0'%(label,*xyz,-math.degrees(v.get('pitch',0)),math.degrees(v.get('yaw',0))))
 if 'freight_wagon' in name or 'freight_platform' in name:
  end=16.15 if 'wagon' in name else 14.9
  for sign in (-1,1):qc.append('$attachment "coupler_%s" "root" %.6f 0 %.6f rotate 0 %s 0'%('front' if sign>0 else 'rear',sign*end*SU,1.13*SU,0 if sign>0 else 180))
 if 'container' in name:
  for i,(x,y) in enumerate([(a,b) for a in [-11.8,11.8] for b in [-2.4,2.4]]):qc.append('$attachment "lock_%d" "root" %.6f %.6f 0'%(i,x*SU,y*SU))
 qc+=['$collisionmodel "collision.smd"','{','    $mass '+str(mass),'    $inertia 1','    $damping 0','    $rotdamping 0','    $concave','    $maxconvexpieces 128','}']
 (p/(name+'.qc')).write_text('\n'.join(qc)+'\n')
 row={'name':name,'source_collection':c.name,'qc':str((p/(name+'.qc')).relative_to(OUT)).replace('\\','/'),'model':'models/groennerland/railway_v07/'+name+'.mdl','mesh_parts':parts,'triangles_lod0':sum(counts),'collision_convex_islands':len(cnames),'collision_parts':cnames,'bounds_m':[list(v) for v in bounds],'ports_m_radians':ports,'rig':'single root, static bind pose','staticprop':not isvehicle,'origin':'rail-top centre for vehicles; bottom-centre for container; start port for V06 track; centred origin for legacy 12m beams','native_tested':False}
 manifest.append(row)
 print('EXPORTED',name,'tris',sum(counts),'bodyparts',len(parts),'collision',len(cnames),flush=True)
(OUT/'metadata').mkdir(exist_ok=True)
(OUT/'metadata/models.json').write_text(json.dumps(manifest,indent=2))
(OUT/'metadata/materials.json').write_text(json.dumps(material_defs,indent=2))
(OUT/'metadata/RAIL_RENDER_REDUCTION_QA_V07_2.json').write_text(json.dumps({'status':'PASS','native_compiler_executed':False,'checks':list(RAIL_QA.values())},indent=2))
print('ALL_EXPORTS_FINISHED',len(manifest),len(material_defs),flush=True)
