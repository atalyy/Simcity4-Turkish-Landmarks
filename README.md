# SC4 Turkish Landmarks Expansion Pack

**Developer:** Kara Production  
**Target:** SimCity 4 Deluxe Edition (Steam)  
**Version:** `0.1.0-alpha.1` (Galata Kulesi visual approval prototype)

A modular landmark expansion pack bringing Turkey's iconic historical, cultural, and architectural monuments to **SimCity 4 Deluxe Edition**, calibrated directly to **BAT4Blender** camera angles and **Maxis** color/luminance/contrast standards so every landmark blends seamlessly into the original game.

---

## V0.1 Prototype — Galata Kulesi (Galata Tower)

> **Status:** Built, statically validated, and installed for review. **Awaiting user visual approval** before starting Kız Kulesi and Anıtkabir. In-game checks are marked **Pending In-Game Testing**.

| High-Res Day | High-Res MaxisNite | Architectural Detail |
| :---: | :---: | :---: |
| ![Galata Tower Day](previews/galata_kulesi/galata_hero_day.png) | ![Galata Tower MaxisNite](previews/galata_kulesi/galata_hero_night.png) | ![Galata Tower Detail](previews/galata_kulesi/galata_detail_top.png) |

### All 4 Camera Rotations (Game Scale Zoom 5 — Day)
![4 Rotations](previews/galata_kulesi/galata_4rotations_z5_day.png)

### Day vs MaxisNite (Game Scale Zoom 5)
![Day vs Night](previews/galata_kulesi/galata_day_vs_night_z5.png)

### All 5 Zoom Levels (Z1 – Z5)
![5 Zooms](previews/galata_kulesi/galata_5zooms_south_day.png)

### Specifications
- **Real Proportions:** 62.59 m conical roof peak (66.6 m with gilded Ottoman alem finial), 16.45 m outer base diameter.
- **Lot Size:** `2×2` tiles (32 m × 32 m), ploppable only (`GrowthStage = 0xFF`).
- **Menu Category:** Landmarks (native SC4 menu, custom 4-state `176×44` icon).
- **Cost / Upkeep / Bulldoze:** §45,000 / §120 mo / §4,000
- **Utilities:** Power `18`, Water `12`
- **Effects:** Landmark Effect `55 / 22`, Park Effect `25 / 16`
- **TGI Namespace:** `0x9B400100` (model S3D/FSH), `0x9B400101` (exemplars & bilingual LTEXT)

---

## Maxis Graphics Calibration
Original Maxis landmarks (`Big Ben`, `Taj Mahal`) were inspected locally in read-only mode to calibrate lighting and palette (no game assets are redistributed):

- **Maxis Big Ben (Z5 S):** Mean RGB `(112.7, 97.5, 87.3)` · Luminance `100.0` · Saturation `0.26`
- **Galata Kulesi (Ours, Day Z5 S):** Mean RGB `(102.6, 96.3, 86.9)` · Luminance `97.0` · Saturation `0.20`

---

## Installation

```powershell
# Install built module(s) into Documents\SimCity 4\Plugins\KaraProduction\TurkishLandmarks
.\install.ps1

# Install a single module
.\install.ps1 -Module GalataKulesi

# Uninstall safely
.\uninstall.ps1
```

Existing plugins (such as `TurkishApartments` and `SC4-Advanced-Roads`) are **never** modified.

## Rebuilding from Source

```powershell
.\build.ps1 -Mode all
```

Requires Blender 4.5+ (portable or installed), Python 3.12+ with `pillow` and `numpy`, Java (for `fshgen`), and `fshgen.jar`.

---

## Roadmap
See [ROADMAP.md](ROADMAP.md) for the full V0.1 / V0.2 / V0.3 landmark plan.

- **V0.1:** Galata Kulesi *(current prototype)* · Kız Kulesi *(locked)* · Anıtkabir *(locked)*
- **V0.2:** Sultanahmet Camii · Ayasofya · İzmir Saat Kulesi · Atakule
- **V0.3:** Dolmabahçe Sarayı · Haydarpaşa Garı · Selimiye Camii · Sazova Masal Şatosu · Çamlıca Kulesi

## Documentation
- [CHANGELOG.md](CHANGELOG.md)
- [ROADMAP.md](ROADMAP.md)
- [TEST_REPORT.md](TEST_REPORT.md)
- [TEST_GUIDE.md](TEST_GUIDE.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
