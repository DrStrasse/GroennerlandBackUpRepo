# Blender / Source setup

- Blender 4.5.9 LTS executable: `/home/user/.local/opt/blender-4.5.9-linux-x64/blender`.
- Official download: https://download.blender.org/release/Blender4.5/blender-4.5.9-linux-x64.tar.xz . Installed binary is in excluded .local directory and may need downloading again after workspace restoration.
- SourceIO: `/home/user/tools/SourceIO`, commit 2e7a2294c182bb764549f3c0163da7f56faeeee8. Insert /home/user/tools into sys.path; import SourceIO; SourceIO.register().
- Blender Source Tools: `/home/user/tools/BlenderSourceTools`, commit 3d5fd9bf681547d86fa369715a0e8dd6013edcb7. Insert that directory into sys.path; import io_scene_valvesource; io_scene_valvesource.register(). Registration checked; SMD importer/exporter operators present. SMD roundtrip not yet tested.
- Actual MDL test script: `/home/user/scripts/test_source_import.py`; log: `/home/user/tools/import_test.log`.
- male_04.mdl import completed: 35 meshes, 1 armature, 25844 vertices; 53 material datablocks, 81 image datablocks including startup data. Some external textures absent (Engine/eye-cornea, models/body/mp_arm); detailblendmode 14 shader handler error in log. Full material/render parity NOT established.
- No Crowbar decompilation or Source recompilation performed. No modified user models saved. Original extracted models remain in `/home/user/models_source/GroennerOfficersUndScientists`.


## V12 recovery update
Actual install archives are now preserved under `tools/packages/`; hashes in `toolchain/LOCK.json`. Start with `toolchain/NEXT_AGENT.md` and `toolchain/README.md`. Matching game studiomdl remains external; Crowbar is cached but GUI/rootless execution is not validated. See the latest canonical memory for limits, skeleton and release blockers.
