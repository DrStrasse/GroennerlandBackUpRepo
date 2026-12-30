"""v15 patch (user 2026-12-30: 'progress exists, but still very crooked'):
Armband applique v14 still looked crude at macro: faceted top faces with crease lines
(esp. diagonal fold at P bowl/stem), chunky 0.14cm walls, stroke-buffer letterforms
(lopsided P counter, blobby M vertex). v15 fixes:
1) Designed typographic glyph outlines (unit polygons with proper counters/arcs) scaled
   to regulation TOTAL sizes — replaces centreline-buffer glyphs entirely.
2) Applique thickness 0.14 -> 0.10cm (flat felt, proud 0.05 over band).
3) Top-face subdivision x2 -> x3 so band curvature facets (~0.1cm) shade smoothly.
"""
import pathlib

P = pathlib.Path('scripts/smd_geomlib.py')
s = P.read_text()

# --- 1) replace _seg_rect + _glyph_polys block with designed outlines ---
i0 = s.index("    def _seg_rect(a_, b_, s_):")
i1 = s.index("    def _applique_solid(poly_, extra_base, thick_r, mat_, subname):")
new_block = '''    def _glyph_polys(text, H_total, stroke, cy=0.0):
        # v15: designed typographic outlines in unit space (height 1.0 incl. stroke),
        # scaled to the regulation TOTAL letter height. One clean ring per glyph
        # (holes for P/D counters, C+spur union for G) — no stroke buffers/ribbon joins.
        from shapely.geometry import Polygon as _SP
        from shapely.ops import unary_union as _uu
        st = stroke / H_total
        ADV15 = {'M': 0.80, 'P': 0.68, 'G': 0.74, 'U': 0.70, 'I': 0.30, 'D': 0.72, 'E': 0.62}

        def _arc(cx, cy_, rx, ry, a0, a1, n):
            return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
                     cy_ + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]

        def _glyph_unit(ch_):
            if ch_ == 'M':
                return _SP([(-0.36, -0.5), (-0.36, 0.5), (-0.36 + st, 0.5), (0, -0.06),
                            (0.36 - st, 0.5), (0.36, 0.5), (0.36, -0.5), (0.36 - st, -0.5),
                            (0, -0.06 - 1.35 * st), (-0.36 + st, -0.5)])
            if ch_ == 'P':
                _yt, _yb = 0.5 - st, -0.07 + st
                _outer = [(-0.31, -0.5), (-0.31, 0.5), (0.01, 0.5)] + \\
                         _arc(0.01, 0.20, 0.30, 0.30, 90, -58, 6)[1:] + \\
                         [(0.08, -0.07), (-0.31 + st, -0.07), (-0.31 + st, -0.5)]
                _hole = [(-0.31 + st, _yb), (-0.31 + st, _yt), (0.01, _yt)] + \\
                        _arc(0.01, 0.5 * (_yt + _yb), 0.30 - st - 0.02, 0.5 * (_yt - _yb), 90, -90, 5)[1:-1] + \\
                        [(0.01, _yb)]
                return _SP(_outer, [_hole])
            if ch_ == 'U':
                _ring = [(-0.31, 0.5), (-0.31, -0.22)] + _arc(0, -0.22, 0.31, 0.28, 180, 360, 7)[1:] + \\
                        [(0.31, 0.5), (0.31 - st, 0.5), (0.31 - st, -0.16)] + \\
                        _arc(0, -0.16, 0.31 - st, 0.28 - st, 0, -180, 6)[1:] + [(-0.31 + st, 0.5)]
                return _SP(_ring)
            if ch_ == 'D':
                _outer = [(-0.33, -0.5), (-0.33, 0.5), (-0.02, 0.5)] + \\
                         _arc(-0.02, 0, 0.35, 0.5, 90, -90, 8)[1:]
                _hole = [(-0.33 + st, -0.5 + st), (-0.33 + st, 0.5 - st), (-0.02, 0.5 - st)] + \\
                        _arc(-0.02, 0, 0.35 - st, 0.5 - st, 90, -90, 7)[1:-1] + [(-0.02, -0.5 + st)]
                return _SP(_outer, [_hole])
            if ch_ == 'G':
                _cring = _SP(_arc(0.02, 0, 0.32, 0.5, 55, 305, 14) +
                             _arc(0.02, 0, 0.32 - st, 0.5 - st, 305, 55, 14))
                _spur = _SP([(-0.04, -0.05), (0.34, -0.05), (0.34, 0.13), (-0.04, 0.13)])
                return _uu([_cring, _spur])
            if ch_ == 'E':
                _my = 0.02
                return _SP([(-0.28, -0.5), (-0.28, 0.5), (0.28, 0.5), (0.28, 0.5 - st),
                            (-0.28 + st, 0.5 - st), (-0.28 + st, _my + st / 2), (0.16, _my + st / 2),
                            (0.16, _my - st / 2), (-0.28 + st, _my - st / 2), (-0.28 + st, -0.5 + st),
                            (0.28, -0.5 + st), (0.28, -0.5)])
            if ch_ == 'I':
                _hw = max(st, 0.18) / 2
                return _SP([(-_hw, -0.5), (_hw, -0.5), (_hw, 0.5), (-_hw, 0.5)])
            raise KeyError(ch_)

        gap_t = 0.16 * H_total
        total_w = sum(ADV15[ch_] * H_total for ch_ in text) + gap_t * (len(text) - 1)
        pen = -total_w / 2
        out_polys = []
        for ch_ in text:
            _gu = _glyph_unit(ch_)
            _cx = pen + ADV15[ch_] * H_total / 2
            def _scale(pts, _cx=_cx):
                return [(_cx + _x * H_total, _y * H_total + cy) for _x, _y in pts]
            _geoms = [_gu] if _gu.geom_type == 'Polygon' else list(_gu.geoms)
            _parts = []
            for _g in _geoms:
                _ext = _scale(list(_g.exterior.coords[:-1]))
                _holes = [_scale(list(_r.coords[:-1])) for _r in _g.interiors]
                _parts.append(_SP(_ext, _holes))
            out_polys.append(_uu(_parts) if len(_parts) > 1 else _parts[0])
            pen += ADV15[ch_] * H_total + gap_t
        return out_polys

'''
s = s[:i0] + new_block + s[i1:]

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new)

