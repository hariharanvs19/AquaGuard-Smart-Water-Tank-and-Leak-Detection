# AquaGuard â€” Phase 3 Report: Water Infrastructure Mapping

**Project Title:** AquaGuard – Smart Water Tank and Leak Detection (`P16`)  
**Institution:** Coimbatore, Tamil Nadu, India  
**Course:** `23IO601` – Smart Cities and Sustainable Technologies (B.E. CSE (IoT), III Year / VI Sem)  
**Project Brief PDF:** `project specification brief (excluded from public repository)`  
**Phase:** Phase 3 — Water Infrastructure Mapping using kepler.gl and OpenStreetMap (Deliverable **D3**)  
**Rubric Weight:** **11 / 50 marks** (`CO3` / Bloom's `K4`: *"Real data mapped and explained"*)  
**Study Region:** Coimbatore, Tamil Nadu, India (`10.90°N–11.12°N, 76.85°E–77.08°E`)  
**Report Updated:** December 19, 2026  

---

## 1. Objective & PDF Requirements Verification

Per **Phase 3 (Page 4)** of the official project brief, the goal is *"a map of overhead tanks and water points near you"* using real OpenStreetMap data inside **kepler.gl**.

| # | PDF Phase 3 Requirement | Status | Evidence / File |
| --- | --- | --- | --- |
| 1–2 | Retrieve real Coimbatore water towers/infrastructure from OpenStreetMap & export GeoJSON | **PASS** | `data/raw/overpass_coimbatore_water_raw.json`, `data/coimbatore_water_infrastructure.geojson` (45 real points) |
| 3 | Import GeoJSON/CSV into `kepler.gl/demo` | **PASS** | `coimbatore_water_infra` dataset preserved verbatim in `config/keplergl_final_phase3_bundle.json` |
| 4 | Add a **Point layer** for water infrastructure, coloured by a single readable colour | **PASS** | Layer `water-infra-points`: visible (`true`), single colour Cyan (`#00D4FF`), radius `9`, dark stroke outline |
| 5 | Add a point for your **apartment** (`name`, `lat`, `lng`) | **PASS** | Dataset `-oeqgho` (`Sattva_Apartment.csv`): `Sattva Navaratna Residency` at `11.017056, 76.988619`, styled Coral-Red (`#FF4D6D`) with white halo + label |
| 6 | Add a **Hexbin layer** showing infrastructure density | **PASS** | Layer `kr01vql`: visible (`true`), `worldUnitSize: 1.2 km`, `colorAggregation: "count"`, `sizeAggregation: "count"`, sequential blue→teal→gold→orange ramp |
| 7 | Add a **Tooltip** showing important columns | **PASS** | Enabled for both datasets: **9 fields** on `coimbatore_water_infra` and **3 fields** (`name`, `lat`, `lng`) on `Sattva_Apartment.csv` |
| 8 | Export **PNG** and **HTML** (Deliverable **D3**) | **PASS** | `exports/keplergl_aquaguard_final.png` and `exports/keplergl_aquaguard_final.html` (+ keyless copy `exports/keplergl_aquaguard_final_keyless.html`) |

---

## 2. Data Sources & Provenance

| Attribute | Value |
| --- | --- |
| Primary Geospatial Source | OpenStreetMap (OSM) — © OpenStreetMap contributors (ODbL) |
| Retrieval API | Overpass API (`https://overpass-api.de/api/interpreter`) |
| Bounding Box (S, W, N, E) | `10.90, 76.85, 11.12, 77.08` (Coimbatore city & urban belt) |
| OSM Base Timestamp | `2026-12-19T05:05:50Z` |
| Fetch Timestamp (UTC) | `2026-12-19T05:07:22.610942+00:00` |
| Raw Elements Retrieved | `69` (`data/raw/overpass_coimbatore_water_raw.json`) |
| Excluded Non-Water / Unverified | `24` (`16` `operator=BPCL` fuel depot tanks, `3` `content=LPG`, `1` `content=debris`, `4` untagged `man_made=storage_tank` lacking `content=water`) |
| Verified Water Features Retained | **`45`** (`data/coimbatore_water_infrastructure.geojson` & `.csv`) |
| Apartment Site Data | **`Sattva Navaratna Residency`** (`11.017056, 76.988619`) — user-supplied in `kepler.gl.json` (`Sattva_Apartment.csv`) |
| Apartment Template | `data/apartment_locations_template.csv` (kept empty, 0 rows; zero fabricated coordinates) |

*Note on data integrity:* Every coordinate in both datasets is real. Zero water tower or apartment coordinates were invented.

---

## 3. Methodology

1. **Automated Overpass Query (`scripts/fetch_osm_water.py`):** Queried OSM nodes, ways, and relations using `out center tags;` so polygonal structures resolve to geometric centroids. Built with multi-mirror fallback (`overpass-api.de`, `overpass.kumi.systems`, `overpass.openstreetmap.ru`) and a smaller core-city fallback bbox (`10.95, 76.90, 11.07, 77.04`). The primary bbox succeeded on the first attempt (~26 s).
2. **Tag Audit & Filtering:** Inspected all 69 raw OSM elements and tightened the filter so `man_made=storage_tank` is retained **only** when `content` explicitly equals `water`, `potable_water`, `drinking_water`, or `rainwater` — preventing 24 fuel/LPG/debris/unverified tanks from polluting water infrastructure counts.
3. **Inspection & Final Bundle Preparation (`scripts/build_final_phase3_bundle.py`):**
   - Verified the user's `kepler.gl.json` contained all 45 real water points (exact 1-to-1 `osm_id` match with CSV) plus `Sattva Navaratna Residency` (`11.017056, 76.988619`).
   - Identified and fixed gaps relative to the PDF brief: restored the missing individual water Point layer (`water-infra-points`), renamed `"new layer"` to `"Water Infrastructure Density (Hexbin)"`, changed Hexbin aggregation from `"average"` to `"count"` while keeping `worldUnitSize: 1.2 km`, differentiated apartment vs. water marker colours, enabled the `name` label on Sattva, expanded tooltips, and turned the legend ON.
   - Created verified SHA-256 identical backups in `backups/pre_final_phase3_20261219/` before generating `config/keplergl_final_phase3_bundle.json`.
4. **Native kepler.gl Exports:** User imported `config/keplergl_final_phase3_bundle.json` into `https://kepler.gl/demo` and exported both PNG (`exports/keplergl_aquaguard_final.png`) and interactive HTML (`exports/keplergl_aquaguard_final.html`).
5. **Keyless HTML Basemap Remediation (`scripts/make_keyless_kepler_html.py`):** Diagnosed the `"API KEY REQUIRED"` notice in the exported kepler.gl HTML (caused by Mapbox/CARTO style token restrictions), confirmed `https://tiles.openfreemap.org/styles/dark` returns HTTP `200` with no API key required, and produced a separate keyless copy `exports/keplergl_aquaguard_final_keyless.html` with **no embedded API token**.

---

## 4. Results

### 4.1 Verified Coimbatore Water Infrastructure (45 Real OSM Features)

| Infrastructure Type | Count | Share (%) |
| --- | ---: | ---: |
| Water Tower | 22 | 48.9% |
| Reservoir | 10 | 22.2% |
| Water Well | 5 | 11.1% |
| Drinking Water | 4 | 8.9% |
| Water Storage Tank (`content=water`) | 3 | 6.7% |
| Water Point | 1 | 2.2% |
| **Total Verified Real Features** | **45** | **100.0%** |

- **Spatial extent (WGS 84):** Latitude `10.9033255°N` to `11.0826654°N` (mean `11.011929°N`); Longitude `76.8513685°E` to `77.079747°E` (mean `76.968588°E`).
- **Hexbin density clusters (1.2 km / 1.15 km grid):** Highest density appears around **Cheran MaaNagar / Vilankurichi** (cluster of mapped reservoirs near `Cheran MaaNagar Water Tank`) and the **Central–East Coimbatore core** (`11.00°N, 76.97°E`), followed by Peelamedu/Avinashi Road, western drinking-water points, and southern Kurichi/Podanur.

### 4.2 Final kepler.gl Layer Configuration

| Render Order (Top → Bottom) | Layer ID | Type | Dataset | Visual Styling | Tooltip Fields |
| --- | --- | --- | --- | --- | --- |
| 1 (Top) | `r8qomw` | Point | `Sattva_Apartment.csv` (`-oeqgho`) | Coral-Red `#FF4D6D`, radius `14`, white halo (`2.5px`), visible `name` label | `name`, `lat`, `lng` |
| 2 (Middle) | `water-infra-points` | Point | `coimbatore_water_infra` | Single colour Cyan `#00D4FF`, radius `9`, dark outline (`1.5px`) | `name`, `infrastructure_type`, `latitude`, `longitude`, `operator`, `capacity`, `source`, `osm_id`, `osm_url` |
| 3 (Bottom) | `kr01vql` | Hexagon | `coimbatore_water_infra` | `worldUnitSize: 1.2 km`, `resolution: 8`, `count` aggregation, opacity `0.48`, blue→teal→gold→orange ramp, white `pointCount` labels | Aggregated count |

### 4.3 Nearest Water Infrastructure Analysis (Sattva Navaratna Residency)

Great-circle (Haversine) distances computed directly from the real apartment coordinates (**`11.017056°N, 76.988619°E`**) to the 45 verified OpenStreetMap points:

| Rank | Distance | Type | Name | OSM ID | Coordinates (Lat, Lon) |
| ---: | ---: | --- | --- | --- | --- |
| 1 | **1.30 km** | Water Tower | Water Tank | `node/282875725` | `11.027873, 76.983991` |
| 2 | **1.33 km** | Water Tower | Water Tank | `node/296492930` | `11.028831, 76.986508` |
| 3 | **1.55 km** | Water Tower | Puliyakulam Water Tank | `way/134927109` | `11.003788, 76.993058` |
| 4 | **2.06 km** | Water Storage Tank | Water Tank | `node/2017662437` | `11.000431, 76.996968` |
| 5 | **2.35 km** | Water Tower | Unnamed Water Tower | `node/1444788070` | `11.008335, 76.968987` |

**Interpretation for AquaGuard (CO3 / K4):** Sattva Navaratna Residency sits inside Coimbatore's central-east water distribution belt, within **1.30–1.55 km** of three mapped overhead water towers (`node/282875725`, `node/296492930`, and `Puliyakulam Water Tank`) and **2.06 km** of a municipal storage tank (`node/2017662437`). Four verified water facilities lie within a **2.1 km** radius — explaining why the hexbin density around the apartment is elevated. Note that straight-line distance is a spatial proxy; actual municipal supply routing depends on underground pipe networks (not completely mapped in OSM).

### 4.4 Key Named Water Infrastructure in Coimbatore (OSM)

| Name | Type | Latitude | Longitude | Operator Tag |
| --- | --- | ---: | ---: | --- |
| Barathipark water tank | Water Tower | 11.0210743 | 76.9468423 | — |
| Cheran MaaNagar Water Tank | Water Tower | 11.0534161 | 77.0181539 | `Corporation of` |
| Puliyakulam Water Tank | Water Tower | 11.0037879 | 76.9930576 | — |
| Ramakrishna Mills Water Tank | Water Tower | 11.0515891 | 76.9933870 | — |
| Water Tank | Water Tower | 11.0278728 | 76.9839910 | — |
| Water Tank | Water Tower | 11.0288312 | 76.9865077 | — |
| Water Tank | Water Storage Tank | 11.0004312 | 76.9969679 | — |
| Weir (constructed 1972) | Reservoir | 10.9364799 | 76.9194741 | — |
| Unused Open Well | Water Well | 10.9392856 | 76.9152647 | `Bird Nesting Habitat` |

*(Node `1482660882` at `10.9449693, 76.9364166` has no `name` tag, only `operator="Siruvani Water Tank"`, and is retained faithfully as `Unnamed Water Tower (node/1482660882)`.)*

---

## 5. Map Screenshots & Export File Paths

### 5.1 Final Native kepler.gl PNG Export (`1536×729 px`, `RGBA`)
![Final kepler.gl Map — Coimbatore Water Infrastructure & Sattva Navaratna Residency](exports/keplergl_aquaguard_final.png)

### 5.2 Supplementary Analytical Cartographic PNG (`3100×1800 px`, `200 DPI`, Matplotlib)
![Analytical Cartographic Map — Point + Hexbin + Type Breakdown](exports/aquaguard_coimbatore_map.png)

### 5.3 Complete Deliverable & Backup Inventory

| Category | Exact Relative Path | Size (Bytes) | Description |
| --- | --- | ---: | --- |
| Project Brief | `project specification brief (excluded from public repository)` | 342,510 | Official college project PDF |
| **Final kepler.gl PNG (D3)** | `exports/keplergl_aquaguard_final.png` | 397,730 | Native kepler.gl export (`1536×729 px`, all 3 layers + legend). *(Retained with original `.png.png` filename.)* |
| **Final kepler.gl HTML (D3)** | `exports/keplergl_aquaguard_final.html` | 48,247 | Original native kepler.gl read-only HTML export (shows `API KEY REQUIRED` warning on Mapbox/CARTO style). |
| **Keyless kepler.gl HTML** | `exports/keplergl_aquaguard_final_keyless.html` | 49,149 | Modified copy using free **OpenFreeMap Dark** style (`https://tiles.openfreemap.org/styles/dark`) with **zero embedded API keys**. JS syntax validated via `node --check`. |
| Standalone Offline HTML | `exports/aquaguard_coimbatore_map.html` | 47,316 | Zero-dependency HTML5 Canvas interactive map (works offline with graticule or online with tiles). |
| Analytical PNG | `exports/aquaguard_coimbatore_map.png` | 498,744 | Matplotlib dark-theme summary map + type breakdown bar chart + provenance card. |
| Final Map Bundle JSON | `config/keplergl_final_phase3_bundle.json` | 41,132 | Re-importable kepler.gl `v1` bundle (45 water points + Sattva + 3 layers + tooltips). |
| Final Config JSON | `config/keplergl_final_phase3_config.json` | 15,846 | Config-only kepler.gl `v1` JSON. |
| Original User Export | `kepler.gl.json` | 17,663 | Preserved unmodified user kepler.gl JSON. |
| Water GeoJSON | `data/coimbatore_water_infrastructure.geojson` | 40,859 | Clean GeoJSON FeatureCollection (45 verified real points). |
| Water CSV | `data/coimbatore_water_infrastructure.csv` | 9,649 | Clean tabular CSV (45 verified real rows). |
| Raw Overpass Archive | `data/raw/overpass_coimbatore_water_raw.json` | 15,649 | Unmodified raw Overpass API snapshot (69 elements). |
| Apartment Template | `data/apartment_locations_template.csv` | 131 | Empty CSV template (0 rows). |
| Scripts | `scripts/fetch_osm_water.py`, `scripts/build_kepler_and_exports.py`, `scripts/build_final_phase3_bundle.py`, `scripts/make_keyless_kepler_html.py`, `scripts/verify_outputs.py` | — | Full reproducible pipeline & verification suite. |
| Backups | `backups/pre_final_phase3_20261219/` & `backups/pre_doc_update_20261219/` | — | Unmodified backups created prior to updates. |

---

## 6. HTML Basemap `"API KEY REQUIRED"` Diagnosis & Keyless Fix

- **Root Cause:** Native HTML exports from `kepler.gl@3.3.0-alpha.41` include an embedded default Mapbox token placeholder and load `styleType: "dark-matter"`. On local `file://` origins or when the default token is restricted/blocked, the basemap displays `"API KEY REQUIRED"`. *(No API key value is reproduced in this report for security.)*
- **Keyless Fix Applied (Without Paid Keys):**
  - **Free style URL verified (HTTP `200`):** `https://tiles.openfreemap.org/styles/dark` (**OpenFreeMap Dark** — free, open-source vector tiles, no API key or account required).
  - Created a **separate copy** at `exports/keplergl_aquaguard_final_keyless.html` via `scripts/make_keyless_kepler_html.py`:
    - Cleared `window.MAPBOX_TOKEN = ""` (verified zero `pk.` tokens remain in the file).
    - Replaced `savedStyleType` and embedded `config.mapStyle` with `"openfreemap-dark"` pointing to `https://tiles.openfreemap.org/styles/dark`.
    - Passed `node --check` on the full embedded `text/kepler-bootstrap` script.
  - **Manual check recommended:** Open `exports/keplergl_aquaguard_final_keyless.html` once in Chrome or Edge (with internet access) to visually confirm that OpenFreeMap Dark vector tiles render cleanly with no watermark or `"API KEY REQUIRED"` overlay.
  - **Offline fallback:** `exports/aquaguard_coimbatore_map.html` runs with zero external dependencies and displays all 45 points and dynamic hexbins even without internet access.

---

## 7. Limitations

1. **OpenStreetMap Coverage:** OSM is crowd-sourced. Additional municipal overhead tanks, ground-level sumps, and distribution pipelines operated by CCMC/TWAD in Coimbatore may be unmapped, and many features lack `name`, `operator`, and `capacity` tags.
2. **Straight-Line Proximity:** Nearest-tower distances (`1.30–2.35 km`) use Haversine great-circle math rather than actual water pipe network topology or street distance.
3. **Keyless HTML CDN Dependency:** Both native kepler.gl HTML files load `kepler.gl`, React, Redux, and MapLibre assets from public CDNs (`unpkg.com`, `esm.sh`) plus OpenFreeMap tiles, so they require an active internet connection when opened.
4. **No Automated Live WebGL Screenshot Check:** Because no Playwright/Selenium browser automation tool is installed in this environment, the newly patched `exports/keplergl_aquaguard_final_keyless.html` was verified structurally (HTTP `200` style URL + `node --check` JS syntax + zero `pk.` tokens) rather than rendered automatically in a live browser.
5. **Original Double-Extension Filename:** `exports/keplergl_aquaguard_final.png` was left untouched to satisfy the no-overwrite/no-rename instruction; consider keeping or making a clean `.png` copy only inside the final ZIP submission if desired.

---

## 8. AI-Use Declaration & Prompt Log (Per PDF Page 5 Policy)

> **Course Policy:** *"If you used an AI tool, name it and attach your prompts (course AI-use policy)."*

- **AI Tool Used:** **Antigravity AI Coding Assistant (Google DeepMind)** (via CLI session)
- **Date of Use:** December 19, 2026
- **How It Was Used:** Environment inspection, writing reproducible Python scripts to query real OpenStreetMap data via Overpass API, auditing/filtering raw OSM tags (excluding 24 non-water/unverified tanks), generating GeoJSON/CSV/templates, building kepler.gl `v1` JSON bundles, generating a supplementary Matplotlib PNG + offline HTML map, computing Haversine nearest-tower distances, creating a keyless OpenFreeMap HTML copy, verifying outputs, and drafting/updating `README.md` and `PHASE3_REPORT.md`. All geographic coordinates came strictly from OpenStreetMap (Overpass API) and the user's supplied `Sattva_Apartment.csv` inside `kepler.gl.json`.

### Prompts Used in This Session (Summary Log)
1. **Prompt 1 (Phase 3 Build):** Complete Phase 3 of AquaGuard (`Coimbatore, Tamil Nadu, India`) using Windows commands — inspect directory, create plan, retrieve real water towers/infrastructure from OpenStreetMap Overpass API, generate GeoJSON and CSV, prepare kepler.gl config (Point + Hexbin + Tooltips), create empty apartment CSV template, prepare HTML/PNG exports, write `README.md` and `PHASE3_REPORT.md`, verify all files.
2. **Prompt 2 (Tool Check):** Check whether browser automation capabilities exist and can interact with the existing kepler.gl map without modifying or deleting any files; list available tools first.
3. **Prompt 3 (Config Audit Request):** Proceed with option 2 — inspect existing kepler.gl config and datasets, preserve 45 water points and Sattva Navaratna Residency marker, preserve 1.2 km Hexbin, make water points visible, configure tooltips, use distinct colours, generate valid kepler.gl map bundle JSON, explain PNG/HTML export, create backups, follow PDF requirements.
4. **Prompt 4 (PDF & `kepler.gl.json` Verification):** After adding `kepler.gl.json` and the project PDF, read PDF Phase 3 requirements, inspect `kepler.gl.json`, verify 45 water points, Sattva marker, 1.2 km Hexbin, and tooltips, identify missing requirements, back up files, build final map JSON, and guide PNG/HTML export.
5. **Prompt 5 (Documentation & Basemap Fix):** Confirm final PNG/HTML exports work, review PDF requirements, verify deliverables, update `PHASE3_REPORT.md` with final results, nearest infrastructure analysis, screenshots/paths, data sources/limitations, and AI-use declaration + prompts; back up docs first; diagnose/fix HTML basemap `API KEY REQUIRED` without paid/exposed API keys; provide submission checklist and remaining tasks.

---

## 9. Phase 3 Submission Checklist & Remaining Tasks

### Completed (Ready for D3 Submission)
- [x] Real OpenStreetMap Coimbatore water dataset fetched and audited (**45 verified points**, raw archive saved)
- [x] `Sattva Navaratna Residency` (`11.017056, 76.988619`) mapped with distinct colour & label
- [x] Visible individual Water Infrastructure Point layer (`#00D4FF`, single colour per PDF Step 4)
- [x] Visible `1.2 km` Hexbin density layer (`count` aggregation)
- [x] Tooltips configured for both water points (9 fields) and apartment marker (3 fields)
- [x] Native kepler.gl PNG exported (`exports/keplergl_aquaguard_final.png`, `1536×729 px`)
- [x] Native kepler.gl HTML exported (`exports/keplergl_aquaguard_final.html`) + keyless OpenFreeMap copy created (`exports/keplergl_aquaguard_final_keyless.html`)
- [x] Final re-importable bundle JSON verified (`config/keplergl_final_phase3_bundle.json`)
- [x] Nearest water infrastructure analysis computed from real coordinates
- [x] AI-use declaration and prompt log documented
- [x] Backups saved before every modification (`backups/pre_final_phase3_20261219/`, `backups/pre_doc_update_20261219/`)

### Remaining Manual Tasks Before Final College Submission
1. **Open & verify `exports/keplergl_aquaguard_final_keyless.html`** in Chrome/Edge (with internet) to confirm OpenFreeMap Dark tiles load cleanly without `"API KEY REQUIRED"`.
2. **Rename a *copy* (optional)** of `exports/keplergl_aquaguard_final.png` → `keplergl_aquaguard_final.png` inside your final submission ZIP so there is no double `.png.png` extension.
3. **Avoid submitting exposed tokens:** Prefer submitting `exports/keplergl_aquaguard_final_keyless.html` (no embedded token) instead of `exports/keplergl_aquaguard_final.html` (which carries kepler.gl's default Mapbox token).
4. **Integrate into Phase 4 / Final ZIP (`P16_<RollNo>.zip`):** Combine Phase 1 (Wokwi `D1`), Phase 2 (FormIt `D2`), Phase 3 (`D3` — this folder's PNG, HTML, JSON, data, and report section), and Phase 4 (`D4` Excel + `D5` 10–15 page PDF report + viva prep) inside `P16_<RollNo>/`, attach your AI prompt log, and upload to Google Classroom.

