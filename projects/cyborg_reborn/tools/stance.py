"""Optional single pose for the reference camera. No changes to the bind pose."""
from scipy.spatial.transform import Rotation

# Relative XYZ angles in degrees in the modelling basis (Z up).
angles={'pelvis':(0,-4.15522352,0),'lumbar':(0,4.15522352,0),'thorax':(-3,1,3),'head':(4,0,-6),
        'R_arm':(9,4,-5),'R_elbow':(-10,-3,0),'R_hand':(-1,-10,3),
        'L_arm':(-1,-2.2,7),'L_elbow':(-4,0,-2),'L_hand':(1,6,-5),
        'R_hip':(-8,7.4,1),'L_hip':(4,7.4,-4),
        'R_knee':(9,0,0),'L_knee':(4,0,0)}

def rotations():
    result={name:Rotation.from_euler('xyz',a,degrees=True) for name,a in angles.items()}
    for side in ('R','L'):
        result[side+'_foot']=(result['pelvis']*result[side+'_hip']*result[side+'_knee']).inv()*Rotation.from_euler('z',-5,degrees=True)
    return result

def transforms(bones):
    """Forward kinematics with both feet flat, pelvis centred over the stance."""
    pose=rotations();world={};offsets={};shifts={}
    for name,(parent,pivot) in bones.items():
        r0=world.get(parent,Rotation.identity());r=r0*pose.get(name,Rotation.identity())
        world[name]=r
        offsets[name]=r0.apply(pivot)+offsets.get(parent,0)-r.apply(pivot)
        if name.endswith('_foot'):
            shifts[name]=offsets[name][2]
    return world,offsets,shifts
