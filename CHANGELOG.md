# Changelog

All notable changes to **SC4 Turkish Landmarks** by **Kara Production** are documented in this file.

## [0.1.0-alpha.1] - 2026-12-26

### Added
- Project repository structure (`SC4-Turkish-Landmarks`) and automated Steam/Plugins detection.
- Read-only Maxis Landmark calibration analyzer (`scripts/sc4_inspect_readonly.py`) for inspecting `SimCity_1.dat` and `SimCity_4.dat` (never modifies or redistributes game files).
- BAT4Blender camera, sun, and zoom calibration integrated into the headless Blender pipeline (4 rotations, 5 zoom levels, MaxisNite night rendering).
- **Galata Kulesi (Galata Tower)** V0.1 prototype:
  - High-detail procedural Blender model with historically accurate proportions (62.59 m height, 16.45 m outer diameter, tapered stone body, mid-level circular apertures, upper arched observation gallery, cantilevered balcony, lead-clad conical roof, Ottoman finial, historic stone plaza, benches, bollards, and warm night illumination).
  - Real procedural stone masonry, ashlar limestone, weathered lead roof, wrought-iron, timber, and cobblestone textures.
  - Day and MaxisNite renders across all 4 rotations (South, East, North, West) and 5 zoom levels.
  - High-resolution showcase previews and side-by-side Maxis calibration comparison.
  - Custom Landmarks menu icon (44×176 SC4 4-state button strip).
  - Modular SC4 package (`SC4Model`, `SC4Desc`, `SC4Lot`) compiled via `fshgen` and pure-Python DBPF/Exemplar/LTEXT encoder with unique TGI namespace `0x9B4001xx`.
- PowerShell tooling: `install.ps1`, `uninstall.ps1`, `build.ps1`.
- Documentation: `README.md`, `ROADMAP.md`, `TEST_GUIDE.md`, `TEST_REPORT.md`, `THIRD_PARTY_NOTICES.md`.

### Status
- **Visual Approval Pending:** Galata Kulesi prototype awaits user visual review before proceeding to Kız Kulesi and Anıtkabir.
- **In-Game Testing:** Marked `Pending In-Game Testing` (SimCity 4 was not launched automatically).
