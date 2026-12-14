# Current handoff — V16 (overrides historical paths below)

- Read `GROENNERLAND_MEMORY.md` latest V16 sections and `compile/v16/README.md`. Clean source archive is `compile/v16/clean_sources_v16.zip`, 15 QC sets/293 local inputs. QC, all local SMD/VTA/idle/ragdoll/physics live together per model. Materials and texture sources outside model folders.
- 11 genuine human VTA sets,4painted/equipped cyborg variants. Native face/eyes/physics inputs included; no fabricated cyborg VTA. All15static checks and independent SMD/VTA import passed;115VTF decoded. One BST warning retained, independently checked by direct exact-coordinate matching. See reports/v16 and completion marker in V16_ROUNDTRIP_RUN.log.
- Matching compiler/game tests NOT performed. Cyborg locomotion NOT implemented. External stock human include-MDLs resolved by installed game. Neck fit after restoring native full head, flex/eye motion, attachments/physics/bake/LOD/gameplay still need visual/runtime review. Do not call sources a finished playable release.
- New masters/renders/gallery: design/v16/cyborg_*.blend, gallery.html. Human accepted V13/V14 and badge-front V15 constraints preserved. New cyborg masters have used textures packed/unused datablocks purged.
- Original sources: sources/v16/source_library_v16.zip (20source files/16originalQCsets), ZIP integrity passed. Three private archives over100MiB still missing; exact IDs/MD5 in DRIVE_SOURCES.json. Avoid asking user to reupload files already collected. No claim of complete Drive mirror.
- Latest backup script scripts/sync_github_v16.py includes sources/. Check backup/V16_SYNC_STATUS.json and V16_SYNC_VERIFICATION.json for actual completion/SHA. Auth only temporary /tmp, excluded. V16 local packaging alone is not a verified upload.

---
# Historical handoff (superseded where conflicting)

# Current iteration: V15 — read this before legacy notes below

- Canonical record: `GROENNERLAND_MEMORY.md`. Current visual masters: `design/v15/`: eight male04 department office/parade variants, genuine male07/male09 FG parade, plus repaired V15 cyborg field copy. V14 construction and accepted V13 cap are retained. Exact cap badge front preserved; only rear thickness extended into supporting cloth. Saved-master audit is static, not animation acceptance.
- All V15 SMD exports must carry successful bidirectional `export_scene_coordinate_checks` against their evaluated Blender export scene. The first SMD-only roundtrip missed BST top-parent-origin subtraction on unparented props; the corrected exporter parents meshes to the common rig with preserved world transforms. Do not regenerate it from the obsolete bootstrap.
- Current Source candidates: `compile/v15/`, not stale `source/` V11. Thirteen actual diagnostic exports: ten current human office/parade, one V04 human field, two cyborg core forms. Read `README.md`, `index.json`, `paths.csv`, per-QC status and roundtrip results. No production-ready model or newly compiled MDL is claimed. `release/ready` remains empty.
- Field human export protects original body; accessories only receive export-local simplification and category bodygroups. Name-based categories are provisional; inspect membership/contact rather than assuming final assembly. Full seventeen independent paired rank groups exist on office/parade, not field.
- V01 cyborg field had unweighted derived panels. `rig_cyborg_field_v15.py` repaired 86 vertices in ten objects in a NEW V15 file via nearest-triangle barycentric suit weights; geometry/materials unchanged. Motion/contact is NOT accepted. Initial error and first failed validation are retained under reports/.
- Native compilation helpers: `compile_all.py` requires actual matching compiler/game and explicit diagnostic acknowledgment. `collect_compiled.py` checks actual binary companions; manual Crowbar run needs explicit `--allow-manual`. No compiler is bundled as a fictional replacement. Crowbar is a frontend.
- Real male07/09 heads are converted to common garment bind; native male09 hand skeleton is not blindly applied. Male06 identity remains blocked. VTA/flex, tracking eyes, activities, ragdoll, bake and final LOD are still pending.
- Latest upload process: `scripts/sync_github_v15.py`; consult `backup/V15_SYNC_STATUS.json` and verification receipt, not an assumed commit. Tools archives and restore instructions below remain relevant. SSH private credentials intentionally are NOT archived.

## Legacy handoff (historical; V15 above overrides current-path statements)

# Latest visual iteration: V14

See `design/v14/README.md`, `gallery.html`, `audit.json` and canonical memory. Author positively assessed V13 cap; preserve it. V14 removes rejected false pocket welts (permitted no-pocket choice), clips/caps old closure ends below the throat opening, and fixes collar palette: uniform outer tunic cloth, dark inner neck facing, no rectangular spill. New Blender copies only. Source exports remain V11, stale for V14; no newly compiled MDL. Do not describe this visual correction as animation / physics / runtime acceptance.

