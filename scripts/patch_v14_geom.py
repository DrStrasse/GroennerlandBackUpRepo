"""v14 patch (user 2026-12-30): small elements must not overlap/cut/float.
1) Armband applique: ribbon strokes (overlapping at every joint/crossing) -> single-mesh
   outline solids (shapely union of stroke rectangles -> earcut -> extrude onto band),
   perimeter stitch along inset outline. MP / cross / diamond+dot / GUIDE / panel MP.
2) Radio prc148_radio_v11: reseat keys/ALT/screws/nameplate INTO faceplate (were floating
   0.05-0.08cm), LCD screen recessed below bezel front (was proud), speaker slots proud
   only 0.03, screw slots proud 0.01, back screws embedded, PTT/guards/cap seated on
   bumper front face (were passing through), knurl ribs trimmed to straight section.
3) military_frame_buckle: single prong -> twin prongs flush with rails.
4) Pouch: front panel seam columns start above hem row (corner dash overlap fix).
"""
import pathlib

P = pathlib.Path('scripts/smd_geomlib.py')
s = P.read_text()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

# ---------- 1) armband applique helpers (insert before ribbon_letter) ----------
helpers = '''    # ---- v14: single-mesh outline applique (union of stroke rectangles -> earcut -> extrude) ----
    def _seg_rect(a_, b_, s_):
        from shapely.geometry import Polygon as _SP
        _dx, _dy = b_[0] - a_[0], b_[1] - a_[1]
        _L = math.hypot(_dx, _dy)
        if _L < 1e-9:
            return None
        _nx, _ny = -_dy / _L * s_ / 2, _dx / _L * s_ / 2
        return _SP([(a_[0] + _nx, a_[1] + _ny), (b_[0] + _nx, b_[1] + _ny),
                    (b_[0] - _nx, b_[1] - _ny), (a_[0] - _nx, a_[1] - _ny)])

    def _glyph_polys(text, H_total, stroke, cy=0.0):
        from shapely.ops import unary_union as _uu
        Hc = H_total - stroke
        gap_t = 0.16 * H_total
        total_w = sum(ADV[ch_] * H_total for ch_ in text) + gap_t * (len(text) - 1)
        pen = -total_w / 2
        out_polys = []
        for ch_ in text:
            rects = []
            for poly_ in GLYPH[ch_]:
                pts_l = [(pen + px * Hc + ADV[ch_] * H_total / 2, py * Hc + cy) for px, py in poly_]
                for a__, b__ in zip(pts_l[:-1], pts_l[1:]):
                    _r = _seg_rect(a__, b__, stroke)
                    if _r is not None:
                        rects.append(_r)
            out_polys.append(_uu(rects))
            pen += ADV[ch_] * H_total + gap_t
        return out_polys

    def _applique_solid(poly_, extra_base, thick_r, mat_, subname):
        import mapbox_earcut as _ec
        _geoms = [poly_] if poly_.geom_type == 'Polygon' else list(poly_.geoms)
        _P_all, _U_all = [], []
        for _g in _geoms:
            if _g.is_empty:
                continue
            _rings = [[(float(x_), float(y_)) for x_, y_ in _g.exterior.coords[:-1]]]
            for _ri in _g.interiors:
                _rings.append([(float(x_), float(y_)) for x_, y_ in _ri.coords[:-1]])
            _V2, _ring_ends, _loops = [], [], []
            for _ring in _rings:
                _s0 = len(_V2)
                _loops.append(list(range(_s0, _s0 + len(_ring))))
                _V2.extend(_ring)
                _ring_ends.append(len(_V2))
            _idx = _ec.triangulate_float64(np.asarray(_V2, dtype=np.float64), np.asarray(_ring_ends, dtype=np.uint32))
            _T2 = [(int(_idx[_i]), int(_idx[_i + 1]), int(_idx[_i + 2])) for _i in range(0, len(_idx), 3)]
            for _sub in range(2):
                _Vold = _V2
                _emap = {}
                _Vnew = list(_Vold)
                def _mid(_i, _j, _Vold=_Vold, _emap=_emap, _Vnew=_Vnew):
                    _k = (_i, _j) if _i < _j else (_j, _i)
                    _m = _emap.get(_k)
                    if _m is None:
                        _m = len(_Vnew)
                        _emap[_k] = _m
                        _Vnew.append(((_Vold[_i][0] + _Vold[_j][0]) * 0.5, (_Vold[_i][1] + _Vold[_j][1]) * 0.5))
                    return _m
                _Tnew = []
                for _a, _b, _c in _T2:
                    _mab, _mbc, _mca = _mid(_a, _b), _mid(_b, _c), _mid(_c, _a)
                    _Tnew.append((_a, _mab, _mca)); _Tnew.append((_mab, _b, _mbc))
                    _Tnew.append((_mca, _mbc, _c)); _Tnew.append((_mab, _mbc, _mca))
                _Lnew = []
                for _lp in _loops:
                    _nl = []
                    for _i in range(len(_lp)):
                        _a = _lp[_i]; _b = _lp[(_i + 1) % len(_lp)]
                        _nl.append(_a); _nl.append(_mid(_a, _b))
                    _Lnew.append(_nl)
                _V2, _T2, _loops = _Vnew, _Tnew, _Lnew
            _lx = np.array([v[0] for v in _V2]); _ly = np.array([v[1] for v in _V2])
            _u0, _u1 = float(_lx.min()), float(_lx.max()); _v0, _v1 = float(_ly.min()), float(_ly.max())
            _du = max(_u1 - _u0, 1e-6); _dv = max(_v1 - _v0, 1e-6)
            def _map3(_extra):
                _out = np.zeros((len(_V2), 3))
                for _i in range(len(_V2)):
                    _t, _z = to_sz(float(_lx[_i]), float(_ly[_i]))
                    _out[_i] = surfP(_t, _z, _extra)
                return _out
            _Pb = _map3(extra_base); _Pt = _map3(extra_base + thick_r)
            _Pt3, _Ut3 = [], []
            def _uv2(_i):
                return [(_lx[_i] - _u0) / _du, (_ly[_i] - _v0) / _dv]
            for _a, _b, _c in _T2:
                _Pt3.append([_Pt[_a], _Pt[_b], _Pt[_c]]); _Ut3.append([_uv2(_a), _uv2(_b), _uv2(_c)])
            for _a, _b, _c in _T2:
                _Pt3.append([_Pb[_a], _Pb[_c], _Pb[_b]]); _Ut3.append([_uv2(_a), _uv2(_c), _uv2(_b)])
            for _lp in _loops:
                for _i in range(len(_lp)):
                    _a = _lp[_i]; _b = _lp[(_i + 1) % len(_lp)]
                    _Pt3.append([_Pb[_a], _Pb[_b], _Pt[_b]]); _Ut3.append([_uv2(_a), _uv2(_b), _uv2(_b)])
                    _Pt3.append([_Pb[_a], _Pt[_b], _Pt[_a]]); _Ut3.append([_uv2(_a), _uv2(_b), _uv2(_a)])
            _P_arr = np.array(_Pt3); _U_arr = np.array(_Ut3)
            _vol = float(np.einsum('ij,ij->', _P_arr[:, 0, :], np.cross(_P_arr[:, 1, :], _P_arr[:, 2, :])).sum() / 6.0)
            if _vol < 0:
                _P_arr = _P_arr[:, [0, 2, 1], :]; _U_arr = _U_arr[:, [0, 2, 1], :]
            _P_all.append(_P_arr); _U_all.append(_U_arr)
        if not _P_all:
            return []
        return [(mat_, subname, np.concatenate(_P_all, axis=0), np.concatenate(_U_all, axis=0))]

    def _applique_stitch(poly_, extra_top, stitch_mat_, subname, inset):
        _geoms = [poly_] if poly_.geom_type == 'Polygon' else list(poly_.geoms)
        _out = []
        for _g in _geoms:
            if _g.is_empty:
                continue
            _ins = _g.buffer(-inset)
            _sgs = [_ins] if _ins.geom_type == 'Polygon' else (list(_ins.geoms) if not _ins.is_empty else [])
            for _sg in _sgs:
                if _sg.is_empty or _sg.area < 0.05:
                    continue
                _ring = [(float(x_), float(y_)) for x_, y_ in _sg.exterior.coords[:-1]]
                _dense = []
                for _i in range(len(_ring)):
                    _a = _ring[_i]; _b = _ring[(_i + 1) % len(_ring)]
                    _seg = math.hypot(_b[0] - _a[0], _b[1] - _a[1])
                    _ns = max(1, int(math.ceil(_seg / 0.4)))
                    for _k in range(_ns):
                        _dense.append((_a[0] + (_b[0] - _a[0]) * _k / _ns, _a[1] + (_b[1] - _a[1]) * _k / _ns))
                _dense.append(_dense[0])
                _out.extend(_stitch_dashes(_dense, 0.0, extra_top, stitch_mat_, subname))
        return _out

    def _text_applique(text, H_total, stroke, mat_, subname, cy=0.0, extra=None, stitch=None):
        _ex = ro_base - 0.05 if extra is None else extra
        _inset = min(0.30, 0.32 * stroke)
        for _pl in _glyph_polys(text, H_total, stroke, cy=cy):
            parts.extend(_applique_solid(_pl, _ex, 0.14, mat_, subname))
            if stitch:
                parts.extend(_applique_stitch(_pl, _ex + 0.14 - 0.035, stitch, subname + '_st', _inset))

'''
rep("    def ribbon_letter(pts_l, width_r, mat, subname, cy=0.0, extra=None, thick_r=0.14, stitch=None):",
    helpers + "    def ribbon_letter(pts_l, width_r, mat, subname, cy=0.0, extra=None, thick_r=0.14, stitch=None):")

