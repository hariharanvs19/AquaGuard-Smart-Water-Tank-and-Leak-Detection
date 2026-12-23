"""
Build the INTEGRATED Phase 5 Final Report (WITHOUT overwriting the original):
  phase4/AquaGuard_P16_Final_Report_Integrated.html
  phase4/AquaGuard_P16_Final_Report_Integrated.pdf  (via headless Edge)

Integrates:
  - Phase 1 REAL Wokwi project URL (honestly marks CSV log & screenshot PENDING)
  - Phase 2 Visual Polish v2 open-standard 3D building views, rooftop/site plans,
    NOAA 9 AM / 12 PM / 3 PM shadow studies, annual sun-path & IMD 1991-2020 RWH
    (honestly marks native Autodesk FormIt .axm & FormIt Pro screenshots PENDING)
  - Phase 3 REAL OpenStreetMap GIS maps & nearest-5 tower analysis
  - Phase 4 Excel-COM verified D4 workbook (321 formulas, 6 native charts, 0 errors)
  - Updated References (incl. IMD 1991-2020), AI-Use Declaration & Prompt Log

Preserves existing student details (Hariharan V S, Roll No. To be confirmed).
"""

from __future__ import annotations

import csv
import html
import json
import mimetypes
import subprocess
import sys
from pathlib import Path

mimetypes._winreg = None
mimetypes.MimeTypes.read_windows_registry = lambda self, strict=True: None

from openpyxl import load_workbook

# Reuse original report CSS + PDF helper without editing build_d5_report.py
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
PHASE4_DIR = ROOT_DIR / "phase4"
PHASE2_DIR = ROOT_DIR / "phase2"
XLSX_PATH = PHASE4_DIR / "AquaGuard_Phase4_Analysis.xlsx"
OUT_HTML = PHASE4_DIR / "AquaGuard_P16_Final_Report_Integrated.html"
OUT_PDF = PHASE4_DIR / "AquaGuard_P16_Final_Report_Integrated.pdf"

sys.path.insert(0, str(PHASE4_DIR / "scripts"))
import build_d5_report as orig  # noqa: E402


def file_uri(path: Path) -> str:
    return path.resolve().as_uri()


def badge(text: str, cls: str) -> str:
    return f'<span class="badge badge-{cls}">{html.escape(text)}</span>'


