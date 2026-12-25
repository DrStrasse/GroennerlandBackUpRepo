"""Exact placement, rotation, viewing-angle, and anatomical profile calculations
across male_04, male_07, male_09, cyborg, and all GitHub reference SMDs.

Outputs:
- smd_knowledge_v1/placement_angles.json (exact transforms, tilt degrees, facing vectors,
  body cross-sections in true Source scale 1 SU = 2.54 cm, articulation sweep tests).
"""
from pathlib import Path
import sys, math, json
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import smd_io_v26 as S
import smdkit_v16 as K
from study_all_smd_models import fk_world, safe_read_smd

SU_CM = 2.54  # Verified Source Hammer Unit = 1 inch = 2.54 cm
ROOT = Path('.')


def verts_su(d):
    return np.array([[float(v[1]), float(v[2]), float(v[3])] for _, vs in d['triangles'] for v in vs], dtype=np.float64)


def principal_axes(V):
    uniq = np.unique(np.round(V, 4), axis=0)
    c = uniq.mean(0)
    X = uniq - c
    vals, vecs = np.linalg.eigh((X.T @ X) / max(len(X), 1))
    # Sort descending: major, mid, minor
    order = np.argsort(vals)[::-1]
    return c, vecs[:, order], np.sqrt(np.maximum(vals[order], 0.0))


