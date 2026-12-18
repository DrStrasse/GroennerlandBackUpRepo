# WIP02 geometry pass

8 automatic views plus1 manually annotated extreme profile, robust multiview fit; face envelope, convex nasal dorsum/tip, malar/buccal planes, supraorbital ridge, chin pad/labiomental fold, thinner lip proportions. Extra quad refinement and shallow nasolabial/under-eye/forehead/glabella detail applied in actual mesh space. Occiput raised/reduced below; pinna asymmetry; side-part haircut and comb direction instead of radial cap. Original face-photo atlas/eye textures copied byte-identically fromv01. Generic MediaPipe starting connectivity still used; not a scan or final manual retopology.

Excluded search results: restored/AI-segmented anatomy, other artists3Dheads, watermarked Gettyphotos from texture baking, bearded army-thumbnail mismatch from all fitting. Older/date-uncertain BWphotos constrain anatomy, not age-specific wrinkle copying. Sourcephotos outsideuserprovided set are not tobe bundled in publication whenlicenseisuncertain.

## Subsequent visual checks and fixes
- Initial extra refinement only split old facets: replaced by Catmull-Clark smoothing of basis and all shape keys.
- Replaced missing hair-cap polygons (zipper-like gaps) by a continuous narrow part. Hair remains a procedural WIP cap, not final groom.
- Modeled bilateral recessed nostril cavities and independent eyebrow hair curves.
- Tried a new film-frame atlas with masked illumination normalization. **Rejected after actual render review** because of a conspicuous cheek-lighting patch; original v01 atlas restored. No claim that the new albedo is the delivered texture.
- Smoothing reopened the blink targets. Added final-domain lid seam closure; must recheck the new actual render, not only key names.
- Likeness is NOT approved; untextured render still shows oversimplified eye/brow/cheek/ear anatomy. Native GMod export/integration not done.