def main() -> int:
    # Load original verified D4 values + new Phase 2 integrated Excel values
    v = orig.load_verified_values()
    wb = load_workbook(XLSX_PATH, data_only=True)
    inp = wb["1_Inputs_Assumptions"]
    kpi = wb["2_Results_KPI_Table"]
    sav = wb["3_40Flat_Savings"]

    rwh_json = json.loads((PHASE2_DIR / "calculations" / "rwh_calculations.json").read_text(encoding="utf-8"))
    sol_json = json.loads((PHASE2_DIR / "calculations" / "solar_positions_coimbatore.json").read_text(encoding="utf-8"))
    with (PHASE2_DIR / "calculations" / "rwh_monthly_breakdown.csv").open("r", encoding="utf-8") as f:
        monthly_rows = list(csv.DictReader(f))
    wokwi_url = str(inp["B61"].value)

    # Start from original HTML produced by build_d5_report.py, then cleanly replace
    # Cover KPI strip, TOC, Phase 1 evidence, Phase 2 section, KPI Table, RWH Matrix,
    # Rubric Audit, References & Prompt Log!
    doc = orig.build_html(v)

    # Image URIs (actual project renders — zero stock/internet images!)
    p2_se = file_uri(PHASE2_DIR / "exports" / "view_3d_isometric_se.png")
    p2_roof_cu = file_uri(PHASE2_DIR / "exports" / "view_3d_rooftop_closeup.png")
    p2_rwh_cu = file_uri(PHASE2_DIR / "exports" / "view_3d_rwh_closeup.png")
    p2_rplan = file_uri(PHASE2_DIR / "exports" / "view_rooftop_plan.png")
    p2_splan = file_uri(PHASE2_DIR / "exports" / "view_site_plan.png")
    p2_sh_cmp = file_uri(PHASE2_DIR / "exports" / "shadow_study_comparison.png")
    p2_sun = file_uri(PHASE2_DIR / "exports" / "solar_exposure_analysis.png")
    p2_m_rwh = file_uri(PHASE2_DIR / "exports" / "rwh_monthly_potential.png")
    p2_sens = file_uri(PHASE2_DIR / "exports" / "rwh_sensitivity_matrix.png")

    # 1. Update running page footer date/version & cover KPI strip (exact targeted replacements!)
    doc = doc.replace("AquaGuard (P16) • Final Report (Deliverable D5)", "AquaGuard (P16) • Integrated Final Report (D5)")
    doc = doc.replace(
        '<div class="kpi-num">109.5 kL/yr</div>',
        '<div class="kpi-num">260.0 kL/yr</div>',
    )
    doc = doc.replace(
        '<div class="kpi-lbl">Overflow Saved (PDF 30 L/m)<br/>(300 L/day → 0 L/day)</div>',
        '<div class="kpi-lbl">RWH (500 m² Assumed)<br/>PDF 650 mm • IMD: 247.4 kL</div>',
    )
    doc = doc.replace("19 December 2026", "21 December 2026 (Integrated)")
    doc = doc.replace(
        "<b>Executive Summary:</b> Urban apartments in Coimbatore depend heavily on Siruvani and Pilloor water supplies and face recurring summer shortages. This report presents <b>AquaGuard (P16)</b>, an integrated Smart Water Management solution combining an Arduino-based automatic pump controller with night-time leak detection (Phase 1), a FormIt G+4 rainwater-harvesting building model (Phase 2), real OpenStreetMap water infrastructure mapping in kepler.gl (Phase 3), and a fully linked 40-flat techno-economic Excel model (Phase 4). <i>All real data, baselines, assumptions, and pending Phase 1/2 evidence are strictly labelled for full academic transparency.</i>",
        "<b>Executive Summary:</b> Urban apartments in Coimbatore depend heavily on Siruvani and Pilloor water supplies and face recurring summer shortages. This <b>integrated report</b> presents <b>AquaGuard (P16)</b> combining: (1) an Arduino Uno automatic pump &amp; night-time leak controller with a real Wokwi project link (Phase 1; CSV log &amp; screenshot pending), (2) a verified open-standard G+4 3D apartment model (500 m² assumed gross roof), NOAA solar/shadow study, and IMD rainwater harvesting analysis yielding <b>247.4 kL/yr (IMD 618.5 mm)</b> / <b>260.0 kL/yr (PDF 650 mm)</b> (Phase 2; native FormIt .axm/screenshots pending), (3) <b>45 real OpenStreetMap water features</b> mapped in kepler.gl (Phase 3, complete), and (4) an Excel-COM verified 40-flat model with <b>321 live formulas &amp; 6 native charts</b> (Phase 4)."
    )

    # 2. Update TOC for expanded Phase 2 (16 crisp pages total)
    old_toc_line = '<tr><td><b>4</b></td><td>Phase 2: Model the Apartment in Autodesk FormIt</td><td class="c">D2 (11m)</td><td class="c">5</td></tr>'
    new_toc_line = (
        '<tr><td><b>4</b></td><td>Phase 2: 3D Building Model, RWH &amp; Solar/Shadow Study (v2)</td><td class="c">D2 (11m)</td><td class="c">5–7</td></tr>'
    )
    doc = doc.replace(old_toc_line, new_toc_line)
    doc = doc.replace('<tr><td><b>5</b></td><td>Phase 3: Map Water Infrastructure in kepler.gl</td><td class="c">D3 (11m)</td><td class="c">6–7</td></tr>',
                      '<tr><td><b>5</b></td><td>Phase 3: Map Water Infrastructure in kepler.gl</td><td class="c">D3 (11m)</td><td class="c">8–9</td></tr>')
    doc = doc.replace('<tr><td><b>6</b></td><td>Results: Verified KPI Table, Assumptions &amp; Charts</td><td class="c">D4 (6m)</td><td class="c">8–9</td></tr>',
                      '<tr><td><b>6</b></td><td>Results: Verified KPI Table, Assumptions &amp; Charts</td><td class="c">D4 (6m)</td><td class="c">10–11</td></tr>')
    doc = doc.replace('<tr><td><b>7</b></td><td>Leak Detection, False Alarms, Cost &amp; Phased Plan</td><td class="c">D4 / D5</td><td class="c">10–11</td></tr>',
                      '<tr><td><b>7</b></td><td>Leak Detection, False Alarms, Cost &amp; Phased Plan</td><td class="c">D4 / D5</td><td class="c">12–13</td></tr>')
    doc = doc.replace('<tr><td><b>8</b></td><td>Conclusion, Future Work &amp; Rubric Alignment</td><td class="c">D5 (4m)</td><td class="c">12</td></tr>',
                      '<tr><td><b>8</b></td><td>Conclusion, Future Work &amp; Rubric Alignment</td><td class="c">D5 (4m)</td><td class="c">14</td></tr>')
    doc = doc.replace('<tr><td><b>9</b></td><td>References &amp; AI-Use Declaration (+ Prompt Log)</td><td class="c">Policy</td><td class="c">13</td></tr>',
                      '<tr><td><b>9</b></td><td>References &amp; AI-Use Declaration (+ Prompt Log)</td><td class="c">Policy</td><td class="c">15</td></tr>')
    doc = doc.replace('<tr><td><b>A</b></td><td>Appendix: 5-Minute Demo Script &amp; 6 Viva Q&amp;As</td><td class="c">Viva</td><td class="c">14</td></tr>',
                      '<tr><td><b>A</b></td><td>Appendix: 5-Minute Demo Script &amp; 6 Viva Q&amp;As</td><td class="c">Viva</td><td class="c">16</td></tr>')

    # 3. Update Phase 1 Evidence box with REAL Wokwi project link (keep log & screenshot honestly PENDING!)
    old_p1_box = """    <div class="box-title">Phase 1 Evidence — PENDING (Original Files Not Present in Workspace)</div>
    <p style="margin-bottom:4pt;">In strict compliance with data-integrity rules, <b>no Wokwi sensor readings, runtime logs, or screenshots have been fabricated</b>. Replace these placeholders with your actual Phase 1 outputs before submitting <code>P16_&lt;RollNo&gt;.zip</code>:</p>
    <div class="placeholder-slot"><b>[PLACEHOLDER: Wokwi Share Link]</b><br/>Paste your saved URL: <code>https://wokwi.com/projects/________________</code></div>
    <div class="placeholder-slot"><b>[PLACEHOLDER: Working Wokwi Circuit Screenshot]</b><br/>Insert screenshot showing HC-SR04, Relay, Potentiometer, Slide Switch, LED &amp; Buzzer during simulation.</div>
    <div class="placeholder-slot"><b>[PLACEHOLDER: aquaguard_log.csv]</b><br/>Paste real Serial Monitor rows into Excel D4 sheet <code>4_Wokwi_Log_Placeholder</code> (rows 12–511). Summary KPIs auto-calculate.</div>"""
    new_p1_box = f"""    <div class="box-title">Phase 1 Evidence — Real Wokwi Link Saved (Log &amp; Screenshot PENDING)</div>
    <p style="margin-bottom:4pt;"><b>Saved Wokwi Project Link (VERIFIED USER FILE):</b> <a href="{html.escape(wokwi_url)}" style="color:#0F4C81; font-weight:bold;">{html.escape(wokwi_url)}</a> &nbsp; {badge('SAVED LINK','green')}<br/>
    <span class="small">Source: <code>phase1/phase1/wokwi_link.txt.txt</code>. In strict compliance with data-integrity rules, <b>no sensor readings or screenshots were fabricated</b>:</span></p>
    <div class="placeholder-slot"><b>[PENDING: Working Wokwi Circuit Screenshot]</b><br/>Capture live Test 1/2/3 circuit + Serial Monitor as <code>phase1/wokwi_circuit_working.png</code>.</div>
    <div class="placeholder-slot"><b>[PENDING: aquaguard_log.csv]</b><br/>Export real Serial Monitor CSV to <code>phase1/aquaguard_log.csv</code> and paste into Excel D4 sheet <code>4_Wokwi_Log_Placeholder</code> (rows 12–511).</div>"""
    assert old_p1_box in doc, "Could not locate Phase 1 placeholder box!"
    doc = doc.replace(old_p1_box, new_p1_box)

    # 4. Replace Page 5 (old pending Phase 2) with 3 rich, evidence-packed Phase 2 pages!
    p2_start_marker = '<!-- ==================== PAGE 5: PHASE 2 (FORMIT - PENDING) ==================== -->'
    p3_start_marker = '<!-- ==================== PAGE 6: PHASE 3 (METHODOLOGY & DATA) ==================== -->'
    i_s = doc.index(p2_start_marker)
    i_e = doc.index(p3_start_marker)

    # Build monthly IMD HTML rows
    m_rows_html = "\n".join(
        f"<tr class=\"{'hi' if r['Month'] in ('Oct','Nov') else ''}\">"
        f"<td class='c'><b>{r['Month']}</b></td>"
        f"<td class='r'>{float(r['IMD_Rainfall_mm']):.1f}</td>"
        f"<td class='r'>{float(r['Gross_RWH_kL']):.2f}</td>"
        f"<td class='r'>{float(r['Net_RWH_474m2_C080_L'])/1000:.2f}</td>"
        f"<td class='r'>{float(r['Demand_40Flat_kL']):.1f}</td>"
        f"<td class='r'>{float(r['Coverage_pct']):.2f}%</td>"
        f"<td class='r'>{float(r['Days_Supplied_Gross']):.2f} d</td>"
        f"<td class='r'>₹{float(r['Tanker_Savings_INR']):,.0f}</td></tr>"
        for r in monthly_rows
    )

    s9 = sol_json["primary_9_12_15"]["09:00"]
    s12 = sol_json["primary_9_12_15"]["12:00"]
    s15 = sol_json["primary_9_12_15"]["15:00"]

    new_phase2_pages = f"""<!-- ==================== PAGES 5–7: PHASE 2 (INTEGRATED 3D MODEL, RWH & SOLAR) ==================== -->
<div class="page-break">
  <h1 class="sec">4. Phase 2: 3D Building Model &amp; RWH Design (Deliverable D2)</h1>
  <p><b>Goal (PDF p. 3–4):</b> Model a G+4 apartment block (<code>3.5 m</code>/floor) sited at <b>Sattva Navaratna Residency, Coimbatore</b> (<code>11.017056°N, 76.988619°E</code>) with rooftop overhead tank (<code>3×2×1.5 m = 9,000 L</code>), underground sump near the gate, required materials (<b>concrete, glass, green roof, solar panel</b>), solar/shadow studies (<b>9 AM / 12 PM / 3 PM</b>), and annual RWH calculations. <i>Rubric Weight: 11 / 50 marks (CO3 / K3).</i></p>

  <div class="box box-warn avoid-break" style="margin:4pt 0 6pt 0; padding:5pt 8pt;">
    <div class="box-title">Software Transparency Notice — Autodesk FormIt vs. Open-Standard Alternative</div>
    Autodesk FormIt Desktop is <b>not installed</b> locally, and FormIt Web (<code>formit.autodesk.com</code>) requires interactive Autodesk Education sign-in. Therefore, all 3D models (<code>.obj/.mtl/.gltf/.stl</code>, offline HTML5 viewer), architectural renderings, and NOAA solar/shadow projections below are <b>explicitly labelled open-standard alternatives</b> (Visual Polish v2) — <b>NOT</b> native Autodesk FormIt <code>.axm</code> or FormIt Pro outputs. Manual FormIt completion steps are documented in <code>phase2/PHASE2_SETUP_GUIDE.md</code>.
  </div>

  <div class="grid-2 avoid-break">
    <div class="fig" style="margin:0;">
      <img src="{p2_se}" alt="3D Hero View" style="max-height:178pt; width:auto;" />
      <div class="fig-cap">Fig 4.1 — South-East 3D hero view (Visual Polish v2, overlap-free slabs &amp; framed glazing; alternative to FormIt).</div>
    </div>
    <div class="fig" style="margin:0;">
      <img src="{p2_roof_cu}" alt="Rooftop Close-Up" style="max-height:178pt; width:auto;" />
      <div class="fig-cap">Fig 4.2 — Rooftop close-up: ribbed 9,000 L OHT + HC-SR04 pod, ladder, 40 m² green roof, 12 PV panels &amp; gutters.</div>
    </div>
  </div>

  <div class="grid-2 avoid-break" style="margin-top:6pt;">
    <div class="fig" style="margin:0;">
      <img src="{p2_rwh_cu}" alt="RWH System Close-Up" style="max-height:165pt; width:auto;" />
      <div class="fig-cap">Fig 4.3 — RWH chain: Ø110 PVC downpipe → first-flush → dual-chamber filter → 30,000 L sump → rising main &amp; recharge pit.</div>
    </div>
    <div>
      <h2 class="sub" style="margin:0 0 3pt 0;">4.1 Model Specifications &amp; Storage</h2>
      <table style="font-size:7.1pt;">
        <thead><tr><th>Element</th><th class="r">Dimensions / Size</th><th class="c">Status</th></tr></thead>
        <tbody>
          <tr><td>Typology &amp; Levels</td><td class="r">G+4 (5 × 3.5 m = 17.5 m)</td><td class="c">{badge('PDF BASE','blue')}</td></tr>
          <tr><td>Gross Roof Footprint</td><td class="r"><b>25 × 20 m = 500.0 m²</b></td><td class="c">{badge('ASSUMED','amber')}</td></tr>
          <tr><td>Net Open RCC Slab</td><td class="r"><b>474.0 m²</b> (−20−6 m²)</td><td class="c">{badge('CALC','blue')}</td></tr>
          <tr><td>Total GFA (5 levels)</td><td class="r">2,500.0 m² (40 flats)</td><td class="c">{badge('ASSUMED','amber')}</td></tr>
          <tr><td>Overhead Tank (OHT)</td><td class="r">3×2×1.5 m = <b>9,000 L</b></td><td class="c">{badge('PDF EX.','blue')}</td></tr>
          <tr><td>Underground Sump</td><td class="r">4×3×2.5 m = <b>30,000 L</b></td><td class="c">{badge('ASSUMED','amber')}</td></tr>
          <tr><td>Green Roof Zone</td><td class="r">8×5 m = 40.0 m²</td><td class="c">{badge('ASSUMED','amber')}</td></tr>
          <tr><td>Solar PV Array</td><td class="r">12 panels, 24 m² (11° S)</td><td class="c">{badge('ASSUMED','amber')}</td></tr>
        </tbody>
      </table>
      <p class="small" style="margin:2pt 0 0 0;"><i>Tank-depth note:</i> PDF FormIt OHT example is <b>1.5 m</b> deep (10.0 h of 40-flat avg demand), whereas Phase 1 Wokwi <code>sketch.ino</code> uses <code>TANK_CM = 200</code> (2.0 m demo depth). Calibrate <code>TANK_CM</code> to the installed tank height.</p>
    </div>
  </div>
</div>

<div class="page-break">
  <h1 class="sec">4. Phase 2 (cont.): Plans &amp; Solar / Shadow Analysis</h1>

  <div class="grid-2 avoid-break">
    <div class="fig" style="margin:0;">
      <img src="{p2_rplan}" alt="Rooftop Plan" style="max-height:170pt; width:auto;" />
      <div class="fig-cap">Fig 4.4 — Dimensioned rooftop catchment plan (500 m² gross / 474 m² net, slope arrows, gutters &amp; equipment).</div>
    </div>
    <div class="fig" style="margin:0;">
      <img src="{p2_splan}" alt="Site Plan" style="max-height:170pt; width:auto;" />
      <div class="fig-cap">Fig 4.5 — Ground site plan (40 × 34 m): sump near South-East gate, RWH filter, pump room, rising main &amp; recharge pit.</div>
    </div>
  </div>

  <h2 class="sub">4.2 Time-Based Shadow Study (9:00 AM, 12:00 PM &amp; 3:00 PM IST — PDF p. 6 Fallback)</h2>
  <div class="fig avoid-break">
    <img src="{p2_sh_cmp}" alt="Shadow Study Comparison" style="max-height:165pt; width:auto;" />
    <div class="fig-cap">Fig 4.6 — Analytical NOAA shadow projections at Coimbatore (<code>11.017°N, 76.989°E</code>) for Vernal Equinox (21 Mar 2026, H = 18.5 m incl. parapet).</div>
  </div>

  <table style="font-size:7.4pt;">
    <thead><tr><th class="c">Time (IST)</th><th class="r">Altitude</th><th class="r">Azimuth</th><th class="r">Shadow Dir.</th><th class="r">Factor (L/H)</th><th class="r">Shadow Len. (18.5 m)</th><th>PV Array Shading</th></tr></thead>
    <tbody>
      <tr><td class="c"><b>9:00 AM</b></td><td class="r">{s9['solar_altitude_deg']:.2f}°</td><td class="r">{s9['solar_azimuth_deg']:.2f}° (E)</td><td class="r">{s9['shadow_direction_deg']:.2f}° (W)</td><td class="r">{s9['shadow_length_per_m_height']:.3f}</td><td class="r"><b>{18.5*s9['shadow_length_per_m_height']:.2f} m</b></td><td>Unshaded (clear)</td></tr>
      <tr class="hi"><td class="c"><b>12:00 PM</b></td><td class="r"><b>{s12['solar_altitude_deg']:.2f}°</b></td><td class="r">{s12['solar_azimuth_deg']:.2f}° (SE)</td><td class="r">{s12['shadow_direction_deg']:.2f}° (NW)</td><td class="r">{s12['shadow_length_per_m_height']:.3f}</td><td class="r"><b>{18.5*s12['shadow_length_per_m_height']:.2f} m</b></td><td>Unshaded (clear)</td></tr>
      <tr><td class="c"><b>3:00 PM</b></td><td class="r">{s15['solar_altitude_deg']:.2f}°</td><td class="r">{s15['solar_azimuth_deg']:.2f}° (WSW)</td><td class="r">{s15['shadow_direction_deg']:.2f}° (ENE)</td><td class="r">{s15['shadow_length_per_m_height']:.3f}</td><td class="r"><b>{18.5*s15['shadow_length_per_m_height']:.2f} m</b></td><td>Unshaded (clear)</td></tr>
    </tbody>
  </table>
  <p class="small"><b>Solar Noon &amp; Layout Note:</b> Coimbatore (<code>76.99°E</code>) sits <code>5.51°</code> west of the IST meridian (<code>82.5°E</code>), so solar noon occurs at ~<b>12:22 PM IST</b>. Placing the <code>3.0 m</code> headroom and OHT along the <b>North terrace edge</b> keeps the south-tilted 12-panel PV array unshaded at 9 AM, 12 PM &amp; 3 PM.</p>

  <div class="fig avoid-break" style="margin-top:4pt;">
    <img src="{p2_sun}" alt="Solar Exposure Analysis" style="max-height:145pt; width:auto;" />
    <div class="fig-cap">Fig 4.7 — Annual polar sun-path &amp; analytical clear-sky irradiance proxy (alternative to FormIt Pro ray-traced Solar Analysis). Peak midday exposure ≈ 840–1,060 W/m².</div>
  </div>
</div>

<div class="page-break">
  <h1 class="sec">4. Phase 2 (cont.): Rainwater Harvesting (IMD Verified)</h1>
  <div class="box box-info avoid-break">
    <div class="box-title">Official RWH Formula (PDF p. 3 Step 6) &amp; Verified Rainfall Source</div>
    <p style="font-size:9.3pt; text-align:center; margin:3pt 0;">
      <b>RWH Yield (L/year) = Roof Area (m²) × Annual Rainfall (mm/year) × Runoff Coefficient (0.80)</b>
    </p>
    <p class="small" style="margin:0; text-align:center;"><i>Coimbatore rainfall: PDF baseline <b>600–700 mm/yr</b> (midpoint <b>650 mm/yr</b>) &nbsp;|&nbsp; Official source: <b>IMD Climatological Normals 1991–2020 = 618.5 mm/yr</b> (<code>imd.gov.in</code>).</i></p>
  </div>

  <div class="fig avoid-break">
    <img src="{p2_m_rwh}" alt="Monthly RWH Potential" style="max-height:205pt; width:auto;" />
    <div class="fig-cap">Fig 4.8 — Monthly IMD 1991–2020 rainfall vs. harvested rainwater (kL) &amp; days of 40-flat supply (<code>500 m²</code> gross / <code>474 m²</code> net, <code>C = 0.80</code>). Oct–Dec NE monsoon contributes <b>53.2%</b> (328.9 mm) of annual rain.</div>
  </div>

  <h2 class="sub">4.3 Monthly IMD 1991–2020 Rainwater Potential (500 m² Assumed Roof, C = 0.80)</h2>
  <table style="font-size:7.2pt;">
    <thead><tr><th class="c">Month</th><th class="r">Rain (mm)</th><th class="r">Gross (kL)</th><th class="r">Net 474 m² (kL)</th><th class="r">Demand (kL)</th><th class="r">Coverage</th><th class="r">Supply Days</th><th class="r">Tanker Value</th></tr></thead>
    <tbody>
      {m_rows_html}
      <tr class="tot"><td class="c">Total</td><td class="r">618.5</td><td class="r">247.40</td><td class="r">234.54</td><td class="r">7,884.0</td><td class="r">3.14%</td><td class="r">11.45 d</td><td class="r">₹41,233</td></tr>
    </tbody>
  </table>

  <h2 class="sub">4.4 Pending Native Autodesk FormIt Checklist</h2>
  <div class="placeholder-slot" style="text-align:left; padding:6pt 10pt; font-size:7.8pt;">
    <b>Manual Steps Remaining (see <code>phase2/PHASE2_SETUP_GUIDE.md</code> &amp; <code>phase2/screenshots/README_SCREENSHOT_GUIDE.md</code>):</b><br/>
    ☐ Sign in to <code>formit.autodesk.com</code> (Education plan) &amp; pin Sattva Navaratna Residency (<code>11.017056, 76.988619</code>) with satellite underlay.<br/>
    ☐ Save native model as <code>phase2/models/AquaGuard_&lt;RollNo&gt;.axm</code> and confirm real roof area (replace <code>500 m²</code> in Excel <code>B27</code> if different).<br/>
    ☐ Capture native FormIt screenshots: 3D view + Levels, materials/tank/sump, 9 AM / 12 PM / 3 PM shadows, and optional FormIt Pro Solar Analysis.
  </div>
</div>

"""
    doc = doc[:i_s] + new_phase2_pages + doc[i_e:]

    # 5. Update KPI Table Row 5 (Rooftop rainwater per year -> LIVE 260,000 L/yr + IMD 247,400 L/yr!)
    old_rwh_kpi_row = """      <tr><td><b>Rooftop rainwater per year (L)</b><br/><span class="small">roof area × 650 mm × 0.8</span></td><td class="c">—</td><td class="c"><i>PENDING</i></td><td class="c"><i>PENDING</i></td><td class="small c">Enter real B27<br/>in Excel D4</td><td class="c">{badge('PENDING D2','rose')}</td></tr>"""
    # Note: already rendered via badge() inside doc
    old_rwh_kpi_rendered = '<tr><td><b>Rooftop rainwater per year (L)</b><br/><span class="small">roof area × 650 mm × 0.8</span></td><td class="c">—</td><td class="c"><i>PENDING</i></td><td class="c"><i>PENDING</i></td><td class="small c">Enter real B27<br/>in Excel D4</td><td class="c">' + badge('PENDING D2', 'rose') + '</td></tr>'
    new_rwh_kpi_rendered = (
        '<tr><td><b>Rooftop rainwater per year (L)</b><br/><span class="small">500 m² (assumed) × 650 mm × 0.80</span></td>'
        '<td class="c">—</td><td class="r"><b>260,000 L</b><br/><span class="small">(247,400 IMD)</span></td>'
        '<td class="r"><b>260,000 L</b></td>'
        '<td class="r"><b>12.04 d supply</b><br/><span class="small">(₹43,333/yr)</span></td>'
        f'<td class="c">{badge("ASSUMED DESIGN","amber")}</td></tr>'
    )
    assert old_rwh_kpi_rendered in doc, "Could not locate KPI RWH row!"
    doc = doc.replace(old_rwh_kpi_rendered, new_rwh_kpi_rendered)

    doc = doc.replace("<b>233 live formulas, zero errors</b>", "<b>321 live formulas, 6 native charts, zero errors</b>")
    doc = doc.replace("Measured roof area (FormIt)</td><td class=\"r\"><i>Blank</i></td><td class=\"c\">m²</td><td class=\"c\">" + badge('PENDING D2','rose') + "</td><td class=\"small\">Do not fabricate</td>",
                      "Gross roof area (Phase 2 v2)</td><td class=\"r\"><b>500.0</b></td><td class=\"c\">m²</td><td class=\"c\">" + badge('ASSUMED DESIGN','amber') + "</td><td class=\"small\">Representative G+4 (NOT FormIt survey); net = 474 m²</td>")

    # Replace Fig 6.3 chart image with our polished Phase 2 RWH sensitivity matrix!
    old_c3_uri = file_uri(PHASE4_DIR / "charts" / "chart3_rwh_illustrative.png")
    doc = doc.replace(old_c3_uri, p2_sens)
    doc = doc.replace("6.5 Illustrative Rooftop Rainwater Matrix — PENDING Real FormIt Roof Area",
                      "6.5 Rooftop Rainwater Sensitivity Matrix (Modeled 500 m² Gross / 474 m² Net)")
    doc = doc.replace("Fig 6.3 — <b>ILLUSTRATIVE ONLY</b>: Days of 40-flat supply (at 21,600 L/day) for example roof areas 200–600 m² and PDF rainfall 600–700 mm/yr.",
                      "Fig 6.3 — RWH yield &amp; supply days across 200–600 m² (highlighting modeled 500 m² gross / 474 m² net slab and IMD 618.5 mm normal).")

    # 6. Update Rubric Audit table & Total line honestly
    doc = doc.replace(
        f'<tr><td><b>Wokwi controller (D1)</b></td><td class="c">13</td><td class="c">CO5 / K3,K6</td><td class="c">{badge("PENDING FILES","rose")}</td><td class="small">Wiring, code &amp; log template ready. <i>Add link, screenshot &amp; real CSV.</i></td></tr>',
        f'<tr><td><b>Wokwi controller (D1)</b></td><td class="c">13</td><td class="c">CO5 / K3,K6</td><td class="c">{badge("PARTIAL","amber")}</td><td class="small">Real Wokwi link saved. <i>Add circuit screenshot &amp; real CSV log.</i></td></tr>',
    )
    doc = doc.replace(
        f'<tr><td><b>FormIt model (D2)</b></td><td class="c">11</td><td class="c">CO3 / K3</td><td class="c">{badge("PENDING FILES","rose")}</td><td class="small">RWH formula &amp; Excel link ready. <i>Add FormIt images &amp; real roof m².</i></td></tr>',
        f'<tr><td><b>FormIt model (D2)</b></td><td class="c">11</td><td class="c">CO3 / K3</td><td class="c">{badge("ALT COMPLETE","blue")}</td><td class="small">Open 3D v2, RWH (IMD) &amp; NOAA shadows done. <i>Native FormIt .axm/screenshots pending.</i></td></tr>',
    )
    doc = doc.replace(
        "D4 Excel (233 formulas), sensitivity, false alarms, BOM, ROI &amp; phased plan complete.",
        "D4 Excel (321 formulas, 6 charts), Phase 2 IMD integration, sensitivity, BOM &amp; ROI complete.",
    )
    doc = doc.replace("14-page PDF, demo script &amp; 6 viva Q&amp;As done.", "16-page integrated PDF, demo script &amp; 6 viva Q&amp;As done.")

    # 7. Add IMD reference + update AI-Use declaration & Prompt Log
    doc = doc.replace(
        "<li>Python Software Foundation, openpyxl 3.1.5, Matplotlib, Pillow &amp; Microsoft Excel — used for data auditing, formula verification, charting, and report compilation.</li>",
        "<li>India Meteorological Department (IMD). <i>Climatological Normals 1991–2020 — Coimbatore Airport / Observatory (Annual: 618.5 mm; monthly totals)</i>. <span class=\"mono\">https://www.imd.gov.in/</span></li>\n"
        "    <li>NOAA Global Monitoring Laboratory. <i>Solar Position Equations (declination, equation of time, solar altitude &amp; azimuth)</i>.</li>\n"
        "    <li>Python 3.12, openpyxl 3.1.5, Matplotlib, NumPy, Node.js, Microsoft Excel &amp; Edge Headless — used for 3D generation, verification, charting, and PDF rendering.</li>",
    )
    doc = doc.replace(
        "<b>Scope of Assistance:</b> Scripted retrieval and tag-filtering of real OpenStreetMap data",
        "<b>Updated Session:</b> December 21, 2026 (Phase 2 open 3D v2 + IMD RWH + NOAA solar + D4/D5 integration).<br/><b>Scope of Assistance:</b> Scripted retrieval and tag-filtering of real OpenStreetMap data",
    )
    doc = doc.replace(
        "Excel-COM verification of the D4 workbook (233 live formulas, 5 native charts)",
        "Excel-COM verification of the integrated D4 workbook (321 live formulas, 6 native charts)",
    )
    doc = doc.replace(
        "9.3 Complete Chronological Prompt Log (Phases 3 &amp; 4)",
        "9.3 Complete Chronological Prompt Log (Phases 2–5 Integration)",
    )
    doc = doc.replace(
        "Built this 14-page A4 PDF (<code>phase4/AquaGuard_P16_Final_Report.pdf</code>) + audited all 50 marks against project brief.</td></tr>",
        "Built original 14-page A4 PDF (<code>phase4/AquaGuard_P16_Final_Report.pdf</code>) + audited all 50 marks.</td></tr>\n"
        "      <tr><td class='c'>9</td><td>Phase 2 (D2)</td><td>Complete Phase 2 in <code>phase2/</code>: audit FormIt, build editable G+4 3D model, NOAA solar/shadow study (9/12/3), IMD-cited RWH, report &amp; manual FormIt guide.</td><td>Built <code>phase2/</code> (35 files): OBJ/MTL/glTF/STL, offline HTML5 viewer, IMD 618.5 mm/yr RWH, NOAA shadows &amp; verifier.</td></tr>\n"
        "      <tr><td class='c'>10</td><td>Phase 2 (v2)</td><td>Upgrade 3D model visual quality (fix overlaps, boost OHT/PV/green roof/RWH visibility, lighting/materials), back up first, keep dimensions/RWH unchanged.</td><td>Backed up 31 files; built v2 (46 groups, 10,816 tris, overlap-free slabs/glazing, close-ups); verified exact match.</td></tr>\n"
        "      <tr><td class='c'>11</td><td>Integration</td><td>Audit project, back up, integrate Phase 1 link + Phase 2 results into Excel D4 &amp; updated Phase 5 report, prepare <code>final_submission/</code> (no ZIP).</td><td>Excel D4 (321 formulas, 6 charts, 0 errors); 16-page integrated PDF; <code>final_submission/</code> + checklist.</td></tr>",
    )

    OUT_HTML.write_text(doc, encoding="utf-8")
    print(f"[SAVED] Integrated HTML: {OUT_HTML.relative_to(ROOT_DIR)} ({OUT_HTML.stat().st_size:,} bytes)")
    if "--html-only" not in sys.argv:
        orig.render_pdf(OUT_HTML, OUT_PDF)
        print(f"[SAVED] Integrated PDF:  {OUT_PDF.relative_to(ROOT_DIR)} ({OUT_PDF.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
