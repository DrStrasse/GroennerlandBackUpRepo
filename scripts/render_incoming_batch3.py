#!/usr/bin/env python3
"""Рендер третьей входящей загрузки пользователя (185f3af..origin/main) + найденных 10 аксессуаров NatGuard (7996fbb).
Без текстур: 3 ракурса на файл + собранные группы в incoming_batch3_v1/previews/.
"""
import argparse
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_split_parts as R

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def mat_colour(m):
    ml = m.lower()
    if "eyeball" in ml or "glass" in ml or "lens" in ml:
        return (66, 94, 118)
    if "metal" in ml or "helmet_metal" in ml or "met" in ml:
        return (122, 126, 132)
    if "kgb" in ml or "patch" in ml:
        return (168, 42, 46)
    if "belt" in ml or "harness" in ml or "holster" in ml:
        return (68, 50, 36)
    if "leather" in ml or "jacket" in ml:
        return (66, 52, 44)
    if "6b5" in ml or "gasbag" in ml or "vog25" in ml or "buttpad" in ml:
        return (82, 92, 68)
    if "radio" in ml or "nsm" in ml or "phone" in ml or "magazine" in ml:
        return (58, 64, 70)
    if "boots" in ml or "gloves" in ml:
        return (44, 42, 40)
    if "rolled" in ml:
        return (94, 102, 82)
    if "m88" in ml or "uniform" in ml:
        return (102, 110, 88)
    if "vadercape" in ml or "vaderskirt" in ml:
        return (36, 38, 44)
    if "vaderhelmet" in ml:
        return (54, 58, 66)
    if "vaderbody" in ml:
        return (74, 76, 84)
    if "helmet" in ml or "helmeta" in ml:
        return (112, 118, 108)
    if "glove" in ml or "arm" in ml:
        return (78, 82, 76)
    if "carrier" in ml or "pouch" in ml or "props" in ml:
        return (88, 96, 76)
    if "body" in ml or "suit" in ml:
        return (104, 110, 96)
    if "eyelash" in ml or "mouth" in ml:
        return (120, 74, 70)
    return (112, 118, 102)


def load_coloured(path, fallback_part=None):
    names, mi, p, n = R.load(path)
    cols = []
    for idx, m in enumerate(names):
        if fallback_part == "body" and "face" in m.lower():
            c = (206, 166, 142)
        elif "bandana" in m.lower():
            c = (74, 84, 66)
        elif "beret" in m.lower() or "cap" in m.lower():
            c = (78, 88, 70)
        elif "watch" in m.lower():
            c = (142, 112, 72) if "glass" not in m.lower() else (90, 128, 148)
        else:
            c = mat_colour(m)
        cols.append(c)
    col = np.array(cols, float)[mi]
    if fallback_part in ("pants", "body"):
        low = p[..., 2].max(1) < 14.0
        col = col.copy()
        col[low] = (42, 40, 38)
    return p, n, col


def fit_box(meshes, pad=1.28):
    pts = np.concatenate([m[0].reshape(-1, 3) for m in meshes])
    mn, mx = pts.min(0), pts.max(0)
    ctr = (mn + mx) / 2.0
    span = float(np.linalg.norm(mx - mn)) * pad
    return ctr, max(span, 6.0)


