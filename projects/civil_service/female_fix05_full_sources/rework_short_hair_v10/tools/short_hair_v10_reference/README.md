# Reference geometry and art-development scripts
These are the actual workspace scripts used for development. They intentionally retain environment-specific paths and neighbouring helper dependencies. They are NOT certified portable one-click regeneration tools. Some named V10b scripts generate intermediate inputs for the selected V10c pipeline, not the final installed hair sheet.

Selected final pipeline: native-source texture preparation -> bake_short_base_v10_continuous_uv.py -> finish_short_base_v10_fibres.py -> build_short_base_v10_continuous_mesh.py. Immutable native heads and the weighted cranial boundary are read-only. The full archive already contains every resulting SMD/QC/VMT/VTF and the editable PNG masters; no prior archive is required to obtain model inputs.

For portable PNG-to-VTF export use ../short_hair_v10/rebuild_texture_masters.py.
