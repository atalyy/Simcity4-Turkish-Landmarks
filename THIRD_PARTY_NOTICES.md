# Third-Party Notices

## Original Assets
All 3D models, textures, renders, icons, scripts, and SC4 exemplar/lot definitions in this repository are **original works by Kara Production** unless explicitly noted otherwise.

## Tools & References Used During Build
- **BAT4Blender** by `memo33` (`https://github.com/memo33/BAT4Blender`)
  - Referenced for SimCity 4 camera angles, zoom pixel densities (`zoom_sizes`), sun orientation, and TGI instance ID conventions.
  - Lighting rig (`light_rig.blend`) used locally during rendering only; not redistributed in this repository.
- **fshgen** by `memo33` (`https://github.com/memo33/fshgen`)
  - Used locally at build time to compile Blender OBJ LOD slices and PNG renders into valid `.SC4Model` archives (S3D + QFS/DXT1 FSH). Not redistributed in this repository.
- **Blender** (`https://www.blender.org`) — GPL-3.0-or-later
- **Pillow & NumPy** — Python imaging and numeric libraries used by build/validation scripts.

## Copyrighted Game Files
- **No original SimCity 4 game files** (`SimCity_*.dat`, `EP1.dat`, Maxis models, or Maxis FSH textures) are included in this repository or in any release package.
- Local read-only inspection (`scripts/sc4_inspect_readonly.py`) reads the user's legally installed Steam copy solely to calibrate lighting, palette, contrast, and exemplar structure.
