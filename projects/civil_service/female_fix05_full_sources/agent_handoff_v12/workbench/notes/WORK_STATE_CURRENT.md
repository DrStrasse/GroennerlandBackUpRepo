# FIX05 — CURRENT checkpoint after headwear/legs implementation

## User instruction
User explicitly wants the checks done, all female hats individually fitted and everything brought to high quality. Do NOT ask whether to continue; already authorized. Do not pass off trials as finished FIX05. Men/cyborgs remain untouched/deferred. FIX04 immutable.

## Installed candidate: stageB / head_trial_v3 (NOT full FIX05)
- `/var/tmp/gr_female_fix05/candidate`: 66 independent female QC updated, source modelnames now `gr/uniform_fix05/{department}/{female_id}.mdl` to avoid overwriting FIX04 at runtime.
-55 nonparty Collar badges removed as previously, Collar blank0; cloth/Ribbons protected.
-198 hats installed (3x66), fitted per woman. FG/ORPO/security/Army geometric fits share verified same target geometry/material remapping; PARTY source has genuinely different peaked hat geometry and cap UV and was fitted separately, NOT substituted by FG. All per-department original hat UV/material names and skeleton/frame equality asserted on installation.
-42 models (7 separate-hair women x6departments) have3 additional distinct fitted hair files, appended Hair4/5/6, with original four states untouched. Headwear stays0/1/2/3. Native head and original hair unchanged. Hats rigid native Head1 weight1. Original long-hair weights retained (female02/Hawke not all rigid; intentional).
-132 skirt meshes (11x6x2): only actual leg material LABEL changed; every coordinate/UV/weight/rest-of-source byte retained.11 per-woman matte hosiery VMT/VTF pairs sampled from actual cheek/jaw albedo; same tone for both shoes. Shoes/fabric/face/hands/pants2/3 untouched.
-Important correction to prior finding: constant #BDA18C16x16VTF is PUMPS legs only; BOOTS use native skirt/skirt_black texture. `LEG_CONSTANT_COLOR_FINDING.json` corrected. `LEG_MATERIAL_AUDIT.json` resolves33model/dept chains,22skirt variants.
-`install_fitting_candidate.py` executed PASS; NOT safe to rerun on already modified root MODELS (expects original Hair4). For reconstruction start fresh restored baseline + apply_collar + installed minimal inputs then installer.
-`FITTINGS_INSTALLED_STAGE.json`, `FIX05_HAIR_HAT_COMPATIBILITY_CANDIDATE.json`, `FIX05_BODY_MIGRATION_INTERIM.json`, `FIX05_PRESETS_CANDIDATE.json`. Group order/Wraith preserved, actual interim body multipliers recomputed, saved numeric body values incompatible. Rank expansion will change them again.
-Integrity `sources_after_fitting.log`:3906files,0errors. `preflight_fittings.py`/`FITTINGS_PREFLIGHT.json`: all66 QC/catalog/input/VMT paths pass, max39material slots, ALL66 above old32limit; target compiler untested.3289 protected baseline files compared unchanged + extra explicit head/hair/upper/pants checks. Native false.
-Root candidate `COMPILE_DRY_RUN.txt`, `KNOWN_LIMITATIONS.md`, old qa_reports/PACKAGE_PREFLIGHT still historical FIX04 and need final refresh, do not treat them as current acceptance. New current dryrun66commands in project `compile_dry_run_after_fitting.txt`. Final metadata/docs not yet complete.

## CRITICAL new visual diagnosis / immediate next action
V3 much better, but NOT ideal. All11 four-view sheets visually examined. Residual cap-band patching at female04/Fang/Hawke, and Rochelle ponytail at rear rim. Some Hair/band clipping and headset exclusions remain.

