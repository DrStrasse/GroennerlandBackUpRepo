> CURRENT continuation state: read WORK_STATE_CURRENT.md first. V3 head/leg candidate installed in66QC;71-page review saved; remaining cap self-overlap diagnosed; full FIX05/ranks not complete.

# FIX05 — intermediate checkpoint, NOT COMPLETE

## Completed this continuation
- Exact women FIX04, FIX02 donor subset and Army V35 donor subset restored; INPUTS_RESTORED.json and restore.log confirm success. Baseline 3809 original file hashes verified.
- apply_collar.py executed successfully.55 nonparty QC/assets edited in separate hardlink candidate; cloth/Ribbons/bands/holsters retained,55 collar badge assets removed. COLLAR_STAGE.json and interim BODY_MIGRATION_COLLAR_STAGE.json generated. Final presets/multipliers remain pending ranks/headwear.
- Persistent stageA patch archive FIX05_STAGE_A_COLLAR_CHECKPOINT.zip contains changed payloads plus deletion manifest against immutable exact FIX04 archive. NOT full sources/not final. This protects changes if /var/tmp is lost.
- Actual85 rank donors audited: each department has17 different geometry+normal fingerprints. Gestapo/Komitet all17 byte-identical. DONOR_RANK_AUDIT.json.
- build_rank_trial.py adapted from old uniform_fix02 builder: FG17 grades, first female_01 only, per-side blank shoulder frame and upper_long surface, up to3 triangle-interpolated bone weights; actual relief height retained (old .9 reduction removed). Isolated rank_trial directory, not candidate QC,17 actual meshes generated.0 ray misses,~10284 distinct samples/side; trial not full acceptance.
- render_rank_trial.py rendered all17 grades with real texture/material resolution, both shoulders bind-pose. FIX05_RANK_TRIAL_00_16.jpg presented. Full00,09,16 and sheet inspected.
- Important visual finding:09–16 braid visible, but high-rank individual symbols NOT sufficiently distinguishable in this wide overview. Need close-ups/source donor comparison before accepting. Do NOT automatically install this trial everywhere. TRIAL_VISUAL_REVIEW.json.
- Isolated trial meshes+17 raw PNGs+scripts/reports persisted in FIX05_RANK_TRIAL_CHECKPOINT.zip (~12.9MB). Receipts CHECKPOINT_RECEIPTS.json. No final source archive yet.
- LEG_MATERIAL_AUDIT.json resolves actual33 model/dept material chains (11 women x FG/Party/Army),2skirts,heads/hands. All use same leg material u_9888d9e716ad91b7 even black-named skirt meshes. Actual VTF decoded:16x16 ALL RGB(189,161,140)=#BDA18C. Confirmed leg material geometry bounds in LEG_CONSTANT_COLOR_FINDING.json. No leg recoloring/edit made yet. Need individual source-skin comparison, NOT arbitrary constant assumption.

## Next
1. Trial high-rank closeups plus source donor same-light renders: establish whether symbols obscured by braiding or fit; preserve actual insignia, no fabricated duplicate ranks. Then proper per-department fits including V35 Army,all11women, pose checks before installation.
2. Individual head/hair+3 hats inspection/fitting and compatibility table; retain base hair and native Head1 weights1. No work on this yet.
3. Leg materials per woman; preserve geometry,UV,weights,skirt/shoes/shared face materials. Current constant confirmed but target not chosen/validated.
4. Expand55Epaulettes to19states00–16,17none,18approvedblank only after actual meshes validated. Party remainsblank. Update metadata,presets,bodyindex migration and all hashes.66independentQC.
5. Fullbefore/after+posechecks,bandsrecheck, separate fullFIX05archive and verified publication. NativeStudioMDL/GMod unavailable: explicitly unpassed.

## Paths/processes
- /var/tmp/gr_female_fix05/{baseline_FIX04,candidate,donor_FIX02,donor_V35,rank_trial,rank_review_raw,archives}; bulk transient, not workspace-snapshot-safe. Restoring helper available.
- /home/user/projects/civil_service/female_fix05_reference/FIX05_RU.txt and Rank_table_v08.md are authorized spec references.
- All processes exited:restore fix05-fix04-eb5384c7;collar fix05-954f1217;trial fix05-17-8b875e9d;render fix05-17-e2cc6d45.
- Blender /home/user/.local/opt/blender-4.5.9-linux-x64/blender; use -b -t1 and OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1. Initial cold startup >30s; use start_process rather than bash timeout. PythonPILavailable; Blender noPIL, decode through existing external helper.
- Baseline/candidate share hardlinks: MUST unlink before every write. FIX04 immutable. Bulk ZIPs stay /var/tmp; workspace snapshots128MB limit. Never expose auth key.
- Do not label intermediate checkpoints FIX05 finished. Men/cyborgs untouched;cyborgs explicitlydeferred.
