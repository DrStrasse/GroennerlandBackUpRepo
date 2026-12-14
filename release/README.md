# Build outputs

- `candidate_addon/`: actual staged VMT/VTF for testing; no newly compiled model yet.
- `ready/`: verified compiled artifacts only; currently empty except status documentation.

Never copy legacy input MDLs here and label them new builds. Required runtime companions are `.mdl`, `.vvd`, `.dx90.vtx`; `.phy` for verified physics, optional `.ani`. `.vta` is facial animation SOURCE, not a texture or obligatory runtime file. There is no standard Source `.vte` or `.x90` file extension.
