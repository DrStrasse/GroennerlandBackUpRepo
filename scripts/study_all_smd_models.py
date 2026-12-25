"""Comprehensive numerical study of ALL SMD models in GroennerlandBackUpRepo.

Scans all ~1600+ SMD files across the repository and measures:
1. Coordinate conventions, scales (SU, cm), forward direction (-Y vs +Y), signed volume.
2. Complete anatomical & FK skeleton atlas of male_04..male_09 + cyborgs + forces_source.
3. Detailed spatial placement, dimensions, proportions, bone binding, UV & material
   conventions of EVERY real gear/prop/headwear/accessory SMD in the repository.
4. Viewing angles, rest-pose angles, bone orientations, attachment conventions.
"""
from pathlib import Path
import sys, re, json, math, collections
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import smd_io_v26 as S

ROOT = Path('.')
SU_CM = 1.905  # Source Engine Hammer unit -> cm (0.75 inch)


def safe_read_smd(p):
    try:
        return S.read_smd(p)
    except Exception:
        return None


def fk_world(nodes, frame):
    """Exact Source SMD FK (Euler XYZ, radians)."""
    mats = {}
    order = []
    visited = set()

    def visit(b):
        if b in visited:
            return
        visited.add(b)
        name, par = nodes[b]
        if par >= 0 and par in nodes:
            visit(par)
        order.append(b)

    for b in sorted(nodes):
        visit(b)

    for b in order:
        name, par = nodes[b]
        vals = frame.get(b, [0.0] * 6)
        x, y, z, rx, ry, rz = vals[:6]
        cx, sx = math.cos(rx), math.sin(rx)
        cy, sy = math.cos(ry), math.sin(ry)
        cz, sz = math.cos(rz), math.sin(rz)
        Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
        Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
        Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
        R = Rz @ Ry @ Rx
        M = np.eye(4)
        M[:3, :3] = R
        M[:3, 3] = [x, y, z]
        if par >= 0 and par in mats:
            mats[b] = mats[par] @ M
        else:
            mats[b] = M
    return mats


