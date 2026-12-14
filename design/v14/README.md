# V14 — collar and pocketless tunic

Eight new Blender copies: FG / ORPO / ARMY / SEC, office and parade.
Author positively assessed the V13 cap. Its geometry, UVs, weights and materials are preserved in V14.

Chosen permitted pocket option: no pockets. Removed all eight separate welt / lower welt objects (four false pocket imitations). The tunic underneath was already continuous; no holes needed patching. Tunic geometry, UVs and weights are retained.

Collar palette: uniform outer cloth matching tunic; dark internal neck / facing panels. Removed rectangular paint-mask spill onto body / shoulders. Cuffs retained. Central closure ends are clipped and capped at z58.20, below the neck opening, removing old rod-like overrun inside the throat area.

Open gallery.html (self-contained static HTML, 21 images), or the full-size PNGs. This is an artistic correction for author review, not a compiled Source addon. Existing source/ and candidate VTF files remain V11, stale for V14. Bake / LOD / VTA / eyes / animation / physics and actual game compilation are not completed by this correction.

Saved-file checks are in audit.json: selected visible meshes and all cap meshes geometry / UVs / weights, materials except intentional tunic recolor; center closure geometry is intentionally clipped and capped below the neck opening, rig matrices, full remaining mesh count-material inventory, cuffs, pockets absent and 136 rank objects retained. Hidden high-detail reference geometry is not fully rehashed. Static checks are not motion/contact or runtime acceptance.

Canonical record: ../../GROENNERLAND_MEMORY.md. Previous V13 masters are not overwritten. Rebuild order: fix_tunic_v14.py, then trim_closure_v14.py, then audit_tunic_v14.py, then package_v14.py.
