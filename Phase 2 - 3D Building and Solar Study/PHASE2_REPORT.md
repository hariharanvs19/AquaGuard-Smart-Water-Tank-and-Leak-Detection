# AquaGuard (P16) — Phase 2 Report: 3D Building Modelling & Rainwater Harvesting

**Project Title:** AquaGuard – Smart Water Tank and Leak Detection (`P16`)  
**Institution:** Coimbatore, Tamil Nadu, India  
**Course:** `23IO601` – Smart Cities and Sustainable Technologies (B.E. CSE (IoT), III Year / VI Sem)  
**Student Name:** Hariharan V S  
**Authoritative Brief:** `project specification brief (excluded from public repository)` (Pages 2–6)  
**Phase:** Phase 2 — 3D Building Modelling, Solar/Shadow Study & Rainwater Harvesting (Deliverable **D2**)  
**Rubric Weight:** **11 / 50 marks** (`CO3` / Bloom's `K3`: *"Accurate model and correct RWH calculation"*)  
**Report Date:** December 21, 2026  

> **Software Transparency Notice:** **Autodesk FormIt Desktop is not installed** in this environment, and **FormIt Web (`formit.autodesk.com`)** requires interactive Autodesk Education login. Therefore, all 3D models (`.obj`, `.mtl`, `.gltf`, `.stl`, offline HTML5 viewer), architectural renderings, and NOAA solar/shadow analyses inside `phase2/` are **explicitly labelled open-standard alternatives** — **NOT** native Autodesk FormIt `.axm` files or FormIt Pro Solar Analysis screenshots. Manual steps to recreate/import into native FormIt and capture official screenshots are documented in [`PHASE2_SETUP_GUIDE.md`](PHASE2_SETUP_GUIDE.md) and [`screenshots/README_SCREENSHOT_GUIDE.md`](screenshots/README_SCREENSHOT_GUIDE.md).

---

## 1. Objective & Site Context

Per **Phase 2 (Pages 3–4)** of the official project brief, the goal is *"a 3D model of a G+4 apartment block with its rooftop area"*, sited in Coimbatore, including:
- Floor-to-floor height **`3.5 m`** with **Levels** enabled (`5` levels → **`17.5 m`** structural height).
- Rooftop **overhead water tank (OHT)** (`3.0 m × 2.0 m × 1.5 m = 9,000 L` PDF example) and **underground sump near the gate**.
- Applied materials: **Concrete, Glass, Green Roof, and Solar Panel**.
- **Roof catchment area** & **annual rainwater harvesting (RWH) calculation** using Coimbatore rainfall (`600–700 mm/yr`, source-verified against IMD) and runoff coefficient **`0.80`**.
- **3D view, shadow study (`9:00 AM`, `12:00 PM`, `3:00 PM` per PDF p. 6 fallback), and Solar Analysis**.

### Project Site Data (Locked to Phase 3 Real Coordinates)
| Attribute | Value | Data Classification |
| --- | --- | --- |
| Apartment Name | **Sattva Navaratna Residency** | `USER_DATA` (`kepler.gl.json`) |
| Coordinates (WGS 84) | **`11.017056°N, 76.988619°E`** (Coimbatore, Tamil Nadu) | `USER_DATA` (`kepler.gl.json`) |
| Local Time Zone | **IST (`UTC+05:30`)** — solar noon ≈ **12:22 PM IST** | Geographic Fact |
| Rainfall Source | **IMD Climatological Normals 1991–2020** (Coimbatore Airport/Obs., `618.5 mm/yr`) | `VERIFIED_IMD_DATA` |
| Nearest Water Tower (Phase 3) | `Water Tank` (`node/282875725`), **`1.30 km`** away | `REAL_OSM_DATA` |

---

## 2. Building Model Specifications & Area Schedule

The 3D model is defined from a single source of truth ([`source/building_spec.json`](source/building_spec.json)) and generated into open editable formats ([`models/`](models/)). Because the exact surveyed footprint of Sattva Navaratna Residency was not supplied in the PDF or earlier phases, the footprint (`25.0 m × 20.0 m = 500.0 m²`) is explicitly tagged **`ASSUMED_DESIGN`** — sized realistically for **40 flats across G+4 (`8 flats/floor`)** and aligned directly with Phase 4's `200–600 m²` sensitivity matrix.

| Building Element | Dimensions (L × W × H) | Area / Volume | Elevation | Classification |
| --- | --- | ---: | --- | --- |
| Plot & Compound Wall | `40.0 m × 34.0 m`, wall `1.8 m` | `1,360.0 m²` | `0.0 m` | `ASSUMED_DESIGN` |
| Building Footprint (Levels 0–4) | `25.0 m × 20.0 m` × `5` levels | `500.0 m²/lvl` (`2,500.0 m²` GFA) | `0.0–17.5 m` | `ASSUMED_DESIGN` |
| Floor-to-Floor Height | `3.5 m` per level (`G, 1, 2, 3, 4`) | — | `+3.5 m` step | `PDF_BASELINE` |
| Parapet Wall | `0.23 m` thick × `1.0 m` high | — | `17.5–18.5 m` | `ASSUMED_DESIGN` |
| Staircase & Lift Headroom | `5.0 m × 4.0 m × 3.0 m` | `20.0 m²` | `17.5–20.5 m` | `ASSUMED_DESIGN` |
| **Overhead Water Tank (OHT)** | **`3.0 m × 2.0 m × 1.5 m`** (+ `1.2 m` RCC plinth) | **`9.0 m³` (`9,000 L`)** | `18.7–20.2 m` | `PDF_BASELINE` example |
| AquaGuard Sensor Pod | `0.5 m × 0.5 m × 0.35 m` on OHT lid | — | `20.2–20.55 m` | `PDF_DESIGN` (`HC-SR04`) |
| **Green Roof Zone** | `8.0 m × 5.0 m × 0.25 m` soil bed | **`40.0 m²`** | `17.5–17.9 m` | `ASSUMED_DESIGN` (`PDF` material) |
| **Solar PV Array** | `12` panels (`2 × 6`), `2.0 × 1.0 m`, tilted `11° S` | **`24.0 m²`** (`~4.8 kWp`) | `17.5–18.0 m` | `ASSUMED_DESIGN` (`PDF` material) |
| **Underground RCC Sump (near Gate)** | `4.0 m × 3.0 m × 2.5 m` (South-East front) | **`30.0 m³` (`30,000 L`)** | `-2.5–0.0 m` | `ASSUMED_DESIGN` (loc. `PDF`) |
| First-Flush & Dual-Chamber Filter | `1.6 m × 1.2 m × 1.1 m` | — | `0.0–1.1 m` | `ASSUMED_DESIGN` |
| Overflow Groundwater Recharge Pit | `Ø1.5 m × 3.0 m` deep | `5.30 m³` | `-3.0–0.0 m` | `ASSUMED_DESIGN` |
| Rainwater Downpipes | `4` corner PVC pipes (`Ø110 mm`) + header | — | `0.0–17.6 m` | `ASSUMED_DESIGN` |

### Roof Catchment Area Breakdown
- **Gross Roof Footprint (FormIt Rectangle):** **`500.0 m²`** (`25.0 m × 20.0 m`)
- Less Stair & Lift Headroom footprint: `−20.0 m²`
- Less OHT plinth footprint: `−6.0 m²`
- **Net Open RCC Roof Slab:** **`474.0 m²`** *(conservative lower check excluding raised structures; note that water falling on the headroom and OHT roofs typically drains onto the main slab if sloped)*

### Editable 3D Model Exports (`phase2/models/`)
| File | Size | Format Details |
| --- | ---: | --- |
| `aquaguard_g4_apartment.obj` + `.mtl` | `213.7 KB` + `2.6 KB` | Named Wavefront OBJ (`25` groups, `5,672` verts, `3,640` tris, Y-up metres) + materials |
| `aquaguard_g4_apartment.gltf` | `378.7 KB` | Self-contained glTF 2.0 (embedded base64 buffer, PBR materials, normals) |
| `aquaguard_g4_apartment.stl` | `182.1 KB` | Binary STL mesh for CAD / 3D-print interoperability |
| `aquaguard_g4_viewer.html` | `202.4 KB` | **Zero-CDN offline interactive HTML5 3D viewer** (orbit, zoom, presets, live NOAA 9 AM/12 PM/3 PM shadows) |

---

## 3. Rainwater Harvesting (RWH) Calculations

### Formula & Unit Check (PDF Page 3 Step 6)
```text
RWH Yield (litres/year) = Roof Area (m²) × Annual Rainfall (mm/year) × Runoff Coefficient
Unit check: 1 mm rain over 1 m² = 0.001 m × 1 m² = 0.001 m³ = 1 litre
```

### Alignment with Phase 4 Demand Baseline
- **40 flats × 4 persons/flat × 135 LPCD (CPHEEO standard)** = **`21,600 L/day`** (`21.6 kL/day`) = **`7,884,000 L/year`** (`7,884.0 kL/year`).
- **Tanker-equivalent value (Phase 4):** `₹1,000 / 6,000 L` = **`₹0.1667 / L`** (`₹166.67 / kL`).

### 3.1 Annual RWH Potential Summary (`Gross 500.0 m²` vs. `Net 474.0 m²`)

| Rainfall Benchmark | Source / Tag | Gross `500 m²` (`C=0.80`) | Supply Days (`@ 21.6 kL/d`) | `%` Annual Demand | Tanker Equiv. (`6 kL`) | Value (`INR/yr`) | Net `474 m²` (`C=0.80`) | Composite Green Roof (`C=0.768`) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **600.0 mm/yr** | `PDF_BASELINE` (Low) | `240,000 L` (`240.0 kL`) | `11.11 d` | `3.04%` | `40.0` | `₹40,000` | `227,520 L` (`10.53 d`) | `230,400 L` (`10.67 d`) |
| **618.5 mm/yr** | **`VERIFIED_IMD_DATA`** | **`247,400 L` (`247.4 kL`)** | **`11.45 d`** | **`3.14%`** | **`41.23`** | **`₹41,233`** | **`234,535 L` (`10.86 d`)** | **`237,504 L` (`11.00 d`)** |
| **650.0 mm/yr** | `PDF_BASELINE` (Mid / D4 Default) | **`260,000 L` (`260.0 kL`)** | **`12.04 d`** | **`3.30%`** | **`43.33`** | **`₹43,333`** | **`246,480 L` (`11.41 d`)** | **`249,600 L` (`11.56 d`)** |
| **700.0 mm/yr** | `PDF_BASELINE` (High) | `280,000 L` (`280.0 kL`) | `12.96 d` | `3.55%` | `46.67` | `₹46,667` | `265,440 L` (`12.29 d`) | `268,800 L` (`12.44 d`) |

*Note on composite runoff coefficient:* Treating `40 m²` green roof at `C = 0.40` and remaining `460 m²` RCC/paved roof at `C = 0.80` yields `C_composite = (460×0.80 + 40×0.40) / 500 = 0.768` (~4% lower yield due to green-roof retention, which improves thermal cooling & buffers peak storm surges).

### 3.2 Monthly Rainfall & RWH Potential — IMD 1991–2020 Normals (`Coimbatore`)
*(Full CSV: [`calculations/rwh_monthly_breakdown.csv`](calculations/rwh_monthly_breakdown.csv))*

| Month | Days | IMD Rain (mm) | Gross RWH (`500 m²`, kL) | Net RWH (`474 m²`, kL) | 40-Flat Demand (kL) | Coverage (%) | Days Supplied | Tanker Value (INR) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Jan | 31 | 4.1 | 1.64 | 1.55 | 669.6 | 0.24% | 0.08 d | ₹273 |
| Feb | 28 | 10.3 | 4.12 | 3.91 | 604.8 | 0.68% | 0.19 d | ₹687 |
| Mar | 31 | 15.6 | 6.24 | 5.92 | 669.6 | 0.93% | 0.29 d | ₹1,040 |
| Apr | 30 | 43.3 | 17.32 | 16.42 | 648.0 | 2.67% | 0.80 d | ₹2,887 |
| May | 31 | 57.4 | 22.96 | 21.77 | 669.6 | 3.43% | 1.06 d | ₹3,827 |
| Jun | 30 | 24.6 | 9.84 | 9.33 | 648.0 | 1.52% | 0.46 d | ₹1,640 |
| Jul | 31 | 27.6 | 11.04 | 10.47 | 669.6 | 1.65% | 0.51 d | ₹1,840 |
| Aug | 31 | 44.3 | 17.72 | 16.80 | 669.6 | 2.65% | 0.82 d | ₹2,953 |
| Sep | 30 | 62.4 | 24.96 | 23.66 | 648.0 | 3.85% | 1.16 d | ₹4,160 |
| **Oct** | 31 | **156.1** | **62.44** | **59.19** | 669.6 | **9.32%** | **2.89 d** | **₹10,407** |
| **Nov** | 30 | **139.7** | **55.88** | **52.97** | 648.0 | **8.62%** | **2.59 d** | **₹9,313** |
| Dec | 31 | 33.1 | 13.24 | 12.55 | 669.6 | 1.98% | 0.61 d | ₹2,207 |
| **Total** | **365** | **618.5** | **247.40** | **234.54** | **7,884.0** | **3.14%** | **11.45 d** | **₹41,233** |

- **Seasonal breakdown (IMD):** Winter (Jan–Feb) `14.4 mm` (`2.3%`), Summer (Mar–May) `116.3 mm` (`18.8%`), SW Monsoon (Jun–Sep) `158.9 mm` (`25.7%`), **NE Monsoon (Oct–Dec) `328.9 mm` (`53.2%`!)**.

### 3.3 Storage Sizing & Storm Capture Check
- **OHT (`9,000 L`, PDF example):** Holds **`10.0 hours`** of 40-flat average demand — requires `2–3` automated pumping cycles/day via AquaGuard (or twin tanks for full 1-day overhead buffer). Note: Phase 1 demo `sketch.ino` uses `TANK_CM = 200` (`2.0 m` depth) vs. `1.5 m` in the PDF FormIt example; calibrate `TANK_CM` to the installed tank height in deployment.
- **Underground Sump (`30,000 L`, `ASSUMED_DESIGN`):** Holds **`1.39 days`** of 40-flat demand.
- **Combined Storage (`39,000 L`):** Holds **`1.81 days`** of demand.
- **Storm capture:** A `25 mm` storm yields **`10,000 L`** (`500 m² × 25 × 0.80`); a heavy `50 mm` NE monsoon storm yields **`20,000 L`**, fitting safely inside the `30,000 L` sump with overflow directed to the **`Ø1.5 × 3.0 m` groundwater recharge pit**.

---

## 4. Solar & Shadow Analysis (`9:00 AM`, `12:00 PM`, `3:00 PM IST`)

Calculated using **NOAA Solar Position equations** for **Coimbatore (`11.017056°N, 76.988619°E`, `IST UTC+05:30`)**. Because Coimbatore sits `5.51°` west of the IST standard meridian (`82.5°E`), **true solar noon occurs ~22 minutes after 12:00 PM IST (~12:22 PM IST)**. Exact date was unspecified in the PDF, so **Vernal Equinox (`21 March 2026`)** is used as the primary visual reference alongside Summer Solstice (`21 Jun`), Autumn Equinox (`22 Sep`), and Winter Solstice (`21 Dec`).

### 4.1 Primary Equinox Results (`21 March 2026`) — Building Top `H = 18.5 m` (incl. Parapet)

| Time (IST) | Solar Altitude | Solar Azimuth | Shadow Direction | Shadow Factor (`L/H`) | Shadow Length (`18.5 m`) | Clear-Sky GHI Proxy | Tilted PV (`11° S`) Proxy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **9:00 AM** | `36.68°` | `98.49°` (`E`) | `278.49°` (`W`) | `1.343` | **`24.85 m`** | `549.4 W/m²` | `559.4 W/m²` |
| **12:00 PM** | **`76.66°`** | `145.68°` (`SE`) | `325.68°` (`NW`) | `0.237` | **`4.38 m`** | **`1,031.4 W/m²`** | **`1,049.8 W/m²`** |
| **3:00 PM** | `51.11°` | `256.01°` (`WSW`) | `76.01°` (`ENE`) | `0.807` | **`14.93 m`** | `777.6 W/m²` | `791.4 W/m²` |

### 4.2 Seasonal Noon Comparison (`12:00 PM IST`)
- **Summer Solstice (`21 Jun 2026`):** Alt `76.38°`, Az `23.36°` (**`NNE`** — sun passes slightly *north* of zenith in Coimbatore!), shadow `4.48 m` **SSW**.
- **Autumn Equinox (`22 Sep 2026`):** Alt `78.99°`, Az `160.29°` (`SSE`), shadow `3.61 m` **NNW**.
- **Winter Solstice (`21 Dec 2026`):** Alt `55.22°`, Az `171.99°` (`S`), shadow **`12.84 m`** **N** (longest midday shadow).

### Key Architectural Takeaways
1. **Unshaded Solar PV Layout:** Placing the **`3.0 m` stair/lift headroom** and **`2.7 m` OHT assembly** along the **North terrace edge** keeps their `9 AM`, `12 PM`, and `3 PM` shadows completely clear of the south-tilted `12`-panel PV array (`24 m²`, `~4.8 kWp`).
2. **Passive Thermal Comfort:** Long East–West orientation (`25 m`) minimizes harsh low-angle West/East afternoon solar gain, while the `40 m²` green roof buffers direct zenith radiation (`>1,000 W/m²` clear-sky peak near solar noon).
3. **Pump & Solar Synergy:** Daytime clear-sky PV peak (`10 AM – 3 PM`) overlaps ideal automated pumping windows for filling the OHT without relying on night grid power.

---

## 5. Visual Exports Inventory (`phase2/exports/`)

All visuals below are **alternative open-tool exports** (200 DPI PNGs) ready for inspection and inclusion in D5 pending native FormIt screenshots:

| Image | Description |
| --- | --- |
| [`view_3d_isometric_se.png`](exports/view_3d_isometric_se.png) | South-East 3D perspective with callouts, North arrow & material legend |
| [`view_3d_isometric_nw.png`](exports/view_3d_isometric_nw.png) | North-West rear/roof perspective showing headroom, OHT, PV, green roof & downpipe |
| [`view_rooftop_plan.png`](exports/view_rooftop_plan.png) | Dimensioned rooftop catchment (`500 m²` / `474 m²`), slope arrows, OHT, PV & green roof |
| [`view_site_plan.png`](exports/view_site_plan.png) | Ground site plan (`40 × 34 m`) with sump near South gate, filter, recharge pit & trees |
| [`view_elevation_south_east.png`](exports/view_elevation_south_east.png) | South & East elevations (`G+4 × 3.5 m = 17.5 m`, parapet `+18.5 m`, below-grade sump) |
| [`shadow_study_0900_am.png`](exports/shadow_study_0900_am.png) | 9:00 AM IST shadow projection (Equinox, `Alt 36.7°`, `Shadow 24.8 m W`) |
| [`shadow_study_1200_pm.png`](exports/shadow_study_1200_pm.png) | 12:00 PM IST shadow projection (Equinox, `Alt 76.7°`, `Shadow 4.4 m NW`) |
| [`shadow_study_1500_pm.png`](exports/shadow_study_1500_pm.png) | 3:00 PM IST shadow projection (Equinox, `Alt 51.1°`, `Shadow 14.9 m ENE`) |
| [`shadow_study_comparison.png`](exports/shadow_study_comparison.png) | Side-by-side 9 AM / 12 PM / 3 PM comparison strip |
| [`solar_exposure_analysis.png`](exports/solar_exposure_analysis.png) | Polar annual sun-path diagram + clear-sky horizontal/PV irradiance proxy curves |
| [`rwh_monthly_potential.png`](exports/rwh_monthly_potential.png) | Monthly IMD rainfall vs. RWH yield (`kL`), supply days & cumulative annual curve |
| [`rwh_sensitivity_matrix.png`](exports/rwh_sensitivity_matrix.png) | Yield & supply days across `200–600 m²` (aligned with Phase 4 Excel) |

---

## 6. Limitations & Required Manual Steps

1. **Native Autodesk FormIt Missing Locally:** Desktop FormIt is not installed; FormIt Web requires Autodesk Education login. Follow [`PHASE2_SETUP_GUIDE.md`](PHASE2_SETUP_GUIDE.md) to create `AquaGuard_<RollNo>.axm` and save the **8 screenshots** listed in [`screenshots/README_SCREENSHOT_GUIDE.md`](screenshots/README_SCREENSHOT_GUIDE.md).
2. **Assumed Building Footprint:** `25.0 m × 20.0 m` (`500.0 m²`) is a representative G+4 engineering design, **not** a measured survey of Sattva Navaratna Residency. When you import the satellite underlay in FormIt, trace the real roof outline if you wish to replace `500.0 m²`.
3. **Clear-Sky Irradiance Proxy:** `solar_exposure_analysis.png` computes analytical clear-sky irradiance (no cloud cover / neighboring building obstructions). Native **FormIt Pro Solar Analysis** provides ray-traced annual kWh/m²/yr once opened with an Education license.
4. **No Automated Edits to Phase 4 / Phase 5:** Per protection rules, `phase4/AquaGuard_Phase4_Analysis.xlsx` and `phase4/AquaGuard_P16_Final_Report.pdf` were left untouched. See [`PHASE2_VERIFICATION.md`](PHASE2_VERIFICATION.md) for exact cells/sections to update during final integration.

---

## 7. AI-Use Declaration (Course Policy, PDF p. 5)

- **AI Tool Used:** **Antigravity AI Coding Assistant (Google DeepMind)** (CLI session, December 21, 2026).
- **How Used:** Auditing the original instruction PDF and existing Phase 1/3/4 files, retrieving IMD 1991–2020 Coimbatore rainfall normals via web search (`imd.gov.in`), authoring reproducible Python scripts (`phase2/source/*.py`) to build open-standard 3D models (`.obj`, `.mtl`, `.gltf`, `.stl`, offline HTML5 viewer), computing RWH & NOAA solar/shadow analyses, rendering architectural drawings/charts, visually inspecting and polishing image outputs, and drafting Phase 2 documentation. All assumed dimensions and software limitations are explicitly labelled; zero FormIt files or screenshots were fabricated.
