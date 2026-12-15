# V31 working batch — requirements and research

## User feedback and scope
- Ribbon bars accepted in game. This is NOT acceptance of the whole model.
- Rear cyborg antenna: actual seated helmet mount, connector facing wiring, antenna 5–6 cm taller. Reference `uploads/20261215123049_1.jpg`.
- Tall/combat boot cuffs must follow trouser contour and lose the visible open gap; test both sides and motion. Reference `uploads/20261215123511_1.jpg`.
- Knee and elbow pads have NOT been verified repaired. Failed/uninstalled knee candidates are not a fix. Need placement, supports, contour and deformation repair.
- ORPO selectable green beret and strict military cap, retaining peaked cap. Several interchangeable glasses for genuine male04/07/09. Male04 young/aged face textures require a preliminary render before acceptance.
- Actual cyborg visor/glasses interchange; human winter/summer/forest/desert field camouflage.
- Field plate placement and rear grab handle: credible mounting, proper skin weights.
- Belt/cap diamond: inspect actual mesh thickness/integrity/holes/normals and VMT Phong/alpha. Preserve accepted cap silhouette and no blanket nocull/alpha workaround.
- Detailed wear/surface volume/shadows, normals, UVs/baking and material-specific roughness remain requested across the kits. Source Phong is not a drop-in PBR roughness shader.
- Whole shoulderboard seating/weights remain open: V30 diagnostic motion 132 PASS / 498 FAIL. Preserve unified office/parade, unified cyborg, exclusive paired ranks, SEC #001278, native identity heads, prior accepted details and originals/history.
- Publish each verified implementation block promptly. Old intermediate screenshots/renders may be cleared; uploaded references, source assets and archives must remain.

## English documentation/forum research
Read before this checkpoint; these are engineering references, NOT proof that a particular defect has been diagnosed or repaired.

1. https://developer.valvesoftware.com/wiki/$phong
   Phong needs a usable mask; bump-map alpha is commonly the default source and `$basemapalphaphongmask` selects base alpha where supported. Exponent texture R controls exponent, G tint use, A rim mask. Interactions with envmap/transparency differ by Source branch. Inspect actual VMT and VTF channels first; do not blindly add flags.
2. https://developer.valvesoftware.com/wiki/$translucent
   Translucency has sorting/flicker and projected-shadow limitations. Keep opaque hardware opaque; separate real lens surfaces. Binary cutouts may use alphatest. Dilate edge RGB beyond transparent edges for filtering/mips. Alpha-to-coverage behavior needs target-branch confirmation.
3. https://docs.blender.org/manual/en/latest/render/cycles/baking.html
   UVs and an active image target are prerequisites. Tangent normal maps are appropriate for deformation. Cages must correspond to the low-poly topology; extrusion/ray distance affect cross-projection. Implementation should use documentation matching installed Blender 4.5, not assume latest-version parity.
4. https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/solidify.html
   Real thickness and rim geometry can address truly open/thin mesh, but normals and scale matter. Even thickness is approximate and intersections remain possible. Do NOT apply indiscriminate Solidify to every small symbol or overwrite accepted shapes.
5. https://docs.blender.org/manual/en/4.5/render/shader_nodes/vector/normal_map.html
   Normal images should be Non-Color, with matching UV/tangent space. Blender preview is not Source shader validation.
6. https://steamcommunity.com/app/1840/discussions/0/1354868867720708766/
   SFM user reports losing Phong after adding a bump map; a nonblack alpha mask restored the highlight. Useful mask-diagnosis example, not evidence that this project's tiny hardware has that exact fault.
7. https://blender.stackexchange.com/questions/335792/why-does-my-normal-map-bake-come-out-tilted
   Cage/ray directions and unwanted opposite-face projection can bend baked detail. Advice to flatten shading is specific to the planar example, not a universal prescription for rounded helmet/hardware meshes.

## Required diagnostic sequence
Inspect component provenance/topology and winding -> UV/material identity -> alpha/mask pixel ranges and mip behavior -> real thickness and duplicate/coplanar faces -> matching tangent/normal bake -> near/far/grazing preview -> actual Source compiler and game. Only executed stages may be reported PASS. Tiny/thin geometry, wrong mask, reversed normals and sorting remain hypotheses until measured.

## Workspace housekeeping
`authorized_old_preview_cleanup.json` records 125 old intermediate previews removed, 157646084 logical bytes. Uploaded references, models, textures and immutable archives were excluded. A subsequent read-only image-size scan timed out; no further cleanup was executed by that scan.

## Current implementation status
No V31 geometry installed or published at creation of this note. V30 remains the immutable published base. Use a new additive patch/version rather than modify its archive or hardlinked files in place.
