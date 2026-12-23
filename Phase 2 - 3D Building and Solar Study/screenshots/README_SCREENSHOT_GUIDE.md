# Phase 2 — Manual Screenshot Collection Guide (Deliverable D2)

> **Important Honesty Note:** Autodesk FormIt is **not installed** in this local CLI environment, and `formit.autodesk.com` requires interactive browser login with an Autodesk Education account. Therefore, **native Autodesk FormIt screenshots are currently PENDING manual capture by you.**
>
> All Python-generated architectural views, rooftop plans, elevations, and solar/shadow projections in `phase2/exports/` are clearly labelled **alternative open-tool outputs** and must **never** be mislabelled as native FormIt Pro screenshots.

---

## Required Manual Screenshots from Autodesk FormIt

Save every captured image directly into **`phase2/screenshots/`** using the exact filenames below so they drop cleanly into `PHASE2_REPORT.md` and Phase 5 (`AquaGuard_P16_Final_Report.pdf`):

| # | Exact Filename | What Must Be Visible | PDF Requirement | Status |
| --- | --- | --- | --- | --- |
| 1 | `formit_site_location.png` | FormIt **Location** dialog & satellite underlay pinned at **Sattva Navaratna Residency (`11.017056, 76.988619`)**, Coimbatore | Phase 2 Step 2 | **PENDING** |
| 2 | `formit_3d_view_levels.png` | 3D perspective showing the **G+4 mass** (`25 × 20 × 17.5 m`), **Levels** panel enabled (`3.5 m` floor-to-floor), **gross floor area (`500 m²/level`)** visible | Phase 2 Steps 3, 4, 8 | **PENDING** |
| 3 | `formit_3d_materials_tank_sump.png` | Full 3D view with applied materials (**Concrete, Glass, Green Roof, Solar Panel**), rooftop **OHT (`3×2×1.5 m`)**, and **sump near the gate** | Phase 2 Steps 5, 7, 8 | **PENDING** |
| 4 | `formit_shadow_0900am.png` | FormIt **Sun & Shadows** study set to **9:00 AM IST** (Coimbatore, 21 Mar Equinox) | PDF p. 4 & p. 6 fallback | **PENDING** |
| 5 | `formit_shadow_1200pm.png` | FormIt **Sun & Shadows** study set to **12:00 PM IST** (Coimbatore, 21 Mar Equinox) | PDF p. 4 & p. 6 fallback | **PENDING** |
| 6 | `formit_shadow_1500pm.png` | FormIt **Sun & Shadows** study set to **3:00 PM IST** (Coimbatore, 21 Mar Equinox) | PDF p. 4 & p. 6 fallback | **PENDING** |
| 7 | `formit_solar_analysis.png` | **FormIt Pro Solar Analysis** heat-map on roof & facades *(Education license required; optional if using 9/12/3 shadow fallback)* | Phase 2 Step 8 (Pro) | **PENDING** |
| 8 | `formit_roof_area_measurement.png` | Top/roof view showing FormIt's **Properties → Area** measurement for the roof face (use real measured area if replacing the 500 m² assumed footprint!) | Phase 2 Step 6 | **PENDING** |

---

## How to Capture Clean Screenshots on Windows

1. Press **`Win + Shift + S`** (Snipping Tool) in Chrome/Edge while FormIt is maximized.
2. Capture **full model + UI context** (include the **Levels** panel, **Sun & Shadows** time slider, or **Properties → Area** readout so the evaluator can verify real FormIt data).
3. Ensure the **North indicator** and **scale/shadow direction** remain clearly readable.
4. Save each file as `.png` inside `phase2/screenshots/` matching the table above.
5. Also save your native **`.axm`** model file inside `phase2/models/` as **`AquaGuard_<RollNo>.axm`**.

---

## Already-Generated Alternative Visuals (Reference Only — in `phase2/exports/`)

Until you capture native FormIt screenshots, the following verified analytical/3D alternative exports are ready in `phase2/exports/`:

- `view_3d_isometric_se.png` — South-East 3D perspective (labeled, material legend)
- `view_3d_isometric_nw.png` — North-West rear/roof perspective
- `view_rooftop_plan.png` — Dimensioned rooftop catchment, OHT, headroom, green roof, PV & drainage plan
- `view_site_plan.png` — Ground site layout with sump near South-East gate, RWH filter & recharge pit
- `view_elevation_south_east.png` — South & East elevations (`G+4 × 3.5 m = 17.5 m` + below-grade sump)
- `shadow_study_0900_am.png`, `shadow_study_1200_pm.png`, `shadow_study_1500_pm.png` — Exact NOAA solar shadow projections
- `shadow_study_comparison.png` — Side-by-side 9 AM / 12 PM / 3 PM comparison strip
- `solar_exposure_analysis.png` — Annual sun-path polar diagram + analytical clear-sky irradiance proxy
- `rwh_monthly_potential.png` & `rwh_sensitivity_matrix.png` — Monthly IMD RWH & Phase 4 sensitivity charts
