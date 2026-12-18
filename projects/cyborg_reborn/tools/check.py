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
    vertices=a[:,1:4].reshape(-1,3,3)*2.54
    normal=np.cross(vertices[:,1]-vertices[:,0],vertices[:,2]-vertices[:,0]); assert np.all((normal*a[:,4:7].reshape(-1,3,3).mean(1)).sum(1)>0)
    return nodes,bind,vertices,indices[:,0],rows[::4]

nodes,bind,v,idx,materials=read('chassis');n,b,h,hi,_=read('physics');rn,rb=read('rest')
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
    poses['squat'].update({s+'_hip':(-61,0,0),s+'_knee':(90,0,0),s+'_foot':(-29,0,0),s+'_arm':(-40,-12*k,0),s+'_elbow':(-30,0,0)})
    poses['reach'].update({s+'_arm':(-70,-15*k,0),s+'_elbow':(-35,0,0)})
    for j in range(4):
        for m in range(3):poses['fists'][f'{s}_digit{j}_{m}']=(0,k*43,0)

def edges(x):return np.linalg.norm(x-np.roll(x,1,axis=1),axis=2)
report=dict(triangles=len(v),joints=len(nodes),hulls=len(set(hi)),hull_triangles=len(h),height_cm=round(float(np.ptp(v[:,:,2])),4),materials=len(mats),skins=skins,vtfs=len(vtfs),native_compiler=False,gmod=False,pose_errors_cm={})
# Verify the new proportions on the serialized SMD, not the authoring constants.
pivots={}
for i,(_,name,parent) in enumerate(nodes):
    pivots[name]=bind[i,1:4]*2.54+(pivots[nodes[int(parent)][1]] if int(parent)>=0 else 0)
assert np.isclose(report['height_cm'],233.59,atol=.01)
for side in ('R','L'):
    for suffix,z in [('hip',121),('knee',65),('foot',14),('arm',188),('elbow',148),('hand',113)]:
        assert np.isclose(pivots[side+'_'+suffix][2],z)
    feet=v[idx==next(i for i,row in enumerate(nodes) if row[1]==side+'_foot')]
    assert abs(feet[:,:,2].min())<1e-5
report['pivot_cm']={k:np.round(t,3).tolist() for k,t in pivots.items() if 'digit' not in k}

for name,rotations in poses.items():
    rest=[];rots=[];translations=[]
    for i,(_,bone,parent) in enumerate(nodes):
        p=int(parent);assert -1<=p<i
        offset=bind[i,1:4]*2.54;r=Rotation.from_euler('xyz',rotations.get(bone,(0,0,0)),degrees=True).as_matrix()
        rest.append(offset+rest[p] if p>=0 else offset)
        rots.append(rots[p]@r if p>=0 else r)
        translations.append(translations[p]+rots[p]@offset if p>=0 else offset)
    pose=(v-np.array(rest)[idx,None,:])@np.array(rots)[idx].transpose(0,2,1)+np.array(translations)[idx,None,:]
    assert np.isfinite(pose).all() and (name=='bind' or not np.allclose(pose,v))
    err=float(abs(edges(v)-edges(pose)).max());assert err<1e-6;report['pose_errors_cm'][name]=err
    if __name__=='__main__':
        tmp=root/'build';tmp.mkdir(exist_ok=True);np.save(tmp/(name+'.npy'),pose)
if __name__=='__main__':
    text=json.dumps(report,indent=2);print(text);(root/'checks.json').write_text(text+'\n')