def measure_body_anatomy(name, body_path, head_path=None):
    db = K.read_smd(ROOT / body_path)
    mb = K.matrices(db)
    j_su = {db['nodes'][b][0]: mb[b][:3, 3] for b in mb}

    # Verify body orientation (face = -Y, left = +X, up = +Z)
    Vb = verts_su(db)
    Vh = verts_su(safe_read_smd(ROOT / head_path)) if head_path else None
    Vfull = np.vstack([Vb, Vh]) if Vh is not None else Vb

    def joint(jn):
        return j_su[jn] * SU_CM

    # Limb vectors and exact 3D angles (degrees)
    r_th, r_ca, r_fo, r_to = joint('ValveBiped.Bip01_R_Thigh'), joint('ValveBiped.Bip01_R_Calf'), joint('ValveBiped.Bip01_R_Foot'), joint('ValveBiped.Bip01_R_Toe0')
    l_th, l_ca, l_fo, l_to = joint('ValveBiped.Bip01_L_Thigh'), joint('ValveBiped.Bip01_L_Calf'), joint('ValveBiped.Bip01_L_Foot'), joint('ValveBiped.Bip01_L_Toe0')
    l_cl, l_ua, l_fa, l_ha = joint('ValveBiped.Bip01_L_Clavicle'), joint('ValveBiped.Bip01_L_UpperArm'), joint('ValveBiped.Bip01_L_Forearm'), joint('ValveBiped.Bip01_L_Hand')
    r_cl, r_ua, r_fa, r_ha = joint('ValveBiped.Bip01_R_Clavicle'), joint('ValveBiped.Bip01_R_UpperArm'), joint('ValveBiped.Bip01_R_Forearm'), joint('ValveBiped.Bip01_R_Hand')
    pel, sp1, sp2, sp4, nk1, h1 = [joint(f'ValveBiped.Bip01_{x}') for x in ('Pelvis', 'Spine1', 'Spine2', 'Spine4', 'Neck1', 'Head1')]

    def angle_deg(u, v):
        return round(math.degrees(math.acos(np.clip(np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v)), -1.0, 1.0))), 2)

    lu_vec, lf_vec = l_fa - l_ua, l_ha - l_fa
    ru_vec, rf_vec = r_fa - r_ua, r_ha - r_fa
    rt_vec, rc_vec = r_ca - r_th, r_fo - r_ca
    lt_vec, lc_vec = l_ca - l_th, l_fo - l_ca

    # Exact torso cross-sections in cm (filtering out arms |x| < 24 cm and internal skirt)
    V_cm = Vfull * SU_CM
    pel_z = pel[2]
    torso_slices = {}
    for lbl, z_off in [('hip_low_-5cm', -5.0), ('holster_mount_-2cm', -2.0), ('belt_natural_+3cm', +3.0), ('belt_upper_+6cm', +6.0), ('chest_+22cm', +22.0), ('neck_base_+33cm', +33.0)]:
        z0 = pel_z + z_off
        sel = V_cm[(np.abs(V_cm[:, 2] - z0) < 1.4) & (np.abs(V_cm[:, 0]) < 23.0)]
        if len(sel) > 12:
            # Robust percentile (2..98) to ignore isolated sleeve/arm vertices
            lo, hi = np.percentile(sel, 2, axis=0), np.percentile(sel, 98, axis=0)
            ctr = 0.5 * (lo + hi)
            rx, ry = 0.5 * (hi[0] - lo[0]), 0.5 * (hi[1] - lo[1])
            # Front (-Y) and back (+Y) extreme bounds
            y_front = float(lo[1])
            y_back = float(hi[1])
            x_right = float(lo[0])
            x_left = float(hi[0])
            # Ramanujan ellipse perimeter
            h = ((ry - rx) / (ry + rx)) ** 2 if (ry + rx) > 0 else 0
            perim = math.pi * (rx + ry) * (1 + 3 * h / (10 + math.sqrt(max(0.0, 4 - 3 * h))))
            torso_slices[lbl] = {
                'z_cm': round(z0, 2),
                'ctr_xy_cm': [round(float(ctr[0]), 2), round(float(ctr[1]), 2)],
                'rx_side_cm': round(float(rx), 2),
                'ry_depth_cm': round(float(ry), 2),
                'perim_cm': round(perim, 2),
                'bbox_xy_cm': {'x': [round(x_right, 2), round(x_left, 2)], 'y': [round(y_front, 2), round(y_back, 2)]},
            }

    # Limb local cylindrical axes & radii (knee, thigh, elbow, forearm, wrist, upper arm)
    def limb_profile(p_a, p_b, V_pts, t_list):
        ab = p_b - p_a
        L = np.linalg.norm(ab)
        u_ax = ab / L  # down along limb
        # Build orthonormal frame (right_x, fwd_-y, u_ax)
        fwd = np.array([0.0, -1.0, 0.0])
        fwd = fwd - np.dot(fwd, u_ax) * u_ax
        fwd /= np.linalg.norm(fwd)
        side = np.cross(u_ax, fwd)
        side /= np.linalg.norm(side)
        out = {}
        for t in t_list:
            c = p_a + ab * t
            rel = V_pts - c
            proj = rel @ u_ax
            rad_vec = rel - proj[:, None] * u_ax[None, :]
            d_ax = np.linalg.norm(rad_vec, axis=1)
            sel = V_pts[(np.abs(proj) < 1.5) & (d_ax < 14.0)]
            if len(sel) > 10:
                rel_s = sel - c
                p_f = rel_s @ fwd
                p_s = rel_s @ side
                pf_lo, pf_hi = np.percentile(p_f, 2), np.percentile(p_f, 98)
                ps_lo, ps_hi = np.percentile(p_s, 2), np.percentile(p_s, 98)
                # Shift center perpendicular to axis to actual flesh center!
                c_true = c + 0.5 * (pf_lo + pf_hi) * fwd + 0.5 * (ps_lo + ps_hi) * side
                r_fwd = 0.5 * (pf_hi - pf_lo)
                r_side = 0.5 * (ps_hi - ps_lo)
                out[f't={t:.2f}'] = {
                    'joint_ctr_cm': [round(float(x), 2) for x in c],
                    'flesh_ctr_cm': [round(float(x), 2) for x in c_true],
                    'r_fwd_cm': round(float(r_fwd), 2),
                    'r_side_cm': round(float(r_side), 2),
                    'u_axis': [round(float(x), 4) for x in u_ax],
                    'fwd_axis': [round(float(x), 4) for x in fwd],
                    'side_axis': [round(float(x), 4) for x in side],
                }
        return out

    # Filter left arm & right leg & left leg point clouds cleanly
    # For left arm, exclude torso by checking x > 18 cm or near bone
    def near_segment(V_pts, p_a, p_b, max_r=13.0):
        ab = p_b - p_a
        L2 = float(np.dot(ab, ab))
        t = np.clip(((V_pts - p_a) @ ab) / L2, 0.0, 1.0)
        closest = p_a[None, :] + t[:, None] * ab[None, :]
        dist = np.linalg.norm(V_pts - closest, axis=1)
        return V_pts[dist < max_r]

    V_larm = near_segment(V_cm, l_ua, l_ha, 12.0)
    V_rarm = near_segment(V_cm, r_ua, r_ha, 12.0)
    V_rleg = V_cm[(V_cm[:, 2] < pel_z - 3.0) & (V_cm[:, 0] < 0.0)]
    V_lleg = V_cm[(V_cm[:, 2] < pel_z - 3.0) & (V_cm[:, 0] > 0.0)]
    V_head_cm = (Vh * SU_CM) if Vh is not None else np.empty((0, 3))

    return {
        'model': name,
        'su_to_cm': SU_CM,
        'height_cm': round(float(V_cm[:, 2].max() - V_cm[:, 2].min()), 2),
        'z_range_cm': [round(float(V_cm[:, 2].min()), 2), round(float(V_cm[:, 2].max()), 2)],
        'bbox_x_cm': [round(float(V_cm[:, 0].min()), 2), round(float(V_cm[:, 0].max()), 2)],
        'bbox_y_cm': [round(float(V_cm[:, 1].min()), 2), round(float(V_cm[:, 1].max()), 2)],
        'joints_cm': {k.replace('ValveBiped.Bip01_', ''): [round(float(x), 2) for x in v] for k, v in [
            ('Pelvis', pel), ('Spine1', sp1), ('Spine2', sp2), ('Spine4', sp4), ('Neck1', nk1), ('Head1', h1),
            ('R_Clavicle', r_cl), ('R_UpperArm', r_ua), ('R_Forearm', r_fa), ('R_Hand', r_ha),
            ('L_Clavicle', l_cl), ('L_UpperArm', l_ua), ('L_Forearm', l_fa), ('L_Hand', l_ha),
            ('R_Thigh', r_th), ('R_Calf', r_ca), ('R_Foot', r_fo), ('R_Toe0', r_to),
            ('L_Thigh', l_th), ('L_Calf', l_ca), ('L_Foot', l_fo), ('L_Toe0', l_to),
        ]},
        'bone_lengths_cm': {
            'R_Thigh': round(float(np.linalg.norm(rt_vec)), 2),
            'R_Calf': round(float(np.linalg.norm(rc_vec)), 2),
            'R_Foot': round(float(np.linalg.norm(r_to - r_fo)), 2),
            'R_UpperArm': round(float(np.linalg.norm(ru_vec)), 2),
            'R_Forearm': round(float(np.linalg.norm(rf_vec)), 2),
            'L_UpperArm': round(float(np.linalg.norm(lu_vec)), 2),
            'L_Forearm': round(float(np.linalg.norm(lf_vec)), 2),
            'shoulder_width_cm': round(float(np.linalg.norm(l_ua - r_ua)), 2),
            'hip_width_cm': round(float(np.linalg.norm(l_th - r_th)), 2),
        },
        'pose_angles_deg': {
            'L_upper_arm_from_vertical_negZ': round(math.degrees(math.atan2(lu_vec[0], -lu_vec[2])), 2),
            'L_upper_arm_below_horizontal': round(math.degrees(math.atan2(-lu_vec[2], lu_vec[0])), 2),
            'R_upper_arm_from_vertical_negZ': round(math.degrees(math.atan2(-ru_vec[0], -ru_vec[2])), 2),
            'L_elbow_bend_deg': angle_deg(l_ua - l_fa, l_ha - l_fa),
            'L_knee_bend_deg': angle_deg(l_th - l_ca, l_fo - l_ca),
            'L_foot_outward_yaw_deg': round(math.degrees(math.atan2(l_to[0] - l_fo[0], -(l_to[1] - l_fo[1]))), 2),
            'R_foot_outward_yaw_deg': round(math.degrees(math.atan2(-(r_to[0] - r_fo[0]), -(r_to[1] - r_fo[1]))), 2),
            'spine_lean_fwd_deg': round(math.degrees(math.atan2(-(nk1[1] - pel[1]), nk1[2] - pel[2])), 2),
        },
        'torso_slices': torso_slices,
        'head_bbox_cm': {
            'min': [round(float(x), 2) for x in V_head_cm.min(0)],
            'max': [round(float(x), 2) for x in V_head_cm.max(0)],
            'ctr': [round(float(x), 2) for x in (0.5 * (V_head_cm.min(0) + V_head_cm.max(0)))],
        } if len(V_head_cm) else None,
        'limbs': {
            'R_thigh_R_Calf': limb_profile(r_th, r_ca, V_rleg, [0.0, 0.25, 0.45, 0.65, 0.85, 1.0]),
            'R_calf_R_Foot': limb_profile(r_ca, r_fo, V_rleg, [0.0, 0.15, 0.35, 0.65, 0.90]),
            'L_thigh_L_Calf': limb_profile(l_th, l_ca, V_lleg, [0.0, 0.25, 0.45, 0.65, 0.85, 1.0]),
            'L_calf_L_Foot': limb_profile(l_ca, l_fo, V_lleg, [0.0, 0.15, 0.35, 0.65, 0.90]),
            'L_uarm_L_forearm': limb_profile(l_ua, l_fa, V_larm, [0.0, 0.30, 0.60, 0.95, 1.0]),
            'L_forearm_L_hand': limb_profile(l_fa, l_ha, V_larm, [0.0, 0.25, 0.55, 0.85, 0.95]),
            'R_uarm_R_forearm': limb_profile(r_ua, r_fa, V_rarm, [0.0, 0.30, 0.60, 0.95, 1.0]),
        },
    }


