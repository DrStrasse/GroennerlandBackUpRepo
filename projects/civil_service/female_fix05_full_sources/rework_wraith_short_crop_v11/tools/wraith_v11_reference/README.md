# Actual Wraith V11 development scripts
Selected pipeline: build_wraith_v11_crop_surface -> texture_wraith_v11_short_crop -> finalize_wraith_v11_crop_mesh. Final generator adds1320 actual short tapered strand bundles, including120 extra crown bundles. Native faces, eyes and original hairstyles are read-only.

These reference scripts retain environment-specific paths and neighbouring helper dependencies, including the immutable published V10 starting geometry. They are NOT certified portable one-click generators. Procedural surface/alpha/closure support is retained under support; art source under texture_sources/female_wraith/v11_art.

The archive already contains all final SMD/QC/VTA/VMT/VTF and editable PNG masters for all66 models; no older archive is required to obtain compilation inputs. For a portable offline PNG-to-VTF export use ../wraith_v11/rebuild_texture_masters.py.