**Confirmed cap defect is in hat geometry, NOT just hair:**
-`/var/tmp/gr_female_fix05/head_review/trial4_female_fang_side_bare_hatonly.png` rendered WITHOUT HEAD AND WITHOUT HAIR and still shows gray/black self-overlap patches at cap band. Last image inspected. Merely tucking hair further cannot solve this.
-Likely cause: `fit_headwear_v2.py` fit() radial skull projection `q=center+ray/length*(dist+.14)` CLAMPS inner/outer layered cloth/band vertices onto exactly the SAME radius, collapsing their thickness -> coplanar material/normal z-fighting. In addition finite-difference inverse-Jacobian normals were singular there (already repaired inV3,29,031 opposed normals corrected).
-Next implement monotonic radial compression preserving layered radial ordering instead of hard clamp. Proposed for clamped original affine radius L and limit D=skull_hit+.14: `newr=D+a*(L-D)`, positive slope a~.08–.1, bound total inward correction <=.10SU to keep >=.04SU skull margin. This separates original inner/outer layers rather than coalescing. Do not just lift whole hat. Test on Fang cap WITHOUT head/hair first; then all models/materials.
-Use optimized no-Jacobian position fit as in `fit_party_headwear.py`, then reconstruct normals from original hard/smooth groups as `repair_fitted_normals.py`/`repair_party_normals.py`; avoid singular inverse-Jacobian normals entirely. Preserve source material/piping/visor/crown/insignia and Head1 weight1.
-Need ensure closed internal cap/crown underside intersections are distinguished from actual exterior clipping. `HEADWEAR_CLEARANCE_DIAGNOSTIC.json` contains overlap candidates, not acceptance. Peaked hat internal underside plane aroundz68.62 intersects scalp internally; zero overlap across whole closed hat is not sensible exterior criterion.
-Possible accessory exclusions from diagnostics: female04 and Rochelle Headset3+beret (12/5candidate overlaps). Other tested glasses/headsets zero candidates, not full animation pass.

## V4 isolated focused trial — NOT installed, not accepted
-`patch_remaining_head_fits.py` produced `/var/tmp/gr_female_fix05/head_trial_v4` hardlinked fromV3, unlinks before edits.
-Extra cap-hair tuck for04/Fang/Hawke using FULL hat surfaces rather than only cloth. Rochelle local rear lower-rim ponytail arch, no whole-hat lift/native head haircut. `HEAD_FIT_FOCUSED_CORRECTIONS.json`12rows.
-Valid normal fallback patched (degenerated/flattened corners initially produced a few zero normals; function now falls back to original normal and reads fromV3 so repeat is deterministic/idempotent).
-V4 does NOT solve self-overlap in cap band; confirmed hat-only diagnostic. Rochelle arch still leaves some tail crossing; not final.
-Do NOT install V4 as approved fix. Installed candidate/checkpoint remains V3.
-V4 rendered16FGviews,8partyfront/side,8posed head controls +hat-only diagnostic. These are transient; reproducible from minimal saved V3 input checkpoint and scripts.

## Other QA and deliverable created in this turn
-`render_heads.py` now supports STAGE before/trial2/trial3/trial4, DEPT=fg/party, MODELS comma list, VIEWS front/side/back/top, BARE1, HATONLY1, POSE head_turn/head_tilt. Uses `render_mesh_fast.py` inline: fast rest geometry; actual vectorized Head1-subtree skin deformation for35deg worldZ turn and20deg worldY tilt, weighted native long hair, not just rotating whole scene.
-FG before/V3 after:44+44 images (all11x4views with4hat states). Separate-hair bare-head before/after:28+28 images (7x4), native scalp retained. Integrated-hair06/07/Rochelle/Zoey not bald-mesh-cut.
-PARTY before/V3after:22+22 front/side images, unique hat geometry retained. Back/top PARTY and full color variants not yet fully rendered.
-V3 posed controls22 (11turn+11tilt). Inspected full02turn and01tilt; hats follow head properly in these examples. NOT full motion/native/arms/crouch acceptance.
-Leg comparisons11full4figure renders, both shoes before/after; full all11 contact sheet inspected. Matte per-woman shades, reasonably skin-informed; lighting positions differ in four-figure composite, do NOT claim pixel-superimposed before/after for legs.
-**User-facing main document** `FIX05_HEADWEAR_AND_LEGS_REVIEW.pdf`:71pages,18,952,179bytes at last build. Cover+22FGcomparison+14bare+11party+11headpose+11leg+open checks. V3 installed-candidate only, explicitly states V4 is unaccepted/not installed and remaining cap/tail problems. PDF page1/2/last rendered/inspected; margins fixed (440x165image strips), last page within bounds. Made via `make_review_pdf.py` and transient reportlab. Source eye shaders/external eye VTFs unsupported in Blender: white/simplified eyes do NOT mean actual heads/eyes were edited.
-`FIX05_HEADWEAR_BEFORE_AFTER_F01.jpg` already presented to user during progress, V3 clear improvement. `FIX05_LEGS_ALL11_TRIAL.jpg` also saved, not presented.
-Need present main PDF when ending this response; do not call it final FIX05.

