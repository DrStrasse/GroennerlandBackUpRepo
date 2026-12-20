# Shared fast rest-pose render mesh builder; no Source eye shader emulation.
def mesh(path,dx,pose='rest'):
 assert pose=='rest'
 d=read_smd(path)
 selected_pose=os.environ.get('POSE','rest');posecoords=None;posednormals=None
 if selected_pose!='rest':
  from skinning import world
  head=next(i for i,(n,p) in d['nodes'].items() if n=='ValveBiped.Bip01_Head1');headnodes=set()
  for i in d['nodes']:
   j=i
   while j>=0 and j!=head:j=d['nodes'][j][1]
   if j==head:headnodes.add(i)
  vv=[v for mat,tr in d['triangles'] for v in tr];pp=np.array([list(map(float,v[1:4])) for v in vv]);nn=np.array([list(map(float,v[4:7])) for v in vv]);ww=np.array([sum(w for i,w in weights(v) if i in headnodes) for v in vv])[:,None];pivot=world(d)['ValveBiped.Bip01_Head1'][:3,3];angle=math.radians(35 if selected_pose=='head_turn' else 20);axis='Z' if selected_pose=='head_turn' else 'Y';rot=np.array(Matrix.Rotation(angle,3,axis));posecoords=pp+( (pp-pivot)@rot.T+pivot-pp)*ww;posednormals=nn+(nn@rot.T-nn)*ww;posednormals/=np.maximum(np.linalg.norm(posednormals,axis=1)[:,None],1e-12)
 cursor=0;verts=[];normals=[];uv=[];faces=[];names=[];mis=[];a=globals().get('spin',0.);cs=math.cos(a);sn=math.sin(a)
 for name,tr in d['triangles']:
  if name not in names:names.append(name)
  i=len(verts);faces.append((i,i+1,i+2));mis.append(names.index(name))
  for v in tr:
   x,y,z=map(float,v[1:4]);nx,ny,nz=map(float,v[4:7])
   if posecoords is not None:x,y,z=posecoords[cursor];nx,ny,nz=posednormals[cursor]
   cursor+=1;verts.append((x*cs-y*sn+dx,x*sn+y*cs,z));normals.append((nx*cs-ny*sn,nx*sn+ny*cs,nz));uv.append(tuple(map(float,v[7:9])))
 if not faces:return
 me=bpy.data.meshes.new(path.stem);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(path.stem,me);bpy.context.collection.objects.link(o)
 for n in names:me.materials.append(mat(n))
 layer=me.uv_layers.new();layer.data.foreach_set('uv',[x for p in uv for x in p]);me.polygons.foreach_set('material_index',mis);me.polygons.foreach_set('use_smooth',[True]*len(faces));me.normals_split_custom_set(normals)
