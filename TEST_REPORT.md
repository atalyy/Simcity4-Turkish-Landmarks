# Test Report — SC4 Turkish Landmarks V0.1 (Galata Kulesi)

**Date:** 2026-12-26  
**Developer:** Kara Production  
**Target Game:** SimCity 4 Deluxe Edition (Steam, App ID `24780`)  
**Installed Module:** `GalataKulesi` (`Documents\SimCity 4\Plugins\KaraProduction\TurkishLandmarks\GalataKulesi`)

## 1. Environment Detection
- **Steam SC4 Path:** `C:\Program Files (x86)\Steam\steamapps\common\SimCity 4 Deluxe`
- **Active Plugins Path:** `C:\Users\Excalibur\OneDrive\Belgeler\SimCity 4\Plugins`
- **Existing Mods Preserved (Untouched):**
  - `KaraProduction\TurkishApartments`
  - `zzz_SC4-Advanced-Roads`
  - `Network Addon Mod` / `NAM.dll`
- **Render Engine:** Blender 4.5.9 LTS Cycles (`OPTIX` on NVIDIA GeForce RTX 5060 Laptop GPU, executed at `BelowNormal` priority)
- **Model Compiler:** `fshgen 0.2.1` via OpenJDK 25.0.4.1

## 2. Maxis Calibration Comparison (Read-Only Analysis)
Measured from local `SimCity_4.dat` (strictly read-only; no game files copied or redistributed):

| Asset | Mean RGB | Mean Luminance | Mean Saturation |
| :--- | :---: | :---: | :---: |
| Maxis Big Ben (Z5 S Ref) | (112.7, 97.5, 87.3) | 100.0 | 0.26 |
| Maxis Taj Mahal (Z5 S Ref) | (125.7, 111.2, 107.6) | 114.0 | 0.23 |
| **Galata Kulesi (Ours, Day Z5 S)** | **(102.6, 96.3, 86.9)** | **97.0** | **0.20** |
| **Galata Kulesi (Ours, MaxisNite Z5 S)** | **(98.0, 87.4, 74.5)** | **88.7** | **0.25** |

## 3. Static DBPF Package Validation
| File | Size | Unique TGIs | Contents | Duplicates | Corrupt | Status |
| :--- | ---: | ---: | :--- | :---: | :---: | :---: |
| `GalataKulesi.SC4Model` | 324,257 B | 109 | 88 FSH (44 Day + 44 MN), 20 S3D (5×4), 1 DIR | 0 | 0 | **PASS** |
| `GalataKulesi.SC4Desc` | 6,956 B | 4 | 1 Building Exemplar, 2 LTEXT, 1 PNG (176×44 icon) | 0 | 0 | **PASS** |
| `GalataKulesi.SC4Lot` | 456 B | 1 | 1 LotConfig Exemplar (2×2 ploppable, `GrowthStage=0xFF`) | 0 | 0 | **PASS** |

- **Cross-file TGI collisions:** 0
- **Reserved GIDs:** `0x9B400100` (Model/S3D/FSH), `0x9B400101` (Exemplars/LTEXT)
- **Maxis Cohort Inherited:** `(0x05342861, 0xCA386E22, 0x0A64ED55)` (verified read-only against `SimCity_1.dat`)

## 4. In-Game Verification Status
> **SimCity 4 was NOT launched automatically per user constraints.**

| Test Case | Status |
| :--- | :--- |
| Landmarks menu icon & name visibility | **Pending In-Game Testing** |
| Plop placement on 2×2 flat lot (no brown box) | **Pending In-Game Testing** |
| Non-growable confirmation | **Pending In-Game Testing** |
| 4 camera rotations (S / E / N / W) | **Pending In-Game Testing** |
| 5 zoom levels (Z1–Z5) alignment | **Pending In-Game Testing** |
| MaxisNite night lighting transition | **Pending In-Game Testing** |
| Query stats (cost, upkeep, power, water, effects) | **Pending In-Game Testing** |
