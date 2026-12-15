"""Independent BST imports + serialized preservation + actual FK/LBS cuff-to-
cloth collision proximity. Authored motions, NOT game animation/runtime tests.
Actual decoded V30 basecolor textures; Blender lighting is not Source parity.
"""
import bpy,sys,math,json,re,struct,zlib,hashlib
from pathlib import Path
from mathutils import Vector,Matrix,Euler,Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,weights
sys.path.insert(0,str(R/'tools/BlenderSourceTools'));import io_scene_valvesource;io_scene_valvesource.register()
S=R/'compile/v30_rc1';Q=R/'reports/v31';O=R/'design/v31/qa';O.mkdir(parents=True,exist_ok=True);cuffs=json.loads((Q/'cuff_candidates.json').read_text());imports=[];static=[];motion=[]
unique={r['candidate_sha256']:r for r in cuffs['results']}
def mats(d,frame=0):
 ls={i:Matrix.Translation(Vector(v[:3]))@Euler(v[3:],'XYZ').to_matrix().to_4x4() for i,v in d['frames'][frame].items()};out={}
 def solve(i):
  if i not in out:out[i]=solve(d['nodes'][i][1])@ls[i] if d['nodes'][i][1]>=0 else ls[i]
  return out[i]
 for i in ls:solve(i)
 return out,ls
def posed(v,ts):
 p=Vector((*map(float,v[1:4]),1));q=Vector((0,0,0))
 for b,w in weights(v):q+=(ts[b]@p).to_3d()*w
 return q