# ---------- 1b) symbol block: ribbons -> outline solids ----------
old_sym = """    # ---- applique symbols (exact TOTAL sizes) ----
    if symbol == 'MP' and not panel_mat:
        text_ribbons('MP', 6.35, 1.27, symbol_mat, 'applique_mp', stitch=stitch_mat)
    elif symbol == 'cross':
        # one-piece red felt Geneva cross: overall 6.4cm (~63% of band, worn photos), arm 2.13cm
        Ov, Aw = 3.2, 2.13
        ribbon_letter([(0, -Ov), (0, Ov)], Aw, symbol_mat, 'applique_cross', stitch=None)
        ribbon_letter([(-Ov, 0), (Ov, 0)], Aw, symbol_mat, 'applique_cross', extra=ro_base - 0.03, stitch=None)
        if stitch_mat:
            ha, hf, d_ = Aw / 2, Ov, 0.18
            poly = [(-ha + d_, hf - d_), (ha - d_, hf - d_), (ha - d_, ha - d_), (hf - d_, ha - d_),
                    (hf - d_, -ha + d_), (ha - d_, -ha + d_), (ha - d_, -hf + d_), (-ha + d_, -hf + d_),
                    (-ha + d_, -ha + d_), (-hf + d_, -ha + d_), (-hf + d_, ha - d_), (-ha + d_, ha - d_),
                    (-ha + d_, hf - d_)]
            dense_p = []
            for a_, b_ in zip(poly[:-1], poly[1:]):
                seg_len = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
                nseg = max(1, int(math.ceil(seg_len / 0.45)))
                for k in range(nseg):
                    dense_p.append((a_[0] + (b_[0] - a_[0]) * k / nseg, a_[1] + (b_[1] - a_[1]) * k / nseg))
            dense_p.append(poly[-1])
            parts.extend(_stitch_dashes(dense_p, 0.0, ro_base - 0.03 + 0.14 - 0.035, stitch_mat, 'applique_cross_st'))
    elif symbol == 'diamond':
        loop_d = [(0, 2.54), (2.05, 0), (0, -2.54), (-2.05, 0), (0, 2.54)]
        ribbon_letter(loop_d, 0.50, symbol_mat, 'applique_diamond', cy=8.0)
        if symbol2_mat:
            P_dc, U_dc = disc_part(surfP(theta_out, -8.0, ro_base + 0.03), radial(theta_out), u, 0.85, 0.18, n=18)
            parts.append((symbol2_mat, 'applique_disc', P_dc, U_dc))
            text_ribbons('GUIDE', 2.9, 0.52, symbol2_mat, 'applique_text', cy=3.2)
    if panel_mat:
        parts.extend(panel_patch(theta_out, 4.10 / r_mid, 4.8, ro_base - 0.04, panel_mat, 'id_panel'))
        if symbol == 'MP':
            text_ribbons('MP', 3.33, 0.62, symbol_mat, 'applique_mp', extra=ro_base + 0.11, stitch=None)"""
