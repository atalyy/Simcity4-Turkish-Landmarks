# SC4 Turkish Landmarks Expansion Pack — V1.0

**Developer:** Kara Production  
**Target:** SimCity 4 Deluxe Edition (Steam)  
**Version:** `1.0.0` (12 Turkish Landmarks / 14 Modular Packages)

A comprehensive landmark expansion pack bringing **12 of Turkey's most iconic historical, cultural, and architectural monuments** to **SimCity 4 Deluxe Edition**, calibrated directly to **BAT4Blender** camera angles (4 rotations × 5 zoom levels) and **Maxis** color, luminance, and **MaxisNite** lighting standards.

---

## Included Landmarks (12 Monuments · 14 Independent Modules)

### V0.1 — Istanbul & Ankara Icons

| Galata Kulesi *(Approved In-Game)* | Kız Kulesi *(Water + Land Alt)* | Anıtkabir *(Full 5×4 + Compact 3×3)* |
| :---: | :---: | :---: |
| ![Galata Kulesi](previews/galata_kulesi/galata_hero_day.png) | ![Kız Kulesi](previews/kiz_kulesi/kiz_kulesi_hero_day.png) | ![Anıtkabir](previews/anitkabir/anitkabir_hero_day.png) |

### V0.2 — Historic Mosques & Towers

| Ayasofya | Sultanahmet Camii | İzmir Saat Kulesi | Atakule |
| :---: | :---: | :---: | :---: |
| ![Ayasofya](previews/ayasofya/ayasofya_hero_day.png) | ![Sultanahmet Camii](previews/sultanahmet_camii/sultanahmet_camii_hero_day.png) | ![İzmir Saat Kulesi](previews/izmir_saat_kulesi/izmir_saat_kulesi_hero_day.png) | ![Atakule](previews/atakule/atakule_hero_day.png) |

### V0.3 — Palaces, Stations & Modern Landmarks

| Dolmabahçe Sarayı | Haydarpaşa Garı | Selimiye Camii | Sazova Masal Şatosu | Çamlıca Kulesi |
| :---: | :---: | :---: | :---: | :---: |
| ![Dolmabahçe Sarayı](previews/dolmabahce_sarayi/dolmabahce_sarayi_hero_day.png) | ![Haydarpaşa Garı](previews/haydarpasa_gari/haydarpasa_gari_hero_day.png) | ![Selimiye Camii](previews/selimiye_camii/selimiye_camii_hero_day.png) | ![Sazova Masal Şatosu](previews/sazova_satosu/sazova_satosu_hero_day.png) | ![Çamlıca Kulesi](previews/camlica_kulesi/camlica_kulesi_hero_day.png) |

---

## Specifications & Unique TGI Registry

| Module | Milestone | Lot | Plop / Upkeep / Bulldoze | Landmark / Park Effect | Model GID | In-Game Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `GalataKulesi` | V0.1 | 2×2 | §45,000 / §120 / §4,000 | 55/22 · 25/16 | `0x9B400100` | **Passed & Approved** |
| `KizKulesi` *(Water/Land)* | V0.1 | 2×2 | §48,000 / §135 / §4,500 | 60/24 · 22/14 | `0x9B400200` | Pending In-Game Testing |
| `KizKulesiKara` *(Land Alt)* | V0.1 | 2×2 | §48,000 / §135 / §4,500 | 60/24 · 22/14 | `0x9B400E00` | Pending In-Game Testing |
| `Anitkabir` *(Full Campus)* | V0.1 | 5×4 | §95,000 / §220 / §9,000 | 85/32 · 45/26 | `0x9B400300` | Pending In-Game Testing |
| `AnitkabirKompakt` *(Compact)* | V0.1 | 3×3 | §72,000 / §175 / §6,500 | 75/28 · 38/22 | `0x9B400D00` | Pending In-Game Testing |
| `Ayasofya` | V0.2 | 4×4 | §120,000 / §260 / §12,000 | 95/36 · 35/20 | `0x9B400400` | Pending In-Game Testing |
| `SultanahmetCamii` | V0.2 | 4×4 | §110,000 / §240 / §11,000 | 90/34 · 40/22 | `0x9B400500` | Pending In-Game Testing |
| `IzmirSaatKulesi` | V0.2 | 1×1 | §22,000 / §65 / §2,000 | 40/18 · 30/16 | `0x9B400600` | Pending In-Game Testing |
| `Atakule` | V0.2 | 2×2 | §55,000 / §150 / §5,000 | 65/28 · 20/14 | `0x9B400700` | Pending In-Game Testing |
| `DolmabahceSarayi` | V0.3 | 5×3 | §135,000 / §300 / §13,500 | 95/38 · 50/28 | `0x9B400800` | Pending In-Game Testing |
| `HaydarpasaGari` | V0.3 | 4×3 | §82,000 / §190 / §8,000 | 75/28 · 24/16 | `0x9B400900` | Pending In-Game Testing |
| `SelimiyeCamii` | V0.3 | 4×4 | §105,000 / §225 / §10,500 | 92/34 · 38/22 | `0x9B400A00` | Pending In-Game Testing |
| `SazovaSatosu` | V0.3 | 3×3 | §62,000 / §145 / §6,000 | 70/26 · 48/24 | `0x9B400B00` | Pending In-Game Testing |
| `CamlicaKulesi` | V0.3 | 2×2 | §90,000 / §210 / §8,500 | 80/32 · 22/16 | `0x9B400C00` | Pending In-Game Testing |

> **Global Static Validation:** 14/14 modules passed · 1,690 unique non-DIR TGIs · 0 cross-module collisions · 20 non-empty S3Ds per module · Day + MaxisNite FSH verified.

---

## Installation

All 14 modules are independent and can be installed together or individually into:
`Documents\SimCity 4\Plugins\KaraProduction\TurkishLandmarks\<ModuleName>\`

```powershell
# Install all 14 modules
.\install.ps1

# Install a single module
.\install.ps1 -Module Ayasofya

# Uninstall safely (never touches TurkishApartments or SC4-Advanced-Roads)
.\uninstall.ps1
```

## Documentation
- [CHANGELOG.md](CHANGELOG.md)
- [ROADMAP.md](ROADMAP.md)
- [TEST_REPORT.md](TEST_REPORT.md)
- [TEST_GUIDE.md](TEST_GUIDE.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
