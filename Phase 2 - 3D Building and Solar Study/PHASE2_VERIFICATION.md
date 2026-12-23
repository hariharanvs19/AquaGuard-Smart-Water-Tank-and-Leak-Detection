# Phase 2 — Verification Checklist & Integration Guide

**Phase:** Phase 2 — 3D Building Modelling & Rainwater Harvesting (Deliverable **D2**, `11 / 50 marks`, `CO3 / K3`)  
**Verification Date:** December 21, 2026

---

## 1. Automated Verification Summary

| Check | Result | Verification Details |
| --- | --- | --- |
| Original PDF unmodified | **PASS** | `project specification brief (excluded from public repository)` untouched |
| Phase 1 files unmodified | **PASS** | Zero writes inside `phase1/` |
| Phase 3 files unmodified | **PASS** | Zero writes inside `data/`, `config/`, `exports/`, `scripts/`, `kepler.gl.json`, `PHASE3_REPORT.md`, `README.md` |
| Phase 4 Excel & Phase 5 Report unmodified | **PASS** | Zero writes inside `phase4/` |
| All Phase 2 outputs isolated inside `phase2/` | **PASS** | Subfolders: `source/`, `models/`, `exports/`, `calculations/`, `screenshots/` + 4 docs |
| `building_spec.json` valid JSON | **PASS** | Parsed cleanly by all 4 generator scripts |
| RWH formula & unit checks | **PASS** | `500 × 600 × 0.8 = 240,000 L`, `500 × 618.5 × 0.8 = 247,400 L`, `500 × 650 × 0.8 = 260,000 L`, `500 × 700 × 0.8 = 280,000 L` |
| IMD monthly rainfall sum check | **PASS** | `4.1+10.3+15.6+43.3+57.4+24.6+27.6+44.3+62.4+156.1+139.7+33.1 = 618.5 mm` |
| OBJ / MTL / glTF / STL geometry generated | **PASS** | `25` named groups, `5,672` vertices, `3,640` triangles; valid glTF 2.0 JSON & binary STL header/triangle count |
| Interactive HTML viewer JS syntax check | **PASS** | `node --check` exited `0` (verified via `source/verify_phase2.py`) |
| Visual inspection of rendered PNG exports | **PASS** | All key 3D views, plans, elevations, shadows, solar & RWH charts inspected & layout issues fixed |

---

## 2. Official PDF Deliverable Checklist (Phase 2 — D2)

### Completed (Ready Now — Open-Standard Alternatives + Calculations)
- [x] Official Phase 2 requirements, rubric & FormIt availability audit (`PHASE2_REQUIREMENTS.md`)
- [x] Single-source building specification JSON (`source/building_spec.json`)
- [x] Reproducible Python pipeline (`source/generate_phase2_model.py`, `generate_rwh_calculations.py`, `generate_solar_shadow_study.py`, `render_3d_views.py`, `build_interactive_viewer.py`)
- [x] Editable 3D building models: `.obj`, `.mtl`, `.gltf`, `.stl` (`models/`)
- [x] Offline zero-CDN interactive 3D & solar/shadow viewer (`models/aquaguard_g4_viewer.html`)
- [x] Building level/area schedule (`calculations/building_area_schedule.csv`)
- [x] Annual & monthly RWH calculations + sensitivity matrix (`calculations/rwh_*.csv`, `rwh_calculations.json`)
- [x] Verified IMD 1991–2020 Coimbatore rainfall data cited (`618.5 mm/yr`) alongside PDF `600–700 mm/yr` baseline
- [x] Exact NOAA solar positions & shadow lengths for `9:00 AM`, `12:00 PM`, `3:00 PM IST` across all 4 seasons (`calculations/solar_positions_coimbatore.*`)
- [x] 12 high-resolution (200 DPI) visual exports (`exports/*.png`)
- [x] Complete Phase 2 technical report (`PHASE2_REPORT.md`)
- [x] Manual Autodesk FormIt step-by-step execution/import guide (`PHASE2_SETUP_GUIDE.md`)
- [x] Manual screenshot collection guide (`screenshots/README_SCREENSHOT_GUIDE.md`)

### Pending (Requires Manual Action in Autodesk FormIt Web)
- [ ] Create/import model in **`formit.autodesk.com`** using Autodesk Education account (`PHASE2_SETUP_GUIDE.md`)
- [ ] Pin real site (`11.017056, 76.988619`) & import satellite underlay
- [ ] Save native **`phase2/models/AquaGuard_<RollNo>.axm`** file
- [ ] Confirm/measure actual Sattva Navaratna Residency roof footprint (replace `500.0 m²` assumed value if different)
- [ ] Capture and save the **8 screenshots** into `phase2/screenshots/` (especially `formit_3d_view_levels.png`, `formit_shadow_0900am.png`, `formit_shadow_1200pm.png`, `formit_shadow_1500pm.png`, and optional `formit_solar_analysis.png`)

---

## 3. Integration Instructions for Phase 4 & Phase 5 (Do Later — Not Modified Now)

### Phase 4 Excel Workbook (`phase4/AquaGuard_Phase4_Analysis.xlsx`)
1. Open sheet **`1_Inputs_Assumptions`**, cell **`B27`** (*Measured roof area from FormIt*):
   - Currently blank (`PENDING_INPUT`).
   - Enter **`500.0`** ONLY if you adopt our representative G+4 modeled footprint (and change status tag `D27` to `ASSUMED_DESIGN`), **OR** enter your **actual satellite-measured roof area** from FormIt (`USER_MEASURED`).
   - Automatically updates **`'2_Results_KPI_Table'!C10`** (`260,000 L/year` = `12.04 days` supply at `500 m² × 650 mm × 0.80`).
2. Optional check: cells **`B28:B30`** already hold `600 / 650 / 700 mm/yr`. You may cite **`618.5 mm/yr`** (`IMD 1991–2020`) in cell `E28:E30` source notes.

### Phase 5 Final Report (`phase4/AquaGuard_P16_Final_Report.html` / `.pdf`)
1. Replace **Section 4 (`4. Phase 2: Apartment Modeling in Autodesk FormIt`)** pending placeholders with:
   - Your captured FormIt screenshots from `phase2/screenshots/` (and/or our clearly labelled alternative 3D/shadow visuals from `phase2/exports/`).
   - Building & storage schedule from [`PHASE2_REPORT.md`](PHASE2_REPORT.md) Section 2.
   - RWH annual + IMD monthly table (`247.4 kL/yr` IMD normal; `260.0 kL/yr` PDF midpoint; `53.2%` NE monsoon Oct–Dec!).
   - Solar & shadow study table (`9:00 AM / 12:00 PM / 3:00 PM IST`, Equinox `Alt 36.7° / 76.7° / 51.1°`) + design note explaining solar noon offset (`~12:22 PM IST`).
   - Tank depth note (`1.5 m` PDF FormIt OHT example vs. `2.0 m` Phase 1 `TANK_CM = 200` demo).
2. Update AI-use declaration / prompt log in `phase4/AI_PROMPT_LOG.md` with the Phase 2 entry.
3. Update student **Roll Number** (`To be confirmed`) before zipping **`P16_<RollNo>.zip`**.
