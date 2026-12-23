"""Verify integrated Phase 4 Excel workbook (cached Excel-COM values, zero errors)."""

from __future__ import annotations

import csv
import mimetypes
from pathlib import Path

mimetypes._winreg = None
mimetypes.MimeTypes.read_windows_registry = lambda self, strict=True: None

from openpyxl import load_workbook

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
XLSX_PATH = ROOT_DIR / "phase4" / "AquaGuard_Phase4_Analysis.xlsx"
OSM_CSV = ROOT_DIR / "data" / "coimbatore_water_infrastructure.csv"
ERROR_TOKS = ("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "Err:")


def main() -> None:
    wb_v = load_workbook(XLSX_PATH, data_only=True)
    wb_f = load_workbook(XLSX_PATH, data_only=False)

    errs = []
    fcnt = 0
    for sn in wb_v.sheetnames:
        ws_v, ws_f = wb_v[sn], wb_f[sn]
        for row in ws_f.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("="):
                    fcnt += 1
                    cv = ws_v[c.coordinate].value
                    if cv is None:
                        errs.append(f"{sn}!{c.coordinate} cached=None ({c.value})")
                    elif isinstance(cv, str) and any(t in cv for t in ERROR_TOKS):
                        errs.append(f"{sn}!{c.coordinate} error={cv} ({c.value})")
        for row in ws_v.iter_rows():
            for c in row:
                if isinstance(c.value, str) and any(t in c.value for t in ERROR_TOKS):
                    errs.append(f"{sn}!{c.coordinate} error_val={c.value}")

    assert not errs, "Formula errors found:\n" + "\n".join(errs)
    n_charts = len(wb_f["7_Charts"]._charts)
    print(f"[PASS] Sheets ({len(wb_v.sheetnames)}): {wb_v.sheetnames}")
    print(f"[PASS] Live Excel formulas verified: {fcnt} formulas, ZERO errors, ZERO uncached None!")
    print(f"[PASS] Native embedded charts on '7_Charts': {n_charts}")

    inp = wb_v["1_Inputs_Assumptions"]
    kpi = wb_v["2_Results_KPI_Table"]
    sav = wb_v["3_40Flat_Savings"]
    w4 = wb_v["4_Wokwi_Log_Placeholder"]
    roi = wb_v["5_Cost_ROI_Plan"]
    osm = wb_v["6_Phase3_OSM_Data"]

    # Check exact Phase 2 match
    assert inp["B27"].value == 500.0
    assert inp["D27"].value == "ASSUMED_DESIGN"
    assert inp["B29"].value == 650
    assert abs(inp["B31"].value - 0.80) < 1e-6
    assert abs(kpi["C10"].value - 260000.0) < 1e-3
    assert abs(inp["B56"].value - 618.5) < 1e-6
    assert abs(kpi["E30"].value - 247400.0) < 1e-3
    assert abs(kpi["E31"].value - 246480.0) < 1e-3
    assert inp["B57"].value == 9000
    assert inp["B58"].value == 30000
    assert kpi["E34"].value == 39000
    assert abs(sav["C48"].value - 618.5) < 1e-6
    assert abs(sav["D48"].value - 247.4) < 1e-3
    assert w4["B6"].value == 0

    with OSM_CSV.open("r", encoding="utf-8") as f:
        csv_ids = {r["osm_id"] for r in csv.DictReader(f)}
    xlsx_ids = {osm.cell(r, 1).value for r in range(6, 51)}
    assert xlsx_ids == csv_ids and osm["B60"].value == 45

    print("\n=== VERIFIED INTEGRATED EXCEL RESULTS ===")
    print(f"Building / Roof (ASSUMED_DESIGN): {inp['B54'].value} | Gross={inp['B27'].value:.1f} m² | Net={inp['B55'].value:.1f} m²")
    print(f"RWH PDF Midpoint (650 mm, C=0.80): {kpi['C10'].value:,.0f} L/yr ({kpi['E10'].value:.2f} days)")
    print(f"RWH IMD Normal (618.5 mm, C=0.80): {kpi['E30'].value:,.0f} L/yr ({kpi['F30'].value:.2f} days)")
    print(f"RWH Net 474 m² (650 mm, C=0.80):   {kpi['E31'].value:,.0f} L/yr ({kpi['F31'].value:.2f} days)")
    print(f"Monthly IMD Sum (Sheet 3):         {sav['C48'].value:.1f} mm | {sav['D48'].value:.2f} kL/yr | {sav['G48'].value:.2f} d | INR {sav['H48'].value:,.0f}/yr")
    print(f"Storage (OHT + Sump):              {kpi['E32'].value:,.0f} L + {kpi['E33'].value:,.0f} L = {kpi['E34'].value:,.0f} L ({kpi['F34'].value:.2f} days)")
    print(f"Overflow saved (PDF 30 L/min):     {kpi['D6'].value:.1f} L/day ({kpi['E6'].value:,.0f} L/yr) | INR {kpi['E16'].value:,.2f}/yr")
    print(f"CapEx / OpEx / Payback (PDF base): INR {roi['D15'].value:,.0f} / INR {roi['D16'].value:,.0f}/yr / {roi['D20'].value:.2f} yrs")
    print(f"Phase 1 Wokwi CSV rows:            {w4['B6'].value} (ZERO fabricated readings)")
    print(f"Phase 1 real Wokwi link:           {inp['B61'].value}")
    print(f"Phase 3 OSM verified count:        {osm['B60'].value} | Nearest: {osm['G54'].value:.2f} km ({osm['H54'].value})")
    print("\nALL INTEGRATED D4 EXCEL VERIFICATION CHECKS PASSED!")


if __name__ == "__main__":
    main()