def mesh_stats(d, su_cm=SU_CM):
    """Extract vertices, tris, bbox (SU & cm), signed volume, UV range, materials, bones, avg tri area."""
    if not d or not d['triangles']:
        return None
    nodes = d['nodes']
    tris_xyz = []
    verts_all = []
    uvs_all = []
    norms_all = []
    mats = collections.Counter()
    bones = collections.Counter()
    phys_tris = 0
    degen = 0
    area2_sum = 0.0
    vol6_sum = 0.0

    for m, vs in d['triangles']:
        mats[m] += 1
        pts = []
        for v in vs:
            # Vertex fields: bone px py pz nx ny nz u v [nb (bid bw)*]
            px, py, pz = float(v[1]), float(v[2]), float(v[3])
            pts.append([px, py, pz])
            verts_all.append([px, py, pz])
            if len(v) >= 9:
                norms_all.append([float(v[4]), float(v[5]), float(v[6])])
                uvs_all.append([float(v[7]), float(v[8])])
            else:
                phys_tris += 1
            for bid, bw in S.weights(v):
                if bid in nodes:
                    bones[nodes[bid][0]] += bw
        p0, p1, p2 = np.array(pts[0]), np.array(pts[1]), np.array(pts[2])
        cr = np.cross(p1 - p0, p2 - p0)
        a2 = float(np.linalg.norm(cr))
        area2_sum += a2
        if a2 < 1e-10:
            degen += 1
        vol6_sum += float(np.dot(p0, np.cross(p1, p2)))
        tris_xyz.append((p0, p1, p2))

    V = np.array(verts_all, dtype=np.float64)
    mn, mx = V.min(axis=0), V.max(axis=0)
    ctr = 0.5 * (mn + mx)
    ext = mx - mn
    tri_area_su2 = 0.5 * area2_sum
    area_cm2 = tri_area_su2 * (su_cm ** 2)
    vol_su3 = vol6_sum / 6.0
    vol_cm3 = vol_su3 * (su_cm ** 3)
    uv_info = None
    if uvs_all:
        U = np.array(uvs_all, dtype=np.float64)
        uv_mn, uv_mx = U.min(axis=0), U.max(axis=0)
        # Detect 16x16 palette tiling (all UVs tightly inside [0, 1])
        in_01 = bool(uv_mn.min() >= -1e-4 and uv_mx.max() <= 1.0001)
        tiles16 = set((int(np.floor(u * 16)), int(np.floor(v * 16))) for u, v in U[::max(1, len(U)//500)])
        uv_info = {
            'min': [round(float(x), 4) for x in uv_mn],
            'max': [round(float(x), 4) for x in uv_mx],
            'in_0_1': in_01,
            'n_16x16_tiles_sampled': len(tiles16),
            'top_16x16_tiles': sorted(collections.Counter((int(np.floor(u * 16)), int(np.floor(v * 16))) for u, v in U).most_common(5)),
        }

    # Unique vertices count (rounded 1e-4)
    uniq_v = len(set((round(float(x), 4), round(float(y), 4), round(float(z), 4)) for x, y, z in V))
    # Normalized bone distribution
    tot_bw = sum(bones.values()) or 1.0
    top_bones = [(b, round(w / tot_bw, 3)) for b, w in bones.most_common(6)]

    return {
        'n_tris': len(d['triangles']),
        'n_uniq_verts': uniq_v,
        'n_nodes': len(nodes),
        'degen_tris': degen,
        'phys_tris': phys_tris,
        'bbox_su_min': [round(float(x), 3) for x in mn],
        'bbox_su_max': [round(float(x), 3) for x in mx],
        'bbox_su_ext': [round(float(x), 3) for x in ext],
        'ctr_su': [round(float(x), 3) for x in ctr],
        'bbox_cm_min': [round(float(x * su_cm), 2) for x in mn],
        'bbox_cm_max': [round(float(x * su_cm), 2) for x in mx],
        'bbox_cm_ext': [round(float(x * su_cm), 2) for x in ext],
        'ctr_cm': [round(float(x * su_cm), 2) for x in ctr],
        'area_cm2': round(area_cm2, 2),
        'vol_cm3': round(vol_cm3, 2),
        'top_mats': mats.most_common(5),
        'top_bones': top_bones,
        'uv': uv_info,
    }


def main():
    all_smds = sorted(p for p in ROOT.rglob('*.smd') if '.git' not in p.parts)
    print(f"Scanning {len(all_smds)} SMD files across repository...")

    corpus_summary = collections.Counter()
    skel_types = collections.Counter()
    uv_modes = collections.Counter()
    vol_signs = collections.Counter()
    errors = 0
    phys_files = 0
    total_tris = 0
    total_verts = 0

    for p in all_smds:
        d = safe_read_smd(p)
        if d is None:
            errors += 1
            continue
        parts = p.parts
        grp = parts[0] if len(parts) > 1 else 'ROOT'
        corpus_summary[grp] += 1
        bnames = [n for n, _ in d['nodes'].values()]
        if any(b.startswith('ValveBiped.') for b in bnames):
            skel_types['ValveBiped'] += 1
        elif any('Bip01' in b or 'bip_' in b.lower() for b in bnames):
            skel_types['Bip01/custom_human'] += 1
        elif len(bnames) == 1 and bnames[0] in ('root', 'static_prop', 'polymsh'):
            skel_types['rigid_single_bone'] += 1
        else:
            skel_types['other_rig'] += 1

        if d['triangles']:
            total_tris += len(d['triangles'])
            v0 = d['triangles'][0][1][0]
            if len(v0) < 9:
                phys_files += 1
            else:
                try:
                    u, v = float(v0[7]), float(v0[8])
                    if 0.0 <= u <= 1.0 and 0.0 <= v <= 1.0:
                        uv_modes['first_vert_in_0_1'] += 1
                    else:
                        uv_modes['first_vert_outside_0_1'] += 1
                except Exception:
                    uv_modes['parse_err'] += 1

    print(f"Parse errors: {errors}, Physics/no-UV files: {phys_files}, Total triangles across repo: {total_tris:,}")
    print("Skeleton types:", dict(skel_types))
    print("UV distribution (first vert):", dict(uv_modes))

    # 1. ANATOMICAL ATLAS OF ALL DECOMPILED MALE BODIES (male_04..male_09)
    print("\n================ 1. MALE_04..MALE_09 ANATOMY & FK ATLAS ================")
    key_bones = [
        'ValveBiped.Bip01_Pelvis', 'ValveBiped.Bip01_Spine', 'ValveBiped.Bip01_Spine1',
        'ValveBiped.Bip01_Spine2', 'ValveBiped.Bip01_Spine4',
        'ValveBiped.Bip01_Neck1', 'ValveBiped.Bip01_Head1',
        'ValveBiped.Bip01_L_Clavicle', 'ValveBiped.Bip01_R_Clavicle',
        'ValveBiped.Bip01_L_UpperArm', 'ValveBiped.Bip01_R_UpperArm',
        'ValveBiped.Bip01_L_Forearm', 'ValveBiped.Bip01_R_Forearm',
        'ValveBiped.Bip01_L_Hand', 'ValveBiped.Bip01_R_Hand',
        'ValveBiped.Bip01_L_Thigh', 'ValveBiped.Bip01_R_Thigh',
        'ValveBiped.Bip01_L_Calf', 'ValveBiped.Bip01_R_Calf',
        'ValveBiped.Bip01_L_Foot', 'ValveBiped.Bip01_R_Foot',
        'ValveBiped.Bip01_L_Toe0', 'ValveBiped.Bip01_R_Toe0',
    ]
    male_atlas = {}
    for mid in ['male04', 'male05', 'male06', 'male07', 'male08', 'male09']:
        bp = ROOT / 'decompiled' / f'{mid}_dec' / f'{mid[:5]}_{mid[5:]}.smd'
        if not bp.exists():
            # try body.smd in compile/v16
            cands = list((ROOT / 'compile' / 'v16' / 'modelsrc' / 'humans').rglob(f'*{mid[:5]}_{mid[5:]}/army/*/body.smd'))
            bp = cands[0] if cands else None
        if not bp or not bp.exists():
            print(f"  {mid}: not found")
            continue
        d = safe_read_smd(bp)
        ms = mesh_stats(d)
        mats = fk_world(d['nodes'], d['frames'][0])
        by_name = {d['nodes'][b][0]: mats[b][:3, 3] for b in mats}
        # Measure key anatomical dimensions in cm
        def dist_cm(a, b):
            return round(float(np.linalg.norm(by_name[a] - by_name[b]) * SU_CM), 2) if (a in by_name and b in by_name) else None
        # A-pose upper arm tilt angle from vertical (-Z) and forearm angle
        def arm_angles():
            if 'ValveBiped.Bip01_L_UpperArm' in by_name and 'ValveBiped.Bip01_L_Forearm' in by_name:
                sh, el, ha = by_name['ValveBiped.Bip01_L_UpperArm'], by_name['ValveBiped.Bip01_L_Forearm'], by_name['ValveBiped.Bip01_L_Hand']
                v1 = el - sh
                v2 = ha - el
                drop_deg = math.degrees(math.atan2(-v1[2], v1[0]))  # deg below horizontal (+X)
                from_vert_deg = math.degrees(math.atan2(v1[0], -v1[2]))  # deg away from -Z
                elbow_bend_deg = math.degrees(math.acos(np.clip(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2)), -1, 1)))
                return {'upper_arm_below_horiz_deg': round(drop_deg, 1), 'upper_arm_from_vert_deg': round(from_vert_deg, 1), 'elbow_bend_deg': round(elbow_bend_deg, 1)}
            return {}
        # Face direction check: eyeball vs head, toe vs foot
        face_dir = None
        for k in by_name:
            if 'eyeball' in k.lower() and 'r' in k.lower():
                if 'ValveBiped.Bip01_Head1' in by_name:
                    dv = by_name[k] - by_name['ValveBiped.Bip01_Head1']
                    face_dir = [round(float(x * SU_CM), 2) for x in dv]
                break
        toe_dir = None
        if 'ValveBiped.Bip01_L_Toe0' in by_name and 'ValveBiped.Bip01_L_Foot' in by_name:
            dv = by_name['ValveBiped.Bip01_L_Toe0'] - by_name['ValveBiped.Bip01_L_Foot']
            toe_dir = [round(float(x * SU_CM), 2) for x in dv]

        # Measure horizontal slices (elliptical cross-sections) of body mesh in cm
        V_cm = np.array([[float(v[1])*SU_CM, float(v[2])*SU_CM, float(v[3])*SU_CM] for _, vs in d['triangles'] for v in vs])
        slices = {}
        pelvis_z = float(by_name['ValveBiped.Bip01_Pelvis'][2] * SU_CM) if 'ValveBiped.Bip01_Pelvis' in by_name else 40.0
        for label, z_rel in [('lower_hip', -6.0), ('belt_waist', +6.0), ('chest_mid', +20.0)]:
            z0 = pelvis_z + z_rel
            sel = V_cm[np.abs(V_cm[:, 2] - z0) < 1.8]
            sel = sel[np.abs(sel[:, 0]) < 22.0]  # torso only (exclude hanging hands)
            if len(sel) > 10:
                mn, mx = sel.min(0), sel.max(0)
                ext = mx - mn
                ctr = 0.5 * (mn + mx)
                a_y = ext[1] / 2.0  # sagittal semi-axis (front-back)
                b_x = ext[0] / 2.0  # coronal semi-axis (left-right)
                h = ((a_y - b_x) / (a_y + b_x)) ** 2 if (a_y + b_x) > 0 else 0
                perim = math.pi * (a_y + b_x) * (1 + 3 * h / (10 + math.sqrt(max(0.0, 4 - 3 * h))))
                slices[label] = {
                    'z_cm': round(z0, 2),
                    'ctr_xy_cm': [round(float(ctr[0]), 2), round(float(ctr[1]), 2)],
                    'half_x_side_cm': round(float(b_x), 2),
                    'half_y_depth_cm': round(float(a_y), 2),
                    'perim_cm': round(perim, 2),
                }

        info = {
            'path': str(bp),
            'tris': ms['n_tris'],
            'nodes': ms['n_nodes'],
            'height_cm_zmin_zmax': [ms['bbox_cm_min'][2], ms['bbox_cm_max'][2]],
            'x_span_cm': [ms['bbox_cm_min'][0], ms['bbox_cm_max'][0]],
            'y_span_cm': [ms['bbox_cm_min'][1], ms['bbox_cm_max'][1]],
            'limb_lengths_cm': {
                'thigh_R': dist_cm('ValveBiped.Bip01_R_Thigh', 'ValveBiped.Bip01_R_Calf'),
                'calf_R': dist_cm('ValveBiped.Bip01_R_Calf', 'ValveBiped.Bip01_R_Foot'),
                'foot_R': dist_cm('ValveBiped.Bip01_R_Foot', 'ValveBiped.Bip01_R_Toe0'),
                'upper_arm_L': dist_cm('ValveBiped.Bip01_L_UpperArm', 'ValveBiped.Bip01_L_Forearm'),
                'forearm_L': dist_cm('ValveBiped.Bip01_L_Forearm', 'ValveBiped.Bip01_L_Hand'),
                'spine_pelvis_to_neck': dist_cm('ValveBiped.Bip01_Pelvis', 'ValveBiped.Bip01_Neck1'),
                'neck_to_head': dist_cm('ValveBiped.Bip01_Neck1', 'ValveBiped.Bip01_Head1'),
                'shoulder_width': dist_cm('ValveBiped.Bip01_L_UpperArm', 'ValveBiped.Bip01_R_UpperArm'),
                'hip_width': dist_cm('ValveBiped.Bip01_L_Thigh', 'ValveBiped.Bip01_R_Thigh'),
            },
            'apose_angles': arm_angles(),
            'eyeball_minus_head_cm': face_dir,
            'toe_minus_foot_cm': toe_dir,
            'key_joints_cm': {k.replace('ValveBiped.Bip01_', ''): [round(float(x * SU_CM), 2) for x in by_name[k]] for k in key_bones if k in by_name},
            'torso_slices_cm': slices,
        }
        male_atlas[mid] = info
        print(f"  {mid} ({bp.name}): {ms['n_tris']} tris, Z=[{ms['bbox_cm_min'][2]}, {ms['bbox_cm_max'][2]}] cm, "
              f"thigh={info['limb_lengths_cm']['thigh_R']} calf={info['limb_lengths_cm']['calf_R']} "
              f"uarm={info['limb_lengths_cm']['upper_arm_L']} farm={info['limb_lengths_cm']['forearm_L']} "
              f"shW={info['limb_lengths_cm']['shoulder_width']} apose={info['apose_angles']}")
        print(f"    face_dir(eyeball-Head1)={face_dir} toe_dir={toe_dir} slices={slices}")

    # 2. ALL 69 ROOT SMDs — SPATIAL PLACEMENT, SCALE, PROPORTIONS, MATERIALS, BONES
    print("\n================ 2. ALL 69 ROOT SMDs (SPATIAL & GEOMETRY AUDIT) ================")
    root_atlas = {}
    for p in sorted(ROOT.glob('*.smd')):
        d = safe_read_smd(p)
        ms = mesh_stats(d)
        if not ms:
            continue
        root_atlas[p.name] = ms
        print(f"  {p.name:34s} tris={ms['n_tris']:5d} uniqV={ms['n_uniq_verts']:4d} "
              f"ext_cm=({ms['bbox_cm_ext'][0]:5.1f},{ms['bbox_cm_ext'][1]:5.1f},{ms['bbox_cm_ext'][2]:5.1f}) "
              f"ctr_cm=({ms['ctr_cm'][0]:5.1f},{ms['ctr_cm'][1]:5.1f},{ms['ctr_cm'][2]:5.1f}) "
              f"vol={ms['vol_cm3']:8.1f} bones={[b for b,_ in ms['top_bones'][:2]]} mat={[m for m,_ in ms['top_mats'][:1]]}")

    # 3. DECOMPILED MALE04 ACCESSORIES (tunic, pants, hands, officer_gear, caps, epaulettes, gestapo_armor)
    print("\n================ 3. DECOMPILED MALE04_DEC ACCESSORIES ================")
    dec_atlas = {}
    for p in sorted((ROOT / 'decompiled' / 'male04_dec').glob('*.smd')):
        d = safe_read_smd(p)
        ms = mesh_stats(d)
        if not ms:
            continue
        dec_atlas[p.name] = ms
        print(f"  {p.name:34s} tris={ms['n_tris']:5d} uniqV={ms['n_uniq_verts']:4d} "
              f"ext_cm=({ms['bbox_cm_ext'][0]:5.1f},{ms['bbox_cm_ext'][1]:5.1f},{ms['bbox_cm_ext'][2]:5.1f}) "
              f"ctr_cm=({ms['ctr_cm'][0]:5.1f},{ms['ctr_cm'][1]:5.1f},{ms['ctr_cm'][2]:5.1f}) "
              f"bones={[b for b,_ in ms['top_bones'][:2]]} uv01={ms['uv']['in_0_1'] if ms['uv'] else None} "
              f"mat={[m for m,_ in ms['top_mats'][:2]]}")

    # 4. COMPILE/V16 HUMANS & CYBORGS & USER HOLSTER & FORCES_SOURCE
    print("\n================ 4. COMPILE/V16 KEY MODELS & CANONICAL ASSETS ================")
    v16_key = {}
    key_paths = [
        'compile/v16/modelsrc/humans/male_04/army/field/body.smd',
        'compile/v16/modelsrc/humans/male_04/army/field/head.smd',
        'compile/v16/modelsrc/humans/male_04/army/field/part_belt.smd',
        'compile/v16/modelsrc/humans/male_04/army/field/part_vest.smd',
        'compile/v16/modelsrc/humans/male_04/army/field/part_gear.smd',
        'compile/v16/modelsrc/humans/male_04/army/field/part_helmet.smd',
        'compile/v16/modelsrc/humans/male_04/army/office/body.smd',
        'compile/v16/modelsrc/humans/male_04/army/parade/body.smd',
        'compile/v16/modelsrc/humans/male_04/fg/office/body.smd',
        'compile/v16/modelsrc/humans/male_04/orpo/field/body.smd',
        'compile/v16/modelsrc/humans/male_04/sec/office/body.smd',
        'compile/v16/modelsrc/humans/male_07/army/field/body.smd',
        'compile/v16/modelsrc/humans/male_09/army/field/body.smd',
        'source_assets/user_holster/holster.smd',
    ]
    # Also find cyborg bodies & shoes & ranks
    for extra in sorted((ROOT / 'compile' / 'v16' / 'modelsrc').rglob('body.smd')):
        s = str(extra)
        if 'cyborg' in s.lower() or 'groenner' in s.lower():
            if s not in key_paths:
                key_paths.append(s)
    for rel in key_paths:
        p = ROOT / rel
        if not p.exists():
            continue
        d = safe_read_smd(p)
        ms = mesh_stats(d)
        if not ms:
            continue
        v16_key[rel] = ms
        print(f"  {rel:62s} tris={ms['n_tris']:5d} ext_cm=({ms['bbox_cm_ext'][0]:5.1f},{ms['bbox_cm_ext'][1]:5.1f},{ms['bbox_cm_ext'][2]:5.1f}) "
              f"ctr_cm=({ms['ctr_cm'][0]:5.1f},{ms['ctr_cm'][1]:5.1f},{ms['ctr_cm'][2]:5.1f}) "
              f"uv_tiles={ms['uv']['top_16x16_tiles'][:2] if ms['uv'] else None} mat={[m for m,_ in ms['top_mats'][:2]]}")

    # 5. SAVE COMPLETE JSON
    out_dir = Path('smd_knowledge_v1')
    out_dir.mkdir(exist_ok=True)
    (out_dir / 'corpus_survey.json').write_text(json.dumps({
        'total_smds': len(all_smds),
        'parse_errors': errors,
        'physics_files': phys_files,
        'total_tris': total_tris,
        'skeleton_types': dict(skel_types),
        'male_atlas': male_atlas,
        'root_atlas': root_atlas,
        'dec_atlas': dec_atlas,
        'v16_key': v16_key,
    }, indent=2, ensure_ascii=False))
    print("\nSaved smd_knowledge_v1/corpus_survey.json")


if __name__ == '__main__':
    main()