new_sym = """    # ---- applique symbols (exact TOTAL sizes; v14: single-mesh outline solids, no ribbon overlaps) ----
    if symbol == 'MP' and not panel_mat:
        _text_applique('MP', 6.35, 1.27, symbol_mat, 'applique_mp', stitch=stitch_mat)
    elif symbol == 'cross':
        # one-piece red felt Geneva cross: overall 6.4cm (~63% of band, worn photos), arm 2.13cm
        from shapely.ops import unary_union as _uu_cross
        from shapely.geometry import Polygon as _SPc
        Ov, Aw = 3.2, 2.13
        _cross_poly = _uu_cross([_SPc([(-Aw / 2, -Ov), (Aw / 2, -Ov), (Aw / 2, Ov), (-Aw / 2, Ov)]),
                                 _SPc([(-Ov, -Aw / 2), (Ov, -Aw / 2), (Ov, Aw / 2), (-Ov, Aw / 2)])])
        parts.extend(_applique_solid(_cross_poly, ro_base - 0.05, 0.14, symbol_mat, 'applique_cross'))
        if stitch_mat:
            parts.extend(_applique_stitch(_cross_poly, ro_base - 0.05 + 0.14 - 0.035, stitch_mat, 'applique_cross_st', 0.30))
    elif symbol == 'diamond':
        from shapely.geometry import Polygon as _SPd, Point as _SPdPt
        _dia_outer = _SPd([(0, 10.54), (2.05, 8.0), (0, 5.46), (-2.05, 8.0)])
        _dia_ring = _dia_outer.difference(_dia_outer.buffer(-0.50, join_style=2))
        parts.extend(_applique_solid(_dia_ring, ro_base - 0.05, 0.14, symbol_mat, 'applique_diamond'))
        if symbol2_mat:
            _dot_poly = _SPdPt(0, 8.0).buffer(0.85, quad_segs=10)
            parts.extend(_applique_solid(_dot_poly, ro_base - 0.05, 0.14, symbol2_mat, 'applique_disc'))
            _text_applique('GUIDE', 2.9, 0.52, symbol2_mat, 'applique_text', cy=3.2)
    if panel_mat:
        parts.extend(panel_patch(theta_out, 4.10 / r_mid, 4.8, ro_base - 0.04, panel_mat, 'id_panel'))
        if symbol == 'MP':
            _text_applique('MP', 3.33, 0.62, symbol_mat, 'applique_mp', extra=ro_base + 0.11)"""