def render_3view(title, fname, items, out_dir):
    rows = []
    for label, meshes in items:
        box = fit_box(meshes, 1.28)
        cells = [(f"{label} az{az}", R.render(meshes, az, (320, 320), box, el=6)) for az in (0, 90, 270)]
        rows.append(cells)
    R.sheet(title, rows, os.path.join(out_dir, fname))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="previews/incoming_batch3")
    a = ap.parse_args()
    out_dir = os.path.join(REPO_ROOT, a.out)
    os.makedirs(out_dir, exist_ok=True)

    # 1. Groennerland / Soviet 6B5 + M88 + KGB + Leather jacket + EQ
    p = lambda fn: os.path.join(REPO_ROOT, fn)
    groen_items = [
        ("TORSO_6B5_01", [load_coloured(p("TORSO_6B5_01.smd"))]),
        ("EQ_GASBAG_01_6B5", [load_coloured(p("EQ_GASBAG_01_6B5.smd"))]),
        ("EQ_VOG25BAG_01_6B5", [load_coloured(p("EQ_VOG25BAG_01_6B5.smd"))]),
        ("EQ_RADIO_01_6B5", [load_coloured(p("EQ_RADIO_01_6B5.smd"))]),
        ("EQ_BUTTPAD_01", [load_coloured(p("EQ_BUTTPAD_01.smd"))]),
        ("TORSO_M88COLLAR_02", [load_coloured(p("TORSO_M88COLLAR_02.smd"))]),
        ("TORSO_SLEEVE_M88_01", [load_coloured(p("TORSO_SLEEVE_M88_01.smd"))]),
        ("TORSO_SLEEVE_M88_02", [load_coloured(p("TORSO_SLEEVE_M88_02.smd"))]),
        ("TORSO_SLEEVE_M88_03 (rolled)", [load_coloured(p("TORSO_SLEEVE_M88_03.smd"))]),
        ("TORSO_LEATHERJACKET_02", [load_coloured(p("TORSO_LEATHERJACKET_02.smd"))]),
        ("PATCH_KGB_01", [load_coloured(p("PATCH_KGB_01.smd"))]),
        ("M88+SLEEVE01+LEGS+BFC_HEAD (combo)", [
            load_coloured(p("HEAD_BFV_CUSTOM_01.smd"), "body"),
            load_coloured(p("TORSO_M88COLLAR_02.smd")),
            load_coloured(p("TORSO_SLEEVE_M88_01.smd")),
            load_coloured(p("LEGS_M88PANTS_02.smd"), "pants"),
            load_coloured(p("HE_BERET_01_MA.smd")),
        ]),
        ("6B5+EQUIP+SLEEVE02+LEGS (combo)", [
            load_coloured(p("TORSO_6B5_01.smd")),
            load_coloured(p("TORSO_M88COLLAR_02.smd")),
            load_coloured(p("TORSO_SLEEVE_M88_02.smd")),
            load_coloured(p("LEGS_M88PANTS_02.smd"), "pants"),
            load_coloured(p("EQ_GASBAG_01_6B5.smd")),
            load_coloured(p("EQ_VOG25BAG_01_6B5.smd")),
            load_coloured(p("EQ_RADIO_01_6B5.smd")),
            load_coloured(p("EQ_BUTTPAD_01.smd")),
        ]),
    ]
    render_3view("incoming batch 3 — 6B5 / M88 / KGB / Leather jacket (no textures)",
                 "batch3_groenner_6b5_m88.jpg", groen_items, out_dir)

    # 2. Star Wars: DeathTrooper + Darth Vader
    dt_core = ["Helmet.smd", "armor.smd", "suit.smd", "Gloves.smd", "belt.smd", "Neuro-Saav Macromotion Monitor.smd"]
    dt_full = dt_core + ["pauldron.smd", "Vest.smd", "Ammo_Pouch.smd"]
    sw_items = [
        ("DeathTrooper (base)", [load_coloured(p(f)) for f in dt_core]),
        ("DeathTrooper (full + vest/pauldron/ammo)", [load_coloured(p(f)) for f in dt_full]),
        ("DT belt.smd", [load_coloured(p("belt.smd"))]),
        ("DT Ammo_Pouch.smd", [load_coloured(p("Ammo_Pouch.smd"))]),
        ("DT pauldron.smd", [load_coloured(p("pauldron.smd"))]),
        ("DT Vest.smd", [load_coloured(p("Vest.smd"))]),
        ("Darth Vader (Vader.smd)", [load_coloured(p("Vader.smd"))]),
    ]
    render_3view("incoming batch 3 — Star Wars: DeathTrooper & Darth Vader (no textures)",
                 "batch3_star_wars.jpg", sw_items, out_dir)

    # 3. USS Commander (Resident Evil Requiem)
    cmd_core = ["USS_Commander_head.smd", "USS_Commander_Body.smd", "USS_Commander_Glove.smd"]
    cmd_gear = ["USS_Commander_Body_Carrier.smd", "USS_Commander_Body_Magazines.smd",
                "USS_Commander_Body_Phone.smd", "USS_Commander_Body_Pouches.smd", "USS_Commander_Body_Radio.smd"]
    re_items = [
        ("USS Commander (head+body+glove)", [load_coloured(p(f)) for f in cmd_core]),
        ("USS Commander (+ carrier/gear)", [load_coloured(p(f)) for f in cmd_core + cmd_gear]),
        ("USS_Commander_head", [load_coloured(p("USS_Commander_head.smd"))]),
        ("USS_Commander_Arm (bare)", [load_coloured(p("USS_Commander_Arm.smd"))]),
        ("Carrier + Pouches + Mags + Radio + Phone", [load_coloured(p(f)) for f in cmd_gear]),
        ("USS_Commander_Body_Pouches", [load_coloured(p("USS_Commander_Body_Pouches.smd"))]),
        ("USS_Commander_Body_Carrier", [load_coloured(p("USS_Commander_Body_Carrier.smd"))]),
    ]
    render_3view("incoming batch 3 — USS Commander / RE Requiem (no textures)",
                 "batch3_uss_commander.jpg", re_items, out_dir)

    # 4. Bonus: 10 NatGuard accessories recovered from commit 7996fbb
    ng_acc = [
        "Military_acces_Glasses01_BMS.smd",
        "Military_acces_Glasses02_BMS.smd",
        "Military_access_Gasmask_BMS.smd",
        "Military_accessories_Beret_new.smd",
        "Military_accessories_Cap.smd",
        "Military_accessories_Gloves.smd",
        "Military_accessories_holster.smd",
    ]
    ng_items = [(fn.replace(".smd", ""), [load_coloured(p(fn))]) for fn in ng_acc]
    # Assembled NatGuard head + glasses/beret/gasmask
    ng_head = load_coloured(p("NatGuard_Head_mask.smd"), "body")
    ng_items.append(("NatGuard head + Beret + Glasses01", [ng_head, load_coloured(p("Military_accessories_Beret_new.smd")), load_coloured(p("Military_acces_Glasses01_BMS.smd"))]))
    ng_items.append(("NatGuard head + Cap + Gasmask", [ng_head, load_coloured(p("Military_accessories_Cap.smd")), load_coloured(p("Military_access_Gasmask_BMS.smd"))]))
    render_3view("NatGuard: 10 missing SMDs recovered from root commit 7996fbb (no textures)",
                 "batch3_natguard_found10.jpg", ng_items, out_dir)


if __name__ == "__main__":
    main()
