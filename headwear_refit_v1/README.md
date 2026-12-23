# Female headwear refit v1 — bare hats (hat_peaked / hat_cap / hat_beret)

Overlay on top of the immutable V12 `source_current` tree
(`projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current`
on branch `characters/civil-service-women-full-fix05`). Unzip and copy
`modelsrc/<owner>/<dept>/` over the same paths in the source tree. QC files
are unchanged (they already reference these filenames); heads, Hair0,
belts and holsters are untouched.

## Archive

`headwear_refit_v1_changed_meshes.zip` — 180 SMD (10 owners × 6 departments
× 3 hat types), 112,147,697 bytes,
sha256 `4165c25880f06ee1223816f8621296dc236316dd276b08352ac265a3086cfa15`.

Verify: `sha256sum headwear_refit_v1_changed_meshes.zip`

## Method

- **Stage 1** (`scripts/refit_headwear_v1.py`): per owner×hat-type affine
  fit (dx/dy/dz, per-axis scale 0.86–1.06, pitch/roll) against a BVH
  signed-distance objective on the V12 head. All hat verts are 100%
  `Bip01_Head1`, so the transform is a pure mesh offset.
- **Stage 2** (`scripts/refit_headwear_v1_stage2.py`): smooth-field radial
  seating (7×7×7 position-space grid, gain 0.55, 2 rounds, safety pass)
  for `hat_cap` / `hat_beret` only. `hat_peaked` and Hawke cap/beret are
  affine-only — the peaked band contains thin chain/badge geometry that
  the field tears, and Hawke's low narrow head (Z 8.50 vs 11.4–11.9)
  cannot seat the shared cap/beret crown without folding it.
- Only vertex positions (and normals, stage 1) change. UVs, weights,
  materials, skeleton, QC: byte-identical to the V13 overlay.

## Verification (rest pose, full mesh, BVH signed distance)

Targets: penetration ≤ 1.5%, seating-band median ≤ 0.35 SU.
FG + Party audited (`audit_fg.json`, `audit_party.json`); the other four
departments share FG geometry exactly (verified byte-for-byte), so they
are covered by the FG result. **52/60 PASS; 4 borderline peaked**
(band_med 0.35–0.41, pen ≤ 1.1%, visually clean); **4 FAIL —
Hawke hat_cap / hat_beret** (pen 8.0–8.8%, band_med 0.70–0.97; better
than V13's 1.55–1.92 / 9.8%, but not seated). V13 baselines were
band_med 0.49–1.92 across the board.

Not run: StudioMDL / GMod / flex. This is a source candidate, same
status as V13. `hat_*_hair` and `fix05_hair_hat1-3` variants are the
next block.

Scripts: `scripts/refit_headwear_v1.py`, `scripts/refit_headwear_v1_stage2.py`,
`scripts/audit_headwear_fit.py`, `scripts/render_headwear_fit.py`.