rep(old_sym, new_sym)

# ---------- 2) radio reseats ----------
rep("    fy = D * 0.5 + 0.30\n",
    "    fy = D * 0.5 + 0.30\n    _fp_front = D * 0.5 + 0.08 + 0.225  # v14: faceplate front face plane (all front smalls reseat on it)\n")
rep("beveled_box([0.0, fy, zs_], [4.7, 0.16, 0.24], bevel=0.06, n_corner=1)  # v11b: gaps between slots (touching faces welded -> nm)",
    "beveled_box([0.0, _fp_front + 0.03 - 0.08, zs_], [4.7, 0.16, 0.24], bevel=0.06, n_corner=1)  # v14: proud only 0.03 (reads as slot, no raised bar)")
rep("beveled_box([0.0, fy + 0.24, 4.85], [4.15, 0.14, 1.75], bevel=0.10, n_corner=2)",
    "beveled_box([0.0, fy + 0.08 + 0.14 - 0.03 - 0.07, 4.85], [4.15, 0.14, 1.75], bevel=0.10, n_corner=2)  # v14: screen recessed 0.03 below bezel front")
rep("beveled_box([xc_, fy + 0.30, zr_], [1.65, 0.50, 0.95], bevel=0.38, n_corner=3)",
    "beveled_box([xc_, _fp_front - 0.15 + 0.25, zr_], [1.65, 0.50, 0.95], bevel=0.38, n_corner=3)  # v14: keys embedded 0.15 (were floating 0.045)")
rep("disc_part([-1.85, fy + 0.30, 1.35], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0], 0.66, 0.44, n=18)",
    "disc_part([-1.85, _fp_front - 0.10 + 0.22, 1.35], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0], 0.66, 0.44, n=18)  # v14: ALT embedded 0.10")
rep("beveled_box([1.05, fy + 0.10, 1.35], [3.1, 0.22, 0.85], bevel=0.10, n_corner=2)",
    "beveled_box([1.05, _fp_front - 0.08 + 0.11, 1.35], [3.1, 0.22, 0.85], bevel=0.10, n_corner=2)  # v14: nameplate embedded 0.08")
