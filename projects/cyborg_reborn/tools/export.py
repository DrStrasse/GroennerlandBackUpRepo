"""Build an editable glTF rig and independent Source 1 compilation inputs."""
import json,struct
from collections import defaultdict
from frame import bones,parts,hulls,box,paint,amber
import frame, stance
from finish import root,out,patterns,materials,colors,metal,rough,rgb,bake,Image,np,textured_metals
names=list(bones)

def local(name):
    p,v=bones[name];return v-bones[p][1] if p else v

def y_up(x):return np.asarray(x)[...,[0,2,1]]*[1,1,-1]

def glb():
    data=bytearray();views=[];accessors=[];images=[];mats=[];prims=[];nodes=[]
    def store(blob):
        data.extend(bytes(-len(data)%4));views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(blob)));data.extend(blob);return len(views)-1
    def accessor(a,fmt='f',kind='VEC3',bounds=False):
        a=np.asarray(a,dtype='<'+fmt);acc=dict(bufferView=store(a.tobytes()),componentType={'f':5126,'H':5123,'I':5125}[fmt],type=kind,count=len(a))
        if kind!="MAT4":views[-1]["target"]=34963 if kind=="SCALAR" else 34962
        if bounds:acc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        accessors.append(acc);return len(accessors)-1
    for key in [*patterns,'surface','normal_gl']:
        images.append(dict(name=key,mimeType='image/png',bufferView=store((out/(key+'.png')).read_bytes())))
    for i,key in enumerate(patterns):
        mats.append(dict(name='GR07_'+key,normalTexture=dict(index=7),pbrMetallicRoughness=dict(baseColorTexture=dict(index=i),metallicRoughnessTexture=dict(index=6))))
    for i,key in enumerate(materials[1:],1):
        col=list((np.array(rgb(colors[i]))/255)**2.2)+[1]
        mats.append(dict(name=key,pbrMetallicRoughness=dict(baseColorFactor=col,metallicFactor=metal[i],roughnessFactor=rough[i])))
        if i in textured_metals:
            surface=mats[-1]['pbrMetallicRoughness']
            del surface['baseColorFactor']
            surface['baseColorTexture']=dict(index=len(images))
            images.append(dict(name=key,mimeType='image/png',bufferView=store((out/(key+'.png')).read_bytes())))
        if i==amber:mats[-1]['emissiveFactor']=[1,.29,.01]
    matrices=[]
    for j,name in enumerate(names):
        node=dict(name=name,translation=(y_up(local(name))*.01).tolist());children=[i for i,n in enumerate(names) if bones[n][0]==name]
        if children:node['children']=children
        nodes.append(node);m=np.eye(4);m[3,:3]=-y_up(bones[name][1])*.01;matrices.append(m)
    ext='KHR_materials_variants'
    for i,key in enumerate(materials):
        rows=[]
        for j,name in enumerate(names):
            for mat,fs in parts[name]:
                if mat!=i:continue
                for p,n,t in fs:rows.append(np.column_stack((y_up(p)*.01,y_up(n),t,[j]*3)))
        a,idx=np.unique(np.vstack(rows).astype('f'),axis=0,return_inverse=True)
        zeros=np.zeros((len(a),4));joints=zeros.copy();joints[:,0]=a[:,8];zeros[:,0]=1
        attrs=dict(POSITION=accessor(a[:,:3],bounds=True),NORMAL=accessor(a[:,3:6]),TEXCOORD_0=accessor(a[:,6:8],kind='VEC2') if i==0 or i in textured_metals else None,JOINTS_0=accessor(joints,'H','VEC4'),WEIGHTS_0=accessor(zeros,kind='VEC4'))
        if not i:
            f=idx.reshape(-1,3);uv=a[f,6:8];p=a[f,:3]
            d1,d2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
            e1,e2=p[:,1]-p[:,0],p[:,2]-p[:,0]
            det=(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])[:,None]
            assert np.min(abs(det))>1e-10
            t=(e1*d2[:,1:]-e2*d1[:,1:])/det;b=(e2*d1[:,:1]-e1*d2[:,:1])/det
            tangents=np.zeros_like(a[:,:3]);bi=np.zeros_like(tangents)
            for j in range(3):
                np.add.at(tangents,f[:,j],t);np.add.at(bi,f[:,j],b)
            n=a[:,3:6];tangents-=n*(n*tangents).sum(1)[:,None]
            tangents/=np.linalg.norm(tangents,axis=1)[:,None]
            sign=np.sign((np.cross(n,tangents)*bi).sum(1));assert np.all(abs(sign)==1)
            attrs['TANGENT']=accessor(np.column_stack((tangents,sign)),kind='VEC4')
        elif i not in textured_metals:del attrs['TEXCOORD_0']
        prim=dict(attributes=attrs,indices=accessor(idx.ravel(),'I','SCALAR'),material=i+len(patterns)-1 if i else 0)
        if not i:prim['extensions']={ext:dict(mappings=[dict(material=j,variants=[j]) for j in range(len(patterns))])}
        prims.append(prim)
    nodes.append(dict(name='GR-07 | Field chassis',mesh=0,skin=0))
    skin=dict(name='GR07_Rig',skeleton=0,joints=list(range(len(names))),inverseBindMatrices=accessor(matrices,kind='MAT4'))
    doc=dict(asset=dict(version='2.0',generator='Groennerland GR-07'),scene=0,scenes=[dict(nodes=[0,len(names)])],nodes=nodes,skins=[skin],meshes=[dict(name='GR-07',primitives=prims)],materials=mats,textures=[dict(source=i) for i in range(len(images))],images=images,extensionsUsed=[ext],extensions={ext:dict(variants=[dict(name=n) for n in patterns])},bufferViews=views,accessors=accessors,buffers=[dict(byteLength=len(data))])
    # One selectable still pose, not a locomotion sequence. Animation data
    # has no ARRAY_BUFFER/ELEMENT_ARRAY_BUFFER target in glTF.
    def keyframe(value,kind):
        i=accessor(np.array([value]),kind=kind,bounds=kind=='SCALAR')
        views[accessors[i]['bufferView']].pop('target',None)
        return i
    time=keyframe([0.],'SCALAR');samplers=[];channels=[]
    def channel(name,path,index):
        channels.append(dict(sampler=len(samplers),target=dict(node=names.index(name),path=path)))
        samplers.append(dict(input=time,output=index,interpolation='STEP'))
    for name,r in stance.rotations().items():
        x,y,z,w=r.as_quat()
        channel(name,'rotation',keyframe([x,z,-y,w],'VEC4'))
    shifts=stance.transforms(bones)[2]
    assert np.ptp(list(shifts.values()))<1e-5
    root_position=local('pelvis')-[0,0,min(shifts.values())]
    channel('pelvis','translation',keyframe(y_up(root_position)*.01,'VEC3'))
    doc['animations']=[dict(name='GR07_Art',channels=channels,samplers=samplers)]
    doc['buffers'][0]['byteLength']=len(data)
    text=json.dumps(doc,separators=(',',':')).encode();text+=b' '*(-len(text)%4);data.extend(bytes(-len(data)%4))
    (root/'GR07.glb').write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(text)+len(data),len(text),0x4e4f534a)+text+struct.pack('<I4s',len(data),b'BIN\0')+data)

