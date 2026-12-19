"""Read exported files, not constructor objects. Does not simulate VPhysics."""
from pathlib import Path
import json, shlex, struct, re
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation

root=Path(__file__).resolve().parents[1];folder=root/'build/kit/modelsrc'

def read(name):
    lines=(folder/(name+'.smd')).read_text().splitlines();i=lines.index('end');nodes=[shlex.split(l) for l in lines[2:i]]
    bind=np.array([list(map(float,l.split())) for l in lines[i+3:i+3+len(nodes)]])
    assert (bind[:,0]==np.arange(len(nodes))).all() and not bind[:,4:].any()
    if name=='rest':return nodes,bind
    rows=lines[lines.index('triangles')+1:-1];assert len(rows)%4==0
    a=np.array([list(map(float,s.split())) for j,s in enumerate(rows) if j%4]);assert np.isfinite(a).all()
    assert (a[:,0]==a[:,10]).all() and (a[:,[9,11]]==1).all() and (a[:,0]>=0).all() and (a[:,0]<len(nodes)).all()
    assert np.allclose(np.linalg.norm(a[:,4:7],axis=1),1,atol=1e-5)
    indices=a[:,0].astype(int).reshape(-1,3);assert (indices==indices[:,:1]).all()
    uv=a[:,7:9].reshape(-1,3,2).copy()
    uv[:,:,1]=1-uv[:,:,1]
    vertices=a[:,1:4].reshape(-1,3,3)*2.54
    normal=np.cross(vertices[:,1]-vertices[:,0],vertices[:,2]-vertices[:,0]); assert np.all((normal*a[:,4:7].reshape(-1,3,3).mean(1)).sum(1)>0)
    return nodes,bind,vertices,indices[:,0],rows[::4],uv

nodes,bind,v,idx,materials,texcoords=read('chassis');n,b,h,hi,_,_=read('physics');rn,rb=read('rest')
assert n==nodes==rn and np.array_equal(b,bind) and np.array_equal(rb,bind)
assert set(idx)==set(range(len(nodes))) and len(set(hi))==16
for j in set(hi):
    hull=h[hi==j];convex=ConvexHull(hull.reshape(-1,3));volume=np.sum(np.cross(hull[:,0],hull[:,1])*hull[:,2])/6
    assert np.isclose(volume,convex.volume,rtol=1e-5)
qc=(folder/'gr07.qc').read_text();skins=re.findall(r'\{ "(\w+)" \}',qc);assert len(skins)==6 and skins[0] in materials
vtfs=set();mats=set(materials)|set(skins);dest=root/'build/kit/addon/materials'
for m in mats:
    mat=(dest/'models/groennerland/gr07'/(m+'.vmt')).read_text()
    for t in re.findall(r'"\$(?:basetexture|bumpmap)" "([^"]+)"',mat):
        a=(dest/(t+'.vtf')).read_bytes();vtfs.add(t);assert a[:4]==b'VTF\0'
        w,d=struct.unpack_from('<HH',a,16);assert w==d and a[56]==w.bit_length()
        assert len(a)==80+sum(4*(w>>k)**2 for k in range(a[56]))
poses={'bind':{},'squat':{'lumbar':(13,0,0),'thorax':(9,0,0),'neck':(-14,0,0)},'turn':{'thorax':(0,0,22),'head':(0,0,34)},'reach':{},'fists':{}}
for s,k in [('L',1),('R',-1)]:
    poses['squat'].update({s+'_hip':(-68,0,0),s+'_knee':(90,0,0),s+'_foot':(-22,0,0),s+'_arm':(-40,-12*k,0),s+'_elbow':(-30,0,0)})
    poses['reach'].update({s+'_arm':(-70,-15*k,0),s+'_elbow':(-35,0,0)})
    for j in range(4):
        for m in range(3):poses['fists'][f'{s}_digit{j}_{m}']=(0,k*43,0)

def edges(x):return np.linalg.norm(x-np.roll(x,1,axis=1),axis=2)
report=dict(triangles=len(v),joints=len(nodes),hulls=len(set(hi)),hull_triangles=len(h),height_cm=round(float(np.ptp(v[:,:,2])),4),materials=len(mats),skins=skins,vtfs=len(vtfs),native_compiler=False,gmod=False,pose_errors_cm={})

