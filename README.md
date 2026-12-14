# Groennerland — V16 clean model inputs and painted/equipped cyborgs

Start with [canonical memory](GROENNERLAND_MEMORY.md) and [current instructions](compile/v16/README.md).

- [Clean compiler archive](compile/v16/clean_sources_v16.zip): 15 QC folders, all local SMD/VTA/animations/physics together; 11 humans and four cyborgs. Includes runtime materials, editable texture extractions and compiler/collection helpers. **Not compiled or game-accepted.**
- [Actual cyborg masters, renders and gallery](design/v16/) — woodland/urban/winter/parade. Equipment is weighted geometry; gameplay behavior and full NPC locomotion remain unfinished.
- [Gathered Drive originals](sources/v16/) — 20 project files and 16 original QC sets, kept separate from current model inputs. Three large private archives remain unavailable above connector 100MiB limit. This is not a complete Drive mirror.
- [Static/import QA](reports/v16/) — 15 local sets passed, all SMD/physics roundtrip, complete human VTA direct-coordinate verification, 115 VTF decoded. One BST shrinkwrap reference warning retained and independently checked.
- [Recovery/toolchain](toolchain/) and [tool packages](tools/packages/) — use Git LFS pull. Installed caches/private credentials are excluded.
- [Earlier versions](design/v15/) remain preserved. Accepted cap-diamond front and V13/V14 constructions were not intentionally changed.

No matching studiomdl/runtime test has run here. Base-game include models are external dependencies. New MDL/VVD/VTX/PHY are not fabricated. Full backup inventory: BACKUP_MANIFEST.json; sync verification: backup/V16_SYNC_VERIFICATION.json.
