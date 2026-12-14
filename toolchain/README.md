# Toolchain recovery

Start with `../GROENNERLAND_MEMORY.md`. This folder is a handoff, **not evidence of a completed Source build**.

## Preserved packages

`../tools/packages/` holds actual files, not only download links:
- Blender 4.5.9 Linux x86_64 binary archive, official SHA256 list, corresponding Blender source archive.
- Pinned SourceIO and Blender Source Tools source archives; unpacked sources remain in `../tools/`.
- Git LFS 3.8.1 Linux amd64 archive.
- CPython 3.13 Linux x86_64 wheels and pinned requirements.
- Debian trixie Wine 10 amd64 packages and missing-on-this-base dependencies; PRoot, Wine Mono 9.4 MSI. This is not a complete Debian OS or a 32-bit Windows stack.
- Crowbar 0.74 EXE and original archive in `../tools/Crowbar_0.74/`; corresponding source archive under packages/addons.

Package hashes, sizes, versions and origins are in `LOCK.json`, `ARCHIVES.json` and `WINE_PACKAGES.json`. Blender and Git LFS binary hashes were checked against official published hashes. Other observed hashes are inventory checks, not an additional publisher signature. Debian packages were downloaded through signed apt metadata. Upstream notices remain inside original archives/packages; do not remove them. Blender source is preserved alongside the binary. Other corresponding upstream source locations/license notes are in `SOURCES.md`.

## Restore on compatible Linux

```sh
git lfs install
git lfs pull
python3 toolchain/restore.py --verify
python3 toolchain/restore.py --blender
python3 toolchain/restore.py --python-env
# Optional extraction, NOT a promise that GUI/compilation will work rootless:
python3 toolchain/restore.py --wine-files
```

Python 3.13 and basic OS facilities (`tar`, `xz`, `dpkg-deb`, supported libc/graphics libraries) must already exist. Python wheels are platform-specific. The Blender archive contains its own Python; the external venv is for packaging/check scripts.

Register Blender Source Tools by adding `tools/BlenderSourceTools` to `sys.path`, importing `io_scene_valvesource`, then calling `register()`. SourceIO likewise uses `tools` in `sys.path`. Exact examples are in existing `scripts/test_source_import.py`, `prepare_source_v11.py` and `roundtrip_source_v11.py`.

## Wine / Windows status

Actual Wine `--version` test passed: **wine-10.0 (Debian 10.0~repack-6)**. PRoot also runs its version command. **Crowbar GUI and studiomdl are NOT verified under this rootless sandbox.** Rootless initialization failed on relocated NLS/DLL paths (`cannot get path to ntdll.so`). `wine_rootless_experimental.sh` preserves the unsuccessful experiment for diagnosis, not a working launcher.

`Dockerfile` is a recovery recipe only. Docker is unavailable in this sandbox; no container image was built, tested or archived. Building it needs a base image/network and should pin an actual image digest. Use native Windows with installed Garry's Mod as the primary compiler environment, or validate a complete Wine container first. A 32-bit compiler may require Wine32/i386 and its dependencies; these are not bundled by the amd64-only package set.

## Compiler — explicit external dependency

Crowbar is a frontend/decompiler, **not the game's studiomdl binary**. `compiler_paths.example.json` intentionally has null paths. No matching licensed game compiler/runtime was present; no new MDL was compiled. A few public Source SDK reference headers are preserved under `tools/refs/source_sdk_2013`, with license and commit. They are not a studiomdl implementation; the audited public SDK utils tree does not contain studiomdl.

Obtain the compiler and required DLLs from the legitimate target game's SDK/install, record version and SHA256, and configure actual local paths. Do not redistribute proprietary game binaries without permission. The project does not require passwords or private keys in GitHub.

## Resume checks

```sh
python3 scripts/audit_male_sources.py
python3 scripts/check_source_project.py
# After a real compilation, using the actual resulting model and log:
python3 scripts/check_compiled_set.py /path/to/model.mdl --log /path/to/studiomdl.log
```

The binary companion checker deliberately refuses missing/truncated/mismatched MDL/VVD/VTX. It never generates dummy binaries or changes `release/ready/index.json` to ready. Runtime, face, animation, physics and author acceptance remain separate.

Private backup keys were temporary under `/tmp`; they are intentionally NOT in these archives. Future agents may need renewed GitHub write authorization. The project/tool files themselves are recoverable through Git LFS.
