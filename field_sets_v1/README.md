# Field / combat sets v1 — male + female, FG / Army / Party / Gestapo / Komitet

Parts only (helmet, cap, knee pads, elbow pads) for 13 owners
(10 women + male_04/07/09), 5 departments each. Archive:
`modelsrc.zip.00/.01/.02` (split 40 MB parts; reassemble with
`cat modelsrc.zip.* > modelsrc.zip`), 260 SMD, 113,646,741 bytes,
sha256 `fae1073e39b2257793767ab83227b3b7afe41be3e945650c24012ec68d8305a3`.
Layout after unzip: `modelsrc/<owner>/<dept>/{field_helmet,field_cap,part_knee,part_elbow}.smd`.

## What is reused (no invented geometry)

- **Helmet**: male_04 `part_helmet.smd` (v16 field model, Head1-weighted,
  sci-fi Stahlhelm with side lamp and chinstrap). Women: affine-fitted
  per owner against the V12 `head.smd` (BVH band objective, verified
  visually front/side/3-4). Men: original per-owner stahlhelm SMDs from
  `forces_source` (male_04 = v16 field helmet, male_07/09 = their
  `*_stahlhelm.smd`). Department copies share geometry; tinting is via
  the existing stahlhelm materials at compile time.
- **Knee pads**: male_04 `part_knee.smd` (calf-weighted cups + straps)
  used as-is for all owners — verified visually on female_04 pants,
  male_07 and male_09 bodies (generic design, one size fits all 13).
- **Elbow pads**: derived from the same knee pad (`scripts/make_elbow_master.py`):
  each half mirrored (cup to the back of the arm), scaled 0.5, reweighted
  to `Bip01_*_Forearm`, placed on the elbow joint from the ref skeleton.
  Shape/straps/buckles are the knee pad's own; only scale, mirror and
  placement are new. Verified visually on female_04.
- **Caps**: women — `hat_cap` from `headwear_refit_v1/` (same file,
  self-contained copy as `field_cap.smd`). Men — per-owner
  `cap_MP_MAI_maleXX.smd` originals from `forces_source`.

## QC integration

`scripts/add_field_bodygroups.py <in.qc> <out.qc>` appends
`field_helmet`, `field_cap`, `knee`, `elbow` bodygroups (studio + blank,
v16 pattern) after the last existing bodygroup, before the first
`$sequence`. No existing line is reordered or reformatted. Example:
`examples/civil_service_female_04_fg_field.qc` (diff vs the V12 QC is
additions only). Copy the part SMDs next to the patched QC and compile
with your own StudioMDL run.

male_04/Army already has a complete field model in `compile/v16`
(helmet/knee/vest/belt/gear bodygroups) — the parts here match it.

## Known limitations

- Helmet dome clearance ~0.4 SU on women (band_med 0.42–0.60 after
  affine fit; visually seated). Knee/elbow pads are one-size masters;
  they fit all 13 owners visually but were not per-owner re-fitted.
- Elbow pads are knee-pad adaptations, not dedicated modelling —
  crude but functional; a dedicated elbow pad model is a candidate
  follow-up.
- StudioMDL / GMod / flex not run. Source candidates only.