## Rank work (still NOT installed into55QC)
-Actual85donor meshes audited,17distinct geom/normal fingerprints each department; FG/ORPO/security geometry/UV exact-equivalent, Army V35 own frame/geometry/UV. Gestapo/Komitet byte-identical.
-`build_ranks_v2.py` generated17grades for first female01 across5departments only, isolated `/var/tmp/gr_female_fix05/rank_trial_v2`. Uses per-shoulder clean frame/surface barycentric<=3weights, actual donor heights. `RANK_FIT_V2.json`.
-`plan_rank_relief_clearance.py` plans actual insignia component outward lifts above occluding braid; original13diamond and16sword/planet/gear visible in closeups. V2source-vsfit8closeups09..16; full09/13/16inspected. `RANK_RELIEF_VISUAL_REVIEW_V2.json`.
-Grades09–12 donor meshes heavily simplified4800triangles, small stars not acceptably legible after lift. DO NOT count distinct hashes as visual approval. UV star palette(.34375,.09375) plusoutboardx>5 selects SAME triangles as connected-component extraction; no recovered star detail. `RANK_RELIEF_CLEARANCE_PLAN_V2_COMPONENTS_ONLY.json` retains earlier plan, current plan also UV-validates same selection. No fabricated duplicate ranks accepted.
-Need solve actual source-star readability without silently substituting invented ranks, generate all11x5 properfits, full17rankbothshoulders and poses, then expand Epaulettes00–16,17none,18approvedblank. Party staysblank. Final body/presets/hashes/current docs and separate FULL ZIP publication still pending.

## Persistence / reconstruction — IMPORTANT snapshot limits
-Workspace **`FIX05_FITTING_INPUTS_CHECKPOINT.zip`80,560,741B SHA256 `d55a2f7a2d7b3639ae2b5932e60f05f686bee5b69469f57a7aea6b2c6415d93a`** is the SUCCESSFULLY PERSISTED minimal reconstructible V3 source inputs,130payloads allSHAverified (`FITTING_INPUTS_CHECKPOINT_VERIFIED.json`). Contains `head_trial_v3` FG+PARTY hats/hair (108SMD) and11legVMT/VTFpairs (22), scripts/reports, expected complete candidate FILES_SHA256. Not full FIX05, not deliverable final ZIP.
-If /var/tmp lost: restore exact original inputs using restore_inputs.py; fresh baseline->candidate, apply_collar; extract these saved folders under `/var/tmp/gr_female_fix05`; run install_fitting_candidate; verify candidate3906file integrity expected; run preflight. V4 can be regenerated from savedV3 withfocusedscript, but is not accepted.
-Full V3 candidate delta ZIP192,989,240B and `.tar.xz`159,346,680B are ONLY `/var/tmp/gr_female_fix05`, NOT workspace (too large128MBsnapshot). FulltarSHA `ce24bc261d711b901a5e2c63ac63aa0393cbc9d38bcf0288f23316d66bfe1657`,618payloads allSHAverified `FITTINGS_CHECKPOINT_VERIFIED.json`. FITTINGS_CHECKPOINT_RECEIPT refers this transient archive. Not final/full source archive.
-Slow preset8 solid_checkpoint.py was terminated after9min; do NOT reuse. `solid_checkpoint_fast.py` lzma fast HC3 dict32MiB completed but still159MB; full archives moved transient. `persist_fitting_inputs.py` made80MBminimal zip safe workspace. Existing old rank trial13MB+collarstage520KB checkpoints retained unchanged.
-Workspace project~115MB last observed (includes old13MB); newly created inputs80MB+PDF19MB+othernewfewMB, keep below per-turn snapshot cap. Do not copy bulky fullZIPs into workspace.
-Read-only baseline linked candidate: unlink before ANY write. No credentials packaged/exposed.

## Process state
All render/fit/install/verify/checkpoint processes were observed completed at last bash (`ps` no Blender).
-StageB installer fix05-66-f7edaaec PASS; verifier fix05-dce2420e PASS; FGv3 render fix05-f1f6183c done; PARTY fit fix05-21a6bd8e done; party render fix05-db8210a7 done;bare fix05-989bf722 done;headpose fix05-188d6a99 done;focused renders fix05-d88ff6ef / fix05-548c6f82 done;cap diagnostic fix05-25834d6b done. No automatic future QA is running.
-Original slow solid compression PID30525 explicitly terminated; fast checkpoint process fix05-7c08be4b completed.
-`reportlab`, `pymupdf`, numpy host etc installed transient `/var/tmp/gr_female_fix05/python_deps`; use PYTHONPATH there for PDF inspection. PDFcode adds deps itself. Blender path same4.5.9, low-memory max2–3concurrent processes. Prior v1fit killed OOM when5Blendersran; do not repeat that concurrency.
