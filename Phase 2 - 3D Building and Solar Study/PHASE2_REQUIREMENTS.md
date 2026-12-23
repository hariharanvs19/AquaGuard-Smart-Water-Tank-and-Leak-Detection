# Phase 2 — Official Requirements, Rubric & Assumptions Audit

**Authoritative Source:** `project specification brief (excluded from public repository)` (Pages 1–6)  
**Deliverable:** **D2** — FormIt images and rainwater calculation  
**Due:** Week 2  
**Rubric Weight:** **11 / 50 marks** (`CO3` / Bloom's `K3`: *"Accurate model and correct RWH calculation"*)  
**Student:** `Hariharan V S`

---

## 1. Autodesk FormIt Availability Audit (Local Environment)

| Check | Result | Evidence |
| --- | --- | --- |
| Desktop Autodesk FormIt installed? | **NO** | `C:\Program Files\Autodesk\` contains only `AdODIS`, `AdskIdentityManager`, and `Autodesk AdSSO`. No `formit` binary on `PATH`. |
| FormIt Web (`formit.autodesk.com`) accessible for automation? | **NO** | Browser web app requires interactive **Autodesk Education Account** sign-in (`PDF p. 2`). |
| Native `.axm` file created? | **NO (Pending manual step)** | Only Autodesk FormIt creates native `.axm` files. |
| Available alternative 3D/CAD/solar tools | **YES** | Python 3.12 (`numpy`, `matplotlib`, `scipy`, `pandas`, `PIL`), Node.js, Edge/Chrome |

**Transparency Rule Applied:** No output in `phase2/` is falsely claimed to be a native Autodesk FormIt model or FormIt Pro Solar Analysis result. Open-standard editable 3D exports (`.obj`, `.mtl`, `.gltf`, `.stl`), a standalone offline HTML5 3D viewer, and exact NOAA solar/shadow analyses are provided as **explicitly labelled alternatives**, alongside a complete manual FormIt execution guide (`PHASE2_SETUP_GUIDE.md`).

---

## 2. Official PDF Phase 2 Requirement Checklist

| Step | PDF Requirement (Pages 3–4, 6) | Delivered (Open Alternative) | Pending (Manual in FormIt) | Status |
| --- | --- | --- | --- | --- |
| 1 | Open `formit.autodesk.com`, sign in, start new sketch, save as `AquaGuard_<RollNo>` | Manual guide provided in `PHASE2_SETUP_GUIDE.md` | Create & save native `AquaGuard_<RollNo>.axm` | **PENDING MANUAL** |
| 2 | Click **Location**, search apartment in Coimbatore, pin site & import satellite image | Real Phase 3 coordinates locked: **Sattva Navaratna Residency (`11.017056°N, 76.988619°E`)** | Pin location & capture satellite underlay in FormIt | **DATA READY / CAPTURE PENDING** |
| 3 | Draw footprint with Rectangle (length × width in m), Push/Pull to height | Editable 3D model (`25.0 m × 20.0 m × 17.5 m`) in `.obj`, `.mtl`, `.gltf`, `.stl`, viewer HTML | Draw natively in FormIt for solid massing | **ALTERNATIVE COMPLETE** |
| 4 | Turn on **Levels** (floor-to-floor height **`3.5 m`**); report gross floor area per level | Exact 5-level schedule (`G, 1, 2, 3, 4 × 3.5 m = 17.5 m`, `500 m²/level`, `2,500 m²` GFA) in `building_area_schedule.csv` | Verify Levels panel readout inside FormIt | **ALTERNATIVE COMPLETE** |
| 5 | Draw **overhead tank** on roof (e.g., `3 m × 2 m × 1.5 m`) & **sump near the gate** | Modeled OHT (`3×2×1.5 m = 9,000 L` + HC-SR04 pod) & underground sump (`4×3×2.5 m = 30,000 L`) near South gate + RWH filter + recharge pit | Re-create/import in FormIt | **ALTERNATIVE COMPLETE** |
| 6 | Note roof area & calculate **RWH (L/yr) = roof area × annual rainfall (600–700 mm, check source) × 0.8** | Full calculation + IMD 1991–2020 source (`618.5 mm/yr`) + monthly/annual/storage/demand/sensitivity outputs in `calculations/` | Replace `500 m²` if actual Sattva site roof differs | **COMPLETE (ASSUMED ROOF)** |
| 7 | Apply materials: **glass, concrete, green roof, solar panel** | All 4 PDF materials applied in `.mtl`, `.gltf`, 3D renders, rooftop plan & HTML viewer | Apply native FormIt Materials library | **ALTERNATIVE COMPLETE** |
| 8 | Export images: **3D view**, **shadow studies (9 AM, 12 PM, 3 PM)**, and **Solar Analysis** | High-res SE/NW 3D views, plans, elevations, 9/12/3 shadow projections & annual sun-path/exposure chart exported in `exports/` | Capture native FormIt screenshots + Solar Analysis (Pro) | **ALTERNATIVE COMPLETE / FORMIT PENDING** |

---

## 3. Data Provenance & Assumptions Register

Every input value used in Phase 2 is strictly classified to prevent mixing real data with design assumptions:

| Parameter | Value | Classification | Source / Basis |
| --- | --- | --- | --- |
| Site Name & Coordinates | `Sattva Navaratna Residency` (`11.017056°N, 76.988619°E`) | **`USER_DATA`** | Real user-supplied coordinates from Phase 3 (`kepler.gl.json`) |
| Building Typology | G+4 apartment (5 levels) | **`PDF_BASELINE`** | Official PDF p. 3 Phase 2 Goal |
| Floor-to-Floor Height | `3.5 m` (total structural height `17.5 m`) | **`PDF_BASELINE`** | Official PDF p. 3 Step 4 |
| Flat Count | `40 flats` (8 flats/floor assumed) | **`PDF_BASELINE`** | Official PDF p. 4 Phase 4 |
| Occupancy & Demand | `4 persons/flat`, `135 LPCD` → `21,600 L/day` | **`ASSUMED` / `CPHEEO_STANDARD`** | Matches Phase 4 Excel `1_Inputs_Assumptions` verbatim |
| Overhead Tank Size | `3.0 m × 2.0 m × 1.5 m = 9,000 L` | **`PDF_BASELINE` (example)** | Official PDF p. 3 Step 5 |
| Annual Rainfall (Range) | `600 / 650 / 700 mm/year` | **`PDF_BASELINE`** | Official PDF p. 3 Step 6 (`650 mm` = Phase 4 KPI default) |
| Annual & Monthly Rainfall (Source) | **`618.5 mm/year`** (Oct `156.1 mm`, Nov `139.7 mm`, ...) | **`VERIFIED_IMD_DATA`** | IMD Climatological Normals 1991–2020, Coimbatore Airport/Obs. (`imd.gov.in`) |
| Runoff Coefficient (RCC Roof) | `0.80` | **`PDF_BASELINE`** | Official PDF p. 3 Step 6 |
| Tanker-Equivalent Water Cost | `₹1,000 / 6,000 L` (`₹0.1667 / L`) | **`ASSUMED`** | Matches Phase 4 Excel `1_Inputs_Assumptions` verbatim |
| Building Footprint (`L × W`) | `25.0 m × 20.0 m = 500.0 m²` | **`ASSUMED_DESIGN`** | Representative 40-flat G+4 block (fits Phase 4's `200–600 m²` range; NOT surveyed) |
| Net Open Roof Slab | `474.0 m²` (excl. `20 m²` headroom + `6 m²` OHT plinth) | **`CALCULATED`** | Derived from modeled geometry |
| Building Orientation | Long facade E–W facing South/North | **`ASSUMED_DESIGN`** | Passive solar & south-tilted PV best practice at `11.02°N` |
| Plot Size & Setbacks | `40.0 m × 34.0 m = 1,360 m²` | **`ASSUMED_DESIGN`** | Contextual site apron for sump, driveway & shadows |
| Parapet Wall Height | `1.0 m` (`+18.5 m` top of parapet) | **`ASSUMED_DESIGN`** | Standard residential safety parapet |
| Underground Sump Size | `4.0 m × 3.0 m × 2.5 m = 30,000 L` | **`ASSUMED_DESIGN`** | Near South-East main gate per PDF Step 5 |
| Green Roof Zone | `8.0 m × 5.0 m = 40.0 m²` (aux. `C = 0.40`) | **`ASSUMED_DESIGN`** | Required visual material per PDF Step 7 |
| Solar PV Array | 12 panels (`24.0 m²`), `11° S` tilt (~`4.8 kWp`) | **`ASSUMED_DESIGN`** | Required visual material per PDF Step 7 |
| Primary Solar Study Date | `21 March 2026` (Vernal Equinox) | **`ASSUMED_REFERENCE_DATE`** | Unspecified in PDF; standard balanced date + Solstices also computed |
| Solar Study Times | `9:00 AM`, `12:00 PM`, `3:00 PM IST` | **`PDF_BASELINE`** | Official PDF p. 6 Troubleshooting fallback |

---

## 4. Known Consistency Notes Across Phases

1. **OHT Tank Depth (Phase 1 vs. Phase 2):**
   - Phase 1 Wokwi code (`phase1/sketch/sketch.ino`) defines `TANK_CM = 200` (`2.0 m` sensor-to-bottom depth for the scaled bench demo).
   - Phase 2 PDF example overhead tank is `3.0 m × 2.0 m × 1.5 m` (`1.5 m` depth, `9,000 L`).
   - *Action for D5/Viva:* Explicitly note that in a real deployment, `TANK_CM` is configured to match the actual installed tank's internal height (and an air-gap dead zone is reserved above `FULL_PCT = 95%`).
2. **OHT Capacity vs. 40-Flat Demand (Phase 2 vs. Phase 4):**
   - One `9,000 L` tank holds **10.0 hours** of average 40-flat demand (`21,600 L/day`). Practical 40-flat deployment either pumps 2–3 cycles/day from the `30,000 L` sump or uses twin `10,000–12,000 L` rooftop tanks.
3. **Phase 4 Excel Cell `'1_Inputs_Assumptions'!B27`:**
   - Currently intentionally **blank** (`PENDING_INPUT`) inside `phase4/AquaGuard_Phase4_Analysis.xlsx` (which was **NOT modified** per project protection rules).
   - After you verify or measure the real Sattva Navaratna Residency roof footprint in Autodesk FormIt, enter that exact measured value (or clearly document `500.0 m²` as a representative assumed G+4 design) into cell `B27`.
