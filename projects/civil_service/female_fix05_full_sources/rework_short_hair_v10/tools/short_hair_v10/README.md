# Editable V10 texture masters
Python3.11+ with NumPy and Pillow. From the source root: `python tools/short_hair_v10/rebuild_texture_masters.py --verify-only`. Without --verify-only exports VTFs after intentional PNG edits; update your file-integrity manifest after editing.

Diffuse PNGs are2048x1024, normal PNGs1024x512. Hair and owner-skin underlayer share one padded atlas/material. Exact archived working VTFs were regenerated from these PNGs and hash-checked. This tool does not compile models, edit original shared face textures or access the network.
