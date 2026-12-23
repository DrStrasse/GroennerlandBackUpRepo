# Female headwear refit v1 — `_hair` variants (block 2)

Same method as `headwear_refit_v1/` (bare hats), applied to the
`hat_{peaked,cap,beret}_hair.smd` files: affine stage 1
(`scripts/refit_headwear_v1.py --suffix _hair`) + smooth-field stage 2
(`scripts/refit_headwear_v1_stage2.py --suffix _hair`) for cap/beret;
peaked and Hawke cap/beret affine-only. `_hair` files are the same hat
topology as bare hats (V13 hair-state fits, ≤0.23 SU from bare), so the
same head-seating objective applies.

Archive: `headwear_refit_v1_hair_changed_meshes.zip.00/.01/.02` (split
40 MB parts; reassemble with
`cat headwear_refit_v1_hair_changed_meshes.zip.* > headwear_refit_v1_hair_changed_meshes.zip`),
180 SMD, 112,278,763 bytes,
sha256 `8ce3ac2c045183ab182d46e0a9193f7e30805bf55970acaf71819cde38caa9f5`.
Overlay over the same V12 `source_current` paths; QC unchanged.

Verification (rest pose, full mesh, FG + Party; other departments share
FG geometry): **50/60 PASS** (pen ≤ 1.5%, band_med ≤ 0.35 SU);
5 borderline gap (0.38–0.41, pen ≤ 1.0%); 4 FAIL — Hawke
`hat_cap_hair` / `hat_beret_hair` (pen 7.0–9.5%, band_med 0.89–1.04,
affine-only, same known limitation as bare hats).

Not run: StudioMDL / GMod / flex. `fix05_hair_hat1-3` (Hair bodygroup
states 4–6) not included — separate block if needed.