for rec in unique.values():
 rel=rec['file'];a=read_smd(S/rel);b=read_smd(R/'staging/v31_cuffs'/rel);assert a['nodes']==b['nodes'] and a['frames']==b['frames'];assert len(a['triangles'])==len(b['triangles']);changed=0;zero=0;flip=0;badw=0;badn=0
 for (am,av),(bm,bv) in zip(a['triangles'],b['triangles']):
  assert am==bm
  for x,y in zip(av,bv):
   assert x[0]==y[0] and x[7:]==y[7:]
   if int(float(x[7])*16)!=7 or float(x[3])<=rec['transition_from_z']:assert x==y
   changed+=x!=y;badw+=abs(sum(w for bb,w in weights(y))-1)>3e-6;badn+=abs(Vector(tuple(map(float,y[4:7]))).length-1)>3e-5
  op=[Vector(tuple(map(float,v[1:4]))) for v in av];np=[Vector(tuple(map(float,v[1:4]))) for v in bv];on=(op[1]-op[0]).cross(op[2]-op[0]);nn=(np[1]-np[0]).cross(np[2]-np[0]);zero+=nn.length<1e-9
  osign=on.dot(sum((Vector(tuple(map(float,v[4:7]))) for v in av),Vector()));nsign=nn.dot(sum((Vector(tuple(map(float,v[4:7]))) for v in bv),Vector()));flip+=osign*nsign< -1e-10
 static.append({'file':rel,'changed_records':changed,'new_zero_area_triangles':zero,'normal_winding_sign_flips':flip,'bad_weights':badw,'bad_normals':badn,'pass':not(zero or flip or badw or badn)})
 rest,ls=mats(b);inv={i:m.inverted() for i,m in rest.items()};ids={n:i for i,(n,p) in b['nodes'].items()}
 # Existing V30 authored crouch clip uses the identical service rig.
 poses=[('rest',0,{i:Matrix.Identity(4) for i in rest})]
 clip=read_smd(S/Path(rel).parent/'qa_natural_crouch.smd')
 for frame in clip['frames']:
  gp,_=mats(clip,frame);poses.append(('authored_crouch',frame,{i:gp[i]@inv[i] for i in gp}))
 for name in ['walk','ankle_flex','kneel']:
  for frame in range(9):
   strength=math.sin(math.pi*frame/8);loc={i:m.copy() for i,m in ls.items()}
   angles=({'L_Thigh':-28,'R_Thigh':22,'L_Calf':38,'R_Calf':12,'L_Foot':-15,'R_Foot':18} if name=='walk' else {'L_Foot':28,'R_Foot':-22} if name=='ankle_flex' else {'L_Thigh':-65,'L_Calf':110,'R_Thigh':-25,'R_Calf':40})
   for suffix,deg in angles.items():
    i=ids['ValveBiped.Bip01_'+suffix];axis=rest[i].to_3x3().inverted()@Vector((1,0,0));loc[i]=loc[i]@Quaternion(axis.normalized(),math.radians(deg*strength)).to_matrix().to_4x4()
   gp={}
   def solve(i):
    if i not in gp:gp[i]=solve(b['nodes'][i][1])@loc[i] if b['nodes'][i][1]>=0 else loc[i]
    return gp[i]
   for i in loc:solve(i)
   poses.append((name,frame,{i:gp[i]@inv[i] for i in gp}))
 for label,frame,ts in poses:
  gaps=[]
  for sign in [-1,1]:
   ps=[];fs=[];probes=[]
   for m,vs in b['triangles']:
    if sum(float(v[1]) for v in vs)*sign<=0:continue
    leather=int(float(vs[0][7])*16)==7
    if leather:
     for v in vs:
      if float(v[3])>=rec['full_fit_from_z']-1e-5:probes.append(posed(v,ts))
    else:
     pts=[posed(v,ts) for v in vs];orig=[Vector(tuple(map(float,v[1:4]))) for v in vs];on=(orig[1]-orig[0]).cross(orig[2]-orig[0]);center=sum(orig,Vector())/3;rad=Vector((center.x-sign*4.4,center.y,0));
     if on.dot(rad)<0:pts=[pts[0],pts[2],pts[1]]
     i=len(ps);ps.extend(pts);fs.append((i,i+1,i+2))
   tree=BVHTree.FromPolygons(ps,fs,all_triangles=True)
   for p in probes:
    h,no,_,dist=tree.find_nearest(p);gaps.append((p-h).dot(no))
  row={'file':rel,'clip':label,'frame':frame,'cuff_vertex_probes':len(gaps),'signed_gap_min':min(gaps),'signed_gap_max':max(gaps),'pass':min(gaps)>=-.06 and max(gaps)<=.24};motion.append(row)
 print('V31_STATIC_AND_MOTION',rel,static[-1]['pass'],'motion_pass',sum(x['pass'] for x in motion if x['file']==rel),'/',len(poses),flush=True)
(Q/'cuff_serialized_and_motion_tests.json').write_text(json.dumps({'static':static,'motion':motion,'total_motion_cases':len(motion),'passed_motion_cases':sum(r['pass'] for r in motion),'all_pass':all(r['pass'] for r in static+motion),'game_animations':False,'full_volume_collision':False,'compiled':False},indent=2))
# Independently import actual candidate bytes with Blender Source Tools.
files=[R/'staging/v31_cuffs'/r['file'] for r in unique.values()]+[R/'staging/v31_antenna/modelsrc/cyborgs/core/unified/parade_part_helmet.smd']
for path in files:
 bpy.ops.wm.read_factory_settings(use_empty=True);d=read_smd(path);expected=[Vector(tuple(map(float,v[1:4]))) for m,vs in d['triangles'] for v in vs];assert bpy.ops.import_scene.smd(filepath=str(path),doAnim=False,append='NEW_ARMATURE',createCollections=False,boneMode='NONE')=={'FINISHED'};actual=[o.matrix_world@v.co for o in bpy.data.objects if o.type=='MESH' for v in o.data.vertices]
 def kd(ps):
  t=KDTree(len(ps))
  for i,p in enumerate(ps):t.insert(p,i)
  t.balance();return t
 ka,kb=kd(actual),kd(expected);err=max(max(ka.find(p)[2] for p in expected),max(kb.find(p)[2] for p in actual));assert err<1e-4;imports.append({'file':str(path.relative_to(R)),'max_bidirectional_coordinate_error':err,'pass':True});print('V31_BST_IMPORT_PASS',path.name,err,flush=True)
