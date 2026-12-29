"""v13c: (1) pseudonormal sign for signed_clearance_cm region='all' (interpolated
angle-weighted vertex normals at the closest point — robust at pelvis crest and
shoulder ridge where single-face signs and ray parity fail); (2) two-pass push-out
in LC-2 suspenders so grazing side verts at slope breaks also reach >=0.34 cm."""
import pathlib

P = pathlib.Path('scripts/smd_geomlib.py'); s = P.read_text()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80])
    s = s.replace(old, new)

# --- njit closest tri + barycentric, cloned from point_to_mesh_signed_dist regions ---
rep("""@njit(cache=False)
def point_to_mesh_unsigned_dist(pts, tris):""",
"""@njit(cache=False)
def closest_tri_bary(pts, tris):
    \"\"\"Closest point on mesh per point + winning triangle index + barycentric coords.\"\"\"
    n_pts = pts.shape[0]; n_tris = tris.shape[0]
    Q = np.empty((n_pts, 3), dtype=np.float64)
    TID = np.empty(n_pts, dtype=np.int64)
    BAR = np.empty((n_pts, 3), dtype=np.float64)
    for i in range(n_pts):
        px, py, pz = pts[i, 0], pts[i, 1], pts[i, 2]
        best_d2 = 1e18; best_j = 0
        bq0 = bq1 = bq2 = 0.0; bb0, bb1, bb2 = 1.0, 0.0, 0.0
        for j in range(n_tris):
            ax, ay, az = tris[j, 0, 0], tris[j, 0, 1], tris[j, 0, 2]
            bx, by, bz = tris[j, 1, 0], tris[j, 1, 1], tris[j, 1, 2]
            cx, cy, cz = tris[j, 2, 0], tris[j, 2, 1], tris[j, 2, 2]
            abx, aby, abz = bx - ax, by - ay, bz - az
            acx, acy, acz = cx - ax, cy - ay, cz - az
            apx, apy, apz = px - ax, py - ay, pz - az
            d1 = abx * apx + aby * apy + abz * apz
            d2 = acx * apx + acy * apy + acz * apz
            if d1 <= 0.0 and d2 <= 0.0:
                qx, qy, qz = ax, ay, az; w0, w1, w2 = 1.0, 0.0, 0.0
            else:
                bpx, bpy, bpz = px - bx, py - by, pz - bz
                d3 = abx * bpx + aby * bpy + abz * bpz
                d4 = acx * bpx + acy * bpy + acz * bpz
                if d3 >= 0.0 and d4 <= d3:
                    qx, qy, qz = bx, by, bz; w0, w1, w2 = 0.0, 1.0, 0.0
                else:
                    vc = d1 * d4 - d3 * d2
                    if vc <= 0.0 and d1 >= 0.0 and d3 <= 0.0:
                        v = d1 / (d1 - d3)
                        qx, qy, qz = ax + v * abx, ay + v * aby, az + v * abz; w0, w1, w2 = 1.0 - v, v, 0.0
                    else:
                        cpx, cpy, cpz = px - cx, py - cy, pz - cz
                        d5 = abx * cpx + aby * cpy + abz * cpz
                        d6 = acx * cpx + acy * cpy + acz * cpz
                        if d6 >= 0.0 and d5 <= d6:
                            qx, qy, qz = cx, cy, cz; w0, w1, w2 = 0.0, 0.0, 1.0
                        else:
                            vb = d5 * d2 - d1 * d6
                            if vb <= 0.0 and d2 >= 0.0 and d6 <= 0.0:
                                w = d2 / (d2 - d6)
                                qx, qy, qz = ax + w * acx, ay + w * acy, az + w * acz; w0, w1, w2 = 1.0 - w, 0.0, w
                            else:
                                va = d3 * d6 - d5 * d4
                                if va <= 0.0 and (d4 - d3) >= 0.0 and (d5 - d6) >= 0.0:
                                    w = (d4 - d3) / ((d4 - d3) + (d5 - d6))
                                    qx, qy, qz = bx + w * (cx - bx), by + w * (cy - by), bz + w * (cz - bz); w0, w1, w2 = 0.0, 1.0 - w, w
                                else:
                                    denom = 1.0 / (va + vb + vc)
                                    v = vb * denom; w = vc * denom
                                    qx, qy, qz = ax + abx * v + acx * w, ay + aby * v + acy * w, az + abz * v + acz * w; w0, w1, w2 = 1.0 - v - w, v, w
            dx, dy, dz = px - qx, py - qy, pz - qz
            d2_val = dx * dx + dy * dy + dz * dz
            if d2_val < best_d2:
                best_d2 = d2_val; best_j = j
                bq0, bq1, bq2 = qx, qy, qz; bb0, bb1, bb2 = w0, w1, w2
        Q[i, 0], Q[i, 1], Q[i, 2] = bq0, bq1, bq2
        TID[i] = best_j
        BAR[i, 0], BAR[i, 1], BAR[i, 2] = bb0, bb1, bb2
    return Q, TID, BAR


def _vertex_pseudonormals(tris):
    \"\"\"Angle-weighted welded vertex normals per triangle corner, shape (T,3,3),
    following the outward orientation of `tris`.\"\"\"
    T = tris.shape[0]
    fn = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    fl = np.linalg.norm(fn, axis=1, keepdims=True); fl[fl < 1e-12] = 1e12
    fn = fn / fl
    A, B, C = tris[:, 0], tris[:, 1], tris[:, 2]
    def _ang(u, v):
        cc = np.einsum('ij,ij->i', u, v) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1), 1e-12)
        return np.arccos(np.clip(cc, -1.0, 1.0))
    wts = np.stack([_ang(B - A, C - A), _ang(C - B, A - B), _ang(A - C, B - C)], axis=1).reshape(-1)
    V = tris.reshape(-1, 3)
    _, inv = np.unique(np.round(V * 200.0).astype(np.int64), axis=0, return_inverse=True)
    acc = np.zeros((int(inv.max()) + 1, 3))
    np.add.at(acc, inv, np.repeat(fn, 3, axis=0) * wts[:, None])
    acc /= np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-12)
    return acc[inv].reshape(T, 3, 3)


@njit(cache=False)
def point_to_mesh_unsigned_dist(pts, tris):""")