def helmet_component(head):
    """Find the connected shell in chassis.smd, welding across material seams."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    points,faces=np.unique(head.reshape(-1,3),axis=0,return_inverse=True)
    faces=faces.reshape(-1,3)
    ends=np.roll(faces,-1,axis=1)
    graph=coo_matrix((np.ones(faces.size),(faces.ravel(),ends.ravel())),shape=(len(points),)*2)
    _,labels=connected_components(graph,directed=False)
    return labels[faces[:,0]]==labels[points[:,2].argmax()],faces,ends


def verify_helmet():
    selected=idx==next(i for i,row in enumerate(nodes) if row[1]=='head')
    head=v[selected]
    shell,faces,ends=helmet_component(head)
    # Both sides of the sheet must join at the rolled edge; opposite winding.
    pairs=np.column_stack((faces[shell].ravel(),ends[shell].ravel()))
    directed=set(map(tuple,pairs))
    assert len(directed)==len(pairs) and all((j,i) in directed for i,j in directed)
    xyz=head[shell].reshape(-1,3)
    peak=xyz[xyz[:,1].argmin(),2];guard=xyz[xyz[:,1].argmax(),2]
    # Check the exported stamping with the head at its actual mounting angle.
    sides=xyz[[xyz[:,0].argmin(),xyz[:,0].argmax()]]
    assert 3.91 < peak-guard < 4 and 220.09 < peak < 220.16
    assert np.allclose(abs(sides[:,0]),18.708,atol=.02)
    assert np.allclose(sides[:,2],214.73,atol=.02)
    assert np.allclose(sides[0]*[-1,1,1],sides[1],atol=.001)
    # Recover the painted sheet / rolled metal boundary. Every point must
    # lie on the convex outline in plan; R07 pinched inward at the temples.
    labels=np.array(materials)[selected]
    def vertices(label):
        return set(map(tuple,head[shell & (labels==label)].reshape(-1,3)))
    lip=np.array(sorted(vertices(skins[0]) & vertices('gunmetal')))
    plan=Rotation.from_rotvec([-.115,0,0]).apply(lip)[:,:2]
    assert len(plan)==64 and len(ConvexHull(plan).vertices)==len(plan)
    # Test the lens and glass mesh against the shell in both directions.
    optics=head[np.isin(np.array(materials)[selected],['optics','signal'])]
    assert len(optics)>0
    def crosses(src,dst):
        lo,hi=dst.min(axis=1),dst.max(axis=1)
        for a,b in zip(src.reshape(-1,3),np.roll(src,-1,axis=1).reshape(-1,3)):
            subset=dst[((lo<=np.maximum(a,b))&(hi>=np.minimum(a,b))).all(axis=1)]
            if not len(subset):continue
            origin,p,q=subset.transpose(1,0,2)
            e,f,d=p-origin,q-origin,b-a
            h=np.cross(d,f);det=(e*h).sum(axis=1)
            r=a-origin;k=np.cross(r,e)
            with np.errstate(divide='ignore',invalid='ignore'):
                u=(r*h).sum(1)/det;w=(k*d).sum(1)/det;t=(k*f).sum(1)/det
            if ((abs(det)>1e-10)&(u>=0)&(w>=0)&(u+w<=1)&(t>=0)&(t<=1)).any():return True
        return False
    nearby=head[shell]
    nearby=nearby[((nearby.min(1)<=optics.max((0,1)))&(nearby.max(1)>=optics.min((0,1)))).all(1)]
    assert not crosses(optics,nearby) and not crosses(nearby,optics)
    # Inner liner pads should touch the inner sheet, never pierce the paint.
    pads=head[(~shell)&(labels=='bellows')]
    skin=head[shell & (labels==skins[0])]
    # Isolate the two side cushions by their footprint; exclude the
    # through-fasteners and vent gaskets that straddle the sheet by design.
    local=Rotation.from_rotvec([-.115,0,0]).apply(
        pads.reshape(-1,3)-pivots['head']).reshape(-1,3,3)
    pads=pads[(abs(local[:,:,1]+2.6).max(1)<2.25)&(local[:,:,2].min(1)>9.2)
              &(local[:,:,2].max(1)<13.8)&(abs(local[:,:,0]).min(1)>7.6)]
    liner=head[shell & (labels=='bellows')]
    for side in (-1,1):
        cushion=pads[pads[:,0,0]*side>0]
        assert len(cushion)==44 and (crosses(cushion,liner) or crosses(liner,cushion))
    assert not crosses(pads,skin) and not crosses(skin,pads)
    return dict(pads_touch_inner_wall=True,liner_through_paint=False,shell_triangles=int(shell.sum()),closed_edges=True,convex_rim_plan=True,
                extent_cm=np.ptp(xyz,axis=0).round(3).tolist(),
                side_extrema_cm=sides.round(3).tolist(),
                peak_above_nape_cm=round(float(peak-guard),3),optics_crossing=False)


def verify_sightlines():
    """Check openings in the exported head, not a simulated lens FOV."""
    selected=idx==next(i for i,row in enumerate(nodes) if row[1]=='head')
    local=Rotation.from_rotvec([-.115,0,0]).apply(
        v[selected].reshape(-1,3)-pivots['head']).reshape(-1,3,3)
    # Measure forward projection along the local -Y axis, independently
    # of the helmet pitch, camera and material assigned to each plate.
    points=local.reshape(-1,3)
    def forward(low,high):
        z=points[:,2]
        return -float(points[(z>low-210)&(z<high-210),1].min())
    chin=forward(203,207.5); upper=forward(207.5,214.5)
    assert .85 < chin-upper < .95
    report['jaw']=dict(chin_forward_cm=round(chin,3),upper_forward_cm=round(upper,3),
                       chin_lead_cm=round(chin-upper,3))
    emitters=local[np.asarray(materials)[selected]=='signal'].reshape(-1,3)
    slopes_x=list(range(-35,36,5))
    slopes_z=list(range(-20,16,5))
    origins=[]
    for side in (-1,1):
        points=emitters[side*emitters[:,0]>0]
        origin=(points.min(0)+points.max(0))*.5
        origin[1]=points[:,1].min()
        origins.append(origin)
        # Only geometry forward of the emitter can occlude a ray.
        a,b,c=local[local[:,:,1].min(1)<origin[1]].transpose(1,0,2)
        e=b-a;f=c-a;r=origin-a;q=np.cross(r,e)
        for x in slopes_x:
            for z in slopes_z:
                direction=[np.tan(np.deg2rad(x)),-1,np.tan(np.deg2rad(z))]
                h=np.cross(direction,f);det=(e*h).sum(1)
                inv=np.divide(1.,det,out=np.zeros_like(det),where=abs(det)>1e-10)
                u=(r*h).sum(1)*inv;w=(q*direction).sum(1)*inv;t=(q*f).sum(1)*inv
                assert not np.any((u>=0)&(w>=0)&(u+w<=1)&(t>1e-5)),(side,x,z)
    assert np.allclose(origins,[[-6.27,-16.66,6.22],[6.27,-16.66,6.22]],atol=.001)
    return dict(emitter_tips_head_local_cm=np.round(origins,3).tolist(),
                separation_cm=round(float(origins[1][0]-origins[0][0]),3),
                clear_rays_per_eye=len(slopes_x)*len(slopes_z),
                horizontal_slopes_deg=slopes_x,vertical_slopes_deg=slopes_z)


def verify_glb():
    """Compare serialized GLB primitives with the corresponding SMD face streams."""
    data=(root/'GR07.glb').read_bytes()
    magic,version,size,json_size=struct.unpack_from('<4sIII',data)
    assert (magic,version,size)==(b'glTF',2,len(data))
    doc=json.loads(data[20:20+json_size])
    blob=memoryview(data)[28+json_size:]
    def view(i):
        item=doc['bufferViews'][i];offset=item['byteOffset']
        return blob[offset:offset+item['byteLength']]
    def array(i):
        a=doc['accessors'][i]
        dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(view(a['bufferView']),dtype).reshape(a['count'],-1)
    for image in doc['images']:
        assert view(image['bufferView'])==(folder.parent/(image['name']+'.png')).read_bytes()
    assert [doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]==[n[1] for n in nodes]
    assert [item['name'] for item in doc['extensions']['KHR_materials_variants']['variants']]==skins
    vertices=0;matched=0;max_error=0
    for primitive in doc['meshes'][0]['primitives']:
        material=doc['materials'][primitive['material']]['name'].removeprefix('GR07_')
        selected=np.asarray(materials)==material
        attrs=primitive['attributes'];faces=array(primitive['indices']).reshape(-1,3)
        positions=array(attrs['POSITION']).astype(float)
        xyz=positions[faces][:,:,[0,2,1]]*[100,-100,100]
        assert xyz.shape==v[selected].shape
        max_error=max(max_error,float(np.max(abs(xyz-v[selected]))))
        assert np.all(array(attrs['JOINTS_0'])[faces,0]==idx[selected,None])
        assert np.all(array(attrs['WEIGHTS_0'])==[1,0,0,0])
        if 'TEXCOORD_0' in attrs:
            uv=array(attrs['TEXCOORD_0'])[faces]
            assert np.all((uv>=0)&(uv<=1))
            assert np.allclose(uv,texcoords[selected],atol=2e-7,rtol=0)
        vertices+=len(positions);matched+=len(faces)
    assert matched==len(v) and max_error<2e-5
    # Re-evaluate the optional art pose from the animation, not stance.py.
    anim,=doc['animations'];assert anim['name']=='GR07_Art'
    rotations={};translations={}
    for channel in anim['channels']:
        target=channel['target'];i=target['node']
        key,=array(anim['samplers'][channel['sampler']]['output'])
        if target['path']=='rotation':
            x,z,neg_y,w=key
            rotations[i]=Rotation.from_quat([x,-neg_y,z,w])
        else:
            assert target['path']=='translation' and i==0
            translations[i]=key[[0,2,1]]*[100,-100,100]
    world={};position={};soles={}
    for i,(_,name,parent) in enumerate(nodes):
        p=int(parent);r=world.get(p,Rotation.identity())
        world[i]=r*rotations.get(i,Rotation.identity())
        position[i]=position.get(p,0)+r.apply(translations.get(i,bind[i,1:4]*2.54))
        if name.endswith('_foot'):
            rest=v[idx==i].reshape(-1,3)
            posed=position[i]+world[i].apply(rest-pivots[name])
            sole=posed[abs(rest[:,2])<1e-5,2]
            assert np.max(abs(sole))<1e-4 and posed[:,2].min()>-1e-4
            soles[name]=float(np.max(abs(sole)))
    assert len(soles)==2
    return dict(art_pose_sole_error_cm=soles,vertices=vertices,matched_triangles=matched,max_position_error_cm=max_error)


# Verify the new proportions on the serialized SMD, not the authoring constants.
pivots={}
for i,(_,name,parent) in enumerate(nodes):
    pivots[name]=bind[i,1:4]*2.54+(pivots[nodes[int(parent)][1]] if int(parent)>=0 else 0)
assert np.isclose(report['height_cm'],237.811,atol=.01)
for side in ('R','L'):
    for suffix,z in [('hip',128),('knee',79),('foot',18),('arm',192),('elbow',152),('hand',117)]:
        assert np.isclose(pivots[side+'_'+suffix][2],z)
    feet=v[idx==next(i for i,row in enumerate(nodes) if row[1]==side+'_foot')]
    assert abs(feet[:,:,2].min())<1e-5
# Horizontal envelope of painted armour in the exported bind pose; exclude
# exposed pins, actuators and cables so the two revisions are comparable.
def armour_width(*bones):
    indices=[i for i,row in enumerate(nodes) if row[1] in bones]
    mask=np.isin(idx,indices)&(np.asarray(materials)==skins[0])
    return round(float(np.ptp(v[mask,:,0])),2)


widths=dict(shoulders=armour_width('L_arm','R_arm'),thorax=armour_width('thorax'),
            forearm=armour_width('L_elbow'))
assert widths['forearm']==armour_width('R_elbow')
assert widths['shoulders']>125 and widths['thorax']>60 and widths['forearm']>23
report['painted_span_cm']=widths
# Compare vertical joint intervals, not the diagonal Euclidean bone lengths.
report['joint_intervals_cm']={}
for proximal,distal in [('hip','knee'),('knee','foot'),('arm','elbow'),('elbow','hand')]:
    lengths=[pivots[side+'_'+proximal][2]-pivots[side+'_'+distal][2] for side in 'LR']
    assert np.isclose(*lengths) and min(lengths)>0
    report['joint_intervals_cm'][proximal+'_'+distal]=round(float(lengths[0]),3)
report['helmet']=verify_helmet()
report['sightlines']=verify_sightlines()
report['glb']=verify_glb()
report['pivot_cm']={k:np.round(t,3).tolist() for k,t in pivots.items() if 'digit' not in k}

def posed_mesh(rotations):
    rest=[];rots=[];translations=[]
    for i,(_,bone,parent) in enumerate(nodes):
        p=int(parent);assert -1<=p<i
        offset=bind[i,1:4]*2.54;r=Rotation.from_euler('xyz',rotations.get(bone,(0,0,0)),degrees=True).as_matrix()
        rest.append(offset+rest[p] if p>=0 else offset)
        rots.append(rots[p]@r if p>=0 else r)
        translations.append(translations[p]+rots[p]@offset if p>=0 else offset)
    pose=(v-np.array(rest)[idx,None,:])@np.array(rots)[idx].transpose(0,2,1)+np.array(translations)[idx,None,:]
    return pose


for name,rotations in poses.items():
    pose=posed_mesh(rotations)
    assert np.isfinite(pose).all() and (name=='bind' or not np.allclose(pose,v))
    err=float(abs(edges(v)-edges(pose)).max());assert err<1e-6;report['pose_errors_cm'][name]=err
    if __name__=='__main__':
        tmp=root/'build';tmp.mkdir(exist_ok=True);np.save(tmp/(name+'.npy'),pose)
if __name__=='__main__':
    text=json.dumps(report,indent=2);print(text);(root/'checks.json').write_text(text+'\n')