rep("disc_part([scx_, fy + 0.16, scz_], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0], 0.27, 0.16, n=12)",
    "disc_part([scx_, _fp_front - 0.06 + 0.08, scz_], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0], 0.27, 0.16, n=12)  # v14: screw heads embedded 0.06 (were floating)")
rep("micro_box([scx_, fy + 0.25, scz_], [0.36, 0.08, 0.11], [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])",
    "micro_box([scx_, _fp_front - 0.06 + 0.16 + 0.01 - 0.04, scz_], [0.36, 0.08, 0.11], [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])  # v14: slot insert proud 0.01 only")
rep("disc_part([scx_, -D * 0.5 - 0.10, 6.35], [0.0, -1.0, 0.0], [1.0, 0.0, 0.0], 0.27, 0.16, n=12)",
    "disc_part([scx_, -D * 0.5 - 0.02, 6.35], [0.0, -1.0, 0.0], [1.0, 0.0, 0.0], 0.27, 0.16, n=12)  # v14: back screws embedded 0.06")
rep("micro_box([kx_ + 1.04 * math.cos(aa_), 1.04 * math.sin(aa_), 7.72], [0.34, 0.16, 1.15], [tan_k, rad_k, [0.0, 0.0, 1.0]])",
    "micro_box([kx_ + 1.04 * math.cos(aa_), 1.04 * math.sin(aa_), 7.70], [0.34, 0.16, 1.05], [tan_k, rad_k, [0.0, 0.0, 1.0]])  # v14: ribs end inside knob straight section")
rep("micro_box([kx_, 0.55, 8.48], [0.75, 0.20, 0.10], [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])",
    "micro_box([kx_, 0.55, 8.44], [0.75, 0.20, 0.10], [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])  # v14: indicator embedded 0.06")
rep("beveled_box([W * 0.53, 0.25, 4.6], [0.55, 2.0, 3.0], bevel=0.18, n_corner=2)",
    "beveled_box([W * 0.49 + 0.45, 0.25, 4.6], [0.55, 2.0, 3.0], bevel=0.18, n_corner=2)  # v14: PTT seated on bumper front face (was passing through)")
rep("beveled_box([W * 0.53, 0.25, gz_], [0.50, 2.3, 0.55], bevel=0.14, n_corner=2)",
    "beveled_box([W * 0.49 + 0.425, 0.25, gz_], [0.50, 2.3, 0.55], bevel=0.14, n_corner=2)  # v14: guards seated on bumper front face")
rep("disc_part([-W * 0.53, 0.25, 3.6], [-1.0, 0.0, 0.0], [0.0, 1.0, 0.0], 0.85, 0.32, n=16)",
    "disc_part([-(W * 0.49 + 0.265), 0.25, 3.6], [-1.0, 0.0, 0.0], [0.0, 1.0, 0.0], 0.85, 0.32, n=16)  # v14: cap seated on bumper front face")

# ---------- 3) buckle twin prongs ----------
rep("""    # Roller prong tongue resting across front (+Y) of center bar
    P, U = beveled_box([0.0, thick_cm * 0.45, -0.15], [bar_t * 0.72, 0.34, height_cm * 0.78], bevel=0.08, n_corner=2)
    parts.append(('buckle_prong', P, U))""",
"""    # v14: twin prongs hinged on the center bar front, fronts flush with the rails
    for _psx in (-1.0, 1.0):
        P, U = beveled_box([_psx * bar_t * 0.61, thick_cm * 0.5 - 0.13, -0.15],
                           [0.34, 0.26, height_cm * 0.74], bevel=0.06, n_corner=2)
        parts.append((f'buckle_prong_{1 if _psx > 0 else -1}', P, U))""")

# ---------- 4) pouch seam corner ----------
rep("        for z_ in np.arange(-5.15, -0.75, 1.15):",
    "        for z_ in np.arange(-4.6, -0.75, 1.15):  # v14: start above hem row (corner dash overlap fix)")

P.write_text(s)
print('geomlib patched')

# ---------- 5) belt builder patches ----------
P3 = pathlib.Path('scripts/build_training_gear_v3.py')
t = P3.read_text()

def rep3(old, new, n=1):
    global t
    assert t.count(old) == n, (t.count(old), old[:90])
    t = t.replace(old, new)

