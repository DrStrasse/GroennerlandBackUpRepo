"""Optional geometric QA, after export.py. Requires python-fcl 0.7.0.11.

A touching pair isn't automatically a defect: neighbouring pieces are supposed
to meet at a pivot. This tests continuity and finds contacts *across* pivots,
not joint travel limits, physics stability or penetration depth at a bearing.
"""
import itertools
import json
from hashlib import sha256

import fcl
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from check import folder, root, nodes, v, idx, pivots
from stance import transforms


def bvh(triangles):
    points = triangles.reshape(-1, 3)
    tree = fcl.BVHModel()
    tree.beginModel(len(triangles), len(points))
    tree.addSubModel(points, np.arange(len(points)).reshape(-1, 3))
    tree.endModel()
    return fcl.CollisionObject(tree)


def mounted(triangles, tolerance=.025):
    # Reassemble disconnected shells by geometric position, independent of
    # seams, materials, normals, vertex numbering and constructor order.
    points, ids = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    faces = ids.reshape(-1, 3)
    edges = (faces.ravel(), np.roll(faces, 1, axis=1).ravel())
    graph = coo_matrix((np.ones(faces.size), edges), shape=(len(points),)*2)
    n, labels = connected_components(graph, directed=False)
    shells = [triangles[labels[faces[:, 0]] == j] for j in range(n)]
    boxes = [(a.min((0, 1)), a.max((0, 1))) for a in shells]
    objects = [bvh(a) for a in shells]
    touch = np.zeros((n, n), bool)
    for i, j in itertools.combinations(range(n), 2):
        lo, hi = boxes[i]
        low, high = boxes[j]
        if np.any(lo > high+tolerance) or np.any(low > hi+tolerance):
            continue
        touch[i, j] = fcl.distance(objects[i], objects[j]) <= tolerance
    return n, connected_components(touch, directed=False, return_labels=False)


def contacts(mesh, main):
    objects = {i:bvh(mesh[idx == i]) for i in main}
    return {(i,j) for i,j in itertools.combinations(main, 2)
            if fcl.collide(objects[i], objects[j], fcl.CollisionRequest(), fcl.CollisionResult())}



def check_head_motion(names):
    """Sample local XYZ angles from the shipped QC, not a VPhysics simulation."""
    from scipy.spatial.transform import Rotation
    from check import qc, materials, helmet_component
    import re

    limits = {a:(int(lo),int(hi)) for a,lo,hi in re.findall(
        r'\$jointconstrain "head" ([xyz]) limit (-?\d+) (-?\d+)',qc)}
    axes = []
    for axis, step in zip('xyz', (2, 3, 5)):
        low, high = limits[axis]
        assert low < 0 < high
        axes.append(sorted(set(range(low,high,step)) | {0,high}))
    mask = idx == names.index('head')
    geom = v[mask]
    pivot = pivots['head']
    shell = bvh(geom[helmet_component(geom)[0]])
    glass = bvh(geom[np.isin(np.asarray(materials)[mask], ['optics','signal'])])
    head = bvh(geom)
    neck = bvh(v[idx == names.index('neck')])
    chest = bvh(v[idx == names.index('thorax')])
    cases = [('shell_neck',shell,neck),('optics_neck',glass,neck),('head_chest',head,chest)]
    count = 0
    for angles in itertools.product(*axes):
        rotation = Rotation.from_euler('xyz',angles,degrees=True).as_matrix()
        transform = fcl.Transform(rotation,pivot-rotation@pivot)
        for label, moving, fixed in cases:
            moving.setTransform(transform)
            if fcl.collide(moving,fixed,fcl.CollisionRequest(),fcl.CollisionResult()):
                raise AssertionError((label,angles))
        count += 1
    return dict(limits_xyz_degrees=limits, samples=count, tested=[name for name,_,_ in cases],
                intersections=0, space='SMD local XYZ grid, neck and thorax at rest')