# --- 'all' branch: pseudonormal sign ---
rep("""            # Exact unsigned distance + robust parity sign (nearest-normal signs fail
            # at pelvis/shoulder creases; parity does not).
            inside = _ray_parity_inside(pts, self.tris_all)
            return np.where(inside, -ud_all, ud_all)""",
"""            # Exact unsigned distance + pseudonormal sign at the closest point
            # (interpolated angle-weighted vertex normals): robust at pelvis crest
            # and shoulder ridge where single-face signs fail.
            _q, _tidx, _bary = closest_tri_bary(pts, self.tris_all)
            _VN = _vertex_pseudonormals(self.tris_all)
            _pn = np.einsum('ni,nij->nj', _bary, _VN[_tidx])
            _pn /= np.maximum(np.linalg.norm(_pn, axis=1, keepdims=True), 1e-12)
            _sgn = np.einsum('ij,ij->i', pts - _q, _pn) >= 0
            return np.where(_sgn, ud_all, -ud_all)""")

# --- two-pass push-out in suspenders ---
i0 = s.index("    # Final push-out:")
i1 = s.index("\n    return parts", i0)
new_block = """    # Final push-out (2 passes): lift any vertex lying <0.34 cm along its closest face
    # normal (slope-break chord cutting / crease projections / grazing side verts) to
    # exactly 0.34. Deterministic in position: coincident verts move identically.
    for _pass in range(2):
        for _pi in range(len(parts)):
            _sn, _P, _U = parts[_pi]
            _V = _P.reshape(-1, 3)
            _ud = point_to_mesh_unsigned_dist(_V, bod.tris_all)
            _cand = np.where(_ud < 0.85)[0]
            if len(_cand) == 0:
                continue
            _uniq, _inv = np.unique(_V[_cand], axis=0, return_inverse=True)
            _fix = {}
            for _ui in range(len(_uniq)):
                _p = _uniq[_ui]
                _q, _ti = mesh_closest_point_full(bod.tris_all, _p)
                _fv = bod.tris_all[_ti]
                _nq = np.cross(_fv[1] - _fv[0], _fv[2] - _fv[0])
                _nq = _nq / max(np.linalg.norm(_nq), 1e-12)
                if float(np.dot(_p - _q, _nq)) < 0.34:
                    _fix[_ui] = _q + _nq * 0.34
            if _fix:
                _new = _V.copy()
                for _ci, _ui in enumerate(_inv):
                    if _ui in _fix:
                        _new[_cand[_ci]] = _fix[_ui]
                parts[_pi] = (_sn, _new.reshape(_P.shape), _U)"""
s = s[:i0] + new_block + s[i1:]
P.write_text(s)
print('v13c geom OK')

# generator: suspenders QA region back to 'all' (pseudonormal sign now robust)
Q = pathlib.Path('scripts/make_v13_from_v12.py'); t = Q.read_text()
for a, b in [("'susp_v13x', _sus_mat), 'torso'", "'susp_v13x', _sus_mat), 'all'"),
             ("_xqa(x_sus_b, 'torso')", "_xqa(x_sus_b, 'all')")]:
    assert t.count(a) == 1, a[:60]
    t = t.replace(a, b)
Q.write_text(t); print('generator regions -> all OK')
