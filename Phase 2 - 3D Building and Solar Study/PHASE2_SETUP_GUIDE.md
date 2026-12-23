# Phase 2 — Manual Autodesk FormIt Execution & Import Guide

> **Why this guide is included:** Autodesk FormIt Desktop is **not installed** in this local CLI environment, and **Autodesk FormIt Web (`formit.autodesk.com`)** requires interactive sign-in with your free Autodesk Education account (`PDF p. 2`). Follow these steps to produce your native **`.axm`** model file and official **FormIt screenshots** (`phase2/screenshots/`).

---

## Option A — Recommended: Native FormIt Solid Massing (~15 Minutes)

Building the mass natively inside FormIt Web ensures **Levels** gross floor area reporting, **Materials**, **Sun & Shadows**, and **FormIt Pro Solar Analysis** work natively with zero mesh-import limitations.

### Step 1: Open & Sign In
1. Go to [https://formit.autodesk.com](https://formit.autodesk.com) in Chrome or Edge.
2. Sign in with your **Autodesk Education** account (college email gives free **FormIt Pro**, required for Solar Analysis per `PDF p. 2 & p. 6`).
3. Start a **New Sketch** → **File → Save Sketch As** → **`AquaGuard_<RollNo>`** (save locally as `phase2/models/AquaGuard_<RollNo>.axm`).
4. Confirm units are set to **Metres (m)** (Settings/Units icon in top bar).

### Step 2: Set Real Site Location & Satellite Image (`PDF Step 2`)
1. Click the **Location** icon on the toolbar.
2. Paste coordinates: **`11.017056, 76.988619`** (or search **`Sattva Navaratna Residency, Coimbatore`**).
3. Drop the location pin precisely on your apartment block.
4. Click **Import Satellite Image** → finish import.
5. **Capture screenshot:** `phase2/screenshots/formit_site_location.png`.

### Step 3: Draw G+4 Building Footprint & Extrude (`PDF Step 3`)
1. Select the **Rectangle** tool on the ground plane (`z = 0`).
2. Type **`25`** (`Tab` or click next dimension) **`20`** (metres) — *OR* trace the actual apartment roof footprint on the satellite image if you want site-specific measured dimensions!
   - *Note:* If Push/Pull refuses to extrude later, make sure the rectangle lines form a closed face (`PDF p. 6 Troubleshooting`).
3. Double-click the closed rectangular face → drag upward (**Push/Pull**) → type **`17.5`** (5 levels × 3.5 m).
4. Optional parapet: draw a `0.23 m` inset border on the top face and pull the outer ring up **`1.0 m`**.

### Step 4: Turn On Levels (`PDF Step 4`)
1. Select the main G+4 building mass.
2. Open **Properties** panel → check **Use Levels**.
3. Open **Levels** panel → set **5 levels** (`Ground`, `Level 1`, `Level 2`, `Level 3`, `Level 4`) at **`3.5 m` floor-to-floor height**.
4. Confirm FormIt reports:
   - **Floor area per level:** **`500.0 m²`** (if using `25 × 20 m`)
   - **Total Gross Floor Area:** **`2,500.0 m²`**
5. **Capture screenshot:** `phase2/screenshots/formit_3d_view_levels.png`.

### Step 5: Add Rooftop Overhead Tank, Headroom & Sump Near Gate (`PDF Step 5`)
Use the **Rectangle + Push/Pull** tools with the exact dimensions from `phase2/source/building_spec.json`:
- **Staircase & Lift Headroom (North-Center of roof):** `5.0 m × 4.0 m`, height **`3.0 m`** (placed on North edge so it never shades South PV panels).
- **Overhead Water Tank — OHT (North-East of roof):**
  - RCC plinth columns / pedestal: **`1.2 m`** tall (optional for extra realism)
  - Tank body: **`3.0 m × 2.0 m`**, height **`1.5 m`** (**`9,000 L`** — exact PDF example!).
  - Small red box on tank lid: `0.5 × 0.5 × 0.35 m` representing the **AquaGuard HC-SR04** ultrasonic sensor pod.
- **Underground Sump (South-East near Main Gate):**
  - Draw `4.0 m × 3.0 m` near the front gate, extrude slightly above grade (`0.28 m` manhole slab) or `-2.5 m` below ground (`30,000 L`).
- **Optional RWH Filter & Recharge Pit:** Small teal box (`1.6 × 1.2 × 1.1 m`) next to sump + circle (`1.5 m` diameter) for overflow recharge pit.

### Step 6: Note Roof Area (`PDF Step 6`)
1. Click **once** on the top flat roof face.
2. Open **Properties** → note **Area** (`500.0 m²` gross if `25 × 20 m`, or your actual traced satellite roof area!).
3. **Capture screenshot:** `phase2/screenshots/formit_roof_area_measurement.png`.
4. If your real traced roof area differs from `500.0 m²`, update **`phase4/AquaGuard_Phase4_Analysis.xlsx` → `'1_Inputs_Assumptions'!B27`** with the measured area.

### Step 7: Apply Required Materials (`PDF Step 7`)
Open the **Materials** panel and paint surfaces cleanly:
- **Concrete:** Building facade, parapet, headroom, RCC plinth
- **Glass:** Window bands/strips across Levels 0–4
- **Green Roof:** Draw an `8.0 m × 5.0 m` (`40.0 m²`) raised planter zone on the West terrace (`0.25 m` tall) → apply **Green Roof / Grass / Planting** material
- **Solar Panel:** Draw two rows of `6` tilted rectangles (`2.0 m × 1.0 m` each, tilted **`11°` facing South** on the South terrace) → apply **Solar Panel / Photovoltaic** material
- *(Optional)* Blue color for the OHT and teal/grey for sump cover & filter.
- **Capture screenshot:** `phase2/screenshots/formit_3d_materials_tank_sump.png`.

### Step 8: Sun, Shadow & Solar Analysis (`PDF Step 8` & `p. 6 Troubleshooting`)
1. Open the **Sun & Shadows** icon → toggle **Shadows ON**.
2. Set date to **March 21** (Equinox reference date — matches `phase2/exports/shadow_study_*.png`).
3. Set time & capture each required view:
   - **`9:00 AM`** → save as `phase2/screenshots/formit_shadow_0900am.png`
   - **`12:00 PM`** → save as `phase2/screenshots/formit_shadow_1200pm.png`
   - **`3:00 PM`** → save as `phase2/screenshots/formit_shadow_1500pm.png`
4. **If you have FormIt Pro (Education license):**
   - Click **Solar Analysis** icon → select the **roof & facades** → click **Analyze**.
   - Capture **`phase2/screenshots/formit_solar_analysis.png`** (shows kWh/m²/yr heat map).
5. Save your final `.axm` file into **`phase2/models/AquaGuard_<RollNo>.axm`**.

---

## Option B — Importing Our Editable 3D Geometry (Alternative Reference)

Pre-built open-format models sit in `phase2/models/`:

| File | Compatibility | Notes |
| --- | --- | --- |
| `aquaguard_g4_apartment.obj` + `.mtl` | FormIt (Windows / Import), Blender, SketchUp, FreeCAD, MeshLab | Named groups (`Building_G4_Concrete_Structure`, `Overhead_Water_Tank_9000L`, `Underground_Sump_30000L_Cover`, `Solar_PV_Array_12_Panels`, `Green_Roof_Vegetation`, etc.) with materials |
| `aquaguard_g4_apartment.gltf` | Windows 3D Viewer, Blender, online glTF viewers, Three.js | Self-contained glTF 2.0 with PBR materials & embedded binary buffer |
| `aquaguard_g4_apartment.stl` | CAD tools, MeshLab, 3D printing | Clean binary STL mesh (units: metres) |
| `aquaguard_g4_viewer.html` | Chrome / Edge (100% **offline**, zero CDN) | Interactive orbit viewer with live NOAA 9 AM / 12 PM / 3 PM shadow slider |

**How to view immediately:**
- Double-click **`phase2/models/aquaguard_g4_viewer.html`** to orbit the model and scrub shadows across 9:00 AM / 12:00 PM / 3:00 PM and all 4 seasons.
- Or double-click **`phase2/models/aquaguard_g4_apartment.gltf`** to open in **Windows 3D Viewer**.
- In **Autodesk FormIt Windows** (if installed later on lab PC): **File → Import → Locally…** → select **`aquaguard_g4_apartment.obj`** (keep `.mtl` in the same folder) or `.stl`. Set import unit to **Metres**. Note: imported mesh faces are triangulated, so for FormIt's native **Levels** area calculation, Option A (native Rectangle + Push/Pull) is strongly preferred.
