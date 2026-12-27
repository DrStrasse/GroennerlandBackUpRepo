"""Audit v10 belt-item placement logic: z ranges vs belt band, azimuth, gaps to belt.

For each belt item: bbox z (cm), belt band z range, overlap of item with belt band,
azimuth centre (deg around pelvis), min vertex distance to belt mesh, and radial
gap between item inner face and belt outer face within the belt z-range.
"""
import sys, math
sys.path.insert(0, 'scripts')
from pathlib import Path
import numpy as np
import smd_io_v26 as S
import smd_geomlib as G
from scipy.spatial import cKDTree

SU = 2.54
body = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/office/body.smd')
pelvis = np.asarray(body.joint('Pelvis'), dtype=float)
print('pelvis joint (cm):', np.round(pelvis, 2))

def verts_of(path):
    smd = S.read_smd(path)
    pts = []
    for t in smd['triangles']:
        for v in t[1]:
            pts.append([float(v[1]) * SU, float(v[2]) * SU, float(v[3]) * SU])
    return np.unique(np.round(np.array(pts), 3), axis=0)

base = Path(sys.argv[1] if len(sys.argv) > 1 else 'training_gear_v10/models')
ver = sys.argv[2] if len(sys.argv) > 2 else 'v10'
belt = verts_of(base / f'tactical_belt_{ver}.smd')
bz0, bz1 = belt[:, 2].min(), belt[:, 2].max()
print(f'BELT z: {bz0:.2f} .. {bz1:.2f} (height {bz1-bz0:.2f} cm), centroid z={belt[:,2].mean():.2f}')
tree = cKDTree(belt)

def azim(P):
    return np.degrees(np.arctan2(P[:, 1] - pelvis[1], P[:, 0] - pelvis[0]))

belt_az = azim(belt)
belt_r = np.hypot(belt[:, 0] - pelvis[0], belt[:, 1] - pelvis[1])

items = [f'utility_pouch_{ver}_L', f'utility_pouch_{ver}_R', f'canteen_{ver}', f'tactical_radio_{ver}', f'field_knife_sheath_{ver}']
for name in items:
    P = verts_of(base / f'{name}.smd')
    az_c = np.degrees(np.arctan2(P[:, 1].mean() - pelvis[1], P[:, 0].mean() - pelvis[0]))
    dmin, _ = tree.query(P)
    inband = (P[:, 2] >= bz0) & (P[:, 2] <= bz1)
    # belt outer radius near item azimuth (+-12 deg, within belt z)
    az_i = azim(P)
    sel_b = np.abs(((belt_az - az_c + 180) % 360) - 180) < 12
    belt_outer = belt_r[sel_b].max() if sel_b.any() else float('nan')
    # item radial gap: verts within belt z and azimuth window: r_item_min - belt_outer_at_same_az approx via belt max in sub-bins
    gaps = []
    for a0 in range(-12, 12, 6):
        sb = sel_b & (np.abs(((belt_az - az_c + 180) % 360) - 180 - (a0 + 3)) < 3)
        si = inband & (np.abs(((az_i - az_c + 180) % 360) - 180 - (a0 + 3)) < 3)
        if sb.any() and si.any():
            r_b = belt_r[sb].max()
            r_i = np.hypot(P[si, 0] - pelvis[0], P[si, 1] - pelvis[1]).min()
            gaps.append(r_i - r_b)
    print(f"{name}: z {P[:,2].min():.2f}..{P[:,2].max():.2f} | top vs belt_top {P[:,2].max()-bz1:+.2f} | bottom vs belt_bot {P[:,2].min()-bz0:+.2f} "
          f"| verts in belt band {inband.mean()*100:.0f}% | az {az_c:+.0f}deg | minDistToBelt {dmin.min():.2f}cm | radialGapToBeltOuter "
          f"{(f'{min(gaps):+.2f}..{max(gaps):+.2f}' if gaps else 'n/a (no z overlap!)')} | beltOuterR {belt_outer:.2f}")