(Q/'independent_imports.json').write_text(json.dumps(imports,indent=2))
# Renderer: actual SMD positions/material swatches, neutral lit close-ups.
def render(path,tag,kind):
 bpy.ops.wm.read_factory_settings(use_empty=True);assert bpy.ops.import_scene.smd(filepath=str(path),doAnim=False,append='NEW_ARMATURE',createCollections=False,boneMode='NONE')=={'FINISHED'};s=bpy.context.scene
 mdir=S/'addon/materials/models/groennerland/v30_rc1'/('humans/male_04/army/service' if kind=='boot' else 'cyborgs/core/parade')
 for ob in bpy.data.objects:
  if ob.type!='MESH':continue
  for slot in ob.material_slots:
   name=slot.material.name.split('.')[0];vmt=mdir/(name+'.vmt')
   if not vmt.exists():continue
   text=vmt.read_text();base=re.search(r'"\$basetexture"\s+"([^"]+)"',text,re.I)[1];blob=(S/'addon/materials'/(base+'.vtf')).read_bytes();w,h=struct.unpack_from('<HH',blob,16);assert struct.unpack_from('<I',blob,52)[0]==0;raw=blob[-w*h*4:]
   def ch(t,a):return struct.pack('>I',len(a))+t+a+struct.pack('>I',zlib.crc32(t+a)&0xffffffff)
   png=O/(name+'_actual_basecolor.png')
   if not png.exists():png.write_bytes(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+ch(b'IDAT',zlib.compress(b''.join(b'\0'+raw[y*w*4:(y+1)*w*4] for y in range(h))))+ch(b'IEND',b''))
   mat=bpy.data.materials.new('ActualBasecolor_'+name);mat.use_nodes=True;p=mat.node_tree.nodes.get('Principled BSDF');tx=mat.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(png),check_existing=True);mat.node_tree.links.new(tx.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.48;p.inputs['Metallic'].default_value=.12;slot.material=mat
 s.world=bpy.data.worlds.new('QA neutral');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.28,.30,.32,1)
 target=Vector((0,-.2,17.8 if 'jack' in tag else 11.5)) if kind=='boot' else Vector((1.6,2,73.2));loc=target+Vector((19,-30,25)) if kind=='boot' else target+Vector((10,25,9));scale=13 if kind=='boot' else 11
 for off,power,size in [((15,20,25),18000,15),((-16,-15,12),11000,12)]:
  light=bpy.data.lights.new('QA softbox','AREA');light.energy=power;light.shape='DISK';light.size=size;o=bpy.data.objects.new('QA light',light);s.collection.objects.link(o);o.location=target+Vector(off);o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
 cam=bpy.data.objects.new('QA camera',bpy.data.cameras.new('QA camera'));s.collection.objects.link(cam);s.camera=cam;cam.location=loc;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=1;s.view_settings.view_transform='Standard';s.render.resolution_x=1000;s.render.resolution_y=1000;s.render.resolution_percentage=100;s.render.filepath=str(O/(tag+'.png'));bpy.ops.render.render(write_still=True);print('V31_ACTUAL_SMD_RENDERED',tag,flush=True)
for foot in ['jackboots','combatboots']:
 rel=Path('modelsrc/humans/male_04/army/service')/('lower_'+foot+'_plain.smd')
 for version,root in [('before',S),('candidate',R/'staging/v31_cuffs')]:render(root/rel,foot+'_'+version,'boot')
for version,root in [('before',S),('candidate',R/'staging/v31_antenna')]:render(root/'modelsrc/cyborgs/core/unified/parade_part_helmet.smd','antenna_'+version,'helmet')
print('V31_TESTS_AND_PREVIEWS_COMPLETE',flush=True)
