# V15 cyborg export: observed initial failure

The first attempt used `design/v01/cyborg_field.blend`. Observed Blender output:

```
RuntimeError: Unweighted export vertex: cyborg_split_abdominal_-1
```

This is an observed error excerpt, not a reconstructed full execution log. `compile/v15/EXPORT_RUN.log` retains the original orchestrator traceback. The per-variant Blender log path was reused by the retry, so it now contains the later run, not the full original failure. Canonical memory records why a new V15 field copy was necessary. Do not call V01's derived panels fully rigged merely because its base suit was weighted.