def vtf(path,img,normal=False):
    levels=[];w,h=img.size
    while True:
        a=np.array(img.convert('RGBA'))
        if normal:
            n=a[:,:,:3].astype(float)-127.5;n/=np.maximum(.001,np.linalg.norm(n,axis=2,keepdims=True));a[:,:,:3]=np.rint(127.5*(n+1)).clip(0,255)
        levels.append(a.tobytes())
        if img.size==(1,1):break
        img=img.resize((max(1,img.width//2),max(1,img.height//2)),Image.Resampling.BOX)
    header=bytearray(80);struct.pack_into('<4sIIIHHIHH',header,0,b'VTF\0',7,2,80,w,h,0x2080 if normal else 0,1,0)
    struct.pack_into('<3f',header,32,.2,.2,.2);struct.pack_into('<fIBI',header,48,1.,0,len(levels),0xffffffff);struct.pack_into('<H',header,63,1)
    path.write_bytes(header+b''.join(reversed(levels)))

def source():
    folder=out/'modelsrc';folder.mkdir(exist_ok=True);prefix='models/groennerland/gr07';dest=out/'addon/materials'/prefix;dest.mkdir(parents=True,exist_ok=True)
    normal=np.array(Image.open(out/'normal_gl.png'));normal[:,:,1]=255-normal[:,:,1]
    normal=Image.fromarray(normal);normal.putalpha(Image.open(out/'surface.png').getchannel('B'));vtf(dest/'coat_n.vtf',normal,True)
    flat=Image.new('RGBA',(16,16),(128,128,255,185));vtf(dest/'alloy_n.vtf',flat,True)
    for key in [*patterns,*materials[1:]]:
        painted=key in patterns;i=0 if painted else materials.index(key)
        base=Image.open(out/(key+'.png')) if painted or i in textured_metals else Image.new('RGB',(16,16),tuple(rgb(colors[i])))
        vtf(dest/(key+'.vtf'),base)
        lines=['"VertexLitGeneric"','{',f'    "$basetexture" "{prefix}/{key}"']
        if i==amber:lines+=['    "$selfillum" "1"']
        elif i!=2:
            bump='coat_n' if painted else 'alloy_n'
            lines.extend([f'    "$bumpmap" "{prefix}/{bump}"','    "$phong" "1"',f'    "$phongexponent" "{int(12/rough[i])}"',f'    "$phongboost" "{.45+1.5*metal[i]:.2f}"','    "$phongfresnelranges" "[0.12 0.5 1]"'])
        (dest/(key+'.vmt')).write_text('\n'.join(lines+['}','']))
    def fmt(v):return ' '.join(f'{x:.7f}' for x in v)
    header=['version 1','nodes']+[f'{i} "{n}" {names.index(bones[n][0]) if bones[n][0] else -1}' for i,n in enumerate(names)]+['end','skeleton','time 0']+[f'{i} {fmt(local(n)/2.54)} 0 0 0' for i,n in enumerate(names)]+['end']
    def write(filename,records=None):
        lines=header.copy()
        if records:
            lines.append('triangles')
            for n in names:
                if n not in records:continue
                group=records[n]
                j=names.index(n)
                for i,fs in group:
                    for p,norm,t in fs:
                        lines.append(materials[i] if i else 'woodland')
                        for a,b,(u,v) in zip(p,norm,t):lines.append(f'{j} {fmt(a/2.54)} {fmt(b)} {u:.7f} {1-v:.7f} 1 {j} 1')
            lines.append('end')
        (folder/(filename+'.smd')).write_text('\n'.join(lines)+'\n')
    write('rest');write('chassis',parts)
    # A separate convex bevelled hull per physical segment.
    collision=defaultdict(list);old=frame.parts;frame.parts=collision
    try:
        for n,(center,dimensions) in hulls.items():
            frame.current=n;box(paint,*center,*dimensions,.55)
    finally:frame.parts=old
    write('physics',collision)
    qc=['$modelname "groennerland/gr07/gr07_ragdoll.mdl"',f'$cdmaterials "{prefix}/"','$surfaceprop "metal"','$contents "solid"','$body "chassis" "chassis.smd"','$texturegroup skinfamilies','{']+[f'    {{ "{k}" }}' for k in patterns]+['}']
    qc+=[f'$bonemerge "{n}"' for n in names]
    qc+=['$sequence "ragdoll" "rest.smd" activity ACT_DIERAGDOLL 1 fps 1','$illumposition 0 0 46','$collisionjoints "physics.smd"','{','    $mass 170','    $inertia 5','    $damping 0.1','    $rotdamping 2','    $rootbone "pelvis"']
    limits={'head':[(-32,28),(-23,23),(-65,65)],'lumbar':[(-20,28),(-12,12),(-18,18)],'thorax':[(-15,23),(-14,14),(-23,23)],'hand':[(-50,50),(-30,30),(-55,55)],'elbow':[(-118,0),(-6,6),(-40,40)],'hip':[(-100,28),(-25,25),(-26,26)],'knee':[(0,121),(0,0),(-4,4)],'foot':[(-22,32),(-12,12),(-10,10)]}
    for n in hulls:
        if n=='pelvis':continue
        lim=limits.get(n.split('_')[-1],[(-125,44),(-120,15) if n.startswith('L') else (-15,120),(-70,70)])
        for axis,(low,high) in zip('xyz',lim):qc.append(f'    $jointconstrain "{n}" {axis} limit {low} {high} 0')
    (folder/'gr07.qc').write_text('\n'.join(qc+['}','']))

if __name__=='__main__':
    bake();glb();source()
