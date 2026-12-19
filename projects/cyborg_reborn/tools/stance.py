"""Optional single pose for the reference camera. No changes to the bind pose."""
from scipy.spatial.transform import Rotation

# Relative XYZ angles in degrees in the modelling basis (Z up).
angles={'pelvis':(0,-3.634569,0),'lumbar':(0,3.634569,0),'thorax':(-3,1,3),'head':(4,0,-6),
        'R_arm':(9,4,-5),'R_elbow':(-11,-2,0),'R_hand':(-1,-10,3),
        'L_arm':(-2,-1,7),'L_elbow':(-4,1,0),'L_hand':(1,6,-5),
        'R_hip':(-5,6.2,1),'L_hip':(2,6.2,-4),
        'R_knee':(6,0,0),'L_knee':(3,0,0)}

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
