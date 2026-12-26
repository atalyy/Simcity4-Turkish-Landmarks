# Test Report — SC4 Turkish Landmarks Expansion Pack V1.0

**Date:** 2026-12-27  
**Developer:** Kara Production  
**Target Game:** SimCity 4 Deluxe Edition (Steam, App ID `24780`)  
**Installed Location:** `C:\Users\Excalibur\OneDrive\Belgeler\SimCity 4\Plugins\KaraProduction\TurkishLandmarks\`

## 1. Environment & Preservation
- **Steam SC4 Path:** `C:\Program Files (x86)\Steam\steamapps\common\SimCity 4 Deluxe`
- **Existing Mods Untouched:** `KaraProduction\TurkishApartments`, `zzz_SC4-Advanced-Roads`, `Network Addon Mod`
- **Galata Kulesi Preserved:** Working approved files (`0x9B400100`) were kept untouched.
- **Render Engine:** Blender 4.5.9 LTS Cycles (`OPTIX` RTX 5060 GPU + GPU denoiser, `BelowNormal` priority)
- **Model Compiler:** `fshgen 0.2.1` via OpenJDK 25.0.4.1

## 2. Global Static DBPF & Cross-Pack TGI Validation (14 Modules)

| Module | S3D (Non-Empty) | FSH (Day + MN) | Exemplars | LTEXT | PNG Icon | Static Status | In-Game Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `GalataKulesi` | 20 | 88 | 2 | 2 | 1 | **PASS** | **Passed & Approved** |
| `KizKulesi` | 20 | 64 | 2 | 2 | 1 | **PASS** | Pending In-Game Testing |
| `KizKulesiKara` | 20 | 64 | 2 | 2 | 1 | **PASS** | Pending In-Game Testing |
| `Anitkabir` | 20 | 128 | 2 | 2 | 1 | **PASS** | Pending In-Game Testing |
| `AnitkabirKompakt` | 20 | 64 | 2 | 2 | 1 | **PASS** | Pending In-Game Testing |
| `Ayasofya` | 20 | 128 | 2 | 2 | 1 | **PASS** | Pending In-Game Testing |
| `SultanahmetCamii` | 20 | 128 | 2 | 2 | 1 | **PASS** | Pending In-Game Testing |
| `IzmirSaatKulesi` | 20 | 40 | 2 | 2 | 1 | **PASS** | Pending In-Game Testing |
| `Atakule` | 20 | 104 | 2 | 2 | 1 | **PASS** | Pending In-Game Testing |
| `DolmabahceSarayi` | 20 | 128 | 2 | 2 | 1 | **PASS** | Pending In-Game Testing |
| `HaydarpasaGari` | 20 | 108 | 2 | 2 | 1 | **PASS** | Pending In-Game Testing |
| `SelimiyeCamii` | 20 | 128 | 2 | 2 | 1 | **PASS** | Pending In-Game Testing |
| `SazovaSatosu` | 20 | 64 | 2 | 2 | 1 | **PASS** | Pending In-Game Testing |
| `CamlicaKulesi` | 20 | 104 | 2 | 2 | 1 | **PASS** | Pending In-Game Testing |

- **Total Unique Non-DIR TGIs:** `1,690`
- **Cross-Module TGI Collisions:** `0`
- **Corrupt / Empty S3D or FSH Entries:** `0`

## 3. Notes
- SimCity 4 was **not** launched automatically per user constraints.
- Existing city saves were **not** touched.
- Functional transit-enabled rail station variant for Haydarpaşa Garı is noted as an optional future addon; V1.0 ships the validated Landmark edition.