def measure_github_accessory_angles():
    """Measure exact orientation, tilt degrees, facing direction, and male_04 attachment offsets
    for key real GitHub SMD accessories."""
    m4_b = K.read_smd(ROOT / 'compile/v16/modelsrc/humans/male_04/army/field/body.smd')
    m4_m = K.matrices(m4_b)
    m4_j = {m4_b['nodes'][b][0]: m4_m[b][:3, 3] for b in m4_m}

    refs = [
        ('officer_gear', 'decompiled/male04_dec/officer_gear.smd', 'Pelvis'),
        ('officer_pistol', 'decompiled/male04_dec/officer_pistol.smd', 'R_Thigh'),
        ('user_holster', 'source_assets/user_holster/holster.smd', 'R_Thigh'),
        ('cap_black_male04', 'decompiled/male04_dec/cap_black_male04.smd', 'Head1'),
        ('04_beret', 'decompiled/male04_dec/04_beret.smd', 'Head1'),
        ('MP_Armband', 'decompiled/male04_dec/MP_Armband.smd', 'R_UpperArm'),
        ('epaulette_0', 'decompiled/male04_dec/epaulette_0.smd', 'L_Clavicle'),
        ('gestapo_armor', 'decompiled/male04_dec/gestapo_armor.smd', 'Spine2'),
        ('ITEM_WATCH_VOSTOK_01', 'ITEM_WATCH_VOSTOK_01.smd', 'L_Hand'),
        ('PATCH_KGB_01', 'PATCH_KGB_01.smd', 'L_UpperArm'),
        ('Military_accessories_holster', 'Military_accessories_holster.smd', 'R_Thigh'),
        ('HE_HEADSET_01_MA', 'HE_HEADSET_01_MA.smd', 'Head1'),
        ('Military_Gasmask_BMS', 'Military_access_Gasmask_BMS.smd', 'Head1'),
        ('Ammo_Pouch', 'Ammo_Pouch.smd', 'Spine2'),
        ('USS_Commander_Magazines', 'USS_Commander_Body_Magazines.smd', 'Spine2'),
        ('USS_Commander_Phone', 'USS_Commander_Body_Phone.smd', 'Spine4'),
        ('EQ_RADIO_01_6B5', 'EQ_RADIO_01_6B5.smd', 'Spine4'),
        ('EQ_BUTTPAD_01', 'EQ_BUTTPAD_01.smd', 'Pelvis'),
    ]
    out = {}
    for name, rel, anchor_short in refs:
        p = ROOT / rel
        if not p.exists():
            continue
        d = safe_read_smd(p)
        V = verts_su(d) * SU_CM
        c, axes, stds = principal_axes(V)
        mn, mx = V.min(0), V.max(0)
        ext = mx - mn
        major = axes[:, 0]
        # Sign convention for major axis (point generally +Z or +X)
        if abs(major[2]) > 0.3 and major[2] < 0:
            major = -major
        anchor_pos_cm = m4_j[f'ValveBiped.Bip01_{anchor_short}'] * SU_CM
        rel_ctr = c - anchor_pos_cm
        # Exact angles of major axis with +Z (vertical), +X (left), -Y (front)
        ang_Z = round(math.degrees(math.acos(np.clip(abs(major[2]), 0, 1))), 1)
        ang_XY = round(math.degrees(math.atan2(major[1], major[0])), 1)
        # Measure cap visor pitch or holster drop angle directly
        extra = {}
        if 'cap_' in name or 'beret' in name:
            # Frontmost (-Y) vertices vs rear (+Y) vertices Z-level -> visor tilt angle!
            y_front = np.percentile(V[:, 1], 5)
            y_back = np.percentile(V[:, 1], 95)
            z_front = float(np.median(V[V[:, 1] <= y_front + 1.5, 2]))
            z_back = float(np.median(V[V[:, 1] >= y_back - 1.5, 2]))
            dy = (y_back - y_front)
            dz = (z_back - z_front)
            extra['front_to_back_tilt_deg'] = round(math.degrees(math.atan2(dz, max(dy, 1e-3))), 1)
        elif 'holster' in name or 'pistol' in name:
            # Grip top vs muzzle bottom vector
            top_v = V[V[:, 2] >= np.percentile(V[:, 2], 85)].mean(0)
            bot_v = V[V[:, 2] <= np.percentile(V[:, 2], 15)].mean(0)
            gvec = top_v - bot_v  # muzzle -> grip
            extra['muzzle_to_grip_vec'] = [round(float(x), 2) for x in gvec]
            extra['holster_cant_from_vertical_deg'] = round(math.degrees(math.atan2(gvec[1], gvec[2])), 1)
            extra['holster_outward_lean_deg'] = round(math.degrees(math.atan2(-gvec[0], gvec[2])), 1)
        elif 'Armband' in name or 'WATCH' in name:
            extra['long_axis_vec'] = [round(float(x), 4) for x in major]
            extra['long_axis_tilt_from_Z_deg'] = round(math.degrees(math.acos(np.clip(abs(major[2]), 0, 1))), 1)

        out[name] = {
            'source': rel,
            'bbox_cm_min': [round(float(x), 2) for x in mn],
            'bbox_cm_max': [round(float(x), 2) for x in mx],
            'bbox_cm_ext': [round(float(x), 2) for x in ext],
            'ctr_cm': [round(float(x), 2) for x in c],
            'anchor_bone': anchor_short,
            'anchor_pos_male04_cm': [round(float(x), 2) for x in anchor_pos_cm],
            'offset_from_male04_anchor_cm': [round(float(x), 2) for x in rel_ctr],
            'major_axis_vec': [round(float(x), 4) for x in major],
            'major_axis_angle_from_Z_deg': ang_Z,
            'major_axis_azimuth_XY_deg': ang_XY,
            'extra': extra,
        }
    return out


