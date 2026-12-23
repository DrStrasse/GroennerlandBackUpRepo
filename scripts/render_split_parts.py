#!/usr/bin/env python3
"""Software renderer for the split-part models (field sets v1, headwear refit v1).

No Blender/GPU: SMD triangles -> numba z-buffer, orthographic camera, smooth
normals. Game textures are Git LFS objects that are not used here, so every
material gets a flat conventional colour (see colour()).

Input layout (--work):
  z/field, z/hat, z/hair      unpacked split archives from arena/076a604c
  fix05/<...>/modelsrc        V12 source_current (characters/civil-service-women-full-fix05)
  v13out                      V13 headwear patch output (hair fitted under hats)
  men/<owner>/{body,head}.smd compile/v16/modelsrc (male_04 army/field, male_07/09 fg/parade)

Usage: python3 scripts/render_split_parts.py --work /tmp/w --out previews/split_parts_2026-12-23
"""
import argparse, functools, os
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont

W = OUT = None
WOMEN = ["female_%s" % n for n in "01 02 03 04 06 07 fang hawke rochelle zoey".split()]
MEN = ["male_04", "male_07", "male_09"]
SRC = "fix05/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/modelsrc"
BG = (226, 228, 231)

# ---------------------------------------------------------------- loading
@functools.lru_cache(maxsize=64)
def load(path):
    """-> list of material names, material index (n,), pos (n,3,3), normal (n,3,3)"""
    with open(path, errors="replace") as fh:
        lines = fh.read().split("\n")
    i = next(k for k, s in enumerate(lines) if s.strip() == "triangles") + 1
    names, mi, data = [], [], []
    while lines[i].strip() != "end":
        m = lines[i].strip()
        if m not in names:
            names.append(m)
        mi.append(names.index(m))
        for k in (1, 2, 3):
            data.append(lines[i + k].split()[1:7])
        i += 4
    a = np.array(data, np.float64).reshape(-1, 3, 6)
    return names, np.array(mi), a[..., :3], a[..., 3:]

def colour(mat, part):
    m = mat.lower()
    if part == "helmet": return (78, 88, 70)
    if part == "knee":   return (52, 55, 58)
    if part == "elbow":  return (70, 74, 80)
    if "eyeball" in m:   return (70, 90, 110)
    if "eyelash" in m:   return (40, 30, 28)
    if "mouth" in m:     return (120, 60, 60)
    if m.endswith(("facemap", "cylmap", "_face", "_skin", "_head")): return (214, 170, 145)
    if "hair" in m:      return (48, 36, 30)
    if "glove" in m:     return (38, 36, 36)
    if "badge" in m or m in ("u_873658298ff334a3", "u_7d178350948acaab"): return (192, 190, 180)
    if m == "u_479e5e3218aa8fde": return (34, 34, 36)
    if part == "cap":    return (92, 100, 82)
    if part == "pants":  return (66, 70, 62)
    if part == "boots":  return (40, 38, 36)
    if part == "belt":   return (58, 42, 30)
    if part == "rank":   return (150, 140, 100)
    return (108, 114, 96)

def mesh(path, part):
    names, mi, p, n = load(path)
    col = np.array([colour(x, part) for x in names], np.float64)[mi]
    if part in ("pants", "body"):   # boots: lower leg of trousers / whole-body meshes
        low = p[..., 2].max(1) < 14.0
        col = col.copy(); col[low] = (40, 38, 36)
    return p, n, col

# ---------------------------------------------------------------- raster
@njit(cache=False)
def raster(sx, sy, depth, shade, img, zb):
    h, w = zb.shape
    for t in range(sx.shape[0]):
        x0, x1, x2 = sx[t]; y0, y1, y2 = sy[t]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            continue
        for y in range(max(int(np.floor(min(y0, y1, y2))), 0), min(int(np.ceil(max(y0, y1, y2))) + 1, h)):
            for x in range(max(int(np.floor(min(x0, x1, x2))), 0), min(int(np.ceil(max(x0, x1, x2))) + 1, w)):
                a = ((x1 - x) * (y2 - y) - (x2 - x) * (y1 - y)) / area
                b = ((x2 - x) * (y0 - y) - (x0 - x) * (y2 - y)) / area
                c = 1.0 - a - b
                if a < -1e-6 or b < -1e-6 or c < -1e-6:
                    continue
                d = a * depth[t, 0] + b * depth[t, 1] + c * depth[t, 2]
                if d < zb[y, x]:
                    zb[y, x] = d
                    for k in range(3):
                        img[y, x, k] = a * shade[t, 0, k] + b * shade[t, 1, k] + c * shade[t, 2, k]

