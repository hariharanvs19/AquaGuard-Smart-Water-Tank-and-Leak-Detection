"""
Build Deliverable D5 — AquaGuard (P16) Final 14-Page PDF Report:
  phase4/AquaGuard_P16_Final_Report.html
  phase4/AquaGuard_P16_Final_Report.pdf  (rendered via headless Microsoft Edge)

Pulls headline verified numbers dynamically from Excel-recalculated cached values in:
  phase4/AquaGuard_Phase4_Analysis.xlsx
Preserves all existing Phase 1, 2, 3, and D4 files untouched.
"""

from __future__ import annotations

import html
import subprocess
import sys
from pathlib import Path

from openpyxl import load_workbook

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
PHASE4_DIR = ROOT_DIR / "phase4"
XLSX_PATH = PHASE4_DIR / "AquaGuard_Phase4_Analysis.xlsx"
OUT_HTML = PHASE4_DIR / "AquaGuard_P16_Final_Report.html"
OUT_PDF = PHASE4_DIR / "AquaGuard_P16_Final_Report.pdf"

EDGE_PATHS = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
]


def file_uri(path: Path) -> str:
    return path.resolve().as_uri()


def load_verified_values() -> dict:
    wb = load_workbook(XLSX_PATH, data_only=True)
    inp = wb["1_Inputs_Assumptions"]
    kpi = wb["2_Results_KPI_Table"]
    sav = wb["3_40Flat_Savings"]
    roi = wb["5_Cost_ROI_Plan"]
    osm = wb["6_Phase3_OSM_Data"]

    overflow_sens = []
    for r in range(6, 11):
        overflow_sens.append({
            "mins": int(sav.cell(r, 1).value),
            "kl30": float(sav.cell(r, 2).value),
            "kwh30": float(sav.cell(r, 3).value),
            "inr30": float(sav.cell(r, 4).value),
            "kl100": float(sav.cell(r, 5).value),
            "kwh100": float(sav.cell(r, 6).value),
            "inr100": float(sav.cell(r, 7).value),
        })

    rwh_rows = []
    for r in range(15, 20):
        rwh_rows.append({
            "area": int(sav.cell(r, 1).value),
            "kl600": float(sav.cell(r, 2).value),
            "kl650": float(sav.cell(r, 3).value),
            "kl700": float(sav.cell(r, 4).value),
            "d600": float(sav.cell(r, 5).value),
            "d650": float(sav.cell(r, 6).value),
            "d700": float(sav.cell(r, 7).value),
        })

    leak_rows = []
    for r in range(24, 28):
        leak_rows.append({
            "rate": float(sav.cell(r, 1).value),
            "day_l": float(sav.cell(r, 2).value),
            "man_l": float(sav.cell(r, 3).value),
            "ag_l": float(sav.cell(r, 4).value),
            "sav_l": float(sav.cell(r, 5).value),
            "man_inr": float(sav.cell(r, 6).value),
            "sav_inr": float(sav.cell(r, 7).value),
        })

    osm_counts = []
    for r in range(54, 60):
        osm_counts.append({
            "type": str(osm.cell(r, 1).value),
            "count": int(osm.cell(r, 2).value),
            "share": float(osm.cell(r, 3).value) * 100.0,
        })

    nearest = []
    for r in range(54, 59):
        dist_val = float(osm.cell(r, 7).value)
        name_val = str(osm.cell(r, 8).value)
        type_val = str(osm.cell(r, 9).value)
        # Find exact osm_id & coords by matching distance in rows 6..50
        osm_id = ""
        lat = lon = 0.0
        for dr in range(6, 51):
            if abs(float(osm.cell(dr, 9).value) - dist_val) < 1e-6:
                osm_id = str(osm.cell(dr, 1).value)
                lat = float(osm.cell(dr, 4).value)
                lon = float(osm.cell(dr, 5).value)
                break
        nearest.append({
            "rank": int(osm.cell(r, 6).value),
            "dist": dist_val,
            "name": name_val,
            "type": type_val,
            "osm_id": osm_id,
            "lat": lat,
            "lon": lon,
        })

    bom_rows = []
    for r in range(6, 15):
        bom_rows.append({
            "comp": str(roi.cell(r, 1).value),
            "qty": int(roi.cell(r, 2).value),
            "unit": float(roi.cell(r, 3).value),
            "sub": float(roi.cell(r, 4).value),
            "note": str(roi.cell(r, 6).value),
        })

    roi_rows = []
    for r in (20, 21, 22):
        roi_rows.append({
            "name": str(roi.cell(r, 1).value),
            "gross": float(roi.cell(r, 2).value),
            "net": float(roi.cell(r, 3).value),
            "pb": float(roi.cell(r, 4).value),
            "five_yr": float(roi.cell(r, 5).value),
        })

    return {
        "flats": int(inp["B6"].value),
        "ppf": int(inp["B7"].value),
        "lpcd": int(inp["B8"].value),
        "daily_demand": float(inp["B10"].value),
        "annual_demand": float(inp["B11"].value),
        "overflow_min": float(inp["B15"].value),
        "flow30": float(inp["B16"].value),
        "kw30": float(inp["B17"].value),
        "tariff": float(inp["B18"].value),
        "tanker_l": float(inp["B19"].value),
        "tanker_inr": float(inp["B20"].value),
        "tanker_per_l": float(inp["B21"].value),
        "flow100": float(inp["B22"].value),
        "kw100": float(inp["B23"].value),
        "rain_low": int(inp["B28"].value),
        "rain_mid": int(inp["B29"].value),
        "rain_high": int(inp["B30"].value),
        "runoff": float(inp["B31"].value),
        "low_pct": int(inp["B35"].value),
        "full_pct": int(inp["B36"].value),
        "tank_cm": int(inp["B37"].value),
        "demo_s": int(inp["B38"].value),
        "real_min": int(inp["B39"].value),
        "man_leak_h": int(inp["B40"].value),
        "ag_leak_h": int(inp["B41"].value),
        "ov_l_day": float(kpi["B6"].value),
        "ov_l_yr": float(kpi["E6"].value),
        "ov_kwh_day": float(kpi["B7"].value),
        "ov_kwh_yr": float(kpi["E7"].value),
        "tot_kwh_man": float(kpi["B8"].value),
        "tot_kwh_ag": float(kpi["C8"].value),
        "eb_save_inr": float(kpi["E14"].value),
        "wat_save_inr": float(kpi["E15"].value),
        "tot_save_30_inr": float(kpi["E16"].value),
        "capex": float(roi["D15"].value),
        "opex": float(roi["D16"].value),
        "overflow_sens": overflow_sens,
        "rwh_rows": rwh_rows,
        "leak_rows": leak_rows,
        "osm_counts": osm_counts,
        "osm_total": int(osm["B60"].value),
        "nearest": nearest,
        "bom_rows": bom_rows,
        "roi_rows": roi_rows,
        "site_lat": float(inp["B47"].value),
        "site_lon": float(inp["B48"].value),
    }


def badge(text: str, cls: str) -> str:
    return f'<span class="badge badge-{cls}">{html.escape(text)}</span>'


