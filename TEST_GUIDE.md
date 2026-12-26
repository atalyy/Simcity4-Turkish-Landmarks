# In-Game Test Guide — SC4 Turkish Landmarks

> **Important:** Do NOT test inside your main city saves. Always use a disposable test region/city.

## Installation Check
1. Confirm the module is installed at:
   `Documents\SimCity 4\Plugins\KaraProduction\TurkishLandmarks\GalataKulesi\`
2. Confirm the following files exist:
   - `GalataKulesi.SC4Model`
   - `GalataKulesi.SC4Desc`
   - `GalataKulesi.SC4Lot`

## In-Game Verification Checklist (Galata Kulesi)
Status: **Pending In-Game Testing**

1. **Menu Visibility**
   - Open SimCity 4 Deluxe Edition and load a test city.
   - Open **Civic → Landmarks** menu.
   - Verify **Galata Kulesi / Galata Tower** appears with its custom icon, name, description, and cost.
2. **Placement & Footprint**
   - Plop Galata Kulesi on flat land (2×2 lot).
   - Confirm no brown box, missing textures, or z-fighting.
   - Confirm it does NOT auto-grow on any zone.
3. **Camera Rotations (All 4)**
   - Rotate camera South, East, North, West.
   - Verify correct silhouette, lighting direction, and no clipping/missing tiles.
4. **Zoom Levels (All 5)**
   - Zoom from Z1 (farthest) through Z5 (closest).
   - Verify crisp scale transition and alignment with neighboring Maxis buildings.
5. **MaxisNite Night Lighting**
   - Switch game to Night view.
   - Verify warm facade/window/balcony illumination without overly dark or neon artifacts.
6. **Stats & Effects**
   - Query the building.
   - Verify Plop Cost, Monthly Maintenance, Bulldoze Cost, Power/Water consumption, Landmark Effect, and Park Effect.
7. **Uninstall Safety**
   - Before removing the plugin, bulldoze any placed instances in the test city, save, and exit.
   - Run `.\uninstall.ps1` and verify only `KaraProduction\TurkishLandmarks` is removed.
