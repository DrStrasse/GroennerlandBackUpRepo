"""Alta v3: global cap-frame sectors (elbow fix), crease-arc straps via direction vectors,
tab just outside foam edge, fabric interval band between sections."""
import pathlib

p = pathlib.Path('scripts/smd_geomlib.py')
src = p.read_text()

def rep(old, new, n=1):
    global src
    c = src.count(old)
    assert c == n, f'count {c} != {n} for: {old[:90]!r}'
    src = src.replace(old, new)

# 1 _sector: arc in GLOBAL cap frame (s, f), radius lookup projected into profile frame; r_off/binding params
rep("        def _sector(prof, off_u, width_s, b_tgt, nm):",
    "        def _sector(prof, off_u, width_s, b_tgt, nm, r_off=0.18, binding=True):")
rep("""            for a in angs:
                d_out = math.cos(a) * s_s + math.sin(a) * f_s
                idx_a = int(round(a / (2.0 * math.pi) * len(r_s))) % len(r_s)
                r_base = max(float(r_s[idx_a]), r_floor) + sleeve_gap_cm + sleeve_thick_cm + 0.18  # sleeve outer
                r_ctr = r_base + 0.18 + 0.35  # sector inner face 0.18 above sleeve outer, thick 0.70""",
    """            for a in angs:
                d_out = math.cos(a) * s + math.sin(a) * f  # GLOBAL cap frame (elbow fwd is flipped!)
                a_p = math.atan2(float(np.dot(d_out, f_s)), float(np.dot(d_out, s_s))) % (2 * math.pi)
                idx_a = int(round(a_p / (2 * math.pi) * len(r_s))) % len(r_s)
                r_base = max(float(r_s[idx_a]), r_floor) + sleeve_gap_cm + sleeve_thick_cm + 0.18  # sleeve outer
                r_ctr = r_base + r_off + 0.35  # sector inner face r_off above sleeve outer, thick 0.70""")
rep("""            for ei, e_off in enumerate((-(0.5 * width_s - 0.15), (0.5 * width_s - 0.15))):""",
    """            for ei, e_off in enumerate((-(0.5 * width_s - 0.15), (0.5 * width_s - 0.15)) if binding else ()):""")

# 2 fabric interval band between sections (cordura, slightly recessed, on upper bone)
rep("""        if sleeve_lower_profile is not None:
            _sector(sleeve_lower_profile, 0.8 + _sec_dist, _sec_w, bone_lower, 'pad_sector_lower')""",
    """        if sleeve_lower_profile is not None:
            _sector(sleeve_lower_profile, 0.8 + _sec_dist, _sec_w, bone_lower, 'pad_sector_lower')
        if sleeve_upper_profile is not None:
            _sector(sleeve_upper_profile, 0.8, 2.4, bone_upper, 'pad_sector_mid', r_off=0.10, binding=False)""")

# 3 revert th_s alta assignment (alta arc built from vectors below)
rep("""        if alta_style:
            th_s = np.linspace(-0.26, -2.88, 25)  # back arc: NO front segment (real Alta strap path!)
        else:
            th_s = np.linspace(0.0, 2.0 * math.pi, n_s, endpoint=False)""",
    "        th_s = np.linspace(0.0, 2.0 * math.pi, n_s, endpoint=False)")

# 4 strap loop: alta branch builds crease arc from global direction vectors
rep("""        ctrs, ups, rads = [], [], []
        for a in th_s:
            d_out = math.cos(a) * s_l + math.sin(a) * f_l
            # Raycast along d_out in actual limb profile (theta=0 is +side, pi/2 is +fwd!)
            # Take max(actual r(a), 96th percentile) + gap + thick/2 -> 100% outside!
            idx_a = int(round(a / (2.0 * math.pi) * len(r_l))) % len(r_l)
            if (s_idx == 0 and has_sleeve_up) or (s_idx == 1 and has_sleeve_lo):
                # Strap encircles OVER the sleeve: inner surface embedded 0.10 into sleeve outer wall!
                r_here = max(float(r_l[idx_a]), float(np.percentile(r_l, 75))) + sleeve_gap_cm + sleeve_thick_cm + 0.21 - 0.10
            else:
                r_here = max(float(r_l[idx_a]), float(np.percentile(r_l, 75))) + gap_cm + 0.42
            ctrs.append(c_l + r_here * d_out)
            ups.append(u_l)
            rads.append(d_out)""",
    """        ctrs, ups, rads = [], [], []
        if alta_style:
            # Crease arc in GLOBAL cap frame: alpha from crease dir (-f); tab end +72deg just outside
            # foam edge, far end -60deg dives under opposite foam edge. NO front segment (real Alta!)
            for alpha in np.linspace(1.26, -1.05, 25):
                d_out = math.cos(alpha) * (-f) + math.sin(alpha) * s
                d_out = d_out / max(np.linalg.norm(d_out), 1e-9)
                a_lp = math.atan2(float(np.dot(d_out, f_l)), float(np.dot(d_out, s_l))) % (2 * math.pi)
                idx_a = int(round(a_lp / (2.0 * math.pi) * len(r_l))) % len(r_l)
                if (s_idx == 0 and has_sleeve_up) or (s_idx == 1 and has_sleeve_lo):
                    r_here = max(float(r_l[idx_a]), float(np.percentile(r_l, 75))) + sleeve_gap_cm + sleeve_thick_cm + 0.21 - 0.10
                else:
                    r_here = max(float(r_l[idx_a]), float(np.percentile(r_l, 75))) + gap_cm + 0.42
                ctrs.append(c_l + r_here * d_out); ups.append(u_l); rads.append(d_out)
        else:
            for a in th_s:
                d_out = math.cos(a) * s_l + math.sin(a) * f_l
                idx_a = int(round(a / (2.0 * math.pi) * len(r_l))) % len(r_l)
                if (s_idx == 0 and has_sleeve_up) or (s_idx == 1 and has_sleeve_lo):
                    r_here = max(float(r_l[idx_a]), float(np.percentile(r_l, 75))) + sleeve_gap_cm + sleeve_thick_cm + 0.21 - 0.10
                else:
                    r_here = max(float(r_l[idx_a]), float(np.percentile(r_l, 75))) + gap_cm + 0.42
                ctrs.append(c_l + r_here * d_out)
                ups.append(u_l)
                rads.append(d_out)""")

# 5 tab direction: alpha=+72deg in global cap frame; radius index projected into lp frame
rep("""        b_ang = -0.26 if alta_style else (0.22 if s_idx == 0 else -0.22)
        b_dir = math.cos(b_ang) * s_l + math.sin(b_ang) * f_l
        idx_b = int(round((b_ang % (2 * math.pi)) / (2 * math.pi) * len(r_l))) % len(r_l)""",
    """        b_ang = -0.26 if alta_style else (0.22 if s_idx == 0 else -0.22)
        b_dir = math.cos(b_ang) * s_l + math.sin(b_ang) * f_l
        if alta_style:
            b_dir = math.cos(1.26) * (-f) + math.sin(1.26) * s
            b_dir = b_dir / max(np.linalg.norm(b_dir), 1e-9)
            _a_lp = math.atan2(float(np.dot(b_dir, f_l)), float(np.dot(b_dir, s_l))) % (2 * math.pi)
            idx_b = int(round(_a_lp / (2 * math.pi) * len(r_l))) % len(r_l)
        else:
            idx_b = int(round((b_ang % (2 * math.pi)) / (2 * math.pi) * len(r_l))) % len(r_l)""")

p.write_text(src)
print('alta v3 patch OK')