# Latest visual iteration: V13

See `design/v13/README.md`, `gallery.html`, `audit.json` and canonical `GROENNERLAND_MEMORY.md`. V13 corrects cap band materials, strap/cord construction and trouser/shoe coloring in new Blender masters. V11 structured Source exports and candidate VTFs are NOT refreshed for V13. Re-export / bake / optimize before compiling; do not claim V11 Source validation as V13 validation. `rejected_prototype/` is intentionally rejected history, not current geometry.

# Next agent — resume here

1. Read the canonical `../GROENNERLAND_MEMORY.md`, especially its latest V12 handoff section. Legacy notes describe earlier states; use the latest verified sync receipt.
2. Clone the repository with Git LFS; **run `git lfs pull`** before interpreting small pointer files as actual tools or models. Verify `toolchain/LOCK.json` with `restore.py --verify`.
3. Restore Blender and the external Python environment with the documented commands. Installed `.local`, `.venv` and `.cache` paths are disposable and may vanish. Actual archives under `tools/packages` are the recovery source.
4. Current visual masters are the eight V11 office/parade copies; current field master is V04. Never alter original imports or silently overwrite accepted/previous versions.
5. Current structured Source candidates: `source/modelsrc/humans/male_04/<department>/<role>/uniform.qc`; material inputs under `source/materialsrc`; actual candidate VMT/VTF under `release/candidate_addon/materials`.
6. **No verified compiled release exists.** `release/ready/index.json` must stay empty until real compiler + engine validation. Do not copy old source MDLs or change filename extensions to manufacture a release.
7. Read `reports/male_sources.json`: all six source heads have 58 bones and matching hierarchy; male05/07/08 differ only within the 1e-4 local bind tolerance (not a broken rig). Male09 has meaningful hand/bind deviations and needs explicit review. The `male06_dec` folder actually declares male07 and is identity-blocked. Do not invent a male06 or rename male07 as proof of completion.
8. Read `reports/field_parts.json`: real V04 components are inventoried (including vest, knees, helmet, belt/pouches/holster). Inventory is NOT fit/animation acceptance. No elbow component was identified by the current name-based audit; inspect the model and create/identify correct elbow protection rather than claiming it exists.
9. Required architecture: separate weighted SMD parts on an explicitly matching common skeleton, optional bodygroups, 17 independent paired shoulderboard groups, game controller selecting one pair. Standalone accessory MDLs only when genuinely needed, using validated bonemerge/rest alignment. Bodygroups cannot swap collision models.
10. Run `scripts/check_source_project.py`. It checks real dependencies, weights, baseline counts, lowercase structured paths and bodygroup combinations. There are known warnings: all-state triangle review budget, single-mip diagnostic textures, and 128 FG armband rim UV degenerates. Fix final UV/bake/LOD before production. Adding armor to the existing near-budget all-variant models is not a free operation.
11. Obtain/configure the legitimate matching game `studiomdl` plus required DLLs/runtime. Crowbar is already cached, but it is only a frontend. Current Linux Wine version works; relocated/rootless GUI initialization does not. Native Windows is the primary compiler route; Docker recipe is NOT built/tested. No credentials are included.
12. Implement face work honestly: V11 office/parade heads have zero shape keys; transfer the saved source VTA and resolve AU12/AU18 conflicts. Field V04 has a separate earlier facial recovery experiment; do not equate its existence to production flex acceptance in all models. Static baked eye maps are not engine eyeball tracking.
13. Test movement and contact for plates, knees, elbows, armbands, belts and all attachments; retain flexible cloth weights and rigid plate attachment. Recheck eyes/face and simple physics/physgun. A static render or 58 bone names is not animation proof.
14. Compile, retain complete logs and compiler/game hashes, inspect real MDL/VVD/DX90.VTX/PHY, run `check_compiled_set.py`, then MDL roundtrip, game tests and author acceptance. Only then populate `release/ready/` and its index with actual per-model/material links and receipts.
15. Update the canonical MD before every GitHub sync. `scripts/sync_github_v12.py` includes the new folders. GitHub keys in `/tmp` are intentionally not recoverable from this repository; reauthorization may be necessary. Never upload private keys, Steam credentials or a user Wine prefix.

Latest baseline before this handoff: V11 remote main `c61495886ab29d696293994e57fee05d0ee0ee2a`. Handoff publication result belongs in `backup/V12_SYNC_STATUS.json` / `V12_SYNC_VERIFICATION.json`; do not repeat an old SHA as the current head.
