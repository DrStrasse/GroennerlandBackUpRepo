# Groennerland — project backup

Start with `GROENNERLAND_MEMORY.md`. Notes/scripts are saved first; the full asset copy is complete only when `BACKUP_VERIFICATION.json` confirms the asset commit and remote LFS availability.

Large binary assets use Git LFS. Restore with Git LFS installed: `git clone <repository>` then `git lfs pull`. Compare hashes against `BACKUP_MANIFEST.json`.

Credentials, cache, installed Blender and nested tool Git metadata are excluded. Third-party tool sources retain their licenses. Working Blender scenes are not all Source/GMod-validated releases.
