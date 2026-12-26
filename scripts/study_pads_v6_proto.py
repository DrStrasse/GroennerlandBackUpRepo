"""Prototype: alta_style knee_R + elbow_L pads vs real AltaCONTOUR construction.
Renders isolation/on-body tiles to /tmp/v6proto/. Run: /tmp/venv/bin/python scripts/study_pads_v6_proto.py"""
import sys, math
sys.path.insert(0, 'scripts')
from pathlib import Path
import numpy as np
from PIL import Image
import smd_geomlib as G
import smd_io_v26 as S
import build_training_gear_v3 as B

OUT = Path('/tmp/v6proto'); OUT.mkdir(parents=True, exist_ok=True)
TEX = Path('training_gear_v5/materials')

def focus_bounds(pts_cm, az_deg, el_deg, pad_cm):
    a, e = math.radians(az_deg), math.radians(el_deg)
    cam = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    fwd = -cam
    right = np.cross(fwd, [0.0, 0.0, 1.0]); n = np.linalg.norm(right)
    right = right / n if n > 1e-9 else np.array([1.0, 0.0, 0.0])
    up = np.cross(right, fwd); up /= max(np.linalg.norm(up), 1e-9)
    P = np.asarray(pts_cm, dtype=np.float64).reshape(-1, 3)
    u, v = P @ right, P @ up
    return (float(u.min()) - pad_cm, float(u.max()) + pad_cm, float(v.min()) - pad_cm, float(v.max()) + pad_cm)

def pts_of_smd(smd_d):
    return np.array([[[float(v[1]), float(v[2]), float(v[3])] for v in t[1]] for t in smd_d['triangles']], dtype=np.float64) * 2.54

def main():
    mats = B.make_special_textures(TEX)
    tex = B.load_tex_images(mats)
    body = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/office/body.smd')
    arr_body = B.smd_dict_to_arrays(body.smd, {}, {'_default': (92, 102, 118)})
    jobs = [
        ('kneeR_alta', lambda: B.build_knee_pad_v3(body, side='R', detail=True, alta_style=True), 'R_leg'),
        ('elbowL_alta', lambda: B.build_elbow_pad_v3(body, side='L', detail=True, alta_style=True), 'L_arm'),
        ('kneeR_v5', lambda: B.build_knee_pad_v3(body, side='R', detail=True, alta_style=False), 'R_leg'),
    ]
    for name, fn, region in jobs:
        out = fn()
        builders = list(out[:3]) + [out[4]] if len(out) == 5 else list(out)
        smd = B.combine_with_ref(body.smd, builders)
        qa = G.run_strict_qa(smd, body_surface=body, check_clearance=True, clearance_region=region)
        print(f"{name}: PASS={qa['passed']} tris={qa['tris']} nm={qa['non_manifold_edges']} bnd={qa['boundary_edges']} "
              f"deg={qa['degenerate_tris']} vol={qa['volume_cm3']:+.1f} clr={qa['clearance_min_cm']:+.3f}")
        if not qa['passed']:
            for k in ('non_manifold_edges', 'boundary_edges', 'degenerate_tris', 'uv_out_of_range', 'bad_weights'):
                if k in qa and qa[k]:
                    print('  FAILTHINGS', k, qa[k])
        arr = B.smd_dict_to_arrays(smd, tex)
        P = pts_of_smd(smd).reshape(-1, 3)
        is_elbow = 'elbow' in name
        views = [('front', 180 if is_elbow else 0, 10), ('back', 0 if is_elbow else 180, 10),
                 ('side', 90, 8), ('q34', 38 if not is_elbow else 218, 14)]
        for vn, az, el in views:
            B.render_scene_ortho([arr], az, el, (520, 520), ss=2, bg=(28, 33, 42)).save(OUT / f'{name}_iso_{vn}.jpg', quality=92)
            bnd = focus_bounds(P, az, el, 6.0)
            B.render_scene_ortho([arr_body, arr], az, el, (520, 520), ss=2, bg=(28, 33, 42), bounds_override=bnd).save(
                OUT / f'{name}_body_{vn}.jpg', quality=92)
        print('  renders saved', name)

if __name__ == '__main__':
    main()