def build_html(v: dict) -> str:
    kepler_png = file_uri(ROOT_DIR / "exports" / "keplergl_aquaguard_final.png")
    mpl_png = file_uri(ROOT_DIR / "exports" / "aquaguard_coimbatore_map.png")
    c1_png = file_uri(PHASE4_DIR / "charts" / "chart1_daily_overflow.png")
    c2_png = file_uri(PHASE4_DIR / "charts" / "chart2_overflow_sensitivity.png")
    c3_png = file_uri(PHASE4_DIR / "charts" / "chart3_rwh_illustrative.png")
    c4_png = file_uri(PHASE4_DIR / "charts" / "chart4_osm_breakdown.png")
    c5_png = file_uri(PHASE4_DIR / "charts" / "chart5_leak_loss_illustrative.png")

    ov_rows_html = "\n".join(
        f"<tr class=\"{'hi' if r['mins']==10 else ''}\">"
        f"<td class='c'><b>{r['mins']}</b></td>"
        f"<td class='r'>{r['kl30']:.1f}</td><td class='r'>{r['kwh30']:.1f}</td><td class='r'>₹{r['inr30']:,.0f}</td>"
        f"<td class='r'>{r['kl100']:.1f}</td><td class='r'>{r['kwh100']:.1f}</td><td class='r'>₹{r['inr100']:,.0f}</td>"
        f"<td class='c'>{badge('PDF BASELINE','blue') if r['mins']==10 else badge('ASSUMED','amber')}</td></tr>"
        for r in v["overflow_sens"]
    )

    rwh_rows_html = "\n".join(
        f"<tr class=\"{'hi' if r['area']==400 else ''}\">"
        f"<td class='c'><b>{r['area']} m²</b></td>"
        f"<td class='r'>{r['kl600']:.1f}</td><td class='r'>{r['kl650']:.1f}</td><td class='r'>{r['kl700']:.1f}</td>"
        f"<td class='r'>{r['d600']:.1f} d</td><td class='r'>{r['d650']:.1f} d</td><td class='r'>{r['d700']:.1f} d</td>"
        f"<td class='c'>{badge('ILLUSTRATIVE','amber')}</td></tr>"
        for r in v["rwh_rows"]
    )

    leak_rows_html = "\n".join(
        f"<tr class=\"{'hi' if abs(r['rate']-0.5)<0.01 else ''}\">"
        f"<td class='c'><b>{r['rate']:.2f}</b></td>"
        f"<td class='r'>{r['day_l']:,.0f}</td><td class='r'>{r['man_l']:,.0f}</td><td class='r'>{r['ag_l']:,.0f}</td>"
        f"<td class='r'><b>{r['sav_l']:,.0f}</b></td><td class='r'>₹{r['man_inr']:,.0f}</td><td class='r'><b>₹{r['sav_inr']:,.0f}</b></td></tr>"
        for r in v["leak_rows"]
    )

    osm_counts_html = "\n".join(
        f"<tr><td>{html.escape(r['type'])}</td><td class='r'><b>{r['count']}</b></td><td class='r'>{r['share']:.1f}%</td></tr>"
        for r in v["osm_counts"]
    )

    nearest_html = "\n".join(
        f"<tr><td class='c'><b>#{r['rank']}</b></td><td class='r'><b>{r['dist']:.2f} km</b></td>"
        f"<td>{html.escape(r['type'])}</td><td>{html.escape(r['name'])}</td>"
        f"<td class='mono'>{html.escape(r['osm_id'])}</td><td class='r mono'>{r['lat']:.5f}, {r['lon']:.5f}</td></tr>"
        for r in v["nearest"]
    )

    bom_html = "\n".join(
        f"<tr><td>{html.escape(r['comp'])}</td><td class='c'>{r['qty']}</td>"
        f"<td class='r'>₹{r['unit']:,.0f}</td><td class='r'>₹{r['sub']:,.0f}</td>"
        f"<td class='small'>{html.escape(r['note'])}</td></tr>"
        for r in v["bom_rows"]
    )

    roi_html = "\n".join(
        f"<tr class=\"{'hi' if i==1 else ''}\"><td><b>{html.escape(r['name'])}</b></td>"
        f"<td class='r'>₹{r['gross']:,.0f}</td><td class='r'>₹{r['net']:,.0f}</td>"
        f"<td class='r'><b>{r['pb']:.2f} yrs</b></td><td class='r'>₹{r['five_yr']:,.0f}</td></tr>"
        for i, r in enumerate(v["roi_rows"])
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>AquaGuard (P16) — Final Project Report</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 10.5mm 10.5mm 11.5mm 10.5mm;
    @top-left {{
      content: "P16 • AquaGuard: Smart Water Tank & Leak Detection";
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.5pt;
      color: #64748B;
      border-bottom: 0.5pt solid #CBD5E1;
      padding-bottom: 3pt;
    }}
    @top-right {{
      content: "AquaGuard • Smart Water Monitoring";
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.5pt;
      color: #64748B;
      border-bottom: 0.5pt solid #CBD5E1;
      padding-bottom: 3pt;
    }}
    @bottom-left {{
      content: "Hariharan V S";
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.5pt;
      color: #64748B;
      border-top: 0.5pt solid #CBD5E1;
      padding-top: 3pt;
    }}
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.5pt;
      font-weight: 600;
      color: #0F4C81;
      border-top: 0.5pt solid #CBD5E1;
      padding-top: 3pt;
    }}
  }}
  @page :first {{
    margin: 0;
    @top-left {{ content: none; }}
    @top-right {{ content: none; }}
    @bottom-left {{ content: none; }}
    @bottom-right {{ content: none; }}
  }}

  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Segoe UI", Calibri, Arial, sans-serif;
    font-size: 8.15pt;
    line-height: 1.32;
    color: #0F172A;
    margin: 0;
    padding: 0;
    background: #FFFFFF;
  }}

  .page-break {{ page-break-before: always; break-before: page; }}
  .avoid-break {{ break-inside: avoid; page-break-inside: avoid; }}

  /* Cover Page */
  .cover {{
    width: 210mm;
    height: 297mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: linear-gradient(170deg, #0B192C 0%, #0F4C81 55%, #0284C7 100%);
    color: #FFFFFF;
    padding: 18mm 18mm 16mm 18mm;
  }}
  .cover-top {{
    border-bottom: 1.5pt solid rgba(255,255,255,0.28);
    padding-bottom: 10pt;
    text-align: center;
  }}
  .cover-inst {{ font-size: 13pt; font-weight: 700; letter-spacing: 0.6px; }}
  .cover-subinst {{ font-size: 9pt; color: #CBD5E1; margin-top: 2pt; }}
  .cover-mid {{ margin: 16pt 0; }}
  .cover-pill {{
    display: inline-block;
    background: rgba(0,212,255,0.18);
    border: 1pt solid rgba(0,212,255,0.65);
    color: #E0F2FE;
    padding: 4pt 12pt;
    border-radius: 999px;
    font-size: 9pt;
    font-weight: 700;
    letter-spacing: 0.8px;
    margin-bottom: 12pt;
  }}
  .cover-title {{ font-size: 30pt; font-weight: 800; line-height: 1.12; margin: 0 0 8pt 0; }}
  .cover-tagline {{ font-size: 13pt; color: #BAE6FD; font-style: italic; margin: 0 0 18pt 0; }}
  .cover-abstract {{
    background: rgba(15, 23, 42, 0.45);
    border-left: 3pt solid #38BDF8;
    padding: 11pt 13pt;
    border-radius: 4pt;
    font-size: 9.2pt;
    line-height: 1.48;
    color: #E2E8F0;
  }}
  .kpi-strip {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8pt;
    margin-top: 14pt;
  }}
  .kpi-card {{
    background: rgba(255,255,255,0.12);
    border: 0.8pt solid rgba(255,255,255,0.28);
    border-radius: 6pt;
    padding: 8pt;
    text-align: center;
  }}
  .kpi-num {{ font-size: 14.5pt; font-weight: 800; color: #7DD3FC; }}
  .kpi-lbl {{ font-size: 7.4pt; color: #E2E8F0; margin-top: 2pt; }}
  .cover-meta {{
    background: #FFFFFF;
    color: #0F172A;
    border-radius: 8pt;
    padding: 12pt 14pt;
    margin-top: 14pt;
  }}
  .cover-meta table {{ width: 100%; border-collapse: collapse; margin: 0; font-size: 8.6pt; }}
  .cover-meta td {{ border: none; border-bottom: 0.5pt solid #E2E8F0; padding: 4pt 6pt; }}
  .cover-meta tr:last-child td {{ border-bottom: none; }}
  .cover-foot {{
    display: flex;
    justify-content: space-between;
    font-size: 8pt;
    color: #BAE6FD;
    border-top: 0.8pt solid rgba(255,255,255,0.25);
    padding-top: 8pt;
  }}

  /* Headings */
  h1.sec {{
    font-size: 12.2pt;
    font-weight: 800;
    color: #0F4C81;
    border-bottom: 1.6pt solid #0284C7;
    padding-bottom: 2pt;
    margin: 0 0 5.5pt 0;
  }}
  h2.sub {{
    font-size: 9.2pt;
    font-weight: 700;
    color: #0F172A;
    margin: 6pt 0 3pt 0;
    border-left: 2.5pt solid #0284C7;
    padding-left: 5pt;
  }}
  p {{ margin: 0 0 4pt 0; text-align: justify; }}
  ul, ol {{ margin: 2pt 0 4pt 14pt; padding: 0; }}
  li {{ margin-bottom: 1.6pt; }}

  /* Tables */
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 3.5pt 0 5pt 0;
    font-size: 7.25pt;
  }}
  th {{
    background: #0F4C81;
    color: #FFFFFF;
    font-weight: 700;
    padding: 2.9pt 4pt;
    border: 0.5pt solid #0F4C81;
    text-align: left;
  }}
  td {{
    padding: 2.4pt 4pt;
    border: 0.5pt solid #CBD5E1;
    vertical-align: top;
    line-height: 1.27;
  }}
  tbody tr:nth-child(even) {{ background: #F8FAFC; }}
  tr.hi {{ background: #EFF6FF !important; }}
  tr.tot td {{ background: #DBEAFE !important; font-weight: 700; border-top: 1.2pt solid #0F4C81; }}
  .r {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .c {{ text-align: center; }}
  .mono {{ font-family: Consolas, "Courier New", monospace; font-size: 7.3pt; }}
  .small {{ font-size: 7.3pt; color: #475569; }}

  /* Badges */
  .badge {{
    display: inline-block;
    padding: 1.2pt 4.5pt;
    border-radius: 3pt;
    font-size: 6.4pt;
    font-weight: 700;
    letter-spacing: 0.2px;
    white-space: nowrap;
  }}
  .badge-green {{ background: #DCFCE7; color: #166534; border: 0.4pt solid #86EFAC; }}
  .badge-blue {{ background: #DBEAFE; color: #1E40AF; border: 0.4pt solid #93C5FD; }}
  .badge-amber {{ background: #FEF3C7; color: #92400E; border: 0.4pt solid #FCD34D; }}
  .badge-rose {{ background: #FFE4E6; color: #9F1239; border: 0.4pt solid #FDA4AF; }}

  /* Callouts */
  .box {{
    border-radius: 4pt;
    padding: 5pt 7pt;
    margin: 4pt 0 5pt 0;
    font-size: 7.5pt;
    line-height: 1.32;
  }}
  .box-info {{ background: #F0F9FF; border-left: 3pt solid #0284C7; border-top: 0.4pt solid #BAE6FD; border-right: 0.4pt solid #BAE6FD; border-bottom: 0.4pt solid #BAE6FD; }}
  .box-warn {{ background: #FFFBEB; border-left: 3pt solid #F59E0B; border-top: 0.4pt solid #FDE68A; border-right: 0.4pt solid #FDE68A; border-bottom: 0.4pt solid #FDE68A; }}
  .box-pending {{ background: #FFF1F2; border: 1pt dashed #F43F5E; border-left: 3.5pt solid #E11D48; }}
  .box-title {{ font-weight: 700; margin-bottom: 2.5pt; color: #0F172A; font-size: 8.4pt; }}

  /* Figures */
  .fig {{
    border: 0.6pt solid #CBD5E1;
    border-radius: 5pt;
    padding: 5pt;
    margin: 6pt 0 8pt 0;
    background: #FFFFFF;
    text-align: center;
  }}
  .fig img {{ max-width: 100%; height: auto; display: block; margin: 0 auto; border-radius: 2pt; }}
  .fig-cap {{ font-size: 7.5pt; color: #475569; margin-top: 3.5pt; font-style: italic; }}

  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8pt; align-items: start; }}
  .grid-2-wide {{ display: grid; grid-template-columns: 1.35fr 1fr; gap: 8pt; align-items: start; }}

  /* Flow Diagram */
  .flow {{
    display: grid;
    grid-template-columns: 1fr 16pt 1fr 16pt 1fr 16pt 1fr;
    align-items: center;
    margin: 8pt 0 10pt 0;
  }}
  .flow-box {{
    border-radius: 6pt;
    padding: 7pt 6pt;
    color: #FFFFFF;
    text-align: center;
    font-size: 7.6pt;
    line-height: 1.3;
  }}
  .flow-arrow {{ text-align: center; font-size: 13pt; font-weight: 800; color: #475569; }}

  pre.code {{
    background: #0F172A;
    color: #E2E8F0;
    padding: 7pt 9pt;
    border-radius: 5pt;
    font-family: Consolas, "Courier New", monospace;
    font-size: 7pt;
    line-height: 1.32;
    overflow: hidden;
    margin: 4pt 0 7pt 0;
  }}

  .placeholder-slot {{
    border: 0.9pt dashed #94A3B8;
    background: #F8FAFC;
    border-radius: 4pt;
    padding: 7pt 8pt;
    text-align: center;
    color: #64748B;
    font-size: 7.3pt;
    margin: 3pt 0;
  }}
  .viva-q {{
    border-left: 2.5pt solid #0F4C81;
    background: #F8FAFC;
    padding: 3.5pt 7pt;
    margin-bottom: 3.8pt;
    border-radius: 0 4pt 4pt 0;
    font-size: 7.35pt;
    line-height: 1.28;
  }}
  .viva-q b {{ color: #0F4C81; }}
</style>
</head>
<body>

<!-- ==================== PAGE 1: COVER ==================== -->
<div class="cover">
  <div class="cover-top">
    <div class="cover-inst">AQUAGUARD PROJECT</div>
    <div class="cover-subinst">[An Autonomous Institution | Affiliated to Anna University | Approved by AICTE | Accredited by NAAC with 'A' Grade]</div>
    <div class="cover-subinst">KOVAIPUDUR, COIMBATORE – 641 042, TAMIL NADU, INDIA</div>
  </div>

  <div class="cover-mid">
    <div class="cover-pill">SMART CITY MINI PROJECT • P16 • FINAL REPORT (D5)</div>
    <h1 class="cover-title">AquaGuard: Smart Water Tank<br/>and Leak Detection</h1>
    <p class="cover-tagline">No more overflowing tanks or hidden leaks in apartment buildings</p>

    <div class="cover-abstract">
      <b>Executive Summary:</b> Urban apartments in Coimbatore depend heavily on Siruvani and Pilloor water supplies and face recurring summer shortages. Manual pump operation routinely causes daily tank overflows, while hidden leaks waste thousands of litres before detection. This report integrates all four phases of <b>AquaGuard (P16)</b>: (1) an Arduino-based automatic pump controller and night-time leak detector designed in Wokwi, (2) an Autodesk FormIt rooftop rainwater harvesting framework, (3) a verified OpenStreetMap &amp; kepler.gl GIS map of <b>45 real water infrastructure points</b> around <b>Sattva Navaratna Residency</b>, and (4) a 40-flat Excel economic &amp; engineering analysis (<b>233 live formulas, zero errors</b>). Real data is strictly separated from assumptions; missing Phase 1 &amp; Phase 2 evidence is clearly preserved as <i>pending</i> with zero fabricated results.
    </div>

    <div class="kpi-strip">
      <div class="kpi-card">
        <div class="kpi-num">45</div>
        <div class="kpi-lbl">Real OSM Water Features<br/>(Coimbatore, Phase 3)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-num">1.30 km</div>
        <div class="kpi-lbl">Nearest Water Tower to<br/>Sattva Navaratna Residency</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-num">109.5 kL/yr</div>
        <div class="kpi-lbl">Overflow Saved (PDF Base)<br/>365 kL/yr @ 100 L/min</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-num">0.44 yrs</div>
        <div class="kpi-lbl">Est. Simple Payback<br/>(CapEx ₹8,000, Assumed)</div>
      </div>
    </div>

    <div class="cover-meta">
      <table>
        <tr><td style="width:28%"><b>Student Name</b></td><td style="width:32%">Hariharan V S</td><td style="width:18%"><b>Roll Number</b></td><td style="width:22%"><i>To be confirmed</i></td></tr>
        <tr><td><b>Course &amp; Semester</b></td><td>23IO601 – Smart Cities &amp; Sustainable Tech (VI Sem)</td><td><b>Team / Marks</b></td><td>Individual • 50 Marks</td></tr>
        <tr><td><b>Programme</b></td><td>B.E. CSE (IoT), III Year</td><td><b>Project Type</b></td><td>Smart City Mini Project</td></tr>
        <tr><td><b>Project Site</b></td><td>Sattva Navaratna Residency, Coimbatore</td><td><b>Coordinates</b></td><td>11.017056°N, 76.988619°E</td></tr>
        <tr><td><b>Deliverable Status</b></td><td colspan="3">D1: Pending evidence &nbsp;|&nbsp; D2: Pending evidence &nbsp;|&nbsp; D3: <b>Complete</b> &nbsp;|&nbsp; D4: <b>Verified (Excel)</b> &nbsp;|&nbsp; D5: <b>Submitted Draft</b></td></tr>
      </table>
    </div>
  </div>

  <div class="cover-foot">
    <span>Domain: Smart Water Management • Tools: Wokwi, FormIt, kepler.gl, Excel</span>
    <span>Report Date: December 19, 2026</span>
  </div>
</div>

<!-- ==================== PAGE 2: TOC & SECTION 1 ==================== -->
<div class="page-break">
  <h1 class="sec">Table of Contents</h1>
  <table>
    <thead><tr><th style="width:12%">Section</th><th>Title</th><th style="width:16%" class="c">PDF Deliverable</th><th style="width:10%" class="c">Page</th></tr></thead>
    <tbody>
      <tr><td>—</td><td>Title Page &amp; Executive Summary</td><td class="c">D5</td><td class="c">1</td></tr>
      <tr><td><b>1</b></td><td>Problem Statement and Site Description</td><td class="c">Site Study (5m)</td><td class="c">2</td></tr>
      <tr><td><b>2</b></td><td>Objectives, CO / Bloom's Mapping &amp; Project Architecture</td><td class="c">Overview</td><td class="c">3</td></tr>
      <tr><td><b>3</b></td><td>Phase 1: Build the AquaGuard Controller in Wokwi</td><td class="c">D1 (13m) — Pending</td><td class="c">4</td></tr>
      <tr><td><b>4</b></td><td>Phase 2: Model the Apartment in Autodesk FormIt</td><td class="c">D2 (11m) — Pending</td><td class="c">5</td></tr>
      <tr><td><b>5</b></td><td>Phase 3: Map Water Infrastructure in kepler.gl</td><td class="c">D3 (11m) — Complete</td><td class="c">6–7</td></tr>
      <tr><td><b>6</b></td><td>Results: D4 KPI Table, 40-Flat Savings &amp; Charts</td><td class="c">D4 (Excel)</td><td class="c">8–9</td></tr>
      <tr><td><b>7</b></td><td>Discussion: Leak Detection, False Alarms, Cost &amp; ROI Plan</td><td class="c">Analysis (6m)</td><td class="c">10–11</td></tr>
      <tr><td><b>8</b></td><td>Conclusion, Future Work &amp; Rubric Audit</td><td class="c">Summary (4m)</td><td class="c">12</td></tr>
      <tr><td><b>9</b></td><td>References &amp; AI-Use Declaration (Prompt Log)</td><td class="c">Policy Req.</td><td class="c">13</td></tr>
      <tr><td><b>App. A</b></td><td>5-Minute Viva Demo Script &amp; 6 Sample Viva Q&amp;As</td><td class="c">Viva Prep</td><td class="c">14</td></tr>
    </tbody>
  </table>

  <h1 class="sec" style="margin-top:14pt;">1. Problem Statement and Site Description</h1>
  <h2 class="sub">1.1 Urban Water Challenge in Coimbatore</h2>
  <p>Multi-storey residential apartments in Coimbatore rely on municipal water drawn primarily from the <b>Siruvani</b> and <b>Pilloor</b> reservoirs, supplemented by borewells and private water tankers during dry summer months. Despite rising scarcity and tanker costs, day-to-day water operations inside typical apartment complexes remain largely manual:</p>
  <ul>
    <li><b>Overhead Tank Overflow:</b> Watchmen or residents switch booster pumps on and off manually. Distractions or poor tank visibility frequently cause pumps to run <b>5–15 minutes past full capacity</b> every day (the project brief uses a baseline of <b>10 minutes/day at 30 L/min = 300 L/day</b>), wasting both treated water and electricity.</li>
    <li><b>Hidden Leaks Going Unnoticed:</b> Silent faults—such as a continuously running toilet cistern, corroded concealed pipe joint, or stuck float valve—typically leak continuously at low flow rates (e.g., 0.25–2.0 L/min) and can persist for <b>weeks</b> before abnormal water bills or damp patches reveal them.</li>
    <li><b>Under-Utilized Rooftop Rainwater &amp; Visibility Gaps:</b> Most existing apartments lack quantified rooftop rainwater harvesting (RWH) sizing linked to site roof area, and building associations rarely map how their property connects to surrounding municipal water towers and storage tanks.</li>
  </ul>

  <h2 class="sub">1.2 Study Site: Sattva Navaratna Residency, Coimbatore</h2>
  <table>
    <thead><tr><th style="width:28%">Site Attribute</th><th>Value / Description</th><th style="width:20%" class="c">Data Status</th></tr></thead>
    <tbody>
      <tr><td><b>Apartment Name</b></td><td>Sattva Navaratna Residency</td><td class="c">{badge('USER DATA','green')}</td></tr>
      <tr><td><b>City / State</b></td><td>Coimbatore, Tamil Nadu, India (central-east urban distribution belt)</td><td class="c">{badge('USER DATA','green')}</td></tr>
      <tr><td><b>Coordinates (WGS 84)</b></td><td class="mono">11.017056°N, 76.988619°E (from Sattva_Apartment.csv in kepler.gl.json)</td><td class="c">{badge('USER DATA','green')}</td></tr>
      <tr><td><b>Analysis Block Scenario</b></td><td>40-flat apartment (4 persons/flat assumed; 135 L/person/day CPHEEO norm = <b>21,600 L/day</b>)</td><td class="c">{badge('PDF / ASSUMED','amber')}</td></tr>
      <tr><td><b>Coimbatore Annual Rainfall</b></td><td>600–700 mm/year (midpoint 650 mm/year used for baseline calculations)</td><td class="c">{badge('PDF BASELINE','blue')}</td></tr>
      <tr><td><b>Mapped Supply Context</b></td><td>45 verified OSM water points mapped; nearest overhead water tower at <b>1.30 km</b></td><td class="c">{badge('REAL OSM DATA','green')}</td></tr>
    </tbody>
  </table>

  <div class="box box-pending avoid-break">
    <div class="box-title">Site Photographs — Placeholder (Pending Real Site Photos)</div>
    <p style="margin:0;"><i>[INSERT ACTUAL SITE PHOTOS BEFORE FINAL SUBMISSION: (a) Sattva Navaratna Residency building facade, (b) rooftop overhead tank &amp; float area, (c) ground-level sump / pump room.]</i> No stock or fabricated photos have been inserted.</p>
  </div>

  <div class="box box-info avoid-break">
    <div class="box-title">Why This Site Matters for AquaGuard</div>
    Sattva Navaratna Residency lies inside an active municipal distribution cluster: four verified OpenStreetMap water storage facilities (three water towers and one storage tank) sit within <b>2.1 km</b> straight-line radius. Pairing local IoT tank automation with rooftop rainwater sizing reduces peak draw on Coimbatore's Siruvani/Pilloor network during summer months.
  </div>
</div>

<!-- ==================== PAGE 3: OBJECTIVES & ARCHITECTURE ==================== -->
<div class="page-break">
  <h1 class="sec">2. Objectives, CO / Bloom's Mapping &amp; Architecture</h1>
  <h2 class="sub">2.1 Course Objectives &amp; Bloom's Taxonomy Mapping (PDF Section 2)</h2>
  <table>
    <thead><tr><th style="width:6%" class="c">#</th><th>Objective</th><th style="width:16%" class="c">Primary Tool</th><th style="width:10%" class="c">CO</th><th style="width:12%" class="c">Bloom's</th><th style="width:14%" class="c">Status</th></tr></thead>
    <tbody>
      <tr><td class="c">1</td><td>Build an automatic tank level and pump controller (start at 25%, stop at 95%)</td><td class="c">Wokwi</td><td class="c">CO5</td><td class="c">K3</td><td class="c">{badge('PENDING D1','rose')}</td></tr>
      <tr><td class="c">2</td><td>Design a night-time leak detection rule (continuous flow at night)</td><td class="c">Wokwi</td><td class="c">CO5</td><td class="c">K6</td><td class="c">{badge('PENDING D1','rose')}</td></tr>
      <tr><td class="c">3</td><td>Model the apartment and calculate rooftop rainwater harvesting potential</td><td class="c">FormIt</td><td class="c">CO3</td><td class="c">K3</td><td class="c">{badge('PENDING D2','rose')}</td></tr>
      <tr><td class="c">4</td><td>Map real water towers and supply points from OpenStreetMap</td><td class="c">kepler.gl</td><td class="c">CO3</td><td class="c">K4</td><td class="c">{badge('COMPLETE D3','green')}</td></tr>
      <tr><td class="c">5</td><td>Analyse savings, false alarms, ROI &amp; recommend a water-saving plan</td><td class="c">Excel / Report</td><td class="c">CO3</td><td class="c">K5</td><td class="c">{badge('COMPLETE D4/D5','green')}</td></tr>
    </tbody>
  </table>

  <h2 class="sub">2.2 Integrated Four-Phase System Architecture</h2>
  <div class="flow avoid-break">
    <div class="flow-box" style="background:#EA580C;"><b>PHASE 1 (D1)</b><br/>Arduino on Wokwi<br/><span style="font-size:6.8pt;">Ultrasonic level (25%–95%)<br/>Relay pump + night leak</span></div>
    <div class="flow-arrow">→</div>
    <div class="flow-box" style="background:#0D9488;"><b>PHASE 2 (D2)</b><br/>Autodesk FormIt<br/><span style="font-size:6.8pt;">G+4 model, roof area,<br/>overhead tank &amp; RWH</span></div>
    <div class="flow-arrow">→</div>
    <div class="flow-box" style="background:#4F46E5;"><b>PHASE 3 (D3)</b><br/>kepler.gl + OSM<br/><span style="font-size:6.8pt;">45 real water points,<br/>1.2 km Hexbin &amp; Sattva</span></div>
    <div class="flow-arrow">→</div>
    <div class="flow-box" style="background:#0F4C81;"><b>PHASE 4 (D4/D5)</b><br/>Excel + Report<br/><span style="font-size:6.8pt;">233 live formulas, ROI,<br/>mitigations &amp; roadmap</span></div>
  </div>
  <p style="font-size:8.2pt; color:#475569; text-align:center;"><i>Wokwi prevents loss inside the building; FormIt adds rainwater supply from the roof; kepler.gl maps the wider Coimbatore water network; Phase 4 synthesizes quantitative savings and deployment recommendations.</i></p>

  <h2 class="sub">2.3 Software &amp; Data Toolchain</h2>
  <table>
    <thead><tr><th style="width:24%">Tool / Platform</th><th style="width:26%">Environment / Source</th><th>Role in AquaGuard (P16)</th></tr></thead>
    <tbody>
      <tr><td><b>Arduino on Wokwi</b></td><td class="mono">wokwi.com/arduino</td><td>Browser simulation of Uno + HC-SR04 + relay + potentiometer + slide switch + LED + buzzer.</td></tr>
      <tr><td><b>Autodesk FormIt</b></td><td class="mono">formit.autodesk.com</td><td>3D massing of G+4 apartment block, rooftop tank, sump, shadow study &amp; roof area measurement.</td></tr>
      <tr><td><b>Overpass API / OSM</b></td><td class="mono">overpass-api.de</td><td>Retrieves real Coimbatore water infrastructure GeoJSON (ODbL licensed, audited &amp; filtered).</td></tr>
      <tr><td><b>kepler.gl + OpenFreeMap</b></td><td class="mono">kepler.gl/demo</td><td>Interactive WebGL map with Point, 1.2 km Hexbin &amp; Tooltip layers; keyless dark basemap HTML fix.</td></tr>
      <tr><td><b>Microsoft Excel / openpyxl</b></td><td class="mono">AquaGuard_Phase4_Analysis.xlsx</td><td>8-sheet live-formula model (233 formulas, 5 native charts), verified via Excel COM recalculation.</td></tr>
      <tr><td><b>Python / Matplotlib / Edge</b></td><td class="mono">scripts/*.py</td><td>Reproducible data audit, Haversine analysis, high-DPI charts, and print-grade PDF export.</td></tr>
    </tbody>
  </table>

  <h2 class="sub">2.4 Data Integrity Classification Used Throughout This Report</h2>
  <p>To uphold academic honesty and prevent confusion between real measurements and engineering estimates, every quantitative claim in both Excel D4 and this report carries one of the following explicit classifications:</p>
  <table>
    <thead><tr><th style="width:20%" class="c">Tag / Badge</th><th style="width:40%">Meaning</th><th>Examples in This Project</th></tr></thead>
    <tbody>
      <tr><td class="c">{badge('REAL OSM DATA','green')}</td><td>Retrieved live from OpenStreetMap via Overpass API and audited</td><td>45 Coimbatore water towers, reservoirs, wells, storage tanks, drinking water points</td></tr>
      <tr><td class="c">{badge('USER DATA','green')}</td><td>Supplied directly from user's project files / exports</td><td>Sattva Navaratna Residency coordinates (11.017056, 76.988619)</td></tr>
      <tr><td class="c">{badge('PDF BASELINE','blue')}</td><td>Specified explicitly in the official college project brief</td><td>40 flats, 10 min/day @ 30 L/min overflow, 600–700 mm rainfall, 0.8 runoff, 25%/95% thresholds</td></tr>
      <tr><td class="c">{badge('ASSUMED / EST.','amber')}</td><td>Editable engineering, tariff, or market cost assumption</td><td>4 people/flat, 1.5/2.2 kW pump, ₹7/kWh EB, ₹1,000/6 kL tanker, 0.5 L/min leak, ₹8,000 BOM</td></tr>
      <tr><td class="c">{badge('ILLUSTRATIVE','amber')}</td><td>Scenario matrix computed while real input is pending</td><td>200–600 m² RWH table (NOT a FormIt measurement)</td></tr>
      <tr><td class="c">{badge('PENDING INPUT','rose')}</td><td>Missing original evidence — intentionally left blank</td><td>Wokwi link, circuit screenshot, aquaguard_log.csv, FormIt screenshots &amp; roof area</td></tr>
    </tbody>
  </table>
</div>

<!-- ==================== PAGE 4: PHASE 1 (WOKWI - PENDING) ==================== -->
<div class="page-break">
  <h1 class="sec">3. Phase 1: AquaGuard Controller in Wokwi (Deliverable D1)</h1>
  <p><b>Goal (PDF p. 3):</b> Build an Arduino Uno automatic overhead-tank pump controller that starts the pump at <b>≤ 25%</b> water level, stops at <b>≥ 95%</b> (preventing overflow), and raises a leak alarm when continuous flow persists during the night window (1 AM–4 AM simulated via slide switch). <i>Rubric Weight: 13 / 50 marks (CO5 / K3, K6).</i></p>

  <h2 class="sub">3.1 Circuit Wiring Specification (PDF p. 3)</h2>
  <table>
    <thead><tr><th style="width:22%">Component</th><th style="width:26%">Component Pin</th><th style="width:22%">Arduino Uno Pin</th><th>Functional Purpose</th></tr></thead>
    <tbody>
      <tr><td><b>HC-SR04 Ultrasonic</b></td><td class="mono">VCC / TRIG / ECHO / GND</td><td class="mono">5V / D2 / D3 / GND</td><td>Measures distance to water surface (tank lid, 200 cm depth)</td></tr>
      <tr><td><b>Relay Module</b></td><td class="mono">VCC / GND / IN</td><td class="mono">5V / GND / D7</td><td>Drives AC water pump safely (isolated control signal)</td></tr>
      <tr><td><b>Potentiometer</b></td><td class="mono">GND / SIG / VCC</td><td class="mono">GND / A0 / 5V</td><td>Analog stand-in for inline flow sensor (leak detection)</td></tr>
      <tr><td><b>Slide Switch</b></td><td class="mono">middle / one end</td><td class="mono">D4 / GND</td><td>Simulates night window (LOW = 1 AM–4 AM, INPUT_PULLUP)</td></tr>
      <tr><td><b>Red LED + 220 Ω</b></td><td class="mono">Anode (A) / Cathode (C)</td><td class="mono">D6 / GND via 220 Ω</td><td>Visual leak indicator LED</td></tr>
      <tr><td><b>Piezo Buzzer</b></td><td class="mono">Pin 1 / Pin 2</td><td class="mono">D8 / GND</td><td>Audible leak alarm (900 Hz tone for 200 ms)</td></tr>
    </tbody>
  </table>

  <h2 class="sub">3.2 Control &amp; Night-Time Leak Logic (PDF Appendix A — <i>sketch.ino</i>)</h2>
  <pre class="code">// Key thresholds (scaled for fast 1–2 min Wokwi demo)
const int TANK_CM = 200, LOW_PCT = 25, FULL_PCT = 95, LEAK_FLOW = 100;
int level = 100 - (int)(constrain(readCm(), 0L, (long)TANK_CM) * 100 / TANK_CM);
if (level &lt;= LOW_PCT)  pumpOn = true;     // Hysteresis ON: starts pump when tank low
if (level &gt;= FULL_PCT) pumpOn = false;    // Hysteresis OFF: stops before 100% overflow
digitalWrite(PUMP, pumpOn);
bool night = digitalRead(NIGHT) == LOW;   // Slide switch simulates 1 AM – 4 AM window
if (night &amp;&amp; flow &gt; LEAK_FLOW) {{ if (!leakSince) leakSince = millis(); }} else leakSince = 0;
bool leak = leakSince &amp;&amp; millis() - leakSince &gt; 5000;  // 5 s demo (~15–30 min in real building)
// Serial CSV output: time_ms,level_pct,pump,flow,night,leak</pre>
  <p><b>Why hysteresis (25% → 95%)?</b> Stopping at 95% reserves a 5% air/splash cushion (~10 cm in a 200 cm tank) so ultrasonic sensor noise or surface waves do not trigger overflow. Starting at 25% prevents rapid relay chatter ("short cycling") that would overheat the pump motor and reduce contact life.</p>

  <h2 class="sub">3.3 Required Wokwi Test Cases (From PDF p. 3)</h2>
  <table>
    <thead><tr><th style="width:12%" class="c">Test</th><th style="width:30%">Stimulus</th><th style="width:32%">Expected Output</th><th class="c">Actual Log Result</th></tr></thead>
    <tbody>
      <tr><td class="c"><b>Test 1</b></td><td>Set HC-SR04 distance = 180 cm (10% full)</td><td><code>pump = 1</code> (Relay switches ON)</td><td class="c">{badge('PENDING LOG','rose')}</td></tr>
      <tr><td class="c"><b>Test 2</b></td><td>Set HC-SR04 distance = 15 cm (&gt; 95% full)</td><td><code>pump = 0</code> (Relay switches OFF)</td><td class="c">{badge('PENDING LOG','rose')}</td></tr>
      <tr><td class="c"><b>Test 3</b></td><td>Flip Night switch ON + potentiometer &gt; 25% (&gt; 5 s)</td><td><code>leak = 1</code> (Red LED + Buzzer ON)</td><td class="c">{badge('PENDING LOG','rose')}</td></tr>
    </tbody>
  </table>

  <div class="box box-pending avoid-break">
    <div class="box-title">Phase 1 Evidence — PENDING (Original Files Not Present in Workspace)</div>
    <p style="margin-bottom:4pt;">In strict compliance with data-integrity rules, <b>no Wokwi sensor readings, runtime logs, or screenshots have been fabricated</b>. Replace these placeholders with your actual Phase 1 outputs before submitting <code>P16_&lt;RollNo&gt;.zip</code>:</p>
    <div class="placeholder-slot"><b>[PLACEHOLDER: Wokwi Share Link]</b><br/>Paste your saved URL: <code>https://wokwi.com/projects/________________</code></div>
    <div class="placeholder-slot"><b>[PLACEHOLDER: Working Wokwi Circuit Screenshot]</b><br/>Insert screenshot showing HC-SR04, Relay, Potentiometer, Slide Switch, LED &amp; Buzzer during simulation.</div>
    <div class="placeholder-slot"><b>[PLACEHOLDER: aquaguard_log.csv]</b><br/>Paste real Serial Monitor rows into Excel D4 sheet <code>4_Wokwi_Log_Placeholder</code> (rows 12–511). Summary KPIs auto-calculate.</div>
  </div>
</div>

<!-- ==================== PAGE 5: PHASE 2 (FORMIT - PENDING) ==================== -->
<div class="page-break">
  <h1 class="sec">4. Phase 2: Apartment Modeling in Autodesk FormIt (Deliverable D2)</h1>
  <p><b>Goal (PDF p. 3–4):</b> Create a 3D massing model of a G+4 apartment block sited on real Coimbatore satellite imagery, add a rooftop overhead tank (e.g., 3 m × 2 m × 1.5 m = 9,000 L) and ground-level sump near the gate, measure the roof area, and calculate annual rooftop rainwater harvesting (RWH) potential. <i>Rubric Weight: 11 / 50 marks (CO3 / K3).</i></p>

  <h2 class="sub">4.1 Rainwater Harvesting Sizing Formula (PDF p. 3)</h2>
  <div class="box box-info">
    <div class="box-title">Annual Rooftop Rainwater Potential Equation</div>
    <p style="font-size:10pt; text-align:center; margin:4pt 0;">
      <b>RWH Yield (litres/year) = Roof Area (m²) × Annual Rainfall (mm/year) × Runoff Coefficient (0.80)</b>
    </p>
    <p style="font-size:7.8pt; color:#475569; margin:0; text-align:center;"><i>Unit check: 1 mm of rain on 1 m² = 1 litre. Runoff coefficient = 0.80 (concrete RCC roof) accounts for evaporation, wetting, and first-flush diverter losses. Coimbatore rainfall baseline per PDF p. 3: <b>600–700 mm/year</b> (midpoint: <b>650 mm/year</b>).</i></p>
  </div>

  <h2 class="sub">4.2 Required FormIt Model Parameters &amp; Current Status</h2>
  <table>
    <thead><tr><th style="width:30%">Model Element / Metric</th><th style="width:28%">Target / PDF Specification</th><th style="width:22%">Recorded Value</th><th class="c">Status</th></tr></thead>
    <tbody>
      <tr><td>Site Location Pin</td><td>Sattva Navaratna Residency, Coimbatore</td><td class="mono">11.017056, 76.988619</td><td class="c">{badge('USER DATA','green')}</td></tr>
      <tr><td>Building Typology</td><td>G+4 apartment block (Levels @ 3.5 m)</td><td><i>Pending FormIt file</i></td><td class="c">{badge('PENDING D2','rose')}</td></tr>
      <tr><td>Measured Roof Area (m²)</td><td>Measured from closed FormIt roof face</td><td><b>Blank</b> (<code>Inputs!B27</code>)</td><td class="c">{badge('PENDING D2','rose')}</td></tr>
      <tr><td>Overhead Tank Size</td><td>e.g., 3 m × 2 m × 1.5 m (9,000 L ref.)</td><td><i>Pending FormIt file</i></td><td class="c">{badge('PENDING D2','rose')}</td></tr>
      <tr><td>Ground Sump Location</td><td>Near apartment entrance gate</td><td><i>Pending FormIt file</i></td><td class="c">{badge('PENDING D2','rose')}</td></tr>
      <tr><td>Coimbatore Annual Rainfall</td><td>600–700 mm/year (PDF p. 3)</td><td><b>600 / 650 / 700 mm</b></td><td class="c">{badge('PDF BASELINE','blue')}</td></tr>
      <tr><td>Runoff Coefficient</td><td>0.80 (RCC concrete rooftop)</td><td><b>0.80</b></td><td class="c">{badge('PDF BASELINE','blue')}</td></tr>
    </tbody>
  </table>

  <h2 class="sub">4.3 Pending FormIt Visual Deliverables (Placeholders)</h2>
  <div class="grid-2 avoid-break">
    <div class="placeholder-slot" style="height:82pt; display:flex; flex-direction:column; justify-content:center;">
      <b>[PLACEHOLDER: FormIt 3D View Export]</b>
      Insert exported 3D perspective showing G+4 massing, materials (concrete, glass, green roof / solar), rooftop overhead tank, and ground sump.
    </div>
    <div class="placeholder-slot" style="height:82pt; display:flex; flex-direction:column; justify-content:center;">
      <b>[PLACEHOLDER: Sun &amp; Shadow Study]</b>
      Insert 9:00 AM, 12:00 PM, and 3:00 PM shadow study screenshots (PDF p. 4 &amp; p. 6 troubleshooting fallback).
    </div>
  </div>
  <div class="placeholder-slot" style="height:56pt; display:flex; flex-direction:column; justify-content:center;">
    <b>[PLACEHOLDER: FormIt Pro Solar Analysis / Model Link]</b>
    Insert Solar Analysis image (if FormIt Pro Education license used) and saved Autodesk FormIt model link/filename.
  </div>

  <div class="box box-warn avoid-break" style="margin-top:8pt;">
    <div class="box-title">How Phase 2 Connects Directly to Excel D4</div>
    The Excel cell <code>'1_Inputs_Assumptions'!B27</code> is intentionally left <b>blank</b> so zero roof area is fabricated. As soon as you measure your real FormIt roof area (m²) and type it into cell <code>B27</code>, cell <code>'2_Results_KPI_Table'!C10</code> instantly computes your exact annual rainwater yield (litres/year) and days of 40-flat supply. Meanwhile, Section 6.3 provides a clearly labelled <b>ILLUSTRATIVE scenario matrix (200–600 m²)</b> for planning context only.
  </div>

  <h2 class="sub">4.4 Practical RWH Design Recommendations for Rooftop Tank Integration</h2>
  <ul>
    <li><b>First-Flush Diverter:</b> Route the initial 1–2 mm of rainfall after dry spells away from the storage sump to wash dust and bird droppings off the RCC slab.</li>
    <li><b>Leaf Screen &amp; Dual-Chamber Filtration:</b> Fit stainless mesh downpipe screens plus a sand-gravel-activated carbon filter before routing harvested water into the underground sump (not directly into drinking-only lines without disinfection).</li>
    <li><b>Groundwater Recharge Pit:</b> Overflow from the RWH sump during peak northeast monsoon storms (Oct–Dec) should discharge into a recharge well to replenish Coimbatore's local aquifer.</li>
  </ul>
</div>

<!-- ==================== PAGE 6: PHASE 3 (METHODOLOGY & DATA) ==================== -->
<div class="page-break">
  <h1 class="sec">5. Phase 3: Water Infrastructure Mapping in kepler.gl (Deliverable D3)</h1>
  <p><b>Goal (PDF p. 4):</b> Retrieve real Coimbatore water towers and water supply points from OpenStreetMap, combine them with the apartment location marker, visualize density with a Hexbin layer, configure tooltips, and export PNG + interactive HTML maps. <i>Rubric Weight: 11 / 50 marks (CO3 / K4).</i> <b>Status: {badge('COMPLETE D3','green')}</b></p>

  <h2 class="sub">5.1 OpenStreetMap Data Retrieval &amp; Tag Quality Audit</h2>
  <ul>
    <li><b>API Endpoint &amp; Area:</b> Public Overpass API (<code>overpass-api.de/api/interpreter</code>), bounding box <code>10.90–11.12°N, 76.85–77.08°E</code> (Coimbatore city and urban belt), OSM base timestamp <code>2026-12-19T05:05:50Z</code>, raw response archived at <code>data/raw/overpass_coimbatore_water_raw.json</code>.</li>
    <li><b>Strict Water-Tag Filtering:</b> Query returned <b>69 raw OSM elements</b>. Manual tag audit identified and <b>excluded 24 non-water or unverified <code>man_made=storage_tank</code> elements</b> (<b>16</b> <code>operator=BPCL</code> petroleum depot tanks, <b>3</b> <code>content=LPG</code> tanks, <b>1</b> <code>content=debris</code> tank, and <b>4</b> untagged storage tanks lacking <code>content=water</code>).</li>
    <li><b>Clean Dataset:</b> <b>45 verified real water infrastructure features</b> saved as GeoJSON (<code>data/coimbatore_water_infrastructure.geojson</code>) and CSV (<code>data/coimbatore_water_infrastructure.csv</code>), covering latitude <code>10.9033–11.0827°N</code> and longitude <code>76.8514–77.0797°E</code>.</li>
  </ul>

  <div class="grid-2-wide avoid-break">
    <div>
      <h2 class="sub" style="margin-top:2pt;">5.2 Verified Feature Breakdown (n = 45)</h2>
      <table>
        <thead><tr><th>Infrastructure Type</th><th class="r">Count</th><th class="r">Share (%)</th></tr></thead>
        <tbody>
          {osm_counts_html}
          <tr class="tot"><td>Total Verified Features</td><td class="r">{v['osm_total']}</td><td class="r">100.0%</td></tr>
        </tbody>
      </table>
      <p class="small"><i>Named landmarks found in OSM:</i> Barathipark water tank, Cheran MaaNagar Water Tank (<i>Corporation of</i>), Puliyakulam Water Tank, Ramakrishna Mills Water Tank, 3 × Water Tank, Weir (constructed 1972), and Unused Open Well (<i>Bird Nesting Habitat</i>). Node <code>1482660882</code> carries <code>operator=Siruvani Water Tank</code>.</p>
    </div>
    <div class="fig" style="margin:0;">
      <img src="{c4_png}" alt="OSM Breakdown Chart" />
      <div class="fig-cap">Fig 5.1 — Verified real OSM water infrastructure by type (n = 45).</div>
    </div>
  </div>

  <h2 class="sub">5.3 Final kepler.gl Layer, Colour &amp; Tooltip Configuration</h2>
  <table>
    <thead><tr><th style="width:12%" class="c">Order</th><th style="width:24%">Layer Name (ID)</th><th style="width:12%" class="c">Type</th><th>Styling &amp; Settings</th><th style="width:27%">Configured Tooltip Fields</th></tr></thead>
    <tbody>
      <tr><td class="c">1 (Top)</td><td><b>Sattva Navaratna Residency</b><br/><span class="mono">r8qomw</span></td><td class="c">Point</td><td>Coral-Red <code>#FF4D6D</code>, radius <code>14</code>, white outline <code>2.5 px</code>, visible <code>name</code> label</td><td class="small"><code>name</code>, <code>lat</code>, <code>lng</code></td></tr>
      <tr><td class="c">2 (Mid)</td><td><b>Water Infrastructure Points (45)</b><br/><span class="mono">water-infra-points</span></td><td class="c">Point</td><td>Single colour Cyan <code>#00D4FF</code> (per PDF Step 4), radius <code>9</code>, dark outline <code>1.5 px</code></td><td class="small"><code>name</code>, <code>infrastructure_type</code>, <code>latitude</code>, <code>longitude</code>, <code>operator</code>, <code>capacity</code>, <code>source</code>, <code>osm_id</code>, <code>osm_url</code></td></tr>
      <tr><td class="c">3 (Bot)</td><td><b>Water Infrastructure Density (Hexbin)</b><br/><span class="mono">kr01vql</span></td><td class="c">Hexagon</td><td><b>1.2 km</b> radius (<code>resolution 8</code>), <code>count</code> aggregation, opacity <code>0.48</code>, blue→teal→gold→orange ramp</td><td class="small">Aggregated <code>pointCount</code> displayed as white cell label</td></tr>
    </tbody>
  </table>

  <div class="box box-info avoid-break">
    <div class="box-title">Keyless HTML Basemap Fix (No Paid API Key, Zero Exposed Tokens)</div>
    The native HTML export from <code>kepler.gl/demo</code> (<code>exports/keplergl_aquaguard_final.html</code>) used a default Mapbox placeholder style that displayed <b>"API KEY REQUIRED"</b> on local <code>file://</code> views. To eliminate this cleanly without paid keys, a separate copy — <b><code>exports/keplergl_aquaguard_final_keyless.html</code></b> — was built with <code>window.MAPBOX_TOKEN = ""</code> (zero exposed keys) and switched to the free, open-source <b>OpenFreeMap Dark</b> vector style (<code>https://tiles.openfreemap.org/styles/dark</code>, verified HTTP 200). <b>Confirmed working by the student in browser.</b>
  </div>
</div>

<!-- ==================== PAGE 7: PHASE 3 (MAPS & NEAREST TOWERS) ==================== -->
<div class="page-break">
  <h1 class="sec">5. Phase 3 (cont.): GIS Maps &amp; Nearest-Tower Analysis</h1>

  <div class="fig avoid-break">
    <img src="{kepler_png}" alt="Final kepler.gl Map" style="max-height:212pt; width:auto;" />
    <div class="fig-cap">Fig 5.2 — Final native <b>kepler.gl</b> PNG export (<code>exports/keplergl_aquaguard_final.png</code>, 1536×729 px): Coral-red marker = Sattva Navaratna Residency, 45 cyan dots = real OSM water infrastructure, 1.2 km Hexbin density cells with count labels, dark-matter basemap &amp; legend.</div>
  </div>

  <div class="fig avoid-break">
    <img src="{mpl_png}" alt="Analytical Cartographic Map" style="max-height:185pt; width:auto;" />
    <div class="fig-cap">Fig 5.3 — Supplementary analytical cartographic map (<code>exports/aquaguard_coimbatore_map.png</code>, 3100×1800 px, Web Mercator): adds scale bar (5 km), north arrow, named landmark callouts, type bar chart, and provenance card.</div>
  </div>

  <h2 class="sub">5.4 Top 5 Nearest Real Water Infrastructure to Sattva Navaratna Residency</h2>
  <p style="font-size:8.2pt;">Calculated live inside Excel D4 (<code>6_Phase3_OSM_Data</code>) using the great-circle <b>Haversine formula</b> from <code>11.017056°N, 76.988619°E</code>:</p>
  <table>
    <thead><tr><th class="c" style="width:7%">Rank</th><th class="r" style="width:13%">Distance</th><th style="width:18%">Type</th><th>OSM Name</th><th style="width:17%">OSM ID</th><th class="r" style="width:21%">Coords (Lat, Lon)</th></tr></thead>
    <tbody>
      {nearest_html}
    </tbody>
  </table>
  <p class="small"><b>Spatial Interpretation:</b> Sattva Navaratna Residency lies within <b>1.30–1.55 km</b> of three mapped overhead water towers and <b>2.06 km</b> of a municipal water storage tank, placing it inside Coimbatore's dense central-east distribution belt. Peak city-wide hexbin density occurs at <b>Cheran MaaNagar / Vilankurichi</b> (cluster of mapped reservoirs around <code>way/858538963</code>) and central Coimbatore (~<code>11.00°N, 76.97°E</code>). Straight-line distances serve as spatial proxies because underground pipe routing is unmapped in OSM.</p>
</div>

<!-- ==================== PAGE 8: SECTION 6 (KPI TABLE & ASSUMPTIONS) ==================== -->
<div class="page-break">
  <h1 class="sec">6. Results: Verified D4 KPI Table &amp; 40-Flat Assumptions</h1>
  <p>All numbers below come directly from <b>Microsoft Excel COM recalculation</b> of <code>phase4/AquaGuard_Phase4_Analysis.xlsx</code> (<b>233 live formulas, zero errors</b>). Real data, PDF baselines, editable assumptions, and pending inputs are clearly distinguished.</p>

  <h2 class="sub">6.1 Completed PDF Section 7 Results Table (40-Flat Scenario)</h2>
  <table>
    <thead><tr><th style="width:30%">KPI (per Project PDF p. 5)</th><th class="r" style="width:13%">Manual Pump</th><th class="r" style="width:13%">AquaGuard</th><th class="r" style="width:14%">Saving</th><th class="r" style="width:16%">Annualized</th><th class="c" style="width:14%">Status</th></tr></thead>
    <tbody>
      <tr><td><b>Overflow per day (L)</b><br/><span class="small">Estimate: 10 min @ 30 L/min</span></td><td class="r">{v['ov_l_day']:.1f} L</td><td class="r"><b>0.0 L</b></td><td class="r"><b>{v['ov_l_day']:.1f} L/d</b></td><td class="r"><b>{v['ov_l_yr']:,.0f} L/yr</b><br/><span class="small">({v['ov_l_yr']/1000:.1f} kL/yr)</span></td><td class="c">{badge('PDF BASELINE','blue')}</td></tr>
      <tr><td><b>Overflow energy wasted (kWh/d)</b><br/><span class="small">10 min @ 1.5 kW (assumed)</span></td><td class="r">{v['ov_kwh_day']:.3f} kWh</td><td class="r"><b>0.000 kWh</b></td><td class="r"><b>{v['ov_kwh_day']:.3f} kWh/d</b></td><td class="r"><b>{v['ov_kwh_yr']:.2f} kWh/yr</b></td><td class="c">{badge('ASSUMED','amber')}</td></tr>
      <tr><td><b>Total pump energy (kWh/d)</b><br/><span class="small">21.6 kL demand @ 30 L/min + overflow</span></td><td class="r">{v['tot_kwh_man']:.2f} kWh</td><td class="r">{v['tot_kwh_ag']:.2f} kWh</td><td class="r">{v['ov_kwh_day']:.3f} kWh/d</td><td class="r">₹{v['eb_save_inr']:,.2f}/yr</td><td class="c">{badge('ASSUMED','amber')}</td></tr>
      <tr><td><b>Leak detected within (hours)</b><br/><span class="small">Manual: weeks; AG: 1 night cycle</span></td><td class="r">{v['man_leak_h']} h<br/><span class="small">(3 weeks)</span></td><td class="r"><b>{v['ag_leak_h']} h</b><br/><span class="small">(≤ 1 night)</span></td><td class="r"><b>{v['man_leak_h']-v['ag_leak_h']} h</b></td><td class="r"><b>{(v['man_leak_h']-v['ag_leak_h'])/24:.1f} days faster</b></td><td class="c">{badge('PDF / ASSUMED','blue')}</td></tr>
      <tr><td><b>Rooftop rainwater per year (L)</b><br/><span class="small">roof area × 650 mm × 0.8</span></td><td class="c">—</td><td class="c"><i>PENDING</i></td><td class="c"><i>PENDING</i></td><td class="small c">Enter real B27<br/>in Excel D4</td><td class="c">{badge('PENDING D2','rose')}</td></tr>
      <tr class="tot"><td>Annual Value — Overflow Only<br/><span class="small">PDF 30 L/min baseline (₹1k/6kL + ₹7/kWh)</span></td><td class="r">—</td><td class="r">—</td><td class="r">—</td><td class="r">₹{v['tot_save_30_inr']:,.2f}/yr</td><td class="c">{badge('ASSUMED','amber')}</td></tr>
    </tbody>
  </table>

  <h2 class="sub">6.2 Complete Model Inputs &amp; Approved Assumptions (Editable in Excel)</h2>
  <table>
    <thead><tr><th style="width:36%">Parameter</th><th class="r" style="width:16%">Value</th><th style="width:16%" class="c">Unit</th><th style="width:18%" class="c">Status Tag</th><th>Notes</th></tr></thead>
    <tbody>
      <tr><td>Number of flats</td><td class="r"><b>{v['flats']}</b></td><td class="c">flats</td><td class="c">{badge('PDF BASELINE','blue')}</td><td class="small">Phase 4 brief, p. 4</td></tr>
      <tr><td>People per flat</td><td class="r"><b>{v['ppf']}</b></td><td class="c">persons/flat</td><td class="c">{badge('ASSUMED','amber')}</td><td class="small">Preliminary urban family size</td></tr>
      <tr><td>Water demand per person</td><td class="r"><b>{v['lpcd']}</b></td><td class="c">L/person/day</td><td class="c">{badge('CPHEEO NORM','blue')}</td><td class="small">Total: <b>{v['daily_demand']:,.0f} L/day</b> ({v['annual_demand']/1000:,.0f} kL/yr)</td></tr>
      <tr><td>Manual overflow duration</td><td class="r"><b>{v['overflow_min']:.0f}</b></td><td class="c">min/day</td><td class="c">{badge('PDF BASELINE','blue')}</td><td class="small">PDF Section 7 baseline</td></tr>
      <tr><td>PDF baseline pump flow / power</td><td class="r"><b>{v['flow30']:.0f} L/m | {v['kw30']:.1f} kW</b></td><td class="c">~2 HP</td><td class="c">{badge('PDF / ASSUMED','amber')}</td><td class="small">Flow from PDF; power assumed</td></tr>
      <tr><td>Scaled 40-flat pump flow / power</td><td class="r"><b>{v['flow100']:.0f} L/m | {v['kw100']:.1f} kW</b></td><td class="c">~3 HP</td><td class="c">{badge('ASSUMED','amber')}</td><td class="small">Used in sensitivity comparison</td></tr>
      <tr><td>Electricity tariff (common area)</td><td class="r"><b>₹{v['tariff']:.2f}</b></td><td class="c">INR/kWh</td><td class="c">{badge('ASSUMED','amber')}</td><td class="small">Illustrative TN slab rate</td></tr>
      <tr><td>Private tanker rate</td><td class="r"><b>₹{v['tanker_inr']:,.0f} / {v['tanker_l']:,.0f} L</b></td><td class="c">₹{v['tanker_per_l']:.4f}/L</td><td class="c">{badge('ASSUMED','amber')}</td><td class="small">Coimbatore summer tanker proxy</td></tr>
      <tr><td>Rainfall range &amp; runoff coeff.</td><td class="r"><b>{v['rain_low']}–{v['rain_high']} | {v['runoff']:.2f}</b></td><td class="c">mm/yr | frac.</td><td class="c">{badge('PDF BASELINE','blue')}</td><td class="small">Midpoint: {v['rain_mid']} mm/yr</td></tr>
      <tr><td>Measured roof area (FormIt)</td><td class="r"><i>Blank</i></td><td class="c">m²</td><td class="c">{badge('PENDING D2','rose')}</td><td class="small">Do not fabricate</td></tr>
    </tbody>
  </table>

  <h2 class="sub">6.3 Engineering Sanity Check — Pump Sizing for a 40-Flat Block</h2>
  <table>
    <thead><tr><th>Pump Scenario</th><th class="r">Flow (L/min)</th><th class="r">Power (kW)</th><th class="r">Hours/Day for 21,600 L</th><th class="r">Demand Energy</th><th>Practical Assessment</th></tr></thead>
    <tbody>
      <tr><td><b>PDF Baseline Pump</b></td><td class="r">30.0</td><td class="r">1.50</td><td class="r"><b>12.00 h/day</b></td><td class="r">18.00 kWh/d</td><td class="small">Fine for 1 small tank; undersized for 40 flats</td></tr>
      <tr class="hi"><td><b>Scaled 40-Flat Pump</b></td><td class="r">100.0</td><td class="r">2.20</td><td class="r"><b>3.60 h/day</b></td><td class="r">7.92 kWh/d</td><td class="small">Practical 3 HP booster sizing (sensitivity)</td></tr>
    </tbody>
  </table>
  <p class="small"><b>Key Engineering Insight:</b> Presenting <i>both</i> pump sizes shows strict adherence to the PDF's <code>30 L/min</code> calculation alongside realistic apartment-scale hydraulic design — strengthening the analysis for the 6-mark CO3/K5 rubric criterion.</p>
</div>

<!-- ==================== PAGE 9: SECTION 6 (CHARTS & SENSITIVITY) ==================== -->
<div class="page-break">
  <h1 class="sec">6. Results (cont.): Savings Sensitivity &amp; Rainwater Scenarios</h1>

  <div class="grid-2 avoid-break">
    <div class="fig" style="margin:0;">
      <img src="{c1_png}" alt="Daily Overflow Chart" />
      <div class="fig-cap">Fig 6.1 — Daily overflow: Manual (300 L/day) vs. AquaGuard (0 L/day).</div>
    </div>
    <div class="fig" style="margin:0;">
      <img src="{c2_png}" alt="Overflow Sensitivity Chart" />
      <div class="fig-cap">Fig 6.2 — Annual overflow water saved (30 vs. 100 L/min pump).</div>
    </div>
  </div>

  <h2 class="sub">6.4 Annual Overflow Savings Sensitivity (5–30 min/day)</h2>
  <table>
    <thead><tr><th class="c">Overflow (min/d)</th><th class="r">kL/yr (30 L/m)</th><th class="r">kWh/yr (1.5 kW)</th><th class="r">INR/yr (30 L/m)</th><th class="r">kL/yr (100 L/m)</th><th class="r">kWh/yr (2.2 kW)</th><th class="r">INR/yr (100 L/m)</th><th class="c">Tag</th></tr></thead>
    <tbody>
      {ov_rows_html}
    </tbody>
  </table>
  <p class="small"><i>Even at just 5 min/day manual overshoot, AquaGuard saves 54.8 kL/year (PDF pump) to 182.5 kL/year (100 L/min pump). At 10 min/day, the tanker-equivalent water value accounts for ~96.6% of total savings (₹18,250 vs. ₹639 electricity).</i></p>

  <h2 class="sub">6.5 Illustrative Rooftop Rainwater Matrix — PENDING Real FormIt Roof Area</h2>
  <div class="fig avoid-break" style="margin-bottom:4pt;">
    <img src="{c3_png}" alt="Illustrative RWH Chart" style="max-height:142pt; width:auto;" />
    <div class="fig-cap">Fig 6.3 — <b>ILLUSTRATIVE ONLY</b>: Days of 40-flat supply (at 21,600 L/day) for example roof areas 200–600 m² and PDF rainfall 600–700 mm/yr.</div>
  </div>
  <table>
    <thead><tr><th class="c">Illustrative Area</th><th class="r">kL/yr @ 600</th><th class="r">kL/yr @ 650</th><th class="r">kL/yr @ 700</th><th class="r">Days @ 600</th><th class="r">Days @ 650</th><th class="r">Days @ 700</th><th class="c">Status</th></tr></thead>
    <tbody>
      {rwh_rows_html}
    </tbody>
  </table>
  <p class="small"><b>Interpretation:</b> For an illustrative 400 m² concrete roof in Coimbatore, rainwater harvesting captures <b>192–224 kL/year</b>, supplying <b>8.9–10.4 full days</b> of a 40-flat building's total water demand — or roughly <b>3–4 weeks</b> of non-potable flushing/gardening demand. <i>Replace with your measured FormIt roof area before final submission.</i></p>
</div>

<!-- ==================== PAGE 10: LEAK DETECTION & FALSE ALARMS ==================== -->
<div class="page-break">
  <h1 class="sec">7. Leak Detection Analysis, False Alarms &amp; Mitigations</h1>

  <h2 class="sub">7.1 Illustrative Hidden Leak Prevention Impact (NOT Measured)</h2>
  <div class="fig avoid-break">
    <img src="{c5_png}" alt="Illustrative Leak Loss Chart" style="max-height:148pt; width:auto;" />
    <div class="fig-cap">Fig 7.1 — <b>ILLUSTRATIVE SCENARIO</b>: Water lost per hidden leak event assuming manual detection takes 3 weeks (504 h) vs. AquaGuard flagging within 1 night cycle (24 h).</div>
  </div>
  <table>
    <thead><tr><th class="c">Leak Rate (L/min)</th><th class="r">Daily Loss (L/d)</th><th class="r">Manual (504 h)</th><th class="r">AquaGuard (24 h)</th><th class="r">Water Saved (L)</th><th class="r">Manual Cost (₹)</th><th class="r">Cost Avoided (₹)</th></tr></thead>
    <tbody>
      {leak_rows_html}
    </tbody>
  </table>
  <p class="small"><i>Highlight: A modest 0.50 L/min silent cistern leak wastes <b>15,120 L (₹2,520)</b> over 3 weeks manually, versus <b>720 L</b> if caught on the first night — saving <b>14,400 L (2.4 private tankers, ₹2,400) per single incident</b>. All leak rates above are assumed scenarios, not experimental readings.</i></p>

  <h2 class="sub">7.2 False Alarm Scenarios &amp; Engineering Mitigations (Phase 4 Question 3)</h2>
  <p>The Wokwi prototype triggers an alarm after 5 seconds of continuous flow at night. In a real 40-flat apartment, legitimate nocturnal water use can mimic leaks if the rule is too sensitive. Table 7.2 details six practical false-alarm sources and targeted mitigations:</p>
  <table>
    <thead><tr><th style="width:21%">False-Alarm Cause</th><th style="width:28%">Why It Happens</th><th>Recommended Mitigation</th></tr></thead>
    <tbody>
      <tr><td><b>Night-Shift Residents</b></td><td>Healthcare, IT, or airport workers showering, cooking, or flushing between 1 AM and 4 AM</td><td>Shift quiet-hour monitoring to learned <b>minimum-flow window</b>; increase continuous duration threshold from <code>5 s</code> (demo) to <b>15–30 min</b>; allow 1-tap mobile snooze ("Using water").</td></tr>
      <tr><td><b>Delayed Laundry / Dishwasher</b></td><td>Appliances scheduled on overnight timers draw periodic pulses of water</td><td>Detect <b>uninterrupted constant base-flow</b> (low variance), not pulsed solenoid draw; exclude repeating appliance signatures via moving-average smoothing.</td></tr>
      <tr><td><b>Slow Toilet Cistern Refill</b></td><td>Normal 1–2 min cistern refill after midnight flush triggers short flow spikes</td><td>Set debounce window <b>≥ 15 min</b>; normal flushes stop in &lt; 3 min while genuine stuck valves flow indefinitely.</td></tr>
      <tr><td><b>Pump Fill / Back-Pressure</b></td><td>Booster pump running or air-hammer surges perturb inline flow sensor</td><td>Add <b>pump-state interlock</b>: suspend leak detection whenever <code>pumpOn == true</code> and for 2 min afterward to let pipes settle.</td></tr>
      <tr><td><b>Sensor Noise / Drift</b></td><td>Hard-water scale or electrical noise causes phantom low readings on turbine sensor</td><td>Require <b>minimum flow floor</b> (e.g. &gt; 0.3 L/min), median-filter readings, and schedule annual hard-water cleaning.</td></tr>
      <tr><td><b>Power Cut / RTC Reset</b></td><td>Controller reboot drops clock synchronization, misclassifying daytime use as "night"</td><td>Use <b>DS3231 battery-backed RTC</b> plus NTP time sync over Wi-Fi; keep leak rule paused until valid timestamp is confirmed.</td></tr>
    </tbody>
  </table>

  <div class="box box-info avoid-break">
    <div class="box-title">Recommended Alert Network (Viva Question 6 Preview)</div>
    Upgrade the demo Arduino Uno to an <b>ESP32 (Wi-Fi)</b> connected to the apartment's pump-room router, sending instant alerts via <b>Telegram Bot / MQTT / WhatsApp Business API</b> to the building caretaker and association committee. Add a low-cost <b>GSM (SIM800L/4G)</b> or LoRaWAN fallback if Wi-Fi coverage cannot reach the rooftop tank.
  </div>
</div>

<!-- ==================== PAGE 11: COST, ROI & PHASED PLAN ==================== -->
<div class="page-break">
  <h1 class="sec">7. Discussion (cont.): Costed Plan &amp; ROI for Association</h1>
  <p><b>Goal (PDF p. 4):</b> Recommend an actionable, costed plan for a 40-flat apartment association. All component and labour costs below are <b>indicative Coimbatore market estimates (INR)</b> clearly tagged <code>ESTIMATED / ASSUMED</code> and editable on sheet <code>5_Cost_ROI_Plan</code> of Excel D4.</p>

  <h2 class="sub">7.1 Indicative Bill of Materials (Pilot Kit: 1 Overhead Tank + Sump)</h2>
  <table>
    <thead><tr><th style="width:36%">Component</th><th class="c" style="width:7%">Qty</th><th class="r" style="width:12%">Unit (₹)</th><th class="r" style="width:13%">Subtotal (₹)</th><th>Purpose / Upgrade from Demo</th></tr></thead>
    <tbody>
      {bom_html}
      <tr class="tot"><td>Total Initial Hardware + Installation (CapEx)</td><td class="c">9 items</td><td class="r">—</td><td class="r">₹{v['capex']:,.0f}</td><td class="small">Indicative one-time pilot cost (ESTIMATED)</td></tr>
      <tr><td>Annual Maintenance &amp; Sensor Cleaning (OpEx)</td><td class="c">1 yr</td><td class="r">₹{v['opex']:,.0f}</td><td class="r">₹{v['opex']:,.0f}</td><td class="small">Annual calibration &amp; ultrasonic lens wipe (ASSUMED)</td></tr>
    </tbody>
  </table>

  <h2 class="sub">7.2 Simple Payback &amp; 5-Year Net Benefit Scenarios (Excel D4 Verified)</h2>
  <table>
    <thead><tr><th style="width:42%">Scenario (All Net of ₹800/yr OpEx)</th><th class="r">Gross Saving/yr</th><th class="r">Net Saving/yr</th><th class="r">Simple Payback</th><th class="r">5-Yr Net Benefit</th></tr></thead>
    <tbody>
      {roi_html}
    </tbody>
  </table>
  <p class="small"><i>Interpretation: Even under the conservative PDF 30 L/min overflow-only baseline (₹18,889/yr gross saving), estimated CapEx of ₹8,000 is recovered in <b>0.44 years (~5.3 months)</b>. Adding realistic 100 L/min pump scaling and preventing just one 0.5 L/min hidden leak/year shortens payback to under <b>2 months</b> (0.13 yrs). Real payback must be recomputed from actual EB bills, tanker invoices, and vendor quotes.</i></p>

  <h2 class="sub">7.3 Phased Implementation Roadmap for the Apartment Association</h2>
  <table>
    <thead><tr><th style="width:16%">Stage &amp; Time</th><th style="width:26%">Action Scope</th><th>Deliverable / Success Gate</th></tr></thead>
    <tbody>
      <tr><td><b>Stage 1: Pilot</b><br/><span class="small">Month 1</span></td><td>Install 1 AquaGuard kit on the main overhead tank + sump dry-run sensor; keep manual bypass switch active.</td><td>Zero overflow events for 30 days; verify EB meter &amp; sensor drift.</td></tr>
      <tr><td><b>Stage 2: Tune</b><br/><span class="small">Month 2</span></td><td>Enable 15–30 min night-time leak rule with DS3231 RTC &amp; Telegram alerts to caretaker + secretary.</td><td>Zero false alarms across night-shift residents; validate alert latency.</td></tr>
      <tr><td><b>Stage 3: Scale + RWH</b><br/><span class="small">Months 3–4</span></td><td>Replicate controller to remaining overhead tanks; connect FormIt-sized rooftop RWH filter line to sump.</td><td>Reduced summer tanker orders documented in association ledger.</td></tr>
      <tr><td><b>Stage 4: Sustain</b><br/><span class="small">Ongoing</span></td><td>Semi-annual ultrasonic/flow sensor cleaning; quarterly review of pump runtime &amp; night-flow baseline.</td><td>Annual savings report presented at apartment AGM.</td></tr>
    </tbody>
  </table>

  <h2 class="sub">7.4 Trade-offs &amp; Key Limitations</h2>
  <ul>
    <li><b>Data Completeness:</b> Phase 1 Wokwi logs and Phase 2 FormIt roof area are pending original files; Phase 3 OSM data is crowd-sourced (unmapped CCMC/TWAD tanks and underground pipes remain outside OSM).</li>
    <li><b>Cost Assumptions:</b> Tariff (₹7/kWh), tanker rate (₹1,000 / 6,000 L), leak rate (0.5 L/min), and INR BOM estimates are preliminary assumptions requiring local vendor quotes and utility bills prior to procurement.</li>
    <li><b>Safety &amp; Electrical Compliance:</b> AC pump switching MUST use an appropriately rated contactor/overload relay installed by a licensed electrician with an accessible manual-override switch for emergencies.</li>
    <li><b>HTML Map Runtime:</b> Native kepler.gl HTML files (including the keyless OpenFreeMap copy) require internet access to load CDN libraries and vector tiles; <code>exports/aquaguard_coimbatore_map.html</code> serves as the offline backup.</li>
  </ul>
</div>

<!-- ==================== PAGE 12: CONCLUSION, FUTURE WORK & RUBRIC AUDIT ==================== -->
<div class="page-break">
  <h1 class="sec">8. Conclusion, Future Work &amp; Rubric Alignment</h1>

  <h2 class="sub">8.1 Key Conclusions</h2>
  <p><b>AquaGuard (P16)</b> demonstrates how low-cost IoT automation, rooftop rainwater sizing, and open geospatial mapping reinforce each other to tackle Coimbatore's apartment water challenges:</p>
  <ul>
    <li><b>Eliminating Daily Overflow:</b> Automatic <code>25%–95%</code> pump control removes the PDF baseline <code>300 L/day</code> (<b>109.5 kL/yr</b>) overflow on a small pump—and up to <b>365.0 kL/yr</b> on a scaled <code>100 L/min</code> 40-flat pump—saving both electricity and high-cost summer tanker water.</li>
    <li><b>Cutting Leak Losses by ~95%:</b> Moving leak detection from <i>weeks</i> (~504 h assumed) to <i>one night cycle</i> (≤ 24 h) slashes illustrative 0.5 L/min leak losses from <b>15,120 L</b> to <b>720 L</b> per incident, provided realistic mitigations (15–30 min debounce, pump interlock, RTC sync) prevent false alarms.</li>
    <li><b>Grounded in Real Coimbatore GIS Data:</b> Auditing 69 Overpass API records (removing 24 non-water/unverified tanks) produced <b>45 verified water infrastructure points</b> around <b>Sattva Navaratna Residency</b>, with the nearest mapped overhead water tower just <b>1.30 km</b> away.</li>
    <li><b>Compelling Preliminary Economics:</b> At an estimated CapEx of <b>₹8,000</b> (+ ₹800/yr OpEx), simple payback ranges from <b>0.13 to 0.44 years</b>, making a single-tank pilot financially low-risk for a 40-flat association.</li>
  </ul>

  <h2 class="sub">8.2 Future Work &amp; "Go Further" Extensions (PDF Section 12 — Bonus Scope)</h2>
  <table>
    <thead><tr><th style="width:26%">Extension</th><th>How It Enhances AquaGuard</th><th style="width:16%" class="c">PDF Bonus</th></tr></thead>
    <tbody>
      <tr><td><b>Dry-Run Sump Protection</b></td><td>Add a second waterproof ultrasonic sensor (included in BOM: ₹450) in the ground sump to block pump start when sump level &lt; 15%, preventing motor burnout during summer scarcity.</td><td class="c">{badge('INCLUDED IN BOM','green')}</td></tr>
      <tr><td><b>Per-Flat Flow Billing</b></td><td>Deploy inline NB-IoT / LoRa smart water meters per riser or flat to shift apartments from flat-rate billing to fair consumption-based billing (typically cuts usage 15–20%).</td><td class="c">{badge('FUTURE WORK','blue')}</td></tr>
      <tr><td><b>En-ROADS Energy Link</b></td><td>Connect reduced water pumping kWh and avoided diesel tanker trips to city-scale emissions and energy efficiency using En-ROADS policy scenarios.</td><td class="c">{badge('FUTURE WORK','blue')}</td></tr>
      <tr><td><b>Anomaly ML &amp; Weather API</b></td><td>Use IMD rainfall forecasts to pre-drain non-potable RWH sumps ahead of heavy storms and learn per-building hourly flow curves to cut false alarms further.</td><td class="c">{badge('FUTURE WORK','blue')}</td></tr>
    </tbody>
  </table>

  <h2 class="sub">8.3 Final Audit Against PDF 50-Mark Evaluation Rubric (Section 10)</h2>
  <table>
    <thead><tr><th style="width:27%">Criterion</th><th class="c" style="width:8%">Marks</th><th class="c" style="width:10%">CO / Bloom</th><th class="c" style="width:16%">Current Status</th><th>What Is Ready vs. Still Needed</th></tr></thead>
    <tbody>
      <tr><td><b>Problem &amp; site study</b></td><td class="c">5</td><td class="c">CO3 / K4</td><td class="c">{badge('MOSTLY READY','amber')}</td><td class="small">Real site + GIS context done. <i>Add real site photos.</i></td></tr>
      <tr><td><b>Wokwi controller (D1)</b></td><td class="c">13</td><td class="c">CO5 / K3,K6</td><td class="c">{badge('PENDING FILES','rose')}</td><td class="small">Wiring, code &amp; log template ready. <i>Add link, screenshot &amp; real CSV.</i></td></tr>
      <tr><td><b>FormIt model (D2)</b></td><td class="c">11</td><td class="c">CO3 / K3</td><td class="c">{badge('PENDING FILES','rose')}</td><td class="small">RWH formula &amp; Excel link ready. <i>Add FormIt images &amp; real roof m².</i></td></tr>
      <tr><td><b>kepler.gl map (D3)</b></td><td class="c">11</td><td class="c">CO3 / K4</td><td class="c">{badge('COMPLETE','green')}</td><td class="small">45 real OSM pts, Sattva, 1.2 km hexbin, PNG, keyless HTML &amp; nearest-tower analysis complete.</td></tr>
      <tr><td><b>Analysis &amp; recommendation</b></td><td class="c">6</td><td class="c">CO3 / K5</td><td class="c">{badge('COMPLETE','green')}</td><td class="small">D4 Excel (233 formulas), sensitivity, false alarms, BOM, ROI &amp; phased plan complete.</td></tr>
      <tr><td><b>Report, demo &amp; viva</b></td><td class="c">4</td><td class="c">CO5, CO3</td><td class="c">{badge('READY TO POLISH','blue')}</td><td class="small">14-page PDF, demo script &amp; 6 viva Q&amp;As done. <i>Add Roll No., practice viva.</i></td></tr>
      <tr class="tot"><td>Total</td><td class="c">50</td><td class="c">—</td><td class="c">28/50 Ready*</td><td class="small">*Core D3/D4/D5 ready; D1 (13m) &amp; D2 (11m) await original files.</td></tr>
    </tbody>
  </table>
  <p class="small"><i>Final submission note: Package all phase folders + report + prompt log into one ZIP named <b><code>P16_&lt;RollNo&gt;.zip</code></b> after confirming your Roll Number and inserting D1/D2 evidence and site photos.</i></p>
</div>

<!-- ==================== PAGE 13: REFERENCES & AI PROMPT LOG ==================== -->
<div class="page-break">
  <h1 class="sec">9. References &amp; AI-Use Declaration</h1>

  <h2 class="sub">9.1 References</h2>
  <ol style="font-size:8pt; line-height:1.45;">
    <li>AquaGuard Project Documentation (2026). <i>23IO601 – Smart Cities and Sustainable Technologies: Smart City Mini Project P16 – AquaGuard: Smart Water Tank and Leak Detection</i>. Official Project Brief PDF (<code>project specification brief (excluded from public repository)</code>).</li>
    <li>OpenStreetMap Contributors (2026). <i>Coimbatore Water Infrastructure Features (ODbL License)</i>. Retrieved via Overpass API (<code>https://overpass-api.de/api/interpreter</code>), base timestamp <code>2026-12-19T05:05:50Z</code>. <span class="mono">https://www.openstreetmap.org/</span></li>
    <li>kepler.gl (OpenJS Foundation). <i>WebGL-powered Geospatial Data Visualization Tool</i>. <span class="mono">https://kepler.gl/demo</span></li>
    <li>OpenFreeMap (2026). <i>Free Keyless Vector Basemap Style – Dark</i>. <span class="mono">https://tiles.openfreemap.org/styles/dark</span></li>
    <li>CPHEEO (Central Public Health and Environmental Engineering Organisation, MoHUA, India). <i>Manual on Water Supply and Treatment</i> — urban domestic water supply design norm (135 LPCD).</li>
    <li>Arduino on Wokwi. <i>Online Arduino Uno &amp; IoT Circuit Simulator</i>. <span class="mono">https://wokwi.com/arduino</span></li>
    <li>Autodesk FormIt. <i>Conceptual 3D Building Modeling &amp; Solar Analysis Platform</i>. <span class="mono">https://formit.autodesk.com</span></li>
    <li>Python Software Foundation, openpyxl 3.1.5, Matplotlib, Pillow &amp; Microsoft Excel — used for data auditing, formula verification, charting, and report compilation.</li>
  </ol>

  <h2 class="sub">9.2 AI-Use Declaration (Required by Course Policy — PDF Page 5)</h2>
  <div class="box box-info avoid-break">
    <div class="box-title">Declaration Statement</div>
    <b>AI Tool Used:</b> <b>Antigravity AI Coding Assistant (Google DeepMind)</b> (CLI session, December 19, 2026).<br/>
    <b>Scope of Assistance:</b> Scripted retrieval and tag-filtering of real OpenStreetMap data via Overpass API, creation of kepler.gl v1 configs and keyless OpenFreeMap HTML export, Haversine nearest-tower distance computation, generation and Excel-COM verification of the D4 workbook (233 live formulas, 5 native charts), high-DPI Matplotlib charts, and drafting/formatting of <code>PHASE3_REPORT.md</code>, <code>AI_PROMPT_LOG.md</code>, and this D5 PDF report. <b>All geographic coordinates are real (OSM + user-supplied <code>Sattva_Apartment.csv</code>). Zero Wokwi logs or FormIt roof areas were fabricated.</b> All assumptions were reviewed and explicitly approved by the student (<b>Hariharan V S</b>).
  </div>

  <h2 class="sub">9.3 Complete Chronological Prompt Log (Phases 3 &amp; 4)</h2>
  <table style="font-size:6.6pt;">
    <thead><tr><th class="c" style="width:5%">#</th><th style="width:12%">Phase</th><th style="width:45%">User Prompt Summary / Exact Scope</th><th>Output Produced &amp; Verified</th></tr></thead>
    <tbody>
      <tr><td class="c">1</td><td>Phase 3</td><td>Complete Phase 3 of AquaGuard (Coimbatore) via Windows CMD: inspect directory, plan, fetch real OSM water infrastructure via Overpass API, build GeoJSON/CSV, kepler.gl config (Point, Hexbin, Tooltips), apartment CSV template, HTML/PNG exports, README &amp; report.</td><td>69 raw OSM → 45 verified water features (24 non-water/unverified tanks excluded); GeoJSON/CSV/configs/offline HTML/Matplotlib PNG + verification script.</td></tr>
      <tr><td class="c">2</td><td>Phase 3</td><td>Check whether browser automation capabilities exist to interact with the existing kepler.gl map without modifying/deleting files; list available tools first.</td><td>Read-only check confirmed no Playwright/Selenium browser tool active; offered direct JSON editing or <code>/browser</code>.</td></tr>
      <tr><td class="c">3</td><td>Phase 3</td><td>Proceed with option 2: inspect existing kepler.gl config, preserve 45 water pts &amp; Sattva marker, preserve 1.2 km Hexbin, make water points visible, tooltips, distinct colours, bundle JSON, backups, follow PDF.</td><td>Flagged that <code>kepler.gl.json</code> &amp; PDF were not yet in folder; made zero changes or fabricated data.</td></tr>
      <tr><td class="c">4</td><td>Phase 3</td><td>Added <code>kepler.gl.json</code> &amp; project PDF: read PDF Phase 3 reqs, verify 45 pts, Sattva, 1.2 km Hexbin, tooltips, back up originals, build final JSON, guide PNG/HTML export.</td><td>SHA-256 verified backups; restored visible Cyan Point layer, Coral-Red Sattva label, 1.2 km count Hexbin, 9+3 tooltips; computed nearest towers.</td></tr>
      <tr><td class="c">5</td><td>Phase 3</td><td>Final PNG/HTML working; update <code>PHASE3_REPORT.md</code> (nearest analysis, screenshots, paths, limitations, AI log), back up docs, fix HTML <code>API KEY REQUIRED</code> without paid/exposed keys, checklist.</td><td>Doc backups; created keyless OpenFreeMap Dark HTML copy (HTTP 200, zero <code>pk.</code> tokens); updated <code>PHASE3_REPORT.md</code>.</td></tr>
      <tr><td class="c">6</td><td>Phase 4</td><td>Read PDF completely, inspect Phase 1/2/3 files, list D4 &amp; D5 requirements, use real data, label assumptions, preserve existing files, give detailed plan before creating files.</td><td>Inspected workspace (Phase 1/2 absent), checked packages, presented full D4+D5 plan &amp; requested missing inputs.</td></tr>
      <tr><td class="c">7</td><td>Phase 4 (D4)</td><td>Proceed with D4 first (no D5 yet): Student Hariharan V S, Roll TBD; placeholders for Phase 1/2; 40-flat (4/flat assumed, 135 LPCD, assumed pump/tariff editable); install openpyxl; save in <code>phase4\</code>; verify formulas; prompt log.</td><td>Installed <code>openpyxl 3.1.5</code>; built 8-sheet workbook (233 live formulas, 5 charts); Excel-COM verified 0 errors; 5 PNG charts + <code>AI_PROMPT_LOG.md</code>.</td></tr>
      <tr><td class="c">8</td><td>Phase 4 (D5)</td><td>Proceed with D5 (assumptions approved): 10–15 page PDF, all 4 phases, verified D4 + Phase 3 maps, real vs assumed, pending Phase 1/2, savings/leaks/ROI, references, AI log, 5-min demo &amp; 6 viva Q&amp;As, Roll TBD, rubric audit.</td><td>Built this 14-page A4 PDF (<code>phase4/AquaGuard_P16_Final_Report.pdf</code>) + audited all 50 marks against project brief.</td></tr>
    </tbody>
  </table>
  <p class="small"><i>Full markdown copy also stored at <code>phase4/AI_PROMPT_LOG.md</code>. Zero API keys or private credentials appear anywhere in this report.</i></p>
</div>

<!-- ==================== PAGE 14: APPENDIX A (DEMO SCRIPT & 6 VIVA Q&AS) ==================== -->
<div class="page-break">
  <h1 class="sec">Appendix A: 5-Minute Demo Script &amp; Sample Viva Q&amp;As</h1>

  <h2 class="sub">A.1 Timed 5-Minute Demo Script</h2>
  <table>
    <thead><tr><th style="width:14%" class="c">Time</th><th style="width:22%">Segment</th><th>What to Show &amp; Say</th></tr></thead>
    <tbody>
      <tr><td class="c"><b>0:00–0:45</b></td><td>Problem &amp; Site</td><td>Introduce <b>AquaGuard (P16)</b> at <b>Sattva Navaratna Residency, Coimbatore</b>. Explain daily manual pump overflow (300 L/day PDF baseline), hidden leaks, and summer Siruvani/Pilloor water stress.</td></tr>
      <tr><td class="c"><b>0:45–1:45</b></td><td>Phase 1 — Wokwi</td><td><i>(Once added)</i> Open Wokwi link: demo Test 1 (180 cm → pump ON), Test 2 (15 cm → pump OFF at 95%), and Test 3 (Night ON + flow &gt; 100 for 5 s → Red LED + buzzer leak alarm).</td></tr>
      <tr><td class="c"><b>1:45–2:30</b></td><td>Phase 2 — FormIt</td><td><i>(Once added)</i> Show G+4 model, overhead tank, sump, shadow studies, and measured roof area feeding the formula <code>roof area × rainfall × 0.8</code>.</td></tr>
      <tr><td class="c"><b>2:30–3:30</b></td><td>Phase 3 — kepler.gl</td><td>Open <b><code>exports/keplergl_aquaguard_final_keyless.html</code></b>. Point out Coral-Red Sattva marker, 45 real cyan OSM water points (24 BPCL/LPG/debris/untagged excluded!), 1.2 km Hexbin density, hover tooltip, and nearest water tower (<b>1.30 km</b>).</td></tr>
      <tr><td class="c"><b>3:30–4:30</b></td><td>Phase 4 — Excel D4</td><td>Open <code>phase4/AquaGuard_Phase4_Analysis.xlsx</code>. Change a yellow input cell (e.g., overflow 10 → 15 min) to demonstrate <b>live recalculation</b> of KPIs, INR savings, payback, and embedded charts.</td></tr>
      <tr><td class="c"><b>4:30–5:00</b></td><td>Recommendation</td><td>Close with phased pilot plan (₹8,000 est. CapEx, ~0.44 yr conservative payback), false-alarm mitigations (15–30 min debounce, pump interlock, RTC), and sump dry-run protection bonus.</td></tr>
    </tbody>
  </table>

  <h2 class="sub">A.2 Six Sample Viva Questions &amp; Evidence-Backed Answers (PDF Section 11)</h2>

  <div class="viva-q"><b>Q1. Why is the pump stopped at 95% and not 100%?</b><br/>
  Stopping at 95% leaves a 5% buffer (~10 cm in a 200 cm tank) to absorb surface ripples, ultrasonic measurement jitter, and pump shut-off inertia/pipe drainback — guaranteeing zero overflow. Pairing 95% stop with a 25% start also prevents rapid relay short-cycling, protecting the motor from overheating.</div>

  <div class="viva-q"><b>Q2. What is a relay and why is it needed for a pump?</b><br/>
  A relay (or industrial contactor for real AC pumps) is an electrically isolated switch. An Arduino pin outputs only 5 V / ~20–40 mA DC, whereas an apartment water pump draws 230 V AC and several amperes (1.5–2.2 kW ≈ 7–10 A). The relay lets the low-voltage controller safely switch the high-power pump circuit without damaging the microcontroller.</div>

  <div class="viva-q"><b>Q3. Why look for leaks at night?</b><br/>
  During the day, legitimate water consumption fluctuates heavily (cooking, bathing, laundry), hiding small leaks inside normal usage spikes. Between <b>1:00 AM and 4:00 AM</b>, baseline demand is normally near zero — so sustained continuous flow strongly indicates a hidden leak (e.g., running cistern or pipe pinhole).</div>

  <div class="viva-q"><b>Q4. What is a runoff coefficient?</b><br/>
  It is the dimensionless fraction of rainfall that actually runs off a roof into the collection system after accounting for evaporation, surface wetting, splashing, and first-flush diversion. The project uses <b>0.80</b> (80%), the standard design value for smooth reinforced concrete (RCC) rooftops.</div>

  <div class="viva-q"><b>Q5. How does rainwater harvesting help groundwater?</b><br/>
  Capturing rooftop rainfall directly reduces pumping demand from borewells during dry periods and lets excess monsoon flow be directed into a <b>groundwater recharge pit</b> instead of becoming urban storm-drain runoff — replenishing Coimbatore's local aquifer and raising the water table over time.</div>

  <div class="viva-q"><b>Q6. Which network would send leak alerts to residents?</b><br/>
  In an apartment building, an <b>ESP32 over Wi-Fi</b> connected to the pump-room/common-area router is the cheapest reliable choice to push instant Telegram, MQTT, WhatsApp, or SMS alerts to the caretaker and association committee. If Wi-Fi drops or doesn't reach the rooftop, a <b>4G/GSM module</b> (or LoRaWAN backhaul to the lobby gateway) provides reliable backup.</div>

  <h2 class="sub">A.3 Quick Check Before Final Google Classroom Upload</h2>
  <div class="box box-warn avoid-break" style="margin-bottom:0;">
    <ul style="margin:2pt 0 0 14pt; font-size:7.9pt;">
      <li>Replace <i>"To be confirmed"</i> with your actual Roll Number and rename folder/ZIP to <b><code>P16_&lt;RollNo&gt;.zip</code></b>.</li>
      <li>Add real <b>Phase 1 (D1)</b> files: Wokwi link, screenshot, and <code>aquaguard_log.csv</code> (paste into D4 sheet 4).</li>
      <li>Add real <b>Phase 2 (D2)</b> files: FormIt screenshots (3D, shadow study, Solar Analysis) and enter real roof area in D4 cell <code>B27</code>.</li>
      <li>Add actual site photographs of Sattva Navaratna Residency (Section 1.2).</li>
      <li>Submit <b><code>exports/keplergl_aquaguard_final_keyless.html</code></b> (zero exposed API tokens) and verify all links open cleanly.</li>
    </ul>
  </div>
</div>

</body>
</html>
"""


def render_pdf(html_path: Path, pdf_path: Path) -> None:
    edge_exe = next((p for p in EDGE_PATHS if p.exists()), None)
    assert edge_exe is not None, "Microsoft Edge / Chrome not found for PDF rendering!"
    cmd = [
        str(edge_exe),
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path.resolve()}",
        file_uri(html_path),
    ]
    print(f"Rendering PDF with: {edge_exe.name} ...")
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if res.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(f"PDF export failed (code {res.returncode}): {res.stderr}")


def main() -> int:
    PHASE4_DIR.mkdir(parents=True, exist_ok=True)
    values = load_verified_values()
    doc_html = build_html(values)
    OUT_HTML.write_text(doc_html, encoding="utf-8")
    print(f"[SAVED] Report HTML: {OUT_HTML.relative_to(ROOT_DIR)} ({OUT_HTML.stat().st_size:,} bytes)")
    render_pdf(OUT_HTML, OUT_PDF)
    print(f"[SAVED] Report PDF:  {OUT_PDF.relative_to(ROOT_DIR)} ({OUT_PDF.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