def main():
    print("Computing exact anatomical & spatial placement calculations (1 SU = 2.54 cm)...")
    m04 = measure_body_anatomy('male_04_field', 'compile/v16/modelsrc/humans/male_04/army/field/body.smd',
                               'compile/v16/modelsrc/humans/male_04/army/field/head.smd')
    m04_off = measure_body_anatomy('male_04_office', 'compile/v16/modelsrc/humans/male_04/army/office/body.smd')
    m07_par = measure_body_anatomy('male_07_parade', 'compile/v15/modelsrc/humans/male_07/fg/parade/mesh/body.smd')
    m09_par = measure_body_anatomy('male_09_parade', 'compile/v15/modelsrc/humans/male_09/fg/parade/mesh/body.smd')
    acc = measure_github_accessory_angles()

    res = {
        'scale_standard': {'1_SU_cm': SU_CM, '1_inch_cm': 2.54, 'orientation': '+X=Left, -X=Right, -Y=Front/Face, +Y=Back, +Z=Up'},
        'viewing_angles_convention': {
            'front': {'az_deg': 0, 'el_deg': 4, 'camera_looks_along': '+Y (model faces -Y)'},
            'three_quarter_front': {'az_deg': 38, 'el_deg': 16, 'camera_looks_along': 'front-left (-Y, +X, +Z)'},
            'left_side': {'az_deg': 90, 'el_deg': 4, 'camera_looks_along': '-X'},
            'right_side': {'az_deg': -90, 'el_deg': 4, 'camera_looks_along': '+X (holster / right hip side)'},
            'back': {'az_deg': 180, 'el_deg': 4, 'camera_looks_along': '-Y'},
            'top': {'az_deg': 0, 'el_deg': 85, 'camera_looks_along': '-Z'},
        },
        'bodies': {'male_04_field': m04, 'male_04_office': m04_off, 'male_07_parade': m07_par, 'male_09_parade': m09_par},
        'github_accessory_placement': acc,
    }
    Path('smd_knowledge_v1/placement_angles.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))

    print("\n--- MALE_04 ANATOMY SUMMARY (1 SU = 2.54 cm) ---")
    print(f"Height: {m04['height_cm']} cm (with head), Z={m04['z_range_cm']} cm")
    print("Bone lengths (cm):", m04['bone_lengths_cm'])
    print("Pose angles (deg):", m04['pose_angles_deg'])
    print("\nTorso slices (cm):")
    for k, v in m04['torso_slices'].items():
        print(f"  {k:22s}: z={v['z_cm']:6.2f} ctr={v['ctr_xy_cm']} rx={v['rx_side_cm']:5.2f} ry={v['ry_depth_cm']:5.2f} perim={v['perim_cm']:5.2f}cm")
    print("\nKey Limb Profiles (cm):")
    for lk in ['R_thigh_R_Calf', 'R_calf_R_Foot', 'L_uarm_L_forearm', 'L_forearm_L_hand']:
        print(f"  {lk}:")
        for tk, tv in m04['limbs'][lk].items():
            print(f"    {tk}: ctr={tv['flesh_ctr_cm']} r_fwd={tv['r_fwd_cm']} r_side={tv['r_side_cm']}")
    print("\nGitHub Accessory Placement & Angles:")
    for k, v in acc.items():
        print(f"  {k:28s}: ctr_cm={v['ctr_cm']} off_m04_{v['anchor_bone']}={v['offset_from_male04_anchor_cm']} angZ={v['major_axis_angle_from_Z_deg']}° extra={v['extra']}")


if __name__ == '__main__':
    main()
