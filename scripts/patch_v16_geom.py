"""v16 patch (user 2026-12-30, zooming D-panel MP): 'overall quality decent now, but keep
polishing letter/symbol precision'. Audit of v15 glyph outlines found remaining defects:
- P: bowl arc stopped at -58deg then jogged to (0.08,-0.07) -> pointy bowl bottom-right,
  blobby triangular counter. Fix: full ellipse half (90..-90), concentric counter inset by st.
- U: inner arc centre offset +0.06 from outer -> bottom bar 0.23 thick vs stroke 0.17.
  Fix: concentric arcs (same centre), uniform stroke everywhere.
- G: spur rect y[-0.05,0.13] not stroke-thick/centred and NOT overlapping the ring
  (floating bar, MultiPolygon). Fix: spur thickness = st centred y=0, left end overlaps
  ring material; plus right vertical stem (classic G ┤) united with ring terminal.
- M: inner vertex pinch (1.35st) -> 1.25st, outer vertex -0.06 -> -0.04.
- D: arc segments 8/7 -> 10/9 (smoother bowl at macro).
- E: middle bar centred y=0.02 -> 0.0, shortened 0.16 -> 0.15.
Cross (Geneva 6.4cm, arm 2.13 = 1/3) and diamond ring audited clean - unchanged.
"""
import pathlib

P = pathlib.Path('scripts/smd_geomlib.py')
s = P.read_text()
i0 = s.index("        st = stroke / H_total")
i1 = s.index("        gap_t = 0.16 * H_total")

new_block = '''        st = stroke / H_total
        ADV16 = {'M': 0.80, 'P': 0.68, 'G': 0.74, 'U': 0.70, 'I': 0.30, 'D': 0.72, 'E': 0.62}

        def _arc(cx, cy_, rx, ry, a0, a1, n):
            return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
                     cy_ + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]

        def _glyph_unit(ch_):
            # v16 precision pass: uniform stroke st everywhere; concentric arcs for all
            # counters/curves; P bowl = full ellipse half (no -58deg jog); U inner arc
            # concentric with outer (v15 centre offset made bottom bar 0.23 vs st 0.17);
            # G spur thickness = st centred on y=0 and overlapped into the ring (v15 spur
            # floated disjoint), plus right vertical stem united with the ring terminal.
            if ch_ == 'M':
                return _SP([(-0.36, -0.5), (-0.36, 0.5), (-0.36 + st, 0.5), (0, -0.04),
                            (0.36 - st, 0.5), (0.36, 0.5), (0.36, -0.5), (0.36 - st, -0.5),
                            (0, -0.04 - 1.25 * st), (-0.36 + st, -0.5)])
            if ch_ == 'P':
                _cx, _cyb, _rx, _ry = 0.01, 0.23, 0.30, 0.27  # bowl: top 0.50, bottom -0.04
                _yt, _yb = _cyb + (_ry - st), _cyb - (_ry - st)
                _outer = ([(-0.31, -0.5), (-0.31, 0.5), (_cx, 0.5)]
                          + _arc(_cx, _cyb, _rx, _ry, 90, -90, 9)[1:]
                          + [(-0.31 + st, -0.04), (-0.31 + st, -0.5)])
                _hole = ([(-0.31 + st, _yb), (-0.31 + st, _yt), (_cx, _yt)]
                         + _arc(_cx, _cyb, _rx - st, _ry - st, 90, -90, 7)[1:-1]
                         + [(_cx, _yb)])
                return _SP(_outer, [_hole])
            if ch_ == 'U':
                _ring = ([(-0.31, 0.5), (-0.31, -0.20)]
                         + _arc(0, -0.20, 0.31, 0.30, 180, 360, 9)[1:]
                         + [(0.31, 0.5), (0.31 - st, 0.5), (0.31 - st, -0.20)]
                         + _arc(0, -0.20, 0.31 - st, 0.30 - st, 0, -180, 7)[1:]
                         + [(-0.31 + st, 0.5)])
                return _SP(_ring)
            if ch_ == 'D':
                _outer = ([(-0.33, -0.5), (-0.33, 0.5), (-0.02, 0.5)]
                          + _arc(-0.02, 0, 0.35, 0.5, 90, -90, 10)[1:])
                _hole = ([(-0.33 + st, -0.5 + st), (-0.33 + st, 0.5 - st), (-0.02, 0.5 - st)]
                         + _arc(-0.02, 0, 0.35 - st, 0.5 - st, 90, -90, 9)[1:-1]
                         + [(-0.02, -0.5 + st)])
                return _SP(_outer, [_hole])
            if ch_ == 'G':
                _cring = _SP(_arc(0.0, 0, 0.33, 0.5, 52, 308, 18)
                             + _arc(0.0, 0, 0.33 - st, 0.5 - st, 308, 52, 18))
                _spur = _SP([(-0.19, -st / 2), (0.33, -st / 2), (0.33, st / 2), (-0.19, st / 2)])
                _stem = _SP([(0.33 - st, -0.38), (0.33, -0.38), (0.33, st / 2), (0.33 - st, st / 2)])
                return _uu([_cring, _spur, _stem])
            if ch_ == 'E':
                return _SP([(-0.28, -0.5), (-0.28, 0.5), (0.28, 0.5), (0.28, 0.5 - st),
                            (-0.28 + st, 0.5 - st), (-0.28 + st, st / 2), (0.15, st / 2),
                            (0.15, -st / 2), (-0.28 + st, -st / 2), (-0.28 + st, -0.5 + st),
                            (0.28, -0.5 + st), (0.28, -0.5)])
            if ch_ == 'I':
                _hw = max(st, 0.18) / 2
                return _SP([(-_hw, -0.5), (_hw, -0.5), (_hw, 0.5), (-_hw, 0.5)])
            raise KeyError(ch_)

'''
s = s[:i0] + new_block + s[i1:]
assert s.count('ADV15[ch_]') == 3, s.count('ADV15[ch_]')
s = s.replace('ADV15[ch_]', 'ADV16[ch_]')
# refresh the function header comment
old_hdr = """        # v15: designed typographic outlines in unit space (height 1.0 incl. stroke),
        # scaled to the regulation TOTAL letter height. One clean ring per glyph
        # (holes for P/D counters, C+spur union for G) — no stroke buffers/ribbon joins."""
new_hdr = """        # v15/v16: designed typographic outlines in unit space (height 1.0 incl. stroke),
        # scaled to the regulation TOTAL letter height. One clean ring per glyph
        # (holes for P/D counters, C+spur+stem union for G) — no stroke buffers/ribbon joins.
        # v16: concentric-arc counters/curves, uniform stroke; see DEFECTS_AND_FIXES_RU.md."""
assert s.count(old_hdr) == 1
s = s.replace(old_hdr, new_hdr)
P.write_text(s)
print('geomlib patched v16')