def audit():
    names = [row[1] for row in nodes]
    counts = {}
    for i, name in enumerate(names):
        count, islands = mounted(v[idx == i])
        assert islands == 1, (name, islands)
        counts[name] = count
    main = [i for i,n in enumerate(names) if '_digit' not in n]
    adjacent = {(int(nodes[i][2]), i) for i in main if int(nodes[i][2]) >= 0}
    assert len(main) == 17 and len(adjacent) == 16
    # Compute the same poses directly from the verified SMD as check.py. No
    # dependence on possibly stale diagnostic .npy files from an earlier run.
    from check import poses, posed_mesh
    pose_data = {}
    bones = {name:(names[int(parent)] if int(parent)>=0 else None, pivots[name])
             for _,name,parent in nodes}
    rotations, offsets, _ = transforms(bones)
    art = v.copy()
    for i,name in enumerate(names):
        art[idx == i] = rotations[name].apply(v[idx == i].reshape(-1,3)).reshape(-1,3,3)+offsets[name]
    for key in [*poses, 'GR07_Art']:
        mesh = art if key == 'GR07_Art' else posed_mesh(poses[key])
        pairs = contacts(mesh, main)
        assert pairs == adjacent, (key, [(names[i], names[j]) for i,j in pairs ^ adjacent])
        pose_data[key] = dict(adjacent=len(pairs), nonadjacent=0)
    # Follow the larger pauldrons through lateral lifts and a forward reach.
    # The expected contacts include both shoulder races, not just the elbows.
    for degrees in range(0, 91, 5):
        lift = posed_mesh({'L_arm':(0,-degrees,0), 'R_arm':(0,degrees,0)})
        assert contacts(lift, main) == adjacent, ('lift',degrees)
    # Check both sides through the raised knee and wrist pivots. Keep the
    # full body in each query: a relaxed hand can touch a thigh in a squat.
    for step in range(11):
        for key in ('reach', 'squat'):
            pose = {k:np.array(a)*step/10 for k,a in poses[key].items()}
            assert contacts(posed_mesh(pose), main) == adjacent, (key,step)
    for joint, limits in [('knee', range(0,111,5)), ('hand', range(-35,36,5))]:
        for degrees in limits:
            pose = {side+'_'+joint:(degrees,0,0) for side in ('L','R')}
            assert contacts(posed_mesh(pose), main) == adjacent, (joint,degrees)
    for degrees in [*range(0, 76, 5), 68]:
        squat = posed_mesh({'lumbar':(degrees*13/68,0,0),
                             'L_hip':(-degrees,0,0), 'R_hip':(-degrees,0,0)})
        assert not contacts(squat, [names.index(k) for k in ('lumbar','L_hip','R_hip')]), degrees
    # Separate moving fingers, allowing contact inside the same digit and
    # at the palm. The independent phalanges are not ragdoll collision hulls.
    for side in ('L', 'R'):
        digits = [i for i,name in enumerate(names) if name.startswith(side+'_digit')]
        for f in np.linspace(0, 1, 11):
            mesh = posed_mesh({names[i]:np.array(poses['fists'][names[i]])*f
                               for i in digits if names[i] in poses['fists']})
            pairs = contacts(mesh, digits)
            assert all(names[i][:-1] == names[j][:-1] for i,j in pairs), (side,f,pairs)
            assert all((i,i+1) in pairs for i in digits if not names[i].endswith('_2'))
    return dict(chassis_sha256=sha256((folder/'chassis.smd').read_bytes()).hexdigest(),
                head_motion=check_head_motion(names), shell_counts=counts, mounted_groups=len(counts), mount_tolerance_cm=.025,
                body_groups_excluding_digits=len(main), poses=pose_data,
                shoulder_lift_samples=19, shoulder_lift_max_deg=90, reach_samples=11,
                squat_samples=11, knee_flexion_samples=23, knee_max_deg=110,
                wrist_flexion_samples=15, wrist_range_deg=[-35,35],
                finger_curl_samples_per_hand=11, interdigit_contacts=0,
                lumbar_hip_sweep_samples=17, lumbar_hip_sweep_max_deg=75,
                limits='Surface contacts only. No palm depth, joint depth or VPhysics.')


if __name__ == '__main__':
    result = audit()
    (root/'contacts.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['mounted_groups'], 'mounted groups;', len(result['poses']), 'body poses')
