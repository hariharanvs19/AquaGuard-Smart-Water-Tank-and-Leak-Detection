"""
Integrate verified Phase 2 results (3D building model specs, 500 m2 assumed
gross roof, 474 m2 net slab, IMD 1991-2020 rainfall 618.5 mm/yr, monthly RWH,
OHT 9,000 L, underground sump 30,000 L) and Phase 1's REAL Wokwi project link
into phase4/AquaGuard_Phase4_Analysis.xlsx WITHOUT shifting any existing row
references or fabricating missing Phase 1 sensor readings.

Preserves all existing sheets, styles, and 5 native charts; adds Table E
(Monthly IMD RWH) and Chart 6 (Monthly IMD RWH Yield kL).
"""

from __future__ import annotations

import csv
import json
import mimetypes
from pathlib import Path

mimetypes._winreg = None
mimetypes.MimeTypes.read_windows_registry = lambda self, strict=True: None

from openpyxl import load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
XLSX_PATH = ROOT_DIR / "phase4" / "AquaGuard_Phase4_Analysis.xlsx"
RWH_JSON = ROOT_DIR / "phase2" / "calculations" / "rwh_calculations.json"
MONTHLY_CSV = ROOT_DIR / "phase2" / "calculations" / "rwh_monthly_breakdown.csv"
WOKWI_LINK_FILE = ROOT_DIR / "phase1" / "phase1" / "wokwi_link.txt.txt"

FONT_NAME = "Calibri"
NAVY = "0F172A"
BLUE_SEC = "0F4C81"
SKY_HDR = "DBEAFE"
ZEBRA = "F8FAFC"
INPUT_BG = "FEF9C3"
INPUT_FG = "1D4ED8"
BORDER_CLR = "CBD5E1"

thin = Side(style="thin", color=BORDER_CLR)
med_navy = Side(style="medium", color=BLUE_SEC)
B_CELL = Border(left=thin, right=thin, top=thin, bottom=thin)
B_HDR = Border(left=thin, right=thin, top=med_navy, bottom=med_navy)

FILL_SEC = PatternFill("solid", fgColor=BLUE_SEC)
FILL_HDR = PatternFill("solid", fgColor=SKY_HDR)
FILL_ZEBRA = PatternFill("solid", fgColor=ZEBRA)
FILL_WHITE = PatternFill("solid", fgColor="FFFFFF")
FILL_INPUT = PatternFill("solid", fgColor=INPUT_BG)

F_SEC = Font(name=FONT_NAME, size=11, bold=True, color="FFFFFF")
F_HDR = Font(name=FONT_NAME, size=10, bold=True, color=NAVY)
F_BODY = Font(name=FONT_NAME, size=10, color=NAVY)
F_BOLD = Font(name=FONT_NAME, size=10, bold=True, color=NAVY)
F_INPUT = Font(name=FONT_NAME, size=10, bold=True, color=INPUT_FG)
F_NOTE = Font(name=FONT_NAME, size=9, italic=True, color="475569")

STATUS_STYLES = {
    "COMPLETE": ("DCFCE7", "166534"),
    "PARTIAL": ("FEF3C7", "92400E"),
    "UPDATED": ("DBEAFE", "1E40AF"),
    "ALTERNATIVE_DONE": ("E0F2FE", "075985"),
    "ASSUMED_DESIGN": ("FEF3C7", "92400E"),
    "VERIFIED_IMD_DATA": ("DCFCE7", "166534"),
    "MODELED_ASSUMED": ("FEF3C7", "92400E"),
    "PDF_BASELINE": ("DBEAFE", "1E40AF"),
    "CALCULATED": ("F1F5F9", "334155"),
    "PENDING_INPUT": ("FFE4E6", "9F1239"),
}


def set_status(cell, tag: str) -> None:
    bg, fg = STATUS_STYLES.get(tag, ("E2E8F0", "334155"))
    cell.value = tag
    cell.fill = PatternFill("solid", fgColor=bg)
    cell.font = Font(name=FONT_NAME, size=9, bold=True, color=fg)
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = B_CELL


def section_bar(ws, row: int, c1: int, c2: int, title: str) -> None:
    ws.merge_cells(start_row=row, start_column=c1, end_row=row, end_column=c2)
    cell = ws.cell(row, c1, title)
    cell.font = F_SEC
    cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    for col in range(c1, c2 + 1):
        ws.cell(row, col).fill = FILL_SEC
    ws.row_dimensions[row].height = 22


