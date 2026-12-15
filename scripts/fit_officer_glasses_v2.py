"""Approved three styles; revised close nose seating on all three officer heads.
Isolated review geometry, never modifies the accepted V35 tree.
Run inside Blender after decode_glasses_fit_textures.py.
"""
from pathlib import Path
# Reuse read-only head import, lighting, tube construction and SMD exporter.
source=Path('/home/user/scripts/preview_officer_glasses.py').read_text()
source=source.replace("(-1.265 if name.endswith('_r') else 1.206,0,67.873)","EYES['right' if '_r' in name else 'left']")
exec(compile(source.split('\nrecords=[]')[0].replace("if '_eye_' in name:","if '_eye' in name:"),str(Path('/home/user/scripts/preview_officer_glasses.py')),'exec'))
O=Path('/var/tmp/gr38/glasses_fit');O.mkdir(parents=True,exist_ok=True)
refresh='refresh-other-heads' in sys.argv
_tube=tube;_surface=surface
def tube(name,pts,r,mat,closed=False):return _tube(name,[(x+cx,y,z+cz) for x,y,z in pts],r,mat,closed)
def surface(name,pts,mat):return _surface(name,[(x+cx,y,z+cz) for x,y,z in pts],mat)
records=json.loads((O/'FIT_REPORT.json').read_text())['records'][:3] if refresh else []
for who in (['m07','m09'] if refresh else ['m04','m07','m09']):
 HEAD=B/('modelsrc/h/'+who+'/army/svc/head.smd');D=read_smd(HEAD);headbone=next(i for i,(n,p) in D['nodes'].items() if n=='ValveBiped.Bip01_Head1')
 qc=(HEAD.parent/'model.qc').read_text();eyes=re.findall(r'eyeball "eye_(right|left)" "[^"]+" ([^ ]+) ([^ ]+) ([^ ]+)',qc);EYES={side:(float(x),0,float(z)) for side,x,y,z in eyes};assert len(EYES)==2;cx=sum(x[0] for x in EYES.values())/2-(-.029505);cz=sum(x[2] for x in EYES.values())/2-67.873010019
 for key,label,shape,color,radius in [('01_oval','Thin oval metal','oval',(.19,.20,.22),.027),('02_round','Round gunmetal','round',(.11,.095,.075),.030),('03_dark','Dark rounded rectangular','rect',(.012,.015,.021),.060)]:
  bpy.ops.wm.read_factory_settings(use_empty=True);head,bvh=reference_head();metal=solid('Approved frame style',color,.8 if shape!='rect' else .05,.28 if shape!='rect' else .35);padmat=solid('Nose pad',(.27,.29,.3),0,.42);glass=solid('Clear optical lens',(.95,.98,1),0,.025);pr=glass.node_tree.nodes.get('Principled BSDF');pr.inputs['Transmission Weight'].default_value=1;pr.inputs['IOR'].default_value=1.45;pieces=[];gaps=[];bridgegaps=[];padgaps=[]
  def support(x,z):
   hit,normal,ii,dist=bvh.ray_cast(Vector((x+cx,-20,z+cz)),Vector((0,1,0)),40);return hit.y if hit and hit.y<0 else None
  # Individual nose depth, not a blind rigid shift of the first proposal.
  nose=support(0,68.43);assert nose is not None;depth=nose-(-4.6681)
  def facepoint(x,z):
   y=-4.78+depth+.15*(abs(x)-1.43);h=support(x,z)
   if h is not None:y=min(y,h-.09-radius)
   if h is not None:gaps.append(h-y-radius)
   return (x,y,z)
  def sidepoint(side,y,z):
   hit,normal,ii,dist=bvh.ray_cast(Vector((side*20+cx,y,z+cz)),Vector((-side,0,0)),40)
   x=max(2.8,side*(hit.x-cx)+.07+radius*1.15) if hit else 3.1
   return (side*x,y,z)
  rx=.95 if shape=='round' else 1.01;rz=.94 if shape=='round' else .67;N=72
  for side in [-1,1]:
   pts=[]
   for j in range(N):
    a=2*math.pi*j/N;c=math.cos(a);sn=math.sin(a)
    if shape=='rect':c=math.copysign(abs(c)**.52,c);sn=math.copysign(abs(sn)**.52,sn)
    pts.append(facepoint(side*1.43+rx*c,67.93+rz*sn))
   pieces.append(tube('rim_'+str(side),pts,radius,metal,True));pieces.append(surface('lens_'+str(side),pts,glass))
   # Hinge now starts exactly on the outermost rim, and side supports are refit.
   outer=facepoint(side*(1.43+rx),67.93)
   temple=[outer]+[sidepoint(side,y,z) for y,z in [(-3.35,67.98),(-2.5,68.05),(-.9,67.97),(.8,67.82),(1.65,67.60),(1.95,67.10)]];pieces.append(tube('temple_'+str(side),temple,radius*1.15,metal))
   pads=[]
   for x,z in [(side*.43,68.07),(side*.40,67.83)]:
    h=support(x,z);assert h is not None;p=(x,h-.065-.015,z);pads.append(p);padgaps.append(h-p[1]-.065)
   pieces.append(tube('nosepad_'+str(side),pads,.065,padmat));anchor=facepoint(side*(1.43-rx),67.93);pieces.append(tube('pad_support_'+str(side),[anchor,pads[0]],.018,metal))
  # Bridge anchors are on the actual inner rim, not detached in front of it.
  left=facepoint(-(1.43-rx),67.93);right=facepoint(1.43-rx,67.93);bridge=[]
  for j in range(25):
   t=j/24;x=left[0]*(1-t)+right[0]*t;z=67.93+.50*math.sin(math.pi*t);h=support(x,z);assert h is not None
   arch=h-.055-radius;linear=left[1]*(1-t)+right[1]*t;blend=math.sin(math.pi*t)**.45;y=linear*(1-blend)+arch*blend;y=min(y,arch);bridge.append((x,y,z));bridgegaps.append(h-y-radius)
  pieces.append(tube('bridge',bridge,radius,metal))
  # Dense nearest-surface distances of actual geometry, supplemental not engine QA.
  stats={}
  deps=bpy.context.evaluated_depsgraph_get()
  for ob in pieces:
   if 'lens' in ob.name:continue
   ev=ob.evaluated_get(deps);me=ev.to_mesh();ds=[]
   for v in me.vertices:
    hit,normal,idx,dist=bvh.find_nearest(ob.matrix_world@v.co)
    if hit:ds.append(dist)
   stats[ob.name]={'min_surface_distance':min(ds) if ds else None};ev.to_mesh_clear()
  cam=light((0,0,66.8));s=bpy.context.scene;s.cycles.samples=12;stem=who+'_'+key;s.render.filepath=str(O/(stem+'.jpg'));bpy.ops.render.render(write_still=True)
  cam.location=Vector((20,-12,69));cam.rotation_euler=(Vector((0,0,66.8))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(O/(stem+'_side.jpg'));bpy.ops.render.render(write_still=True)
  if who=='m04' and key=='03_dark':
   cam.data.ortho_scale=5.5;cam.location=Vector((16,-12,69));cam.rotation_euler=(Vector((0,-4,68))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(O/'nose_closeup.jpg');bpy.ops.render.render(write_still=True);cam.data.ortho_scale=14
  cam.location=Vector((9,-26,70.8));cam.rotation_euler=(Vector((0,0,66.8))-cam.location).to_track_quat('-Z','Y').to_euler();triangles=export_smd(pieces,O/(stem+'.smd'))
  for image in bpy.data.images:
   if image.source=='FILE':image.pack()
  bpy.ops.wm.save_as_mainfile(filepath=str(O/(stem+'.blend')),compress=True)
  records.append({'id':stem,'style':key,'style_approved':True,'head':who,'eye_center_alignment_offset':[cx,0,cz],'reference_head_sha256':hashlib.sha256(HEAD.read_bytes()).hexdigest(),'candidate_triangles':triangles,'min_rim_front_gap':min(gaps),'bridge_center_old_front_gap':nose-(-5.91)-radius,'bridge_center_new_front_gap':bridgegaps[12],'min_bridge_front_gap':min(bridgegaps),'min_pad_front_gap':min(padgaps),'actual_geometry_unsigned_surface_distances':stats,'fit_status':'Static preview with sampled front and side ray fitting; unsigned nearest distances are not signed collision/full flex/runtime tests','accepted_archive_modified':False,'installed_in_accepted_package':False});print('CLOSE_FIT_RENDERED',stem,records[-1]['bridge_center_new_front_gap'],flush=True)
  # Avoid cross-scene memory accumulation on all nine candidates.
  import gc;gc.collect()
(O/'FIT_REPORT.json').write_text(json.dumps({'styles_approved':['01_oval','02_round','03_dark'],'requested_change':'Reduce floating distance near nose; refit pads and temples','records':records,'compiled':False,'game_executed':False,'accepted_archive_modified':False},indent=2)+'\n')
