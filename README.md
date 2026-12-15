# Groennerland — V24 RC1 source compilation test

## Current downloadable test

- [Download source ZIP](compile/v24_rc1/compile_test_v24_rc1.zip) — use the file page Download button or Git LFS pull, NOT a pointer file.
- [Russian compilation instructions](compile/v24_rc1/README.md)
- [Known unfinished defects](compile/v24_rc1/KNOWN_ISSUES.md) and [test checklist](compile/v24_rc1/TEST_REPORT.md)
- [Archive SHA256](compile/v24_rc1/SHA256SUMS.txt); [verified payload receipt](reports/V24_ARCHIVE_VERIFICATION.json)

15 complete local source sets, own `v24_rc1` model/material namespace. Default compiler selection: 10 office/parade humans. Field and 4 cyborgs are included ONLY as explicitly unfinished optional diagnostics. Full NPC contracts, field equipment repairs and cyborg repairs are NOT finished. **No compiler or game run is claimed.** New generals 13-16 are installed in all 10 office/parade humans; 9 lowerbody states and real hand replacements are included.

The ZIP contains the full current compile-test inputs/materials and helpers. The loose Git tree below is still the older full-project V16 backup; this delivery is NOT a claim that all V17-V23 design masters/history have now been backed up. Preserve that distinction. Unzip before running helpers, since large model/material trees live INSIDE the ZIP rather than being duplicated here.

---
## Earlier full-project backup (historical)

# Groennerland — V16 clean model inputs and painted/equipped cyborgs

Start with [canonical memory](GROENNERLAND_MEMORY.md) and [current instructions](compile/v16/README.md).

- [Clean compiler archive](compile/v16/clean_sources_v16.zip): 15 QC folders, all local SMD/VTA/animations/physics together; 11 humans and four cyborgs. Includes runtime materials, editable texture extractions and compiler/collection helpers. **Not compiled or game-accepted.**
- [Actual cyborg masters, renders and gallery](design/v16/) — woodland/urban/winter/parade. Equipment is weighted geometry; gameplay behavior and full NPC locomotion remain unfinished.
- [Gathered Drive originals](sources/v16/) — 20 project files and 16 original QC sets, kept separate from current model inputs. Three large private archives remain unavailable above connector 100MiB limit. This is not a complete Drive mirror.
- [Static/import QA](reports/v16/) — 15 local sets passed, all SMD/physics roundtrip, complete human VTA direct-coordinate verification, 115 VTF decoded. One BST shrinkwrap reference warning retained and independently checked.
- [Recovery/toolchain](toolchain/) and [tool packages](tools/packages/) — use Git LFS pull. Installed caches/private credentials are excluded.
- [Earlier versions](design/v15/) remain preserved. Accepted cap-diamond front and V13/V14 constructions were not intentionally changed.

No matching studiomdl/runtime test has run here. Base-game include models are external dependencies. New MDL/VVD/VTX/PHY are not fabricated. Full backup inventory: BACKUP_MANIFEST.json; sync verification: backup/V16_SYNC_VERIFICATION.json.
