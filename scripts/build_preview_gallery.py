#!/usr/bin/env python3
"""Build the HTML gallery + contact sheets for rendered SMD previews.

Reads a directory of PNGs produced by `render_smd_preview.py`
(`<dept>_<kit>_<view>.png`), writes `index.html`, `README_RU.md`, `report.json`
(merged from the per-run JSON reports, optional) and the contact sheets
`sheet_<kit>_kit.png` / `<dept>_turnaround.png`.

Requires Pillow (`pip install pillow`). Usage:
  python build_preview_gallery.py --dir previews/.../female_01 \
      --title "female_01" --report /tmp/report1.json --report /tmp/report2.json
"""
from __future__ import annotations

import argparse
import json
import os
import re
from collections import defaultdict

from PIL import Image

VIEW_LABELS = {
    "front": "спереди",
    "threequarter": "3/4",
    "threequarter_left": "3/4 слева",
    "side": "сбоку",
    "back": "сзади",
}
KIT_LABELS = {"default": "по умолчанию", "full": "полный комплект"}
NAME_RE = re.compile(r"^(?P<dept>.+?)_(?P<kit>default|full)_(?P<view>front|threequarter_left|threequarter|side|back)(?P<extra>_extra)?\.png$")

HTML_HEAD = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — превью моделей</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin: 0; padding: 24px 28px 60px; background: #16181c; color: #e8e8ea;
         font: 15px/1.55 -apple-system, "Segoe UI", Roboto, Arial, sans-serif; }}
  h1 {{ font-size: 24px; margin: 0 0 6px; }}
  h2 {{ font-size: 18px; margin: 34px 0 10px; padding-bottom: 6px; border-bottom: 1px solid #2c3037; }}
  .sub {{ color: #9aa0a8; margin: 0 0 18px; }}
  .note {{ background: #1d2026; border-left: 3px solid #4b6a8f; padding: 10px 14px; margin: 18px 0;
           color: #c8ccd2; font-size: 14px; border-radius: 4px; }}
  .grid {{ display: flex; flex-wrap: wrap; gap: 14px; }}
  figure {{ margin: 0; background: #1d2026; border: 1px solid #2c3037; border-radius: 6px;
            padding: 8px; }}
  figure img {{ display: block; width: {width}px; height: auto; border-radius: 3px; }}
  figcaption {{ font-size: 12.5px; color: #9aa0a8; padding-top: 6px; text-align: center; }}
  a {{ color: #7fb0e6; }}
  code {{ background: #20242a; padding: 1px 5px; border-radius: 3px; font-size: 13px; }}
</style>
</head>
<body>
<h1>{title} — превью моделей</h1>
<p class="sub">Рендеры исходников SMD (Blender/Cycles, CPU), опубликованы через GitHub.
Миниатюры кликабельны — открывается полноразмерный PNG.</p>
<div class="note">
  Текстур в архиве исходников нет (нет <code>modelsrc.zip</code>), поэтому материалы
  показаны <b>условной палитрой</b>: сукно мундира/юбки, кожа (кобура, ремень),
  металл, стекло очков, золото знаков различия, красная повязка. Палитра одна и та же
  во всех рендерах, так что видно геометрию, посадку и разбивку по материалам.
</div>
"""


def collect(directory):
    groups = defaultdict(dict)
    for name in sorted(os.listdir(directory)):
        m = NAME_RE.match(name)
        if not m:
            continue
        dept, kit, view = m.group("dept"), m.group("kit"), m.group("view")
        if m.group("extra"):
            continue
        groups[(dept, kit)][view] = name
    return groups


def contact_sheet(directory, items, out, cols=3, cell=(300, 375)):
    if not items:
        return None
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cell[0] * cols, cell[1] * rows), (22, 24, 28))
    for i, name in enumerate(items):
        img = Image.open(os.path.join(directory, name)).convert("RGB").resize(cell, Image.LANCZOS)
        sheet.paste(img, (cell[0] * (i % cols), cell[1] * (i // cols)))
    sheet.save(out, optimize=True)
    return out


def turnaround(directory, files, out, cell=(360, 450)):
    imgs = [Image.open(os.path.join(directory, f)).convert("RGB").resize(cell, Image.LANCZOS)
            for f in files if os.path.exists(os.path.join(directory, f))]
    if len(imgs) < 2:
        return None
    sheet = Image.new("RGB", (cell[0] * len(imgs), cell[1]), (22, 24, 28))
    for i, img in enumerate(imgs):
        sheet.paste(img, (cell[0] * i, 0))
    sheet.save(out, optimize=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--report", action="append", default=[])
    ap.add_argument("--thumb", type=int, default=260)
    args = ap.parse_args()

    directory = os.path.abspath(args.dir)
    groups = collect(directory)
    if not groups:
        raise SystemExit(f"no preview PNGs found in {directory}")

    depts = sorted({d for d, _ in groups})
    kits = [k for k in ("default", "full") if any(kk == k for _, kk in groups)]

    sheets = {}
    for kit in kits:
        names = [groups[(d, kit)]["front"] for d in depts if "front" in groups.get((d, kit), {})]
        sheets[kit] = contact_sheet(directory, names, os.path.join(directory, f"sheet_{kit}_kit.png"))

    turns = {}
    for dept in depts:
        for kit in kits:
            variants = {v: n for v, n in groups.get((dept, kit), {}).items()}
            extra = sorted(f for f in os.listdir(directory)
                           if f.startswith(f"{dept}_{kit}_extra_") and f.lower().endswith(".png"))
            order = [variants.get("front"), variants.get("threequarter")] + extra
            order = [o for o in order if o]
            if len(order) >= 3:
                path = turnaround(directory, order, os.path.join(directory, f"{dept}_{kit}_turnaround.png"))
                if path:
                    turns[(dept, kit)] = os.path.basename(path)

    reports = []
    for rp in args.report:
        if not os.path.exists(rp):
            continue
        raw = open(rp, "r", encoding="utf-8", errors="replace").read()
        # Blender prints its render progress to stdout as well, so cut everything
        # before the first JSON bracket.
        idx = min([i for i in (raw.find("{"), raw.find("[")) if i >= 0], default=-1)
        if idx < 0:
            continue
        try:
            data = json.loads(raw[idx:])
        except json.JSONDecodeError:
            continue
        reports.extend(data if isinstance(data, list) else [data])
    if reports:
        with open(os.path.join(directory, "report.json"), "w", encoding="utf-8") as fh:
            json.dump(reports, fh, indent=2, ensure_ascii=False)

    out = [HTML_HEAD.format(title=args.title, width=args.thumb)]
    for kit in kits:
        if sheets.get(kit):
            out.append(f'<h2>Контактный лист — комплект «{KIT_LABELS[kit]}»</h2>\n')
            out.append(f'<p><a href="{sheets[kit]}"><img src="{sheets[kit]}" alt="sheet {kit}" '
                       f'style="max-width:100%;border-radius:6px"></a></p>\n')

    for dept in depts:
        out.append(f"<h2>{dept}</h2>\n")
        for kit in kits:
            variants = groups.get((dept, kit), {})
            if not variants:
                continue
            out.append(f'<h3 style="font-size:15px;margin:18px 0 8px;color:#b9bec6">'
                       f'комплект «{KIT_LABELS[kit]}»</h3>\n<div class="grid">\n')
            if turns.get((dept, kit)):
                out.append(f'<figure><a href="{turns[(dept, kit)]}">'
                           f'<img src="{turns[(dept, kit)]}" style="width:{args.thumb * 2}px"></a>'
                           f'<figcaption>круговой обзор: спереди · 3/4 · сбоку · сзади</figcaption></figure>\n')
            for view, name in sorted(variants.items(), key=lambda kv: list(VIEW_LABELS).index(kv[0])):
                out.append(f'<figure><a href="{name}"><img src="{name}"></a>'
                           f'<figcaption>{VIEW_LABELS.get(view, view)}</figcaption></figure>\n')
            out.append("</div>\n")

    total_tris = sum(int(r.get("triangles", 0)) for r in reports)
    out.append('<div class="note">')
    out.append(f"Рендеров: {sum(len(v) for v in groups.values())}; "
               f"моделей (QC × комплект): {len(groups)}; "
               f"суммарно треугольников в кадре: {total_tris:,}".replace(",", " ") + ".")
    out.append("</div>\n")

    if reports:
        out.append("<h2>Что попало в кадр</h2>\n<table style=\"border-collapse:collapse;font-size:13.5px\">"
                   "<tr style=\"text-align:left\"><th style=\"padding:4px 12px 4px 0\">вариант</th>"
                   "<th style=\"padding:4px 12px 4px 0\">треугольников</th>"
                   "<th style=\"padding:4px 12px 4px 0\">SMD-файлов</th></tr>")
        for r in reports:
            out.append(f"<tr><td style=\"padding:2px 12px 2px 0\"><code>{r.get('tag')}</code></td>"
                       f"<td style=\"padding:2px 12px 2px 0\">{int(r.get('triangles', 0)):,}</td>"
                       f"<td style=\"padding:2px 12px 2px 0\">{len(r.get('smd_files', []))}</td></tr>"
                       .replace(",", " "))
        out.append("</table>\n")

    out.append("</body>\n</html>\n")
    index = os.path.join(directory, "index.html")
    with open(index, "w", encoding="utf-8") as fh:
        fh.write("".join(out))

    # README_RU.md
    lines = [f"# {args.title} — превью моделей", "",
             "Рендеры исходников SMD, собранные скриптом `scripts/render_smd_preview.py`",
             "(Blender 5.0 / Cycles, CPU, без GPU и без OpenGL-стека).", "",
             f"Открывать: `{os.path.basename(directory)}/index.html` — галерея со всеми ракурсами.", "",
             "## Состав", ""]
    for dept in depts:
        row = [f"`{dept}`"]
        for kit in kits:
            v = sorted(groups.get((dept, kit), {}))
            row.append(f"{kit}: " + (", ".join(v) if v else "—"))
        lines.append("- " + " · ".join(row))
    lines += ["", "## Важно", "",
              "- Текстур в архиве исходников нет, поэтому материалы показаны условной палитрой",
              "  (сукно / кожа / металл / стекло / золото / красная повязка) — видно геометрию,",
              "  посадку и разбивку по материалам, но не реальные цвета текстур.",
              "- Комплект «по умолчанию» — нулевой индекс каждого `$bodygroup` (как в игре по умолчанию),",
              "  «полный комплект» — первый непустой вариант каждого `$bodygroup`.",
              "- Поза — bind-поза SMD (T-поза), анимации в превью не применяются.", ""]
    with open(os.path.join(directory, "README_RU.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    print(json.dumps({"index": index, "sheets": sheets, "turnarounds": list(turns.values()),
                      "depts": depts, "kits": kits, "renders": sum(len(v) for v in groups.values())},
                     indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