def render(meshes, az, size, box=None, el=4.0, ss=3):
    """az 0 = front (model faces -Y). box = (centre xyz, height) or auto-fit."""
    P = np.concatenate([m[0] for m in meshes]); N = np.concatenate([m[1] for m in meshes])
    C = np.concatenate([m[2] for m in meshes])
    a, e = np.radians(az), np.radians(el)
    fwd = np.array([-np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e)])
    right = np.cross(fwd, [0, 0, 1.0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    W_, H_ = size[0] * ss, size[1] * ss
    u, v, d = P @ right, P @ up, P @ fwd
    if box is None:
        cu, cv = (u.min() + u.max()) / 2, (v.min() + v.max()) / 2
        scale = 0.90 * min(W_ / max(np.ptp(u), 1e-3), H_ / max(np.ptp(v), 1e-3))
    else:
        c = np.array(box[0], float)
        cu, cv, scale = c @ right, c @ up, H_ / box[1]
    nl = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    nl = np.where((nl @ fwd > 0)[..., None], -nl, nl)        # two-sided
    key = -fwd * 0.7 + up * 0.55 - right * 0.45; key /= np.linalg.norm(key)
    fill = -fwd * 0.4 + right * 0.9; fill /= np.linalg.norm(fill)
    lum = 0.42 + 0.62 * np.clip(nl @ key, 0, 1) + 0.22 * np.clip(nl @ fill, 0, 1)
    shade = np.clip(C[:, None, :] * lum[..., None], 0, 255)
    img = np.empty((H_, W_, 3)); img[:] = BG
    zb = np.full((H_, W_), np.inf)
    raster((u - cu) * scale + W_ / 2, H_ / 2 - (v - cv) * scale, d, shade, img, zb)
    return Image.fromarray(img.astype(np.uint8)).resize(size, Image.LANCZOS)

# ---------------------------------------------------------------- sheets
def font(n):
    try: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", n)
    except OSError: return ImageFont.load_default(n)

def sheet(title, rows, path):
    """rows: list of list of (label, image)"""
    width = max(sum(i.width for _, i in r) for r in rows)
    out = Image.new("RGB", (width, 44 + sum(r[0][1].height for r in rows)), BG)
    dr = ImageDraw.Draw(out); dr.text((12, 10), title, (20, 20, 20), font(22)); y = 44
    for r in rows:
        x = 0
        for label, im in r:
            out.paste(im, (x, y)); dr.rectangle([x, y, x + im.width - 1, y + im.height - 1], outline=(180, 183, 188))
            dr.text((x + 8, y + 6), label, (30, 30, 30), font(14)); x += im.width
        y += r[0][1].height
    out.save(path, quality=88, optimize=True)
    print(path, flush=True)

# ---------------------------------------------------------------- assembly
def j(*p): return os.path.join(W, *p)
def hair_tag(o): return "native_f%s_hair" % o[7:] if o[7:].isdigit() else None

def v12(o, sub, f): return j(SRC, o, sub, f + ".smd")

def no_headgear(m):
    """male_07/09 compile/v16 parade bodies carry their own cap - drop it for field sets."""
    keep = m[0][..., 2].min(1) <= 66.0
    return m[0][keep], m[1][keep], m[2][keep]

def base_body(o):
    if o in MEN:
        return [no_headgear(mesh(j("men", o, "body.smd"), "body")), mesh(j("men", o, "head.smd"), "head")]
    return [mesh(v12(o, "common", "head"), "head"), mesh(v12(o, "fg", "upper_long"), "tunic"),
            mesh(v12(o, "fg", "native_f_pants_in_boots"), "pants"),
            mesh(v12(o, "fg", "native_f_hands_gloves"), "hands"),
            mesh(v12(o, "fg", "belt"), "belt"), mesh(v12(o, "fg", "project_f_rank_00"), "rank")]

def part(o, name, kind): return mesh(j("z/field/modelsrc", o, "army", name + ".smd"), kind)

def native_hair(o):
    d = j(SRC, o, "fg")
    f = sorted(x for x in os.listdir(d) if x.startswith("native_") and x.endswith("_hair.smd"))
    return mesh(os.path.join(d, f[0]), "hair") if f else None

def fitted_hair(o, k):
    f = j("v13out", o, "fg", "fix05_hair_hat%d.smd" % k)
    f = f if os.path.exists(f) else v12(o, "fg", "fix05_hair_hat%d" % k)
    return mesh(f, "hair") if os.path.exists(f) else None   # 06/07/rochelle/zoey: hair is part of head.smd

def head_box(o, meshes):
    h = meshes[0] if o not in MEN else meshes[1]
    p = h[0].reshape(-1, 3); c = (p.min(0) + p.max(0)) / 2
    return (c[0], c[1], p.max(0)[2] - 4.6), 15.5

def elbow_centre(m):
    p = m[0].reshape(-1, 3)
    p = p[p[:, 0] > 0]
    return (p.min(0) + p.max(0)) / 2

def field_sheet(o):
    body = base_body(o)
    helmet, cap = part(o, "field_helmet", "helmet"), part(o, "field_cap", "cap")
    knee, elbow = part(o, "part_knee", "knee"), part(o, "part_elbow", "elbow")
    full = body + [knee, elbow]
    rows = []
    for label, hat in (("helmet", helmet), ("cap", cap)):
        rows.append([("%s / %s" % (label, v), render(full + [hat], az, (330, 660), ((0, 0, 38), 80)))
                     for v, az in (("front", 0), ("3/4", 40), ("side", 90), ("back", 180))])
    hb = head_box(o, body)
    rows.append([("helmet close 3/4", render(body + [helmet], 40, (330, 330), hb)),
                 ("cap close 3/4", render(body + [cap], 40, (330, 330), hb)),
                 ("knee pad from the side", render(full, 90, (330, 330), ((0, 0, 19.5), 15))),
                 ("elbow pad close", render(full, 120, (330, 330), (elbow_centre(elbow), 15)))])
    rows.append([("part: helmet", render([helmet], 40, (330, 260), el=12)),
                 ("part: cap", render([cap], 40, (330, 260), el=12)),
                 ("part: knee x2", render([knee], 25, (330, 260), el=12)),
                 ("part: elbow x2", render([elbow], 150, (330, 260), el=12))])
    sheet("%s  -  field set v1 (army copy)" % o, rows, os.path.join(OUT, "field_%s.jpg" % o))

def headwear_sheet(o):
    body = base_body(o); hb = head_box(o, body)
    rows = []
    for suffix in ("", "_hair"):
        for v, az in (("front", 0), ("side", 90), ("back 3/4", 140)):
            r = []
            for k, ht in enumerate(("peaked", "cap", "beret"), 1):
                src = "z/hair" if suffix else "z/hat"
                ms = body + [mesh(j(src, "modelsrc", o, "fg", "hat_%s%s.smd" % (ht, suffix)), "cap")]
                h = fitted_hair(o, k) if suffix else None    # QC pairs: headwear 4..6 <-> Hair 4..6
                if h: ms.append(h)
                r.append(("hat_%s%s / %s" % (ht, suffix, v), render(ms, az, (420, 420), hb)))
            rows.append(r)
    sheet("%s  -  headwear refit v1 (rows 1-3 bare, rows 4-6 with fitted hair)" % o, rows,
          os.path.join(OUT, "headwear_%s.jpg" % o))

def helmet_hair_sheet():
    rows = []
    for v, az in (("3/4", 40), ("back 3/4", 140)):
        r = []
        for o in WOMEN:
            body = base_body(o); hair = native_hair(o)
            r.append(("%s %s%s" % (o[7:], v, "" if hair else " (hair in head)"),
                      render(body + [part(o, "field_helmet", "helmet")] + ([hair] if hair else []),
                                                   az, (330, 330), head_box(o, body))))
        rows += [r[:5], r[5:]]
    sheet("check: field_helmet together with native hair (Hair state 0)", rows,
          os.path.join(OUT, "check_helmet_with_native_hair.jpg"))

# ---------------------------------------------------------------- comparison V12 / V13 / refit
HATS = [h + s for s in ("", "_hair") for h in ("peaked", "cap", "beret")]

def version(o, ht, ver):
    """(hat, hair-or-None) of one hat in V12, V13 (patch) or refit v1."""
    hair_k = ("peaked", "cap", "beret").index(ht.split("_")[0]) + 1 if ht.endswith("_hair") else 0
    name = "hat_%s.smd" % ht
    if ver == "V12":
        hat = v12(o, "fg", "hat_" + ht)
        f = v12(o, "fg", "fix05_hair_hat%d" % hair_k)
        return mesh(hat, "cap"), mesh(f, "hair") if hair_k and os.path.exists(f) else None
    if ver == "V13":
        f = j("v13out", o, "fg", name)
        hat = f if os.path.exists(f) else v12(o, "fg", "hat_" + ht)
    else:
        hat = j("z/hair" if hair_k else "z/hat", "modelsrc", o, "fg", name)
    return mesh(hat, "cap"), fitted_hair(o, hair_k) if hair_k else None

def poke(head, hat, hair):
    """% of the hat silhouette (top, front, both sides) where skin or hair shows through it."""
    def flat(m, c): return m[0], m[1], np.tile(np.array(c, float), (len(m[0]), 1))
    bad = tot = 0
    for az, el in ((0, 89), (0, 4), (90, 4), (270, 4)):
        pts = hat[0].reshape(-1, 3); box = ((pts.min(0) + pts.max(0)) / 2, 16)
        only = np.asarray(render([flat(hat, (0, 0, 0))], az, (240, 240), box, el, 1))
        scene = [flat(hat, (0, 0, 0)), flat(head, (255, 0, 0))] + ([flat(hair, (255, 0, 0))] if hair else [])
        both = np.asarray(render(scene, az, (240, 240), box, el, 1))
        inside = only[..., 0] < 40
        tot += inside.sum(); bad += (inside & (both[..., 0] > 80) & (both[..., 1] < 40)).sum()
    return 100.0 * bad / max(tot, 1)

def compare():
    import json
    res = {}
    for o in WOMEN:
        head = mesh(v12(o, "common", "head"), "head")
        for ht in HATS:
            res.setdefault(o, {})[ht] = {v: round(poke(head, *version(o, ht, v)), 1) for v in ("V12", "V13", "refit")}
        print(o, res[o], flush=True)
    with open(os.path.join(OUT, "poke_through.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    for o in ("female_01", "female_04", "female_hawke"):
        body = base_body(o); hb = head_box(o, body); rows = []
        for ver in ("V12", "V13", "refit"):
            r = []
            for ht in HATS:
                hat, hair = version(o, ht, ver)
                r.append(("%s  %s  %.0f%%" % (ver, ht, res[o][ht][ver]),
                          render(body + [hat] + ([hair] if hair else []), 70, (330, 330), hb, el=14)))
            rows.append(r)
        sheet("%s: V12 / V13 / refit v1  (%% = share of hat covered by skin/hair poking through)" % o, rows,
              os.path.join(OUT, "compare_%s.jpg" % o))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--only", nargs="*", help="field:female_04 headwear:female_04 hair")
    a = ap.parse_args(); W, OUT = a.work, a.out; os.makedirs(OUT, exist_ok=True)
    jobs = a.only or (["field:" + o for o in WOMEN + MEN] + ["headwear:" + o for o in WOMEN] + ["hair", "compare"])
    for job in jobs:
        kind, _, o = job.partition(":")
        if o: {"field": field_sheet, "headwear": headwear_sheet}[kind](o)
        else: {"hair": helmet_hair_sheet, "compare": compare}[kind]()
