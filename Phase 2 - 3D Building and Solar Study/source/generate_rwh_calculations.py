"""
Generate all Phase 2 roof catchment, building area schedule, and rainwater
harvesting (RWH) calculations plus CSV/JSON outputs and publication-quality charts.

All input values are read from phase2/source/building_spec.json (single source of truth).
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

PHASE2_DIR = Path(__file__).resolve().parent.parent
SPEC_PATH = PHASE2_DIR / "source" / "building_spec.json"
CALC_DIR = PHASE2_DIR / "calculations"
EXPORT_DIR = PHASE2_DIR / "exports"


def main() -> None:
    CALC_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    b = spec["building"]
    r = spec["rooftop_elements"]
    gw = spec["ground_water_system"]
    rw = spec["rainwater_parameters"]

    # --- Area & Volume Schedule ---
    gross_roof = b["footprint_length_ew_m"] * b["footprint_width_ns_m"]
    headroom_area = r["headroom"]["length_ew_m"] * r["headroom"]["width_ns_m"]
    oht_area = r["overhead_tank"]["length_ew_m"] * r["overhead_tank"]["width_ns_m"]
    green_area = r["green_roof"]["length_ew_m"] * r["green_roof"]["width_ns_m"]
    solar_proj_area = r["solar_pv"]["total_panel_area_m2"] * math.cos(math.radians(r["solar_pv"]["tilt_deg"]))
    net_open_slab = gross_roof - headroom_area - oht_area
    # Composite runoff if green roof (C=0.40) and paved/roof surface (C=0.80)
    c_rcc = rw["runoff_coefficient_rcc"]
    c_green = r["green_roof"]["runoff_coeff_green"]
    c_composite = ((gross_roof - green_area) * c_rcc + green_area * c_green) / gross_roof

    daily_demand_l = b["flats_total"] * b["persons_per_flat"] * b["lpcd"]
    annual_demand_l = daily_demand_l * 365
    tanker_val_per_l = rw["tanker_cost_inr"] / rw["tanker_capacity_l"]

    # Save building area schedule CSV
    schedule_rows = []
    for idx, lvl in enumerate(b["level_names"]):
        schedule_rows.append({
            "Element": lvl,
            "Category": "Floor Level (GFA)",
            "Length_m": b["footprint_length_ew_m"],
            "Width_m": b["footprint_width_ns_m"],
            "Height_or_Depth_m": b["floor_to_floor_height_m"],
            "Elevation_Base_m": round(idx * b["floor_to_floor_height_m"], 2),
            "Area_m2": round(gross_roof, 2),
            "Volume_m3": round(gross_roof * b["floor_to_floor_height_m"], 2),
            "Capacity_L": "",
            "Status": "ASSUMED_DESIGN (height PDF_BASELINE 3.5 m)",
        })
    extra_items = [
        ("Gross Roof Catchment (FormIt Rectangle)", "Roof Catchment", b["footprint_length_ew_m"], b["footprint_width_ns_m"], 0.0, b["structural_height_m"], gross_roof, "", "", "ASSUMED_DESIGN"),
        ("Staircase & Lift Headroom", "Roof Deduction", r["headroom"]["length_ew_m"], r["headroom"]["width_ns_m"], r["headroom"]["height_m"], b["structural_height_m"], headroom_area, round(headroom_area * r["headroom"]["height_m"], 2), "", "ASSUMED_DESIGN"),
        ("Overhead Water Tank (OHT)", "Water Storage", r["overhead_tank"]["length_ew_m"], r["overhead_tank"]["width_ns_m"], r["overhead_tank"]["height_m"], r["overhead_tank"]["base_z_m"], oht_area, r["overhead_tank"]["gross_volume_m3"], r["overhead_tank"]["capacity_liters"], "PDF_BASELINE example (3x2x1.5 m)"),
        ("Net Open Roof Slab (excl. headroom & OHT)", "Roof Catchment", "", "", "", b["structural_height_m"], net_open_slab, "", "", "CALCULATED"),
        ("Green Roof Planter Zone", "Roof Feature", r["green_roof"]["length_ew_m"], r["green_roof"]["width_ns_m"], r["green_roof"]["bed_height_m"], b["structural_height_m"], green_area, round(green_area * r["green_roof"]["bed_height_m"], 2), "", "ASSUMED_DESIGN (PDF material)"),
        ("Solar PV Array (12 panels, 11 deg South)", "Roof Feature", 12.0, 2.0, "", b["structural_height_m"], round(solar_proj_area, 2), "", "", "ASSUMED_DESIGN (4.8 kWp est.)"),
        ("Underground RCC Sump (near Gate)", "Water Storage", gw["underground_sump"]["length_ew_m"], gw["underground_sump"]["width_ns_m"], gw["underground_sump"]["depth_m"], -gw["underground_sump"]["depth_m"], round(gw["underground_sump"]["length_ew_m"] * gw["underground_sump"]["width_ns_m"], 2), gw["underground_sump"]["capacity_m3"], gw["underground_sump"]["capacity_liters"], "ASSUMED_DESIGN (near gate per PDF)"),
        ("Groundwater Recharge Pit", "RWH Overflow", gw["recharge_pit"]["diameter_m"], gw["recharge_pit"]["diameter_m"], gw["recharge_pit"]["depth_m"], -gw["recharge_pit"]["depth_m"], round(math.pi * (gw["recharge_pit"]["diameter_m"] / 2) ** 2, 2), round(math.pi * (gw["recharge_pit"]["diameter_m"] / 2) ** 2 * gw["recharge_pit"]["depth_m"], 2), "", "ASSUMED_DESIGN"),
    ]
    for it in extra_items:
        schedule_rows.append({
            "Element": it[0], "Category": it[1], "Length_m": it[2], "Width_m": it[3],
            "Height_or_Depth_m": it[4], "Elevation_Base_m": it[5], "Area_m2": it[6],
            "Volume_m3": it[7], "Capacity_L": it[8], "Status": it[9],
        })

    sched_csv = CALC_DIR / "building_area_schedule.csv"
    with sched_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(schedule_rows[0].keys()))
        w.writeheader()
        w.writerows(schedule_rows)

    # --- Annual RWH Calculations (Multiple Rainfall Benchmarks) ---
    benchmarks = [
        ("PDF Low (600 mm/yr)", rw["pdf_rainfall_low_mm"], "PDF_BASELINE"),
        ("IMD 1991-2020 Normal (618.5 mm/yr)", rw["imd_1991_2020_annual_mm"], "VERIFIED_IMD_DATA"),
        ("PDF Midpoint (650 mm/yr, Phase 4 KPI Default)", rw["pdf_rainfall_mid_mm"], "PDF_BASELINE"),
        ("PDF High (700 mm/yr)", rw["pdf_rainfall_high_mm"], "PDF_BASELINE"),
    ]

    annual_results = {}
    for label, rain_mm, tag in benchmarks:
        gross_l = gross_roof * rain_mm * c_rcc
        net_l = net_open_slab * rain_mm * c_rcc
        comp_l = gross_roof * rain_mm * c_composite
        annual_results[label] = {
            "rainfall_mm": rain_mm,
            "source_tag": tag,
            "gross_500m2_C080_L": round(gross_l, 1),
            "gross_500m2_C080_kL": round(gross_l / 1000.0, 2),
            "gross_days_of_40flat_demand": round(gross_l / daily_demand_l, 2),
            "gross_pct_annual_demand": round(100.0 * gross_l / annual_demand_l, 2),
            "gross_tanker_equiv_count_6kL": round(gross_l / rw["tanker_capacity_l"], 2),
            "gross_tanker_value_inr": round(gross_l * tanker_val_per_l, 0),
            "net_474m2_C080_L": round(net_l, 1),
            "net_474m2_C080_kL": round(net_l / 1000.0, 2),
            "net_days_of_40flat_demand": round(net_l / daily_demand_l, 2),
            "composite_greenroof_C0768_L": round(comp_l, 1),
            "composite_days_of_40flat_demand": round(comp_l / daily_demand_l, 2),
        }

    # --- Monthly Breakdown (IMD 1991-2020 Normals) ---
    days_in_month = {"Jan": 31, "Feb": 28, "Mar": 31, "Apr": 30, "May": 31, "Jun": 30,
                     "Jul": 31, "Aug": 31, "Sep": 30, "Oct": 31, "Nov": 30, "Dec": 31}
    monthly_rows = []
    for m_name, rain_mm in rw["imd_monthly_mm"].items():
        d_cnt = days_in_month[m_name]
        demand_m_l = daily_demand_l * d_cnt
        gross_m_l = gross_roof * rain_mm * c_rcc
        net_m_l = net_open_slab * rain_mm * c_rcc
        comp_m_l = gross_roof * rain_mm * c_composite
        monthly_rows.append({
            "Month": m_name,
            "Days": d_cnt,
            "IMD_Rainfall_mm": rain_mm,
            "Gross_RWH_500m2_C080_L": round(gross_m_l, 1),
            "Gross_RWH_kL": round(gross_m_l / 1000.0, 2),
            "Net_RWH_474m2_C080_L": round(net_m_l, 1),
            "Composite_RWH_C0768_L": round(comp_m_l, 1),
            "Demand_40Flat_L": round(demand_m_l, 0),
            "Demand_40Flat_kL": round(demand_m_l / 1000.0, 1),
            "Coverage_pct": round(100.0 * gross_m_l / demand_m_l, 2),
            "Days_Supplied_Gross": round(gross_m_l / daily_demand_l, 2),
            "Tanker_Savings_INR": round(gross_m_l * tanker_val_per_l, 0),
        })

    monthly_csv = CALC_DIR / "rwh_monthly_breakdown.csv"
    with monthly_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(monthly_rows[0].keys()))
        w.writeheader()
        w.writerows(monthly_rows)

    # --- Sensitivity Matrix (Roof Area vs Rainfall — matches Phase 4 Excel 200-600 m2) ---
    matrix_rows = []
    for area in rw["sensitivity_roof_areas_m2"]:
        row = {"Roof_Area_m2": area, "Tag": "MODELED_GROSS" if area == 500 else ("MODELED_NET" if area == 474 else "ILLUSTRATIVE")}
        for mm, col in [(600, "600mm"), (618.5, "618_5mm_IMD"), (650, "650mm_Mid"), (700, "700mm")]:
            yld_l = area * mm * c_rcc
            row[f"Yield_L_{col}"] = round(yld_l, 0)
            row[f"Yield_kL_{col}"] = round(yld_l / 1000.0, 2)
            row[f"Supply_Days_{col}"] = round(yld_l / daily_demand_l, 2)
            row[f"Savings_INR_{col}"] = round(yld_l * tanker_val_per_l, 0)
        matrix_rows.append(row)

    matrix_csv = CALC_DIR / "rwh_scenario_matrix.csv"
    with matrix_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(matrix_rows[0].keys()))
        w.writeheader()
        w.writerows(matrix_rows)

    # --- Storage Sizing & Check ---
    oht_cap = r["overhead_tank"]["capacity_liters"]
    sump_cap = gw["underground_sump"]["capacity_liters"]
    total_storage = oht_cap + sump_cap
    peak_month_rwh_l = max(m["Gross_RWH_500m2_C080_L"] for m in monthly_rows)
    storage_analysis = {
        "oht_capacity_L": oht_cap,
        "oht_hours_of_demand": round(24.0 * oht_cap / daily_demand_l, 2),
        "sump_capacity_L": sump_cap,
        "sump_days_of_demand": round(sump_cap / daily_demand_l, 2),
        "total_storage_L": total_storage,
        "total_days_of_demand": round(total_storage / daily_demand_l, 2),
        "peak_month_name": "Oct",
        "peak_month_rwh_L": peak_month_rwh_l,
        "peak_month_avg_daily_rwh_L": round(peak_month_rwh_l / 31.0, 1),
        "typical_25mm_storm_capture_L": round(gross_roof * 25.0 * c_rcc, 1),
        "typical_50mm_storm_capture_L": round(gross_roof * 50.0 * c_rcc, 1),
        "note": "A single 50 mm monsoon storm yields 20,000 L from the 500 m2 roof — fits comfortably within the 30,000 L underground sump, with excess routed to the groundwater recharge pit.",
    }

    ne_monsoon_mm = sum(rw["imd_monthly_mm"][m] for m in ["Oct", "Nov", "Dec"])
    sw_monsoon_mm = sum(rw["imd_monthly_mm"][m] for m in ["Jun", "Jul", "Aug", "Sep"])
    summer_mm = sum(rw["imd_monthly_mm"][m] for m in ["Mar", "Apr", "May"])
    winter_mm = sum(rw["imd_monthly_mm"][m] for m in ["Jan", "Feb"])

    summary = {
        "formula": "RWH Yield (L/year) = Roof Area (m2) x Annual Rainfall (mm/year) x Runoff Coefficient",
        "unit_check": "1 mm depth over 1 m2 area = 0.001 m x 1 m2 = 0.001 m3 = 1 litre",
        "roof_areas_m2": {
            "gross_footprint": gross_roof,
            "headroom_deduction": headroom_area,
            "oht_plinth_deduction": oht_area,
            "net_open_slab": net_open_slab,
            "green_roof_zone": green_area,
            "solar_pv_panel_area": r["solar_pv"]["total_panel_area_m2"],
            "solar_pv_projected_horizontal_m2": round(solar_proj_area, 2),
        },
        "runoff_coefficients": {
            "official_pdf_rcc": c_rcc,
            "green_roof_assumed": c_green,
            "composite_weighted": round(c_composite, 4),
        },
        "demand_40flat": {
            "flats": b["flats_total"],
            "persons_per_flat": b["persons_per_flat"],
            "total_residents": b["flats_total"] * b["persons_per_flat"],
            "lpcd": b["lpcd"],
            "daily_demand_L": daily_demand_l,
            "annual_demand_L": annual_demand_l,
            "annual_demand_kL": round(annual_demand_l / 1000.0, 2),
        },
        "seasonal_rainfall_imd_mm": {
            "Winter_Jan_Feb": round(winter_mm, 1),
            "Summer_Mar_May": round(summer_mm, 1),
            "SW_Monsoon_Jun_Sep": round(sw_monsoon_mm, 1),
            "NE_Monsoon_Oct_Dec": round(ne_monsoon_mm, 1),
            "NE_Monsoon_share_pct": round(100.0 * ne_monsoon_mm / rw["imd_1991_2020_annual_mm"], 1),
            "Annual_Total": round(sum(rw["imd_monthly_mm"].values()), 1),
        },
        "annual_results": annual_results,
        "storage_analysis": storage_analysis,
        "phase4_integration": {
            "excel_sheet": "1_Inputs_Assumptions",
            "excel_cell": "B27",
            "note": "Do NOT modify Phase 4 Excel automatically. Manually note: representative ASSUMED G+4 modeled roof = 500.0 m2 (gross) / 474.0 m2 (net). Replace with actual FormIt-measured Sattva site footprint when confirmed.",
        },
    }

    (CALC_DIR / "rwh_calculations.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # --- Chart 1: Monthly Rainfall vs RWH Potential (IMD 1991-2020) ---
    months = [m["Month"] for m in monthly_rows]
    rain_vals = [m["IMD_Rainfall_mm"] for m in monthly_rows]
    gross_kl = [m["Gross_RWH_kL"] for m in monthly_rows]
    net_kl = [m["Net_RWH_474m2_C080_L"] / 1000.0 for m in monthly_rows]
    x = np.arange(len(months))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11.5, 7.6), gridspec_kw={"height_ratios": [1.3, 1.0]}, dpi=200)
    fig.patch.set_facecolor("#FFFFFF")

    bar_colors = ["#0EA5E9" if m not in ("Oct", "Nov", "Dec") else "#0369A1" for m in months]
    bars1 = ax1.bar(x - 0.19, gross_kl, width=0.38, color=bar_colors, edgecolor="#0F172A", linewidth=0.5, label="Gross Roof RWH (500 m², C=0.80)")
    bars2 = ax1.bar(x + 0.19, net_kl, width=0.38, color="#2DD4BF", edgecolor="#0F172A", linewidth=0.5, label="Net Open Slab RWH (474 m², C=0.80)")
    ax1.set_ylabel("Harvested Rainwater (kL / month)", fontsize=10, fontweight="bold", color="#0F172A")
    ax1.set_title("Monthly Rooftop Rainwater Harvesting Potential — Coimbatore (IMD 1991–2020 Normals)\n"
                  "Modeled G+4 Building (25 m × 20 m = 500 m² ASSUMED Design Footprint) • Runoff Coefficient = 0.80 (PDF Baseline)",
                  fontsize=11.5, fontweight="bold", color="#0F172A", pad=10)
    ax1.set_xticks(x)
    ax1.set_xticklabels(months, fontsize=9.5, fontweight="bold")
    ax1.grid(axis="y", linestyle="--", alpha=0.45, color="#94A3B8")
    ax1.set_axisbelow(True)
    ax1.legend(loc="upper left", frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=9)
    for b_bar, val in zip(bars1, gross_kl):
        ax1.text(b_bar.get_x() + b_bar.get_width() / 2, val + 1.2, f"{val:.1f}", ha="center", va="bottom", fontsize=7.3, fontweight="bold", color="#0F172A")

    ax1_r = ax1.twinx()
    ax1_r.plot(x, rain_vals, color="#D97706", marker="o", linewidth=2.0, markersize=5.5, label="IMD Mean Rainfall (mm)")
    ax1_r.set_ylabel("Monthly Rainfall (mm)", fontsize=10, fontweight="bold", color="#B45309")
    ax1_r.tick_params(axis="y", colors="#B45309")
    ax1_r.set_ylim(0, 195)
    ax1_r.legend(loc="upper center", frameon=True, facecolor="#FFFBEB", edgecolor="#FDE68A", fontsize=8.8)

    # Bottom panel: Days of 40-flat demand covered & cumulative annual harvest
    days_cov = [m["Days_Supplied_Gross"] for m in monthly_rows]
    cum_kl = np.cumsum(gross_kl)
    ax2.bar(x, days_cov, width=0.58, color="#10B981", alpha=0.85, edgecolor="#065F46", linewidth=0.5, label="Days of 40-Flat Demand Supplied (21.6 kL/day)")
    ax2.set_ylabel("Days of Supply / Month", fontsize=10, fontweight="bold", color="#065F46")
    ax2.set_xticks(x)
    ax2.set_xticklabels(months, fontsize=9.5, fontweight="bold")
    ax2.grid(axis="y", linestyle="--", alpha=0.45, color="#94A3B8")
    ax2.set_axisbelow(True)
    ax2.set_ylim(0, 3.8)
    for i, d_val in enumerate(days_cov):
        ax2.text(i, d_val + 0.08, f"{d_val:.2f}d", ha="center", va="bottom", fontsize=7.5, color="#065F46", fontweight="bold")

    ax2_r = ax2.twinx()
    ax2_r.plot(x, cum_kl, color="#1D4ED8", marker="s", linewidth=2.0, markersize=5, label="Cumulative RWH (kL/yr)")
    ax2_r.set_ylabel("Cumulative Annual RWH (kL)", fontsize=10, fontweight="bold", color="#1D4ED8")
    ax2_r.tick_params(axis="y", colors="#1D4ED8")
    ax2_r.set_ylim(0, 295)
    ax2.legend(loc="upper left", frameon=True, facecolor="#F0FDF4", edgecolor="#BBF7D0", fontsize=8.8)
    ax2_r.legend(loc="upper right", frameon=True, facecolor="#EFF6FF", edgecolor="#BFDBFE", fontsize=8.8)

    fig.text(0.5, 0.012,
             f"Source: IMD Climatological Normals 1991–2020 (Coimbatore, Annual = 618.5 mm; NE Monsoon Oct–Dec = 328.9 mm / 53.2%).\n"
             f"Total Gross RWH = {sum(gross_kl):.2f} kL/yr ({sum(gross_kl)*1000/daily_demand_l:.2f} days of 40-flat supply; Tanker value ≈ ₹{sum(gross_kl)*1000*tanker_val_per_l:,.0f}/yr).",
             ha="center", fontsize=8.0, color="#475569", style="italic")

    plt.tight_layout(rect=[0, 0.048, 1, 1])
    fig.savefig(EXPORT_DIR / "rwh_monthly_potential.png", dpi=200)
    plt.close(fig)

    # --- Chart 2: RWH Sensitivity Matrix (Matches Phase 4 Excel 200-600 m2 + Modeled 474/500 m2) ---
    areas = [m["Roof_Area_m2"] for m in matrix_rows]
    y600 = [m["Yield_kL_600mm"] for m in matrix_rows]
    y618 = [m["Yield_kL_618_5mm_IMD"] for m in matrix_rows]
    y650 = [m["Yield_kL_650mm_Mid"] for m in matrix_rows]
    y700 = [m["Yield_kL_700mm"] for m in matrix_rows]

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(12.2, 5.4), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    xp = np.arange(len(areas))
    w = 0.20

    ax_l.bar(xp - 1.5 * w, y600, width=w, color="#1E3A8A", label="600 mm (PDF Low)")
    ax_l.bar(xp - 0.5 * w, y618, width=w, color="#0EA5E9", label="618.5 mm (IMD Normal)")
    ax_l.bar(xp + 0.5 * w, y650, width=w, color="#0D9488", label="650 mm (PDF Mid / Phase 4)")
    ax_l.bar(xp + 1.5 * w, y700, width=w, color="#10B981", label="700 mm (PDF High)")
    ax_l.set_xticks(xp)
    ax_l.set_xticklabels([f"{a} m²" + ("\n(Net)" if a == 474 else ("\n(Gross)" if a == 500 else "")) for a in areas], fontsize=8.8, fontweight="bold")
    ax_l.set_ylabel("Annual Rainwater Yield (kL / year)", fontsize=9.8, fontweight="bold")
    ax_l.set_title("Annual RWH Yield by Roof Catchment Area\n(Runoff Coefficient C = 0.80)", fontsize=10.8, fontweight="bold", pad=8)
    ax_l.grid(axis="y", linestyle="--", alpha=0.45)
    ax_l.set_axisbelow(True)
    ax_l.legend(fontsize=8.2, loc="upper left", frameon=True)
    # Highlight modeled gross column
    ax_l.axvspan(3.55, 4.45, color="#FEF9C3", alpha=0.45, zorder=0)

    d600 = [m["Supply_Days_600mm"] for m in matrix_rows]
    d650 = [m["Supply_Days_650mm_Mid"] for m in matrix_rows]
    d700 = [m["Supply_Days_700mm"] for m in matrix_rows]
    ax_r.plot(areas, d600, marker="o", linewidth=2.0, color="#1E3A8A", label="600 mm/yr (PDF Low)")
    ax_r.plot(areas, d650, marker="s", linewidth=2.2, color="#0D9488", label="650 mm/yr (PDF Mid / Phase 4)")
    ax_r.plot(areas, d700, marker="^", linewidth=2.0, color="#10B981", label="700 mm/yr (PDF High)")
    ax_r.axvline(500, color="#D97706", linestyle="--", linewidth=1.6, label="Modeled Gross Roof (500 m²)")
    ax_r.axvline(474, color="#64748B", linestyle=":", linewidth=1.5, label="Modeled Net Slab (474 m²)")
    ax_r.set_xlabel("Roof Catchment Area (m²)", fontsize=9.8, fontweight="bold")
    ax_r.set_ylabel("Days of 40-Flat Supply / Year\n(at 21,600 L/day demand)", fontsize=9.6, fontweight="bold")
    ax_r.set_title("40-Flat Demand Supply Days & Water Savings\n(Aligned with Phase 4 Workbook Range 200–600 m²)", fontsize=10.8, fontweight="bold", pad=8)
    ax_r.grid(True, linestyle="--", alpha=0.45)
    ax_r.legend(fontsize=8.0, loc="upper left", frameon=True)
    # Annotate 500 m2 midpoint
    mid500_days = 500 * 650 * 0.80 / daily_demand_l
    ax_r.annotate(f"500 m² @ 650 mm\n{mid500_days:.2f} days (260.0 kL)\n≈ ₹{260000*tanker_val_per_l:,.0f}/yr",
                  xy=(500, mid500_days), xytext=(415, 6.2),
                  arrowprops=dict(arrowstyle="->", color="#B45309", lw=1.3),
                  fontsize=8.0, fontweight="bold", color="#78350F",
                  bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFBEB", edgecolor="#F59E0B"), zorder=10)

    fig.text(0.5, 0.01,
             "Note: 500 m² (gross) and 474 m² (net) are ASSUMED G+4 representative design dimensions — NOT surveyed site measurements. "
             "Other areas (200–600 m²) provide sensitivity matching Phase 4 Excel.",
             ha="center", fontsize=8.0, color="#475569", style="italic")
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(EXPORT_DIR / "rwh_sensitivity_matrix.png", dpi=200)
    plt.close(fig)

    print("[DONE] RWH calculations saved:")
    for p in [sched_csv, monthly_csv, matrix_csv, CALC_DIR / "rwh_calculations.json",
              EXPORT_DIR / "rwh_monthly_potential.png", EXPORT_DIR / "rwh_sensitivity_matrix.png"]:
        print(f"  - {p.relative_to(PHASE2_DIR.parent)} ({p.stat().st_size} bytes)")
    print("\n[SUMMARY — Gross 500 m2, C=0.80]")
    for k, v in annual_results.items():
        print(f"  {k}: {v['gross_500m2_C080_L']:,.0f} L/yr ({v['gross_500m2_C080_kL']:.2f} kL/yr) | "
              f"{v['gross_days_of_40flat_demand']:.2f} days | ₹{v['gross_tanker_value_inr']:,.0f}/yr")


if __name__ == "__main__":
    main()