# --- 2) subdivision x3 (smooth facets on curved band) ---
rep("            for _sub in range(2):", "            for _sub in range(3):  # v15: x3 subdivision - curvature facets ~0.1cm shade smoothly")

# --- 3) thickness 0.14 -> 0.10 (flat felt) ---
rep("            parts.extend(_applique_solid(_pl, _ex, 0.14, mat_, subname))",
    "            parts.extend(_applique_solid(_pl, _ex, 0.10, mat_, subname))  # v15: 0.10 thick felt (was chunky 0.14 walls)")
rep("                parts.extend(_applique_stitch(_pl, _ex + 0.14 - 0.035, stitch, subname + '_st', _inset))",
    "                parts.extend(_applique_stitch(_pl, _ex + 0.10 - 0.035, stitch, subname + '_st', _inset))")
rep("        parts.extend(_applique_solid(_cross_poly, ro_base - 0.05, 0.14, symbol_mat, 'applique_cross'))",
    "        parts.extend(_applique_solid(_cross_poly, ro_base - 0.05, 0.10, symbol_mat, 'applique_cross'))")
rep("            parts.extend(_applique_stitch(_cross_poly, ro_base - 0.05 + 0.14 - 0.035, stitch_mat, 'applique_cross_st', 0.30))",
    "            parts.extend(_applique_stitch(_cross_poly, ro_base - 0.05 + 0.10 - 0.035, stitch_mat, 'applique_cross_st', 0.30))")
rep("        parts.extend(_applique_solid(_dia_ring, ro_base - 0.05, 0.14, symbol_mat, 'applique_diamond'))",
    "        parts.extend(_applique_solid(_dia_ring, ro_base - 0.05, 0.10, symbol_mat, 'applique_diamond'))")
rep("            parts.extend(_applique_solid(_dot_poly, ro_base - 0.05, 0.14, symbol2_mat, 'applique_disc'))",
    "            parts.extend(_applique_solid(_dot_poly, ro_base - 0.05, 0.10, symbol2_mat, 'applique_disc'))")

P.write_text(s)
print('geomlib patched v15')
