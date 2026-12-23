# AquaGuard — Smart Water Tank and Leak Detection

[![Platform](https://img.shields.io/badge/Hardware-Arduino%20Uno%20%7C%20Wokwi-00979D?style=flat-square&logo=arduino&logoColor=white)](https://wokwi.com/projects/483819590926531585)
[![3D Model](https://img.shields.io/badge/3D%20Model-OBJ%20%7C%20glTF%202.0%20%7C%20STL-2E7D32?style=flat-square)](Phase%202%20-%203D%20Building%20and%20Solar%20Study/models/aquaguard_g4_viewer.html)
[![GIS](https://img.shields.io/badge/GIS-OpenStreetMap%20%7C%20kepler.gl-0288D1?style=flat-square)](Phase%203%20-%20GIS%20Mapping/exports/keplergl_aquaguard_final_keyless.html)
[![Analysis](https://img.shields.io/badge/Analytics-Excel%20%7C%20Python-217346?style=flat-square)](Phase%204%20-%20Excel%20Analysis/AquaGuard_Phase4_Analysis.xlsx)

**AquaGuard** is an integrated smart-water management project combining **IoT overhead tank automation and night-time leak detection**, **open-standard 3D architectural modelling with solar/shadow and rainwater harvesting (RWH) analysis**, **real OpenStreetMap GIS mapping of Coimbatore's water infrastructure**, and **financial/energy impact modelling** for a representative **G+4 residential apartment building (40 flats)** at **Sattva Navaratna Residency, Coimbatore (`11.017056°N, 76.988619°E`)**.

> **Transparency & Data Integrity Notice**
> - **Assumed Design Values:** Building footprint (`25.0 × 20.0 m = 500.0 m²`), sump volume (`30,000 L`), occupancy (`4 persons/flat`), tariffs, and leak/overflow sensitivity rates are explicitly labeled **`ASSUMED_DESIGN`** or **`ILLUSTRATIVE`** — not field-surveyed measurements.
> - **No Fabricated Sensor Data:** The Phase 1 Wokwi Arduino sketch and live simulation link are complete, but real exported Serial Monitor CSV logs (`aquaguard_log.csv`) and screenshots are **pending manual capture** (template remains empty).
> - **3D Software Status:** **Native Autodesk FormIt (`.axm`) completion is pending** (requires Autodesk Education sign-in). All 3D models (`.obj`, `.mtl`, `.gltf`, `.stl`, offline HTML5 viewer), renders, and NOAA shadow studies in Phase 2 are **open-standard Python alternatives** — **not** native FormIt exports.
> - **Excluded Material:** Original institutional instruction PDFs and local backup archives are intentionally excluded from this public repository.

---

## Table of Contents

- [Problem Statement](#problem-statement)
- [Objectives](#objectives)
- [System Architecture](#system-architecture)
- [Technologies Used](#technologies-used)
- [Features](#features)
- [Project Phases (Phase 1 to Phase 5)](#project-phases-phase-1-to-phase-5)
- [Project Screenshots & Visuals](#project-screenshots--visuals)
- [Rainwater Harvesting Results](#rainwater-harvesting-results)
- [Solar & Shadow Analysis Summary](#solar--shadow-analysis-summary)
- [Key Financial & GIS Metrics](#key-financial--gis-metrics)
- [Repository Structure](#repository-structure)
- [Installation & Execution Instructions](#installation--execution-instructions)
- [Wokwi Simulation Link](#wokwi-simulation-link)
- [Data Classification & Limitations](#data-classification--limitations)
- [Future Enhancements](#future-enhancements)
- [Author](#author)
- [Data Attribution](#data-attribution)

---

## Problem Statement

Multi-storey apartment complexes in rapidly growing Indian cities like Coimbatore face chronic, avoidable water waste caused by three everyday operational failures:

1. **Manual overhead tank pumping** frequently leads to dry-run faults or unattended tank overflows (baseline example: `30 L/min × 10 min/day = 300 L/day` = **`109.5 kL/year`** wasted per cycle).
2. **Unnoticed night-time plumbing leaks** (running flush valves, dripping taps, hidden line seepage between `1:00 AM – 4:00 AM`) silently drain storage reserves and inflate electricity and tanker bills.
3. **Underutilized rooftop rainwater harvesting (RWH) & limited spatial awareness** of surrounding municipal water towers reduce resilience during low-rainfall months between monsoons.

---

## Objectives

1. **Automate Tank Control & Leak Detection:** Design and simulate an Arduino Uno controller that starts pumping at `≤ 25%`, stops at `≥ 95%`, and triggers a visual + audible alarm after sustained (`> 5 s` demo) night-time flow.
2. **Model 3D Building, Solar Access & RWH:** Produce an editable G+4 building model with overhead tank (`9,000 L`), underground sump (`30,000 L`), green roof, solar PV array, RWH filters, solar/shadow studies (`9 AM`, `12 PM`, `3 PM IST`), and monsoon-aligned RWH sizing.
3. **Map Real Water Infrastructure:** Retrieve, audit, and visualize verified OpenStreetMap (OSM) water towers, reservoirs, wells, and tanks across Coimbatore relative to the apartment site.
4. **Quantify Water, Energy & Cost Savings:** Build a formula-driven Excel workbook combining Phase 2 IMD rainfall, Phase 3 real OSM data, overflow/leak sensitivity scenarios, and CapEx/OpEx/payback estimates.
5. **Document & Communicate End-to-End:** Assemble a cohesive technical report, reproducible scripts, interactive viewers, and honest documentation of real vs. assumed/pending items.

---

## System Architecture

```mermaid
flowchart LR
    subgraph Field["Phase 1: IoT Controller (Wokwi / Arduino Uno)"]
        US["HC-SR04 Ultrasonic<br/>Tank Level (D2/D3)"] --> MCU["Arduino Uno<br/>Control Logic"]
        FLOW["Flow Sensor Stand-in<br/>Potentiometer (A0)"] --> MCU
        NIGHT["Night Window Switch<br/>1 AM - 4 AM (D4)"] --> MCU
        MCU --> RELAY["Relay Module (D7)<br/>Pump ON <=25% / OFF >=95%"]
        MCU --> ALARM["Red LED (D6) + Buzzer (D8)<br/>Leak Alarm (>5s night flow)"]
        MCU --> CSV["Serial CSV Log<br/>9600 baud"]
    end

    subgraph Design["Phase 2: 3D, Solar & RWH"]
        SPEC["building_spec.json"] --> CAD["OBJ / glTF / STL<br/>+ Offline 3D Viewer"]
        IMD["IMD 1991-2020<br/>Coimbatore Normals"] --> RWH["RWH Model<br/>(618.5 mm/yr)"]
        NOAA["NOAA Solar Math<br/>11.017 N, 76.989 E"] --> SHAD["Shadow Studies<br/>9 AM / 12 PM / 3 PM"]
    end

    subgraph GIS["Phase 3: Urban Water GIS"]
        OSM["Overpass API<br/>45 Verified OSM Points"] --> KEP["kepler.gl Keyless HTML<br/>+ Offline Map"]
    end

    subgraph Analytics["Phases 4 & 5: Integration"]
        CSV -. "Pending real CSV" .-> XLS["Excel Workbook<br/>321 Formulas, 6 Charts"]
        RWH --> XLS
        OSM --> XLS
        CAD --> PDF["Integrated Report<br/>(16-page PDF / HTML)"]
        KEP --> PDF
        XLS --> PDF
    end
```

### Phase 1 Pin & Component Mapping (`diagram.json` & `sketch.ino`)

| Component | Wokwi Part ID | Arduino Uno Pin | Role |
| --- | --- | --- | --- |
| HC-SR04 Ultrasonic Sensor | `ultrasonic1` | `5V`, `D2 (TRIG)`, `D3 (ECHO)`, `GND` | Measures water surface distance (`TANK_CM = 200`) |
| 1-Channel Relay Module | `relay1` | `5V`, `D7 (IN)`, `GND` | Controls pump (`ON` at `≤ 25%`, `OFF` at `≥ 95%`) |
| Potentiometer | `pot1` | `5V`, `A0 (SIG)`, `GND` | Stand-in for water flow sensor (`0–1023 ADC`) |
| Slide Switch | `sw1` | `D4`, `GND` (`INPUT_PULLUP`) | Simulates night window (`LOW` = 1 AM – 4 AM) |
| Red LED + 220 Ω Resistor | `led1` + `r1` | `D6` → `220 Ω` → `GND` | Visual night-time leak alert |
| Piezo Buzzer | `bz1` | `D8 (+)`, `GND (−)` | Audible leak alarm (`900 Hz`, `200 ms`) |

---

## Technologies Used

- **IoT / Embedded Simulation:** Arduino Uno (C++), Wokwi Online Simulator, HC-SR04, Relay Module, Piezo Buzzer
- **3D Modelling & Solar/RWH:** Python 3, NumPy, Matplotlib, Wavefront `.obj`/`.mtl`, glTF 2.0 (`.gltf`), Binary STL (`.stl`), zero-CDN HTML5 Canvas 3D viewer, NOAA Solar Position equations, IMD 1991–2020 rainfall normals
- **GIS & Spatial Mapping:** OpenStreetMap Overpass API, GeoJSON, CSV, kepler.gl (`v1` bundle), OpenFreeMap Dark vector tiles (no API key required), standalone HTML5 Canvas offline map, Haversine distance calculations
- **Data Analysis & Visualization:** Microsoft Excel (`.xlsx`, `321` live formulas, `6` native embedded charts), `openpyxl`, Matplotlib
- **Reporting & Verification:** HTML/CSS print-to-PDF (16-page integrated report), Python automated validation scripts, Node.js (`node --check` JS syntax verification)

---

## Features

- **Hysteresis Pump Automation:** Prevents relay chatter by turning the pump `ON` at `≤ 25%` level and `OFF` at `≥ 95%` level.
- **Night-Time Leak Detection:** Distinguishes active night-window flow (`flow > 100` for `> 5 s` continuous demo threshold) from daytime usage, triggering LED + buzzer alerts.
- **Self-Contained Offline 3D Viewer:** Zero-CDN HTML5 viewer (`aquaguard_g4_viewer.html`) with orbit/zoom, camera presets, and live NOAA equinox shadow simulation.
- **Keyless Interactive GIS Map:** `keplergl_aquaguard_final_keyless.html` uses free **OpenFreeMap Dark** vector tiles with **zero exposed Mapbox tokens**, plus an offline canvas fallback (`aquaguard_coimbatore_map.html`).
- **Audited Real OSM Dataset:** 69 raw Overpass elements filtered down to **45 verified water features** (24 fuel/LPG/debris/unverified storage tanks removed).
- **Live Formula-Driven Workbook:** 8-sheet Excel model with **0 formula errors**, phase-by-phase sensitivity matrices, BOM/ROI estimate, and empty placeholder rows for real Wokwi logs.

---

## Project Phases (Phase 1 to Phase 5)

| Phase | Deliverable & Folder | Status | Key Contents |
| --- | --- | --- | --- |
| **Phase 1** | [`Phase 1 - Wokwi Simulation/`](Phase%201%20-%20Wokwi%20Simulation/) | **Partial** *(Log CSV & screenshot pending)* | Arduino [`sketch.ino`](Phase%201%20-%20Wokwi%20Simulation/sketch/sketch.ino), [`diagram.json`](Phase%201%20-%20Wokwi%20Simulation/diagram.json), live [`wokwi_link.txt`](Phase%201%20-%20Wokwi%20Simulation/wokwi_link.txt), [`analyze_wokwi_log.py`](Phase%201%20-%20Wokwi%20Simulation/analyze_wokwi_log.py), empty CSV template, [`WOKWI_SETUP_GUIDE.md`](Phase%201%20-%20Wokwi%20Simulation/WOKWI_SETUP_GUIDE.md) |
| **Phase 2** | [`Phase 2 - 3D Building and Solar Study/`](Phase%202%20-%203D%20Building%20and%20Solar%20Study/) | **Open-Standard Alt Complete** *(Native FormIt `.axm` pending)* | G+4 apartment model (`.obj`, `.mtl`, `.gltf`, `.stl`), offline [`aquaguard_g4_viewer.html`](Phase%202%20-%203D%20Building%20and%20Solar%20Study/models/aquaguard_g4_viewer.html), `14` PNG renders, IMD RWH & NOAA solar JSON/CSV, [`PHASE2_REPORT.md`](Phase%202%20-%203D%20Building%20and%20Solar%20Study/PHASE2_REPORT.md) |
| **Phase 3** | [`Phase 3 - GIS Mapping/`](Phase%203%20-%20GIS%20Mapping/) | **Complete** | `45` verified real OSM Coimbatore water points, raw Overpass archive, [`keplergl_aquaguard_final_keyless.html`](Phase%203%20-%20GIS%20Mapping/exports/keplergl_aquaguard_final_keyless.html), offline [`aquaguard_coimbatore_map.html`](Phase%203%20-%20GIS%20Mapping/exports/aquaguard_coimbatore_map.html), PNG maps, [`PHASE3_REPORT.md`](Phase%203%20-%20GIS%20Mapping/PHASE3_REPORT.md) |
| **Phase 4** | [`Phase 4 - Excel Analysis/`](Phase%204%20-%20Excel%20Analysis/) | **Complete** *(Wokwi log rows blank)* | [`AquaGuard_Phase4_Analysis.xlsx`](Phase%204%20-%20Excel%20Analysis/AquaGuard_Phase4_Analysis.xlsx) (8 sheets, 321 live formulas, 6 native charts, 0 errors), `5` PNG charts, reproducible scripts, [`AI_PROMPT_LOG.md`](Phase%204%20-%20Excel%20Analysis/AI_PROMPT_LOG.md) |
| **Phase 5** | [`Phase 5 - Final Report/`](Phase%205%20-%20Final%20Report/) | **Updated (16 pages)** | Integrated [`AquaGuard_P16_Final_Report_Integrated.pdf`](Phase%205%20-%20Final%20Report/AquaGuard_P16_Final_Report_Integrated.pdf) (4.92 MB, embedded images), portable `.html` companion, and build scripts |

> **Important Note on Phase 2 (Autodesk FormIt):** Native Autodesk FormIt Desktop was not available in the build environment, and FormIt Web requires an interactive Autodesk Education login. Therefore, Phase 2 deliverables are **explicitly open-standard Python alternatives** — step-by-step instructions to complete native FormIt modelling and capture official screenshots remain in [`PHASE2_SETUP_GUIDE.md`](Phase%202%20-%203D%20Building%20and%20Solar%20Study/PHASE2_SETUP_GUIDE.md) and [`README_SCREENSHOT_GUIDE.md`](Phase%202%20-%203D%20Building%20and%20Solar%20Study/screenshots/README_SCREENSHOT_GUIDE.md).

---

## Project Screenshots & Visuals

All visuals below are actual outputs generated inside this repository.

### Phase 2 — 3D G+4 Building Model & Rooftop Close-Up *(Open-Standard Python Renders — Not Native FormIt)*

![AquaGuard G+4 3D South-East Isometric View](Phase%202%20-%203D%20Building%20and%20Solar%20Study/exports/view_3d_isometric_se.png)

![AquaGuard Rooftop Close-Up showing OHT, Sensor Pod, Solar PV and Green Roof](Phase%202%20-%203D%20Building%20and%20Solar%20Study/exports/view_3d_rooftop_closeup.png)

### Phase 2 — Time-Based Shadow Study (21 March 2026 Equinox, NOAA Solar Equations)

![AquaGuard Shadow Study Comparison at 9 AM, 12 PM and 3 PM IST](Phase%202%20-%203D%20Building%20and%20Solar%20Study/exports/shadow_study_comparison.png)

### Phase 2 — Monthly Rainwater Harvesting Potential (IMD 1991–2020 Normals, Assumed `500 m²` Roof)

![Monthly Rainwater Harvesting Potential Chart](Phase%202%20-%203D%20Building%20and%20Solar%20Study/exports/rwh_monthly_potential.png)

### Phase 3 — Coimbatore Water Infrastructure Maps (45 Verified Real OSM Features)

![kepler.gl Coimbatore Water Infrastructure and Hexbin Density Map](Phase%203%20-%20GIS%20Mapping/exports/keplergl_aquaguard_final.png)

![Analytical Cartographic Map with Infrastructure Type Breakdown](Phase%203%20-%20GIS%20Mapping/exports/aquaguard_coimbatore_map.png)

### Phase 4 — Overflow Prevention & Sensitivity Analysis Charts *(Baseline & Assumed Scenarios)*

| Daily Overflow Comparison (Baseline) | Annual Overflow Saved Sensitivity |
| :---: | :---: |
| ![Daily Water Overflow Comparison](Phase%204%20-%20Excel%20Analysis/charts/chart1_daily_overflow.png) | ![Annual Overflow Saved Sensitivity](Phase%204%20-%20Excel%20Analysis/charts/chart2_overflow_sensitivity.png) |

---

## Rainwater Harvesting Results

**Formula:** `RWH Yield (L/year) = Roof Area (m²) × Annual Rainfall (mm/year) × Runoff Coefficient`  
*(Unit check: `1 mm` rain over `1 m²` = `0.001 m³` = `1 L`.)*

**Assumed Demand Baseline (`ASSUMED_DESIGN`):** `40 flats × 4 persons/flat × 135 LPCD` = **`21,600 L/day`** (`7,884 kL/year`)  
**Assumed Tanker Valuation (`ASSUMED`):** `₹1,000 / 6,000 L` = **`₹0.1667 / L`** (`₹166.67 / kL`)

### Annual RWH Summary (`Gross 500.0 m²` vs. `Net 474.0 m²`, `C = 0.80`)

| Rainfall Benchmark | Data Tag | Gross `500 m²` Yield | Days of 40-Flat Supply | % Annual Demand | Tanker Equiv. Value (INR/yr) | Net `474 m²` Yield | Composite Green Roof (`C=0.768`) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **600.0 mm/yr** | `BASELINE_LOW` | `240,000 L` (`240.0 kL`) | `11.11 d` | `3.04%` | `₹40,000` | `227,520 L` | `230,400 L` |
| **618.5 mm/yr** | **`VERIFIED_IMD_DATA`** | **`247,400 L` (`247.4 kL`)** | **`11.45 d`** | **`3.14%`** | **`₹41,233`** | **`234,535 L`** | **`237,504 L`** |
| **650.0 mm/yr** | `BASELINE_MID` | **`260,000 L` (`260.0 kL`)** | **`12.04 d`** | **`3.30%`** | **`₹43,333`** | **`246,480 L`** | **`249,600 L`** |
| **700.0 mm/yr** | `BASELINE_HIGH` | `280,000 L` (`280.0 kL`) | `12.96 d` | `3.55%` | `₹46,667` | `265,440 L` | `268,800 L` |

*Seasonal highlight (`IMD 1991–2020`, `618.5 mm/yr`):* **NE Monsoon (Oct–Dec)** contributes **`328.9 mm` (`53.2%` of annual yield)**, led by October (`156.1 mm` → `62.44 kL`) and November (`139.7 mm` → `55.88 kL`). Full monthly table: [`rwh_monthly_breakdown.csv`](Phase%202%20-%203D%20Building%20and%20Solar%20Study/calculations/rwh_monthly_breakdown.csv).

**Storage Check (`ASSUMED_DESIGN` except OHT baseline):**
- Overhead tank (OHT): **`9,000 L`** (`3 × 2 × 1.5 m`, `10.0 hours` demand buffer)
- Underground sump: **`30,000 L`** (`4 × 3 × 2.5 m`, `1.39 days` demand buffer)
- Total storage: **`39,000 L`** (`1.81 days`) — comfortably captures a heavy `50 mm` storm (`20,000 L`), with excess directed to the `Ø1.5 × 3.0 m` recharge pit.

---

## Solar & Shadow Analysis Summary

Calculated analytically via **NOAA Solar Position equations** for **Coimbatore (`11.017056°N, 76.988619°E`, `IST UTC+05:30`)** on **Vernal Equinox (`21 March 2026`)**, parapet height **`H = 18.5 m`**:

| Time (IST) | Solar Altitude | Solar Azimuth | Shadow Direction | Shadow Length (`18.5 m`) | Clear-Sky GHI Proxy |
| --- | ---: | ---: | --- | ---: | ---: |
| **9:00 AM** | `36.68°` | `98.49°` (E) | `278.49°` (W) | **`24.85 m`** | `549.4 W/m²` |
| **12:00 PM** | **`76.66°`** | `145.68°` (SE) | `325.68°` (NW) | **`4.38 m`** | **`1,031.4 W/m²`** |
| **3:00 PM** | `51.11°` | `256.01°` (WSW) | `76.01°` (ENE) | **`14.93 m`** | `777.6 W/m²` |

*Key design insight:* Locating the stair/lift headroom (`+3.0 m`) and OHT along the **North terrace edge** keeps their shadows clear of the south-tilted `12`-panel solar PV array (`24 m²`, `~4.8 kWp`) at 9 AM, 12 PM, and 3 PM.

---

## Key Financial & GIS Metrics

- **Overflow Prevented (Baseline Simulation Assumption — `30 L/min × 10 min/day`):** **`300 L/day`** = **`109.5 kL/year`** (`₹18,888.75/yr` combined tanker + electricity estimate)
- **Estimated CapEx / OpEx / Simple Payback (`ESTIMATED`, Excel Sheet `5_Cost_ROI_Plan`):** **`₹8,000`** CapEx / **`₹800/yr`** OpEx / **`~0.44 years`** simple payback under baseline assumptions
- **Nearest Verified Water Towers (`REAL_OSM_DATA` from `11.017056°N, 76.988619°E`):**
  1. `Water Tank` (`node/282875725`) — **`1.30 km`**
  2. `Water Tank` (`node/296492930`) — **`1.33 km`**
  3. `Puliyakulam Water Tank` (`way/134927109`) — **`1.55 km`**
  4. `Water Tank` (`node/2017662437`) — **`2.06 km`**
  5. `Unnamed Water Tower` (`node/1444788070`) — **`2.35 km`**
- **Verified OSM Feature Breakdown (`45` total):** Water Tower (`22`), Reservoir (`10`), Water Well (`5`), Drinking Water (`4`), Water Storage Tank (`3`), Water Point (`1`).

---

## Repository Structure

```text
AquaGuard-GitHub/
├── .gitignore
├── README.md
├── Phase 1 - Wokwi Simulation/
│   ├── sketch/sketch.ino
│   ├── diagram.json
│   ├── wokwi_link.txt
│   ├── aquaguard_log_template.csv
│   ├── analyze_wokwi_log.py
│   └── WOKWI_SETUP_GUIDE.md
├── Phase 2 - 3D Building and Solar Study/
│   ├── calculations/          # Building schedule, RWH JSON/CSV, NOAA solar data
│   ├── exports/               # 14 high-DPI PNG renders, shadow & RWH charts
│   ├── models/                # .obj, .mtl, .gltf, .stl + offline HTML5 3D viewer
│   ├── screenshots/           # Guide for pending native FormIt screenshots
│   ├── source/                # building_spec.json & Python generation/verification scripts
│   ├── PHASE2_REPORT.md
│   ├── PHASE2_REQUIREMENTS.md
│   ├── PHASE2_SETUP_GUIDE.md
│   └── PHASE2_VERIFICATION.md
├── Phase 3 - GIS Mapping/
│   ├── config/                # Re-importable kepler.gl v1 configs & bundles
│   ├── data/                  # 45 verified OSM features (GeoJSON/CSV) + raw Overpass snapshot
│   ├── exports/               # Keyless kepler.gl HTML, offline HTML map & PNG exports
│   ├── scripts/               # Overpass fetcher, bundle builder, keyless fixer & verifier
│   └── PHASE3_REPORT.md
├── Phase 4 - Excel Analysis/
│   ├── AquaGuard_Phase4_Analysis.xlsx   # 8 sheets, 321 live formulas, 6 native charts
│   ├── charts/                # 5 exported reference PNG charts
│   ├── scripts/               # Workbook builder, chart & verification scripts
│   └── AI_PROMPT_LOG.md
└── Phase 5 - Final Report/
    ├── AquaGuard_P16_Final_Report_Integrated.pdf   # 4.92 MB integrated report
    ├── AquaGuard_P16_Final_Report_Integrated.html  # Portable relative-path HTML companion
    └── source/                # Report generation scripts
```

**File Size Check:** Total repository size is **~14.98 MB** (`79` files). Largest file is `AquaGuard_P16_Final_Report_Integrated.pdf` (**4.92 MB**), well below GitHub's 50 MB warning and 100 MB hard limits — **Git LFS is not required**.

---

## Installation & Execution Instructions

### 1. Run the Phase 1 IoT Simulation (Wokwi)
1. Open the live project: **[https://wokwi.com/projects/483819590926531585](https://wokwi.com/projects/483819590926531585)** (or load `sketch/sketch.ino` and `diagram.json` at [wokwi.com/arduino](https://wokwi.com/arduino)).
2. Click **Start Simulation** and follow Tests 1–3 in [`WOKWI_SETUP_GUIDE.md`](Phase%201%20-%20Wokwi%20Simulation/WOKWI_SETUP_GUIDE.md).
3. Save Serial Monitor CSV output as `Phase 1 - Wokwi Simulation/aquaguard_log.csv` and analyze it locally:
   ```cmd
   python "Phase 1 - Wokwi Simulation\analyze_wokwi_log.py" "Phase 1 - Wokwi Simulation\aquaguard_log.csv"
   ```

### 2. Explore Interactive HTML Viewers (No Build Step Required)
- **Offline 3D Building & Shadow Viewer:** Open [`Phase 2 - 3D Building and Solar Study/models/aquaguard_g4_viewer.html`](Phase%202%20-%203D%20Building%20and%20Solar%20Study/models/aquaguard_g4_viewer.html) in any modern browser (zero internet required).
- **Offline GIS Map Fallback:** Open [`Phase 3 - GIS Mapping/exports/aquaguard_coimbatore_map.html`](Phase%203%20-%20GIS%20Mapping/exports/aquaguard_coimbatore_map.html) (works offline).
- **Online Keyless kepler.gl Map:** Open [`Phase 3 - GIS Mapping/exports/keplergl_aquaguard_final_keyless.html`](Phase%203%20-%20GIS%20Mapping/exports/keplergl_aquaguard_final_keyless.html) (requires internet for OpenFreeMap Dark vector tiles & CDN scripts; zero API keys).

### 3. Run Python Verification & Regeneration Scripts
**Prerequisites:** Python `3.10+`, `numpy`, `matplotlib`, `pillow`, `openpyxl` *(optional: Node.js for HTML `<script>` syntax checks)*.

```cmd
pip install numpy matplotlib pillow openpyxl
python "Phase 2 - 3D Building and Solar Study\source\verify_phase2.py"
python "Phase 3 - GIS Mapping\scripts\verify_outputs.py"
```

To re-fetch live Coimbatore OpenStreetMap data from Overpass API:
```cmd
python "Phase 3 - GIS Mapping\scripts\fetch_osm_water.py"
```

### 4. Inspect the Phase 4 Excel Workbook
Open [`Phase 4 - Excel Analysis/AquaGuard_Phase4_Analysis.xlsx`](Phase%204%20-%20Excel%20Analysis/AquaGuard_Phase4_Analysis.xlsx) in Microsoft Excel or LibreOffice Calc. Yellow input cells on `1_Inputs_Assumptions` are editable; paste real Wokwi Serial Monitor CSV rows into `4_Wokwi_Log_Placeholder` (rows `12–511`).

---

## Wokwi Simulation Link

- **Live Wokwi Project:** [https://wokwi.com/projects/483819590926531585](https://wokwi.com/projects/483819590926531585)
- *Note:* Capture and add `wokwi_circuit_working.png` and `aquaguard_log.csv` locally after running Tests 1–3 in the browser.

---

## Data Classification & Limitations

| Data Tag | Meaning | Examples |
| --- | --- | --- |
| `REAL_OSM_DATA` | Verified live OpenStreetMap Overpass API features (fetched Dec 2026) | `45` Coimbatore water towers, reservoirs, wells & tanks |
| `VERIFIED_IMD_DATA` | India Meteorological Department 1991–2020 climatological normals | Coimbatore monthly & annual rainfall (`618.5 mm/yr`) |
| `SIMULATED` | Analytical / circuit-simulation results (not field hardware readings) | NOAA solar positions, Wokwi Arduino logic |
| `ASSUMED_DESIGN` | Representative engineering inputs clearly labeled for reproducibility | `25 × 20 m` (`500 m²`) G+4 roof, `30,000 L` sump, `40` flats × `4` residents |
| `ESTIMATED` / `ILLUSTRATIVE` | Parametric sensitivity & cost scenarios | `₹8,000` BOM CapEx, `₹1,000/6 kL` tanker, `0.5 L/min` leak scenarios |

**Known Limitations:**
- Native Autodesk FormIt `.axm` file and FormIt Pro Solar Analysis screenshots are pending manual login/capture.
- Real Wokwi Serial Monitor CSV log rows and working circuit screenshot are pending capture.
- OpenStreetMap coverage may omit unmapped municipal tanks/pipes; nearest-tower distances use Haversine straight-line math.
- Clear-sky irradiance curves do not model cloud cover or shading from neighboring buildings.
- Note that the pre-rendered `Phase 5 - Final Report/AquaGuard_P16_Final_Report_Integrated.pdf` preserves the original integrated report layout; regenerate from `source/` if you wish to update metadata or insert new D1/D2 captures.

---

## Future Enhancements

- **Real Hardware Deployment:** Replace potentiometer with a **YF-S201 Hall-effect flow sensor**, add a **DS3231 RTC** for true night-window scheduling, and calibrate `TANK_CM` to the installed tank height.
- **Cloud Telemetry & Mobile Alerts:** Migrate to **ESP32** with MQTT/ThingSpeak dashboards and Telegram/SMS leak alerts.
- **Automatic Valve Shutoff & Dry-Run Protection:** Add a sump low-level float sensor and motorized solenoid valve on persistent night-time leak detection.
- **Native FormIt & Field Validation:** Complete native Autodesk FormIt `.axm` model with satellite-measured roof area, append real Wokwi test CSV logs, and calibrate savings with live monthly utility bills.
- **Solar-Synced Pumping:** Schedule automated daytime pumping during peak solar PV generation (`10 AM – 3 PM IST`) to reduce grid dependency.

---

## Author

- **Hariharan V S**

---

## Data Attribution

- **Geospatial Data:** © OpenStreetMap contributors, available under the [Open Database License (ODbL)](https://www.openstreetmap.org/copyright).
- **Basemap Tiles:** [OpenFreeMap](https://openfreemap.org/) Dark vector style (keyless, open-source).
- **Rainfall Normals:** India Meteorological Department (IMD), Coimbatore Climatological Normals 1991–2020.
- **Solar Geometry:** NOAA Solar Position Equations.
