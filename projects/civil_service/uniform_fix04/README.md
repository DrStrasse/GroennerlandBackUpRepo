# FIX04 — female band upper rim and continuous texture chart

**SOURCE WORK-IN-PROGRESS. Not compiled or tested in Garry's Mod. Not a user-accepted final release.**

User scope: correct the narrow, elongated upper band protrusion; make textures lie evenly and make the model look normal, for every department. Earlier demand for upright female emblems remains open until visually accepted.

## Actual changes

- All **11 women × 5 departments** (FG, ORPO, Gestapo, Komitet, PARTY): new closed textile-strip band mesh, rather than moving a printed symbol to hide the old contour.
- Government upper rim: broad constant-height outer plateau, smooth transition on both sides toward the armpit. PARTY: level outer upper rim with a smooth inner-side armpit clearance. The outer rim is corrected as requested; the nominal emblem footprint is retained. The inner clearance does not shrink the visible outer band.
- Continuous circumference chart, rear seam unwrapped per triangle. One print on the outer face; inner face and hems use unprinted cloth.
- Artwork is centered vertically on the corrected outer strip without shrinking the previous physical print footprint. Unprinted inner/hem rows are clear of the emblems.
- New female-only textures retain the existing departmental artwork associations and government cloth colors. PARTY remains red; its darker uniform cloth is untouched.
- Skin influences fitted against the **same woman's complete garment** in elbow/raised diagnostic poses. At most 3 influences per vertex. Equivalent government surfaces reuse that woman's verified matching fit.
- QC changes are **material search paths only**. Departmental source folders and controls remain separate.

No clothing triangles/buttons/pockets/slits, heads, glasses, epaulettes, ranks, hats, male sources, bodygroup indices or existing materials are edited by FIX04. The complete garment, not a jagged render-only garment fragment, is loaded in the new render checks.

## What this does not establish

A closed finite mesh and successful diagnostic pose fit do not prove lack of clipping in every Source animation. Static prints still change apparent proportions with curvature and bending; this is not a promise of an invariant undistorted emblem in every pose. Engine material limits, compiler behavior, internal/back views and all-animation testing remain separate acceptance items. **No native compiler or game test was run here.**

## Deliverable / application

The compact candidate archive is a **patch against the exact FIX03 source kit**, commit `012f28de040edce26f77319bd85e8fd361a4c1e3`, not a standalone addon or compiled MDL. It contains 55 female band SMDs, 55 departmental QC material-path additions, and 5 VMT + 5 VTF files, plus manifest/documentation. It inherits the separate-model kit; it does not merge departments into a universal model.

Apply with:

```sh
python apply_candidate.py /path/to/extracted_FIX03 /path/to/NEW_FIX04_candidate
```

The output path must not exist. Input/output hashes are checked; baseline is never overwritten. The older `FILES_SHA256_FIX02.json` inherited inside the kit describes FIX02, not this modified candidate. See the FIX04 manifest/receipt instead.

## Reproduction

Scripts use `/var/tmp` for expanded inputs/candidates to avoid saving gigabytes of duplicate kit files. Restore exact FIX02 + apply FIX03 with `restore_sources.py`, then run `build_rim_textures.py` under host Python/Pillow and `build_band_rim.py`, `fit_rim_weights.py` under Blender. Supply all 11 comma-separated `MODELS` and all 5 `DEPTS`; pose fitting needs only `fg,party`, followed by `copy_government_weights.py` for the verified-identical other government meshes. The scripts depend on previous project utilities/artwork stored alongside FIX02/FIX03. Blender 4.5.9, one CPU render process at a time; no denoising.

Build order: texture generation → rim geometry → skin fitting → identical-government fit copy → scope/mesh validation → 165 full-garment-loaded renders → visual review → checkpoint and application test. Do not treat an earlier preview or skipped existing render as current after edits.

`RIM_BUILD.json`, `RIM_POSE_WEIGHT_FIT.json`, `GOVERNMENT_WEIGHT_REUSE.json`, `VALIDATION.json`, and `VISUAL_REVIEW.json` record the actual checks and limits. Review sheets carry department and pose labels. In the first comparison **FIX03 is on the left; FIX04 is on the right**.
