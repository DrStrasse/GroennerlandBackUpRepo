from pathlib import Path
import sys,os,json,re,math
import bpy,numpy as np
from mathutils import Vector
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix02');K=R/'kit';T=R/'decoded';D=P/'QA';T.mkdir(exist_ok=True);D.mkdir(exist_ok=True);sys.path.insert(0,str(K/'tools'));from smd_io_v26 import read_smd,weights
sys.path.insert(0,str(P));from skinning import pose_matrices
qcpath=None;mats={}
helper=(P.parent/'uniform_v04_modular/render_modular.py').read_text();section=helper[helper.index('def decode(p):'):helper.index('def mesh(')];section=section.replace("str(R/'decode_texture.py')",repr(str(P.parent/'uniform_v04_modular/decode_texture.py')));exec(compile(section,'material_helpers','exec'))

def mesh(path,pose,dx,row,garment=False):
 d=read_smd(path);Tpose=pose_matrices(d,pose);tr=[]
 for mat,vs in d['triangles']:
  if garment:
   points=np.array([list(map(float,v[1:4])) for v in vs])
   if points[:,0].mean()>-3.5 or points[:,2].mean()<40:continue
  tr.append((mat,vs))
 verts=[v for mat,vs in tr for v in vs];pos=np.array([[*map(float,v[1:4]),1] for v in verts]);norm=np.array([list(map(float,v[4:7])) for v in verts]);uv=np.array([list(map(float,v[7:9])) for v in verts]);posed=np.zeros((len(verts),3));normal=np.zeros((len(verts),3));W={i:[] for i in d['nodes']}
 for j,v in enumerate(verts):
  for i,w in weights(v):W[i].append((j,w))
 for i,rows in W.items():
  if not rows:continue
  ids=np.array([j for j,w in rows]);ws=np.array([w for j,w in rows]);posed[ids]+=(pos[ids]@Tpose[i].T)[:,:3]*ws[:,None];normal[ids]+=(norm[ids]@Tpose[i][:3,:3].T)*ws[:,None]
 rot=np.array([[0.,-1.,0.],[1.,0.,0.],[0.,0.,1.]]);posed=(posed-np.array([-8.,0.,53.]))@rot.T;normal=normal@rot.T;up=np.array([0,.08,1.]);up/=np.linalg.norm(up);posed+=np.array([dx,0,0])+up*row
 faces=[];materials=[];mis=[]
 for i,(mat,vs) in enumerate(tr):
  ids=[3*i,3*i+1,3*i+2];center=posed[ids].mean(0)-np.array([dx,0,0])-up*row
  if garment and (not -7<center[0]<8.8 or not -12<center[2]<9):continue
  if mat not in materials:materials.append(mat)
  faces.append(ids);mis.append(materials.index(mat))
 me=bpy.data.meshes.new(path.stem);me.from_pydata(posed.tolist(),[],faces);me.update();ob=bpy.data.objects.new(path.stem,me);bpy.context.collection.objects.link(ob)
 for n in materials:me.materials.append(matfn(n))
 layer=me.uv_layers.new()
 for loop in me.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
 for po,mi in zip(me.polygons,mis):po.material_index=mi;po.use_smooth=True
 me.normals_split_custom_set_from_vertices(normal.tolist())
matfn=mat
models=sorted({m['model'] for m in json.loads((K/'MODELS.json').read_text()) if m['model'].startswith('female')});mats={p.relative_to(K/'addon/materials').as_posix().lower():p for p in (K/'addon/materials').rglob('*') if p.is_file()}
if os.environ.get('SINGLE_MODEL'):models=[os.environ['SINGLE_MODEL']]
for dep in ['fg','party']:
 dest=D/((models[0]+'_'+dep+'_sleeve.png') if os.environ.get('SINGLE_MODEL') else ('ALL_WOMEN_'+dep.upper()+'_RAISED_RAW.png'))
 if dest.exists():continue
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False;s.render.resolution_x=1600;s.render.resolution_y=1200;s.render.resolution_percentage=100;s.render.resolution_x=400 if os.environ.get('SINGLE_MODEL') else 1600;s.render.resolution_y=440 if os.environ.get('SINGLE_MODEL') else 1200;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.15,.18,.22,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
 for i,ident in enumerate(models):
  dx=0 if os.environ.get('SINGLE_MODEL') else (i%4-1.5)*20;row=0 if os.environ.get('SINGLE_MODEL') else (1-i//4)*22;folder=K/'modelsrc'/ident/dep;qcpath=next(folder.glob('*.qc'));mesh(folder/'upper_long.smd','raised',dx,row,True);mesh(R/'band_trial/modelsrc'/ident/dep/('band2.smd' if dep=='party' else 'armband.smd'),'raised',dx,row)
 target=Vector((0,0,0));direction=Vector((0,-1,.08));cam=bpy.data.cameras.new('Sleeve fragments, diagnostic pose only');cam.type='ORTHO';cam.ortho_scale=21 if os.environ.get('SINGLE_MODEL') else 86;ob=bpy.data.objects.new('Review',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=direction.normalized()*140;ob.rotation_euler=(-ob.location).to_track_quat('-Z','Y').to_euler()
 for name,loc,power,size in [('Key',(-30,-55,50),120000,65),('Fill',(40,-25,20),90000,65),('Rim',(0,35,35),100000,65)]:
  l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
 s.view_settings.view_transform='AgX';s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('ALL_FEMALE_BAND_OVERVIEW',dep,flush=True)