rep3("            dz = (0.5 * belt_w_cm + 0.24) * math.cos(a_l)",
     "            dz = (0.5 * belt_w_cm + 0.11) * math.cos(a_l)  # v14: keeper loop inner face kisses strap edge (was 0.13 float)")
rep3("            dr = (0.5 * thick + 0.22) * math.sin(a_l)",
     "            dr = (0.5 * thick + 0.08) * math.sin(a_l)  # v14: keeper loop inner face 0.02 off strap face")
rep3("    p_bk, u_bk = belt_pt(ang_f, extra_r=0.5 * thick + 0.52)",
     "    p_bk, u_bk = belt_pt(ang_f, extra_r=0.5 * thick + 0.38)  # v14: buckle frame back kisses strap outer face")
rep3("        p_e, u_r = belt_pt(a_e, extra_r=0.5 * thick + 0.52)",
     "        p_e, u_r = belt_pt(a_e, extra_r=0.5 * thick + 0.35)  # v14: eyelets embedded 0.06 into tongue (were floating 0.11)")
rep3("        P_h, U_h = G.disc_part(p_e + u_r * 0.13, u_r, np.array([-math.sin(a_e), math.cos(a_e), 0.0]), 0.17, 0.07, n=12)",
     "        P_h, U_h = G.disc_part(p_e + u_r * 0.085, u_r, np.array([-math.sin(a_e), math.cos(a_e), 0.0]), 0.17, 0.07, n=12)  # v14: hole disc face ~flush with eyelet front")
rep3("            P_r, U_r = G.disc_part(p_k2 + u_k2 * 0.58, u_k2, tan_k2, 0.27, 0.26, n=14)",
     "            P_r, U_r = G.disc_part(p_k2 + u_k2 * 0.47, u_k2, tan_k2, 0.27, 0.26, n=14)  # v14: rivet reseated on tightened keeper")
old_st = """        for sz in (-1.0, 1.0):
            for k_d, a_deg in enumerate(range(-180, 180, 12)):
                a_d = math.radians(a_deg)
                p_d, u_d = belt_pt(a_d, extra_r=0.5 * thick + 0.02)
                tan_d = np.array([-math.sin(a_d), math.cos(a_d), 0.0])
                c_d = p_d + np.array([0.0, 0.0, sz * (0.5 * belt_w_cm - 0.55)])
                P_d, U_d = G.micro_box(c_d, [1.15, 0.16, 0.34], [tan_d, u_d, np.array([0.0, 0.0, 1.0])])
                b_leather.add_solid(P_d, U_d, bone='ValveBiped.Bip01_Pelvis', sub_name=f'belt_stitch_{int(sz)}_{k_d}')"""
new_st = """        # v14: realistic stitch pitch ~1.55cm placed by arc length (was 12deg ~ 10cm sparse ticks)
        _thd = np.linspace(-math.pi, math.pi, 1441)
        _ring_pts = np.array([belt_pt(float(_a))[0] for _a in _thd])
        _cum = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(_ring_pts, axis=0), axis=1))])
        _stitch_angs = np.interp(np.arange(0.0, float(_cum[-1]), 1.55), _cum, _thd)
        for sz in (-1.0, 1.0):
            for k_d, a_d in enumerate(_stitch_angs):
                a_d = float(a_d)
                p_d, u_d = belt_pt(a_d, extra_r=0.5 * thick + 0.02)
                tan_d = np.array([-math.sin(a_d), math.cos(a_d), 0.0])
                c_d = p_d + np.array([0.0, 0.0, sz * (0.5 * belt_w_cm - 0.55)])
                P_d, U_d = G.micro_box(c_d, [0.9, 0.16, 0.34], [tan_d, u_d, np.array([0.0, 0.0, 1.0])])
                b_leather.add_solid(P_d, U_d, bone='ValveBiped.Bip01_Pelvis', sub_name=f'belt_stitch_{int(sz)}_{k_d}')"""
rep3(old_st, new_st)
rep3("""        P_ro, U_ro = G.disc_part(p_bk + u_bk * 0.05, u_tan_bk, np.array([0.0, 0.0, 1.0]), 0.30, 3.6, n=14)
        b_steel.add_solid(P_ro, U_ro, bone='ValveBiped.Bip01_Pelvis', sub_name='belt_buckle_roller')""",
"""        # v14: floating roller disc removed (its cut ends hung visibly in the buckle windows)""")

P3.write_text(t)
print('belt builder patched')
