"""
Generate high-DPI PNG reference charts matching the Excel-evaluated values in
phase4/AquaGuard_Phase4_Analysis.xlsx (for visual preview and future D5 PDF report).
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from openpyxl import load_workbook

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
PHASE4_DIR = ROOT_DIR / "phase4"
CHARTS_DIR = PHASE4_DIR / "charts"
XLSX_PATH = PHASE4_DIR / "AquaGuard_Phase4_Analysis.xlsx"

# Clean light report palette
BG = "#FFFFFF"
NAVY = "#0F172A"
MUTED = "#475569"
GRID = "#E2E8F0"


def style_ax(ax) -> None:
    ax.set_facecolor(BG)
    ax.grid(axis="y", color=GRID, linestyle="--", linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.tick_params(colors=MUTED, labelsize=9)


def main() -> int:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    wb = load_workbook(XLSX_PATH, data_only=True)
    kpi = wb["2_Results_KPI_Table"]
    sav = wb["3_40Flat_Savings"]
    osm = wb["6_Phase3_OSM_Data"]

    # 1. Daily Overflow Comparison
    fig, ax = plt.subplots(figsize=(6.8, 4.2), dpi=200, facecolor=BG)
    style_ax(ax)
    labels = ["Manual Pump\n(PDF 10 min @ 30 L/min)", "AquaGuard\n(Stops at 95%)"]
    vals = [kpi["B6"].value, kpi["C6"].value]
    bars = ax.bar(labels, vals, color=["#EF4444", "#10B981"], width=0.5, zorder=3)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 8, f"{v:.0f} L/day", ha="center", va="bottom",
                fontsize=10, fontweight="bold", color=NAVY)
    ax.set_ylim(0, max(vals) * 1.25)
    ax.set_ylabel("Litres / day", color=NAVY, fontsize=9.5)
    ax.set_title("Daily Water Overflow: Manual Pump vs AquaGuard", fontsize=12, fontweight="bold", color=NAVY, pad=12)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "chart1_daily_overflow.png", dpi=200)
    plt.close(fig)

    # 2. Annual Overflow Savings Sensitivity (30 L/min vs 100 L/min)
    fig, ax = plt.subplots(figsize=(7.4, 4.4), dpi=200, facecolor=BG)
    style_ax(ax)
    mins = [f"{int(sav.cell(r,1).value)} min" for r in range(6, 11)]
    kl_30 = [sav.cell(r, 2).value for r in range(6, 11)]
    kl_100 = [sav.cell(r, 5).value for r in range(6, 11)]
    x = np.arange(len(mins))
    w = 0.36
    b1 = ax.bar(x - w / 2, kl_30, width=w, color="#0284C7", label="PDF Baseline (30 L/min)", zorder=3)
    b2 = ax.bar(x + w / 2, kl_100, width=w, color="#F59E0B", label="Scaled 40-Flat (100 L/min, Assumed)", zorder=3)
    for bar in b1:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 14, f"{bar.get_height():.0f}", ha="center", fontsize=8, color=NAVY)
    for bar in b2:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 14, f"{bar.get_height():.0f}", ha="center", fontsize=8, color=NAVY)
    ax.set_xticks(x)
    ax.set_xticklabels(mins)
    ax.set_ylabel("Water Saved (kL / year)", color=NAVY, fontsize=9.5)
    ax.set_title("Annual Overflow Water Saved vs Daily Overflow Duration", fontsize=12, fontweight="bold", color=NAVY, pad=12)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "chart2_overflow_sensitivity.png", dpi=200)
    plt.close(fig)

    # 3. Illustrative Rainwater Harvesting Supply Days
    fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=200, facecolor=BG)
    style_ax(ax)
    areas = [f"{int(sav.cell(r,1).value)} m²" for r in range(15, 20)]
    d600 = [sav.cell(r, 5).value for r in range(15, 20)]
    d650 = [sav.cell(r, 6).value for r in range(15, 20)]
    d700 = [sav.cell(r, 7).value for r in range(15, 20)]
    x = np.arange(len(areas))
    w = 0.25
    ax.bar(x - w, d600, width=w, color="#1E3A8A", label="600 mm/yr (Low)", zorder=3)
    ax.bar(x, d650, width=w, color="#06B6D4", label="650 mm/yr (Mid)", zorder=3)
    ax.bar(x + w, d700, width=w, color="#10B981", label="700 mm/yr (High)", zorder=3)
    ax.set_xticks(x)
    ax.set_xticklabels(areas)
    ax.set_ylabel("Days of 40-Flat Supply (21.6 kL/day)", color=NAVY, fontsize=9.5)
    ax.set_title("Illustrative RWH Supply Days (PENDING Real FormIt Roof Area)", fontsize=11.5, fontweight="bold", color=NAVY, pad=12)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "chart3_rwh_illustrative.png", dpi=200)
    plt.close(fig)

    # 4. Real OSM Coimbatore Water Infrastructure by Type
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=200, facecolor=BG)
    ax.set_facecolor(BG)
    types = [osm.cell(r, 1).value for r in range(54, 60)][::-1]
    counts = [int(osm.cell(r, 2).value) for r in range(54, 60)][::-1]
    colors = ["#F43F5E", "#F59E0B", "#A855F7", "#10B981", "#3B82F6", "#00B4D8"]
    bars = ax.barh(types, counts, color=colors, height=0.62, zorder=3)
    for b, v in zip(bars, counts):
        ax.text(v + 0.4, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=9.5, fontweight="bold", color=NAVY)
    ax.set_xlim(0, max(counts) + 4)
    ax.grid(axis="x", color=GRID, linestyle="--", linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xlabel("Verified Feature Count (OpenStreetMap)", color=NAVY, fontsize=9.5)
    ax.set_title("Coimbatore Real Water Infrastructure (OSM, n = 45)", fontsize=12, fontweight="bold", color=NAVY, pad=12)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "chart4_osm_breakdown.png", dpi=200)
    plt.close(fig)

    # 5. Illustrative Leak Loss per Incident
    fig, ax = plt.subplots(figsize=(7.4, 4.3), dpi=200, facecolor=BG)
    style_ax(ax)
    rates = [f"{sav.cell(r,1).value:.2f} L/min" for r in range(24, 28)]
    man_l = [sav.cell(r, 3).value for r in range(24, 28)]
    ag_l = [sav.cell(r, 4).value for r in range(24, 28)]
    x = np.arange(len(rates))
    w = 0.36
    b1 = ax.bar(x - w / 2, man_l, width=w, color="#EF4444", label="Manual (3 weeks / 504 h — Assumed)", zorder=3)
    b2 = ax.bar(x + w / 2, ag_l, width=w, color="#10B981", label="AquaGuard (1 night / 24 h)", zorder=3)
    for bar in b1:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 900, f"{bar.get_height():,.0f}", ha="center", fontsize=8, color=NAVY)
    for bar in b2:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 900, f"{bar.get_height():,.0f}", ha="center", fontsize=8, color=NAVY)
    ax.set_xticks(x)
    ax.set_xticklabels(rates)
    ax.set_ylabel("Litres Wasted / Incident", color=NAVY, fontsize=9.5)
    ax.set_title("Illustrative Hidden Leak Loss (NOT Measured)", fontsize=12, fontweight="bold", color=NAVY, pad=12)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "chart5_leak_loss_illustrative.png", dpi=200)
    plt.close(fig)

    print(f"[PASS] Saved 5 high-DPI PNG charts to {CHARTS_DIR.relative_to(ROOT_DIR)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