def hdr_row(ws, row: int, headers: list[str]) -> None:
    for ci, h in enumerate(headers, start=1):
        c = ws.cell(row, ci, h)
        c.font = F_HDR
        c.fill = FILL_HDR
        c.border = B_HDR
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 26


def main() -> None:
    rwh = json.loads(RWH_JSON.read_text(encoding="utf-8"))
    with MONTHLY_CSV.open("r", encoding="utf-8") as f:
        monthly_rows = list(csv.DictReader(f))
    wokwi_url = WOKWI_LINK_FILE.read_text(encoding="utf-8").strip() if WOKWI_LINK_FILE.exists() else "Not found"

    wb = load_workbook(XLSX_PATH)

    # ==================== 0_Overview ====================
    ws0 = wb["0_Overview"]
    ws0.cell(11, 2, f"INTEGRATED D4 — Real Phase 3 OSM + Phase 2 3D/RWH (500 m² assumed) + Wokwi link; log & FormIt .axm pending")
    ws0.cell(15, 4); set_status(ws0.cell(15, 4), "PARTIAL")
    ws0.cell(15, 5, f"Real Wokwi link saved ({wokwi_url}); circuit screenshot & aquaguard_log.csv PENDING")
    ws0.cell(16, 4); set_status(ws0.cell(16, 4), "ALTERNATIVE_DONE")
    ws0.cell(16, 5, "Open-standard 3D model (v2), solar/shadow & IMD RWH complete; native FormIt .axm/screenshots pending")
    ws0.cell(17, 4); set_status(ws0.cell(17, 4), "COMPLETE")
    ws0.cell(18, 4); set_status(ws0.cell(18, 4), "COMPLETE")
    ws0.cell(18, 5, "Integrated: 500 m² assumed roof → 260 kL/yr (PDF mid) & 247.4 kL/yr (IMD); Wokwi log pending")
    ws0.cell(19, 4); set_status(ws0.cell(19, 4), "UPDATED")
    ws0.cell(19, 5, "AquaGuard_P16_Final_Report_Integrated.pdf created (original preserved); FormIt/Wokwi evidence pending")
    ws0.cell(31, 1,
             "Data Integrity Note: Zero Wokwi sensor readings and zero native Autodesk FormIt measurements were fabricated. "
             "Cell '1_Inputs_Assumptions'!B27 holds 500.0 m² as a representative ASSUMED_DESIGN G+4 roof area from phase2/ "
             "(NOT a FormIt survey). Real Wokwi project link is recorded; aquaguard_log.csv rows remain blank pending export.")

    # ==================== 1_Inputs_Assumptions ====================
    ws1 = wb["1_Inputs_Assumptions"]
    # Update B27 ONLY (no row shifting!)
    ws1["B27"].value = 500.0
    ws1["B27"].number_format = "#,##0.0"
    ws1["B27"].font = F_INPUT
    ws1["B27"].fill = FILL_INPUT
    ws1["B27"].alignment = Alignment(horizontal="right", vertical="center")
    set_status(ws1["D27"], "ASSUMED_DESIGN")
    ws1["E27"].value = "Phase 2 3D Model v2 (25 × 20 m G+4)"
    ws1["F27"].value = "Representative assumed design (NOT FormIt-measured survey); replace if satellite measurement differs"

    # Append Section F starting at row 52 (zero impact on existing rows 1-50!)
    section_bar(ws1, 52, 1, 6, "F. Verified Phase 2 Building, Storage & IMD Rainfall Data (from phase2/)")
    hdr_row(ws1, 53, ["Parameter", "Value", "Unit", "Status / Tag", "Source / Reference", "Notes"])
    sec_f = [
        ("Building typology & levels", "G+4 (5 × 3.5 m = 17.5 m)", "text", "PDF_BASELINE", "PDF p. 3 & phase2/building_spec.json", "Parapet +18.5 m; 40 flats (~8 flats/floor)", False, "@"),
        ("Net open RCC roof slab", 474.0, "m²", "ASSUMED_DESIGN", "phase2/calculations/rwh_calculations.json", "500 m² gross − 20 m² headroom − 6 m² OHT plinth", True, "#,##0.0"),
        ("IMD 1991–2020 annual rainfall", rwh["seasonal_rainfall_imd_mm"]["Annual_Total"], "mm/year", "VERIFIED_IMD_DATA", "IMD Climatological Normals (imd.gov.in)", "Coimbatore Airport/Obs.; NE monsoon Oct–Dec = 53.2%", True, "#,##0.0"),
        ("Overhead water tank (OHT)", rwh["storage_analysis"]["oht_capacity_L"], "L", "PDF_BASELINE", "PDF p. 3 example (3 × 2 × 1.5 m)", "10.0 h of 40-flat avg demand (vs 2.0 m demo TANK_CM)", True, "#,##0"),
        ("Underground RCC sump (near gate)", rwh["storage_analysis"]["sump_capacity_L"], "L", "ASSUMED_DESIGN", "phase2/building_spec.json (4 × 3 × 2.5 m)", "1.39 days of 40-flat avg demand; combined 39,000 L", True, "#,##0"),
        ("Green roof zone", rwh["roof_areas_m2"]["green_roof_zone"], "m²", "ASSUMED_DESIGN", "phase2/building_spec.json (8 × 5 m)", "Composite C = 0.768 if green roof C = 0.40", True, "#,##0.0"),
        ("Solar PV panel array (12 panels)", rwh["roof_areas_m2"]["solar_pv_panel_area"], "m²", "ASSUMED_DESIGN", "phase2/building_spec.json (11° South)", "Unshaded at 9 AM, 12 PM & 3 PM; ~4.8 kWp est.", True, "#,##0.0"),
        ("Phase 1 real Wokwi project URL", wokwi_url, "URL", "COMPLETE", "phase1/phase1/wokwi_link.txt.txt", "Simulation link saved; CSV log & screenshot pending", False, "@"),
    ]
    for offset, (p, v, u, tag, src, nt, is_in, nf) in enumerate(sec_f):
        rr = 54 + offset
        ws1.cell(rr, 1, p).font = F_BODY if is_in else F_BOLD
        cv = ws1.cell(rr, 2, v)
        cv.number_format = nf
        cv.font = F_INPUT if is_in else F_BOLD
        cv.fill = FILL_INPUT if is_in else FILL_WHITE
        cv.alignment = Alignment(horizontal="right" if nf != "@" else "left", vertical="center", wrap_text=True)
        ws1.cell(rr, 3, u).alignment = Alignment(horizontal="center", vertical="center")
        set_status(ws1.cell(rr, 4), tag)
        ws1.cell(rr, 5, src).font = F_NOTE
        ws1.cell(rr, 6, nt).font = F_NOTE
        for col in (1, 2, 3, 5, 6):
            ws1.cell(rr, col).border = B_CELL
            if col != 2:
                ws1.cell(rr, col).fill = FILL_ZEBRA if rr % 2 else FILL_WHITE
                ws1.cell(rr, col).alignment = Alignment(vertical="center", wrap_text=True, horizontal="center" if col == 3 else "left")
        ws1.row_dimensions[rr].height = 21

    # ==================== 2_Results_KPI_Table ====================
    ws2 = wb["2_Results_KPI_Table"]
    set_status(ws2["F10"], "ASSUMED_DESIGN")
    ws2["G10"].value = (
        "Uses 500.0 m² ASSUMED G+4 gross roof from Phase 2 (NOT FormIt survey): "
        "260,000 L/yr @ 650 mm PDF mid (12.04 d) | 247,400 L/yr @ 618.5 mm IMD normal (11.45 d)."
    )

    # Compact Phase 2 RWH & Storage summary table right below insight box (rows 27-33)
    section_bar(ws2, 27, 1, 7, "Phase 2 Integrated RWH & Storage Summary (Live Formulas Linked to Inputs)")
    hdr_row(ws2, 28, ["Scenario / System", "Roof Area (m²)", "Rainfall (mm/yr)", "Runoff (C)", "Yield / Capacity (L)", "Supply (days / hrs)", "Status / Tag"])
    p2_summary = [
        ("PDF Midpoint Baseline (Default KPI)", "='1_Inputs_Assumptions'!B27", "='1_Inputs_Assumptions'!B29", "='1_Inputs_Assumptions'!B31", "=B29*C29*D29", "=E29/'1_Inputs_Assumptions'!B10", "ASSUMED_DESIGN", "#,##0", "0.00\" days\""),
        ("IMD 1991–2020 Normal (Coimbatore)", "='1_Inputs_Assumptions'!B27", "='1_Inputs_Assumptions'!B56", "='1_Inputs_Assumptions'!B31", "=B30*C30*D30", "=E30/'1_Inputs_Assumptions'!B10", "VERIFIED_IMD_DATA", "#,##0", "0.00\" days\""),
        ("Net Open Slab @ PDF Midpoint", "='1_Inputs_Assumptions'!B55", "='1_Inputs_Assumptions'!B29", "='1_Inputs_Assumptions'!B31", "=B31*C31*D31", "=E31/'1_Inputs_Assumptions'!B10", "ASSUMED_DESIGN", "#,##0", "0.00\" days\""),
        ("Overhead Water Tank (OHT, 3×2×1.5 m)", "—", "—", "—", "='1_Inputs_Assumptions'!B57", "=(E32/'1_Inputs_Assumptions'!B10)*24", "PDF_BASELINE", "#,##0", "0.0\" hrs\""),
        ("Underground RCC Sump (4×3×2.5 m)", "—", "—", "—", "='1_Inputs_Assumptions'!B58", "=E33/'1_Inputs_Assumptions'!B10", "ASSUMED_DESIGN", "#,##0", "0.00\" days\""),
        ("Combined Building Water Storage", "—", "—", "—", "=E32+E33", "=E34/'1_Inputs_Assumptions'!B10", "CALCULATED", "#,##0", "0.00\" days\""),
    ]
    for idx, (nm, ra, rf, rc, yl, sd, tag, nfy, nfs) in enumerate(p2_summary, start=29):
        ws2.cell(idx, 1, nm).font = F_BOLD if idx in (29, 30, 34) else F_BODY
        c2 = ws2.cell(idx, 2, ra); c2.number_format = "#,##0.0"; c2.alignment = Alignment(horizontal="right" if str(ra).startswith("=") else "center")
        c3 = ws2.cell(idx, 3, rf); c3.number_format = "#,##0.0"; c3.alignment = Alignment(horizontal="right" if str(rf).startswith("=") else "center")
        c4 = ws2.cell(idx, 4, rc); c4.number_format = "0.00"; c4.alignment = Alignment(horizontal="right" if str(rc).startswith("=") else "center")
        c5 = ws2.cell(idx, 5, yl); c5.number_format = nfy; c5.alignment = Alignment(horizontal="right"); c5.font = F_BOLD
        c6 = ws2.cell(idx, 6, sd); c6.number_format = nfs; c6.alignment = Alignment(horizontal="right")
        set_status(ws2.cell(idx, 7), tag)
        for col in range(1, 7):
            ws2.cell(idx, col).border = B_CELL
            ws2.cell(idx, col).fill = FILL_HDR if idx == 34 else (FILL_ZEBRA if idx % 2 else FILL_WHITE)
        ws2.row_dimensions[idx].height = 20

    # ==================== 3_40Flat_Savings ====================
    ws3 = wb["3_40Flat_Savings"]
    set_status(ws3["H18"], "MODELED_ASSUMED")  # 500 m2 row in Table B
    ws3["A20"].value = (
        "NOTE: 500 m² (row 18) matches our Phase 2 ASSUMED G+4 design footprint (NOT FormIt-measured survey). "
        "Other rows (200–600 m²) show sensitivity. '1_Inputs_Assumptions'!B27 is now set to 500.0 m²."
    )

    # Table E: Monthly IMD 1991-2020 RWH Breakdown (rows 34-48)
    section_bar(ws3, 34, 1, 8, "E. Monthly Rainwater Harvesting Potential — Coimbatore IMD 1991–2020 Normals (500 m² Assumed Gross Roof, C = 0.80)")
    hdr_row(ws3, 35, [
        "Month", "Days", "IMD Rainfall\n(mm)", "Gross RWH\n(kL / mo)",
        "40-Flat Demand\n(kL / mo)", "Coverage\n(%)", "Supply Days\n(days)", "Tanker Value\n(INR)",
    ])
    for idx, mr in enumerate(monthly_rows, start=36):
        ws3.cell(idx, 1, mr["Month"]).font = F_BOLD
        ws3.cell(idx, 1).alignment = Alignment(horizontal="center")
        ws3.cell(idx, 2, int(mr["Days"])).alignment = Alignment(horizontal="center")
        c_rain = ws3.cell(idx, 3, float(mr["IMD_Rainfall_mm"]))
        c_rain.number_format = "0.0"; c_rain.font = F_INPUT; c_rain.fill = FILL_INPUT; c_rain.alignment = Alignment(horizontal="right")
        c_rwh = ws3.cell(idx, 4, f"='1_Inputs_Assumptions'!$B$27*C{idx}*'1_Inputs_Assumptions'!$B$31/1000")
        c_rwh.number_format = "0.00"; c_rwh.alignment = Alignment(horizontal="right"); c_rwh.font = F_BOLD
        c_dem = ws3.cell(idx, 5, f"=B{idx}*'1_Inputs_Assumptions'!$B$10/1000")
        c_dem.number_format = "#,##0.0"; c_dem.alignment = Alignment(horizontal="right")
        c_cov = ws3.cell(idx, 6, f"=D{idx}/E{idx}")
        c_cov.number_format = "0.00%"; c_cov.alignment = Alignment(horizontal="right")
        c_day = ws3.cell(idx, 7, f"=D{idx}*1000/'1_Inputs_Assumptions'!$B$10")
        c_day.number_format = "0.00"; c_day.alignment = Alignment(horizontal="right")
        c_inr = ws3.cell(idx, 8, f"=D{idx}*1000*'1_Inputs_Assumptions'!$B$21")
        c_inr.number_format = "₹#,##0"; c_inr.alignment = Alignment(horizontal="right")
        for col in (1, 2, 4, 5, 6, 7, 8):
            ws3.cell(idx, col).border = B_CELL
            ws3.cell(idx, col).fill = FILL_HDR if mr["Month"] in ("Oct", "Nov") else (FILL_ZEBRA if idx % 2 else FILL_WHITE)
        c_rain.border = B_CELL
        ws3.row_dimensions[idx].height = 19

    # Total row (row 48)
    ws3.cell(48, 1, "Annual Total").font = F_BOLD
    ws3.cell(48, 2, "=SUM(B36:B47)").alignment = Alignment(horizontal="center")
    ws3.cell(48, 3, "=SUM(C36:C47)").number_format = "0.0"
    ws3.cell(48, 4, "=SUM(D36:D47)").number_format = "0.00"
    ws3.cell(48, 5, "=SUM(E36:E47)").number_format = "#,##0.0"
    ws3.cell(48, 6, "=D48/E48").number_format = "0.00%"
    ws3.cell(48, 7, "=SUM(G36:G47)").number_format = "0.00"
    ws3.cell(48, 8, "=SUM(H36:H47)").number_format = "₹#,##0"
    for col in range(1, 9):
        cell = ws3.cell(48, col)
        cell.font = F_BOLD
        cell.fill = FILL_HDR
        cell.border = B_HDR
        if col >= 3:
            cell.alignment = Alignment(horizontal="right", vertical="center")
    ws3.row_dimensions[48].height = 22

    # ==================== 4_Wokwi_Log_Placeholder ====================
    ws4 = wb["4_Wokwi_Log_Placeholder"]
    ws4["A2"].value = (
        f"Real Wokwi link saved: {wokwi_url}  •  aquaguard_log.csv NOT YET PRESENT (0 fabricated rows — paste real Serial Monitor CSV at Row 12)."
    )

    # ==================== 7_Charts ====================
    ws7 = wb["7_Charts"]
    # Update Chart 3 title to reflect 500 m2 assumed Phase 2 design
    if len(ws7._charts) >= 3:
        ws7._charts[2].title = "RWH Supply Days vs Roof Area (500 m² Modeled Assumed Design)"
    # Add Chart 6 ONLY if not already present (idempotent!)
    if len(ws7._charts) < 6:
        c6 = BarChart()
        c6.type = "col"
        c6.style = 10
        c6.title = "Monthly RWH Yield — Coimbatore IMD 1991–2020 (kL/mo, 500 m²)"
        c6.y_axis.title = "Harvested Rainwater (kL / month)"
        cats6 = Reference(ws3, min_col=1, min_row=36, max_row=47)
        data6 = Reference(ws3, min_col=4, min_row=35, max_row=47)
        c6.add_data(data6, titles_from_data=True)
        c6.set_categories(cats6)
        c6.legend = None
        c6.series[0].graphicalProperties.solidFill = "0EA5E9"
        c6.width = 18
        c6.height = 9.5
        ws7.add_chart(c6, "E61")

    wb.save(XLSX_PATH)
    print(f"[SAVED] Updated Excel workbook: {XLSX_PATH.relative_to(ROOT_DIR)} ({XLSX_PATH.stat().st_size:,} bytes)")
    print(f"[INFO] Integrated Phase 2 (500 m2 assumed, 618.5 mm IMD, 9 kL OHT, 30 kL Sump) + Wokwi URL: {wokwi_url}")
    print("[INFO] Zero Phase 1 sensor readings fabricated (4_Wokwi_Log_Placeholder remains 0 rows).")


if __name__ == "__main__":
    main()
