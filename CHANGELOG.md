# Changelog

All notable changes to **SC4 Turkish Landmarks Expansion Pack** by **Kara Production** are documented in this file.

## [0.4.0-overhaul.1] - 2026-12-27

### Visual Overhaul (Quality Gate: Sultanahmet Camii & Atakule Only)
- **Root-Cause Fix:** Replaced flat procedural shader colors and vertically-streaked 2D brick projections with `1024×1024` weathered architectural diffuse + bump PNG textures (`assets/shared_textures/`) using proper `BOX`/`UV` projection, plus upgraded `fshgen` compression from `Dxt1` to `Dxt3` for smoother 4-bit alpha on thin spires/railings.
- **Sultanahmet Camii (`0x9B400500` preserved):**
  - Rebuilt with authentic Istanbul Küfeki limestone ashlar masonry, weathered charcoal-pewter ribbed lead domes & semi-domes, 4 corner weight-turrets, 3 tiers of carved recessed arched windows + 20-window drum, columned arched cloister courtyard (`revaklar`), monumental portal gates (`taçkapı`), octagonal şadırvan, 6 stepped-şerefe minarets, Sultanahmet Park perimeter walls, walkways, organic cypress/plane trees, streetlamps, and warm MaxisNite architectural floodlighting.
- **Atakule (`0x9B400700` preserved):**
  - Rebuilt with weathered Ankara panelized architectural concrete, 3 vertical structural piers, panoramic glass elevator track, 16 underside crown support brackets, dark reflective mullioned curtain-wall glass revolving restaurant, open-air observation deck railing, segmented red-and-white broadcast spire with aviation beacon, terraced shopping podium with entrance canopy/steps, and landscaped park plaza.
- **Verification:** Added `scripts/verify_fsh_roundtrip.py` (unpacks compiled `.SC4Model` FSH textures and checks PSNR, luminance drift, and alpha fidelity against original Blender renders) and generated 4-rotation (Day + MaxisNite), 5-zoom, and local Maxis comparison sheets.
- **Gate:** Remaining 9 landmarks are held pending user visual approval of Sultanahmet Camii & Atakule.

## [1.0.0] - 2026-12-27

### Added — Complete 12-Monument Expansion Pack (14 Modular Packages)
- **V0.1 Completion:**
  - `KizKulesi` (water/land placeable Bosphorus islet tower with stone seawall, pier, lantern dome, MaxisNite glow)
  - `KizKulesiKara` (dedicated land/shoreline alternative)
  - `Anitkabir` (5×4 full campus: Hall of Honor, Road of Lions, Ceremonial Plaza, colonnades, symbolic towers, Turkish flag with crescent & 5-pointed star)
  - `AnitkabirKompakt` (3×3 compact urban lot edition)
- **V0.2 Completion:**
  - `Ayasofya` (ribbed Great Dome, windowed terracotta drum, semi-domes, buttresses, 4 distinct Ottoman minarets)
  - `SultanahmetCamii` (cascading ribbed blue-lead domes, 6 minarets, domed courtyard with şadırvan)
  - `IzmirSaatKulesi` (4 columned Moorish fountain pavilions, bronze-rimmed illuminated clocks with hands, ribbed lead dome)
  - `Atakule` (125 m white concrete tower, glazed revolving restaurant crown, red-and-white spire)
- **V0.3 Completion:**
  - `DolmabahceSarayi` (5×3 Bosphorus palace with ribbed Ceremonial Hall dome, symmetrical neoclassical wings, formal gardens)
  - `HaydarpasaGari` (4×3 neo-Renaissance sandstone terminal with twin slate turrets and illuminated central clock pediment)
  - `SelimiyeCamii` (4×4 Sinan masterpiece with octagonal drum, 8 weight turrets, ribbed single great dome, 4 triple-balcony minarets)
  - `SazovaSatosu` (3×3 fairytale castle with white stone walls, turquoise-blue conical turrets, gilded spires)
  - `CamlicaKulesi` (2×2 tulip-inspired modern TV tower with twin vertical ribs, multi-level glass pods, slender mast)
- **Shared Engine Upgrade (`landmark_engine.py`):**
  - RTX 5060 `OPTIX` GPU acceleration + `OPTIX` GPU denoiser
  - Maxis-calibrated procedural stone, marble, travertine, lead, slate, cobblestone, and water materials
  - Organic multi-tuft Mediterranean cypress trees and proper Turkish flag geometry
- **Validation & Packaging:**
  - Global cross-pack TGI verification passed across all 14 modules (1,690 unique non-DIR TGIs, 0 collisions, 20 non-empty S3Ds each).
  - Individual ZIP packages for every module + full expansion pack bundle `SC4-Turkish-Landmarks-V1.0-FullPack.zip`.

### Status
- **Galata Kulesi:** Passed in-game testing and user-approved (preserved untouched).
- **Remaining 11 landmarks (13 modules):** Statically validated & installed; marked `Pending In-Game Testing` (SimCity 4 was not launched automatically).

## [0.1.0-alpha.1] - 2026-12-26
- Initial Galata Kulesi prototype, BAT4Blender calibration, read-only Maxis analyzer, and DBPF/fshgen pipeline.
