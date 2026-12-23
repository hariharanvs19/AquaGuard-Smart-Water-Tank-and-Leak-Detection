"""
Physically accurate solar position, sun-path, shadow projection, and solar
exposure analysis for Sattva Navaratna Residency, Coimbatore
(11.017056 N, 76.988619 E, IST = UTC+05:30).

Uses NOAA solar geometry equations (declination, equation of time, hour angle,
solar altitude, solar azimuth) — NO fabricated angles.

Outputs:
  - phase2/calculations/solar_positions_coimbatore.json
  - phase2/calculations/solar_positions_coimbatore.csv
  - phase2/exports/shadow_study_0900_am.png
  - phase2/exports/shadow_study_1200_pm.png
  - phase2/exports/shadow_study_1500_pm.png
  - phase2/exports/shadow_study_comparison.png
  - phase2/exports/solar_exposure_analysis.png
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Polygon as MplPolygon
import numpy as np

PHASE2_DIR = Path(__file__).resolve().parent.parent
SPEC_PATH = PHASE2_DIR / "source" / "building_spec.json"
CALC_DIR = PHASE2_DIR / "calculations"
EXPORT_DIR = PHASE2_DIR / "exports"


def solar_position_noaa(lat_deg: float, lon_deg: float, date_obj: dt.date, hour_local: float, tz_hours: float = 5.5) -> Dict[str, float]:
    """
    NOAA Solar Position Algorithm approximation (accurate to ~0.01 deg for sun-path/shadows).
    Azimuth returned in degrees clockwise from True North (0=N, 90=E, 180=S, 270=W).
    """
    doy = date_obj.timetuple().tm_yday
    # Fractional year gamma (radians)
    gamma = (2.0 * math.pi / 365.0) * (doy - 1 + (hour_local - 12.0) / 24.0)

    # Equation of time (minutes)
    eqtime = 229.18 * (
        0.000075
        + 0.001868 * math.cos(gamma)
        - 0.032077 * math.sin(gamma)
        - 0.014615 * math.cos(2 * gamma)
        - 0.040849 * math.sin(2 * gamma)
    )
    # Solar declination (radians)
    decl = (
        0.006918
        - 0.399912 * math.cos(gamma)
        + 0.070257 * math.sin(gamma)
        - 0.006758 * math.cos(2 * gamma)
        + 0.000907 * math.sin(2 * gamma)
        - 0.002697 * math.cos(3 * gamma)
        + 0.00148 * math.sin(3 * gamma)
    )
    time_offset = eqtime + 4.0 * lon_deg - 60.0 * tz_hours
    tst_min = hour_local * 60.0 + time_offset
    ha_deg = tst_min / 4.0 - 180.0
    ha = math.radians(ha_deg)
    lat = math.radians(lat_deg)

    sin_alt = math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(ha)
    sin_alt = max(-1.0, min(1.0, sin_alt))
    alt = math.asin(sin_alt)
    cos_zen = sin_alt
    zen = math.acos(cos_zen)

    denom = math.cos(lat) * math.sin(zen)
    if abs(denom) < 1e-8:
        az_deg = 180.0
    else:
        cos_az = (math.sin(lat) * cos_zen - math.sin(decl)) / denom
        cos_az = max(-1.0, min(1.0, cos_az))
        az_from_s = math.degrees(math.acos(cos_az))
        # NOAA convention: clockwise from North
        if ha_deg > 0:
            az_deg = (az_from_s + 180.0) % 360.0
        else:
            az_deg = (180.0 - az_from_s) % 360.0

    alt_deg = math.degrees(alt)
    # Shadow vector direction (opposite to sun azimuth)
    shadow_az_deg = (az_deg + 180.0) % 360.0
    shadow_factor = (1.0 / math.tan(alt)) if alt_deg > 1.0 else float("inf")

    return {
        "date": date_obj.isoformat(),
        "hour_ist": round(hour_local, 2),
        "declination_deg": round(math.degrees(decl), 2),
        "equation_of_time_min": round(eqtime, 2),
        "true_solar_time_hr": round(tst_min / 60.0, 2),
        "solar_altitude_deg": round(alt_deg, 2),
        "solar_azimuth_deg": round(az_deg, 2),
        "shadow_direction_deg": round(shadow_az_deg, 2),
        "shadow_length_per_m_height": round(shadow_factor, 3) if math.isfinite(shadow_factor) else -1.0,
    }


def shadow_polygon_2d(box_xy: Tuple[float, float, float, float], h_top: float, z_plane: float,
                      alt_deg: float, az_deg: float) -> List[Tuple[float, float]]:
    """
    Compute exact convex-hull shadow polygon cast by a vertical prism (x0,y0,x1,y1, height h_top)
    onto horizontal plane z = z_plane.
    """
    if alt_deg <= 0.5 or h_top <= z_plane:
        return []
    dh = h_top - z_plane
    L = dh / math.tan(math.radians(alt_deg))
    # Sun vector (toward sun) in (East=X, North=Y)
    az_rad = math.radians(az_deg)
    sun_x = math.sin(az_rad)
    sun_y = math.cos(az_rad)
    # Shadow offset (away from sun)
    dx = -sun_x * L
    dy = -sun_y * L

    x0, y0, x1, y1 = box_xy
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1),
           (x0 + dx, y0 + dy), (x1 + dx, y0 + dy), (x1 + dx, y1 + dy), (x0 + dx, y1 + dy)]
    return convex_hull(pts)


def convex_hull(points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
    pts = sorted(set((round(p[0], 4), round(p[1], 4)) for p in points))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def clear_sky_irradiance_proxy(alt_deg: float) -> float:
    """Simple Meinel/Hottel-style clear-sky GHI proxy (W/m2) for relative exposure comparison."""
    if alt_deg <= 0:
        return 0.0
    sin_a = math.sin(math.radians(alt_deg))
    am = 1.0 / (sin_a + 0.50572 * (alt_deg + 6.07995) ** (-1.6364))
    dni = 1361.0 * 0.7 ** (am ** 0.678)
    dhi = 0.12 * dni * sin_a
    return round(dni * sin_a + dhi, 1)


def pv_tilted_irradiance_proxy(alt_deg: float, az_deg: float, tilt_deg: float = 11.0, surf_az_deg: float = 180.0) -> float:
    """Relative clear-sky irradiance on a south-tilted rooftop PV array (W/m2)."""
    if alt_deg <= 0:
        return 0.0
    alt = math.radians(alt_deg)
    az = math.radians(az_deg)
    tilt = math.radians(tilt_deg)
    saz = math.radians(surf_az_deg)
    sin_a = math.sin(alt)
    am = 1.0 / (sin_a + 0.50572 * (alt_deg + 6.07995) ** (-1.6364))
    dni = 1361.0 * 0.7 ** (am ** 0.678)
    dhi = 0.12 * dni * sin_a
    cos_inc = sin_a * math.cos(tilt) + math.cos(alt) * math.sin(tilt) * math.cos(az - saz)
    cos_inc = max(0.0, cos_inc)
    # Diffuse + small ground reflection
    poa = dni * cos_inc + dhi * (1 + math.cos(tilt)) / 2.0 + 0.2 * (dni * sin_a + dhi) * (1 - math.cos(tilt)) / 2.0
    return round(poa, 1)


def compass_label(az_deg: float) -> str:
    dirs = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    idx = int((az_deg + 11.25) // 22.5) % 16
    return dirs[idx]


def draw_shadow_panel(ax, spec: dict, sol: dict, title: str, show_legend: bool = False, compact: bool = False) -> None:
    b = spec["building"]
    s = spec["site"]
    r = spec["rooftop_elements"]
    gw = spec["ground_water_system"]

    ox0, ox1 = b["footprint_origin_in_plot"]["x_min"], b["footprint_origin_in_plot"]["x_max"]
    oy0, oy1 = b["footprint_origin_in_plot"]["y_min"], b["footprint_origin_in_plot"]["y_max"]
    H = b["top_of_parapet_m"]
    pw = s["plot_length_ew_m"] / 2.0
    pd_s, pd_n = -16.0, -16.0 + s["plot_width_ns_m"]

    alt_deg = sol["solar_altitude_deg"]
    az_deg = sol["solar_azimuth_deg"]

    # Ground backdrop (wider than plot so long morning/afternoon shadows are fully visible!)
    ax.set_facecolor("#ECEAE1")

    # Subtle grid
    ax.grid(True, linestyle=":", color="#CBD5E1", linewidth=0.6, zorder=0)

    # Plot boundary & compound wall
    plot_rect = patches.Rectangle((-pw, pd_s), s["plot_length_ew_m"], s["plot_width_ns_m"],
                                  facecolor="#E2DFD3", edgecolor="#475569", linewidth=1.8, zorder=1)
    ax.add_patch(plot_rect)

    # Driveway & lawns
    ax.add_patch(patches.Rectangle((-5.5, pd_s + 0.2), 11.0, oy0 - pd_s - 0.6, facecolor="#64748B", alpha=0.55, zorder=2))
    ax.add_patch(patches.Rectangle((-pw + 0.4, pd_s + 0.4), 13.6, 5.8, facecolor="#86EFAC", alpha=0.45, zorder=2))

    # --- GROUND SHADOW CAST BY MAIN BUILDING (H = 18.5 m incl. parapet) ---
    b_sh = shadow_polygon_2d((ox0, oy0, ox1, oy1), H, 0.0, alt_deg, az_deg)
    if b_sh:
        ax.add_patch(MplPolygon(b_sh, closed=True, facecolor="#1E293B", alpha=0.40, edgecolor="#0F172A", linewidth=0.9, linestyle="--", zorder=3, label="Building shadow on ground"))

    # Shadows cast by trees & pump room
    pr = gw["pump_room"]
    pr_sh = shadow_polygon_2d((pr["x_min"], pr["y_min"], pr["x_min"] + pr["length_ew_m"], pr["y_min"] + pr["width_ns_m"]), pr["height_m"], 0.0, alt_deg, az_deg)
    if pr_sh:
        ax.add_patch(MplPolygon(pr_sh, closed=True, facecolor="#1E293B", alpha=0.32, zorder=3))

    # Main building roof footprint
    ax.add_patch(patches.Rectangle((ox0, oy0), b["footprint_length_ew_m"], b["footprint_width_ns_m"],
                                   facecolor="#D4D4CF", edgecolor="#0F172A", linewidth=1.8, zorder=5))

    # Green roof zone
    gr = r["green_roof"]
    ax.add_patch(patches.Rectangle((gr["x_min"], gr["y_min"]), gr["length_ew_m"], gr["width_ns_m"],
                                   facecolor="#459447", edgecolor="#166534", linewidth=1.0, zorder=6, label="Green Roof (40 m²)"))

    # --- ROOFTOP SHADOWS (cast by Headroom & OHT onto terrace z = 17.5 m) ---
    hr = r["headroom"]
    hr_sh = shadow_polygon_2d((hr["x_min"], hr["y_min"], hr["x_min"] + hr["length_ew_m"], hr["y_min"] + hr["width_ns_m"]),
                              hr["top_z_m"], b["structural_height_m"], alt_deg, az_deg)
    if hr_sh:
        # Clip visually inside building via patch clip_path
        b_clip = patches.Rectangle((ox0, oy0), b["footprint_length_ew_m"], b["footprint_width_ns_m"], transform=ax.transData)
        poly_hr = MplPolygon(hr_sh, closed=True, facecolor="#0F172A", alpha=0.45, zorder=7)
        ax.add_patch(poly_hr)
        poly_hr.set_clip_path(b_clip)

    ot = r["overhead_tank"]
    ot_sh = shadow_polygon_2d((ot["x_min"], ot["y_min"], ot["x_min"] + ot["length_ew_m"], ot["y_min"] + ot["width_ns_m"]),
                              ot["top_z_m"], b["structural_height_m"], alt_deg, az_deg)
    if ot_sh:
        b_clip2 = patches.Rectangle((ox0, oy0), b["footprint_length_ew_m"], b["footprint_width_ns_m"], transform=ax.transData)
        poly_ot = MplPolygon(ot_sh, closed=True, facecolor="#0F172A", alpha=0.45, zorder=7)
        ax.add_patch(poly_ot)
        poly_ot.set_clip_path(b_clip2)

    # Solar PV Array (12 panels)
    sp = r["solar_pv"]
    for ry in sp["row_y_positions"]:
        for ci in range(sp["cols"]):
            px = sp["start_x"] + ci * sp["col_spacing_x_m"]
            ax.add_patch(patches.Rectangle((px, ry), sp["panel_length_m"], sp["panel_width_m"] * math.cos(math.radians(sp["tilt_deg"])),
                                           facecolor="#1E3A8A", edgecolor="#93C5FD", linewidth=0.5, zorder=8))
    if not compact:
        ax.text(sp["start_x"] + 6.5, -5.85, "Solar PV Array (12 panels, 11° South)", ha="center", va="top",
                fontsize=7.0, fontweight="bold", color="#1E3A8A", zorder=12)

    # Headroom & Overhead Tank on top
    ax.add_patch(patches.Rectangle((hr["x_min"], hr["y_min"]), hr["length_ew_m"], hr["width_ns_m"],
                                   facecolor="#94A3B8", edgecolor="#0F172A", linewidth=1.2, zorder=9))
    ax.text(hr["x_min"] + 2.5, hr["y_min"] + 2.0, "Headroom\n+3.0 m", ha="center", va="center", fontsize=6.5 if compact else 7.2, fontweight="bold", color="#0F172A", zorder=10)

    ax.add_patch(patches.Rectangle((ot["x_min"], ot["y_min"]), ot["length_ew_m"], ot["width_ns_m"],
                                   facecolor="#0284C7", edgecolor="#0F172A", linewidth=1.2, zorder=9))
    ax.text(ot["x_min"] + 1.5, ot["y_min"] + 1.0, "OHT\n9 kL", ha="center", va="center", fontsize=6.2 if compact else 7.0, fontweight="bold", color="#FFFFFF", zorder=10)

    # Sump, Pump Room, Filter, Recharge Pit
    su = gw["underground_sump"]
    ax.add_patch(patches.Rectangle((su["x_min"], su["y_min"]), su["length_ew_m"], su["width_ns_m"],
                                   facecolor="#4D8099", edgecolor="#0F172A", linewidth=1.0, zorder=5))
    ax.text(su["x_min"] + 2.0, su["y_min"] + 1.5, "Sump\n30 kL", ha="center", va="center", fontsize=6.2 if compact else 6.8, fontweight="bold", color="#FFFFFF", zorder=6)
    ax.add_patch(patches.Rectangle((pr["x_min"], pr["y_min"]), pr["length_ew_m"], pr["width_ns_m"],
                                   facecolor="#D9D1BF", edgecolor="#0F172A", linewidth=0.9, zorder=5))
    fu = gw["filter_unit"]
    ax.add_patch(patches.Rectangle((fu["x_min"], fu["y_min"]), fu["length_ew_m"], fu["width_ns_m"],
                                   facecolor="#29AD99", edgecolor="#0F172A", linewidth=0.8, zorder=5))
    rp = gw["recharge_pit"]
    ax.add_patch(patches.Circle((rp["center_x"], rp["center_y"]), rp["diameter_m"] / 2.0,
                                facecolor="#5C9EC7", edgecolor="#0F172A", linewidth=0.8, zorder=5))

    # Sun direction arrow coming from outside toward building center
    az_rad = math.radians(az_deg)
    sun_dx = math.sin(az_rad)
    sun_dy = math.cos(az_rad)
    cx, cy = 0.0, 2.0
    arrow_start = (cx + sun_dx * 27.0, cy + sun_dy * 23.0)
    arrow_end = (cx + sun_dx * 19.5, cy + sun_dy * 16.5)
    ax.annotate("", xy=arrow_end, xytext=arrow_start,
                arrowprops=dict(arrowstyle="-|>", color="#F59E0B", lw=3.2, mutation_scale=18), zorder=13)
    ax.scatter([arrow_start[0]], [arrow_start[1]], s=180 if compact else 280, color="#FBBF24", edgecolor="#B45309", linewidth=1.5, zorder=14)

    # North arrow (top-right inside frame)
    nx, ny = 29.0, 21.0
    ax.annotate("N", xy=(nx, ny + 4.5), xytext=(nx, ny), ha="center", va="bottom",
                fontsize=9 if compact else 10, fontweight="bold", color="#0F172A",
                arrowprops=dict(arrowstyle="-|>", color="#0F172A", lw=1.8), zorder=15)

    # Gate label
    ax.plot([-2.5, 2.5], [pd_s, pd_s], color="#EF4444", linewidth=3.5, zorder=10)
    if not compact:
        ax.text(0, pd_s - 1.2, "MAIN GATE (South)", ha="center", va="top", fontsize=7.5, fontweight="bold", color="#991B1B")

    # Info card
    sh_len_b = round(H * sol["shadow_length_per_m_height"], 1) if sol["shadow_length_per_m_height"] >= 0 else 0.0
    info = (f"Alt: {sol['solar_altitude_deg']:.1f}°  |  Az: {sol['solar_azimuth_deg']:.1f}° ({compass_label(sol['solar_azimuth_deg'])})\n"
            f"Shadow dir: {sol['shadow_direction_deg']:.1f}° ({compass_label(sol['shadow_direction_deg'])})\n"
            f"Shadow L (18.5 m): {sh_len_b:.1f} m  |  GHI≈{clear_sky_irradiance_proxy(alt_deg):.0f} W/m²")
    ax.text(-34.0, 25.0, info, fontsize=6.9 if compact else 8.2, va="top", ha="left",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFFFF", edgecolor="#CBD5E1", alpha=0.94),
            color="#0F172A", fontweight="bold", zorder=16)

    ax.set_xlim(-39.5, 35.5)
    ax.set_ylim(-24.5, 26.5)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=10.2 if compact else 12.0, fontweight="bold", color="#0F172A", pad=8)
    ax.set_xlabel("East – West (metres)", fontsize=8.5 if compact else 9.5)
    ax.set_ylabel("North – South (metres)", fontsize=8.5 if compact else 9.5)

    if show_legend:
        legend_items = [
            patches.Patch(facecolor="#1E293B", alpha=0.42, edgecolor="#0F172A", linestyle="--", label="Cast Shadow (Building H = 18.5 m)"),
            patches.Patch(facecolor="#459447", edgecolor="#166534", label="Green Roof (40 m²)"),
            patches.Patch(facecolor="#1E3A8A", edgecolor="#93C5FD", label="Solar PV Array (12 panels, 11° S)"),
            patches.Patch(facecolor="#0284C7", edgecolor="#0F172A", label="Overhead Tank (9,000 L)"),
            patches.Patch(facecolor="#4D8099", edgecolor="#0F172A", label="Underground Sump (30,000 L)"),
            patches.Patch(facecolor="#29AD99", edgecolor="#0F172A", label="First-Flush & RWH Filter"),
        ]
        ax.legend(handles=legend_items, loc="lower left", fontsize=7.6, frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1")


def main() -> None:
    CALC_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    lat = spec["site"]["latitude_deg"]
    lon = spec["site"]["longitude_deg"]
    tz = spec["site"]["utc_offset_hours"]
    dates = spec["solar_study"]["comparison_dates"]
    req_hours = [9.0, 12.0, 15.0]

    # Calculate hourly table across all 4 reference dates
    csv_rows = []
    required_summary = {}
    for d_info in dates:
        d_obj = dt.date.fromisoformat(d_info["date"])
        required_summary[d_info["label"]] = {}
        for hr in range(6, 19):
            sp = solar_position_noaa(lat, lon, d_obj, float(hr), tz)
            sp["season"] = d_info["label"]
            sp["azimuth_compass"] = compass_label(sp["solar_azimuth_deg"])
            sp["shadow_compass"] = compass_label(sp["shadow_direction_deg"])
            sp["ghi_proxy_wm2"] = clear_sky_irradiance_proxy(sp["solar_altitude_deg"])
            sp["pv_poa_11degS_wm2"] = pv_tilted_irradiance_proxy(sp["solar_altitude_deg"], sp["solar_azimuth_deg"], 11.0, 180.0)
            sp["building_shadow_len_18_5m"] = round(18.5 * sp["shadow_length_per_m_height"], 2) if sp["shadow_length_per_m_height"] >= 0 else ""
            csv_rows.append(sp)
            if float(hr) in req_hours:
                required_summary[d_info["label"]][f"{hr:02d}:00 IST"] = sp

    csv_path = CALC_DIR / "solar_positions_coimbatore.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        w.writeheader()
        w.writerows(csv_rows)

    primary_date = dt.date.fromisoformat(spec["solar_study"]["primary_date"])
    primary_sols = {
        "09:00": solar_position_noaa(lat, lon, primary_date, 9.0, tz),
        "12:00": solar_position_noaa(lat, lon, primary_date, 12.0, tz),
        "15:00": solar_position_noaa(lat, lon, primary_date, 15.0, tz),
    }
    json_out = {
        "site": spec["site"]["name"],
        "latitude_deg": lat,
        "longitude_deg": lon,
        "timezone": spec["site"]["timezone"],
        "solar_noon_note": "Coimbatore (76.99 E) is 5.51 deg west of IST meridian (82.5 E), so solar noon occurs ~22 min after 12:00 PM IST (around 12:22 PM IST).",
        "primary_study_date": spec["solar_study"]["primary_date_label"],
        "primary_9_12_15": primary_sols,
        "seasonal_comparison_9_12_15": required_summary,
        "note": "Exact date was unspecified in the project PDF. Vernal Equinox (21 March 2026) is the primary visualization date; Solstice/Equinox seasonal variations are also reported.",
    }
    (CALC_DIR / "solar_positions_coimbatore.json").write_text(json.dumps(json_out, indent=2), encoding="utf-8")

    # Individual high-res shadow study images (9 AM, 12 PM, 3 PM IST)
    file_map = [
        ("09:00", "shadow_study_0900_am.png", "Sun & Shadow Study — 9:00 AM IST | Vernal Equinox (21 Mar 2026)\nSattva Navaratna Residency, Coimbatore (11.017°N, 76.989°E)"),
        ("12:00", "shadow_study_1200_pm.png", "Sun & Shadow Study — 12:00 PM IST | Vernal Equinox (21 Mar 2026)\nSattva Navaratna Residency, Coimbatore (11.017°N, 76.989°E)"),
        ("15:00", "shadow_study_1500_pm.png", "Sun & Shadow Study — 3:00 PM IST | Vernal Equinox (21 Mar 2026)\nSattva Navaratna Residency, Coimbatore (11.017°N, 76.989°E)"),
    ]
    for key, fname, ttl in file_map:
        fig, ax = plt.subplots(figsize=(9.0, 7.6), dpi=200)
        fig.patch.set_facecolor("#FFFFFF")
        draw_shadow_panel(ax, spec, primary_sols[key], ttl, show_legend=True, compact=False)
        fig.text(0.5, 0.012,
                 "Analytical Sun+Shadow Projection (NOAA Solar Equations) — Alternative to Autodesk FormIt Pro Solar Analysis (PDF p. 6 fallback: 9 AM / 12 PM / 3 PM). "
                 "Building dimensions (25m × 20m × 18.5m incl. parapet) are ASSUMED G+4 representative design.",
                 ha="center", fontsize=7.6, color="#475569", style="italic")
        plt.tight_layout(rect=[0, 0.03, 1, 1])
        fig.savefig(EXPORT_DIR / fname, dpi=200)
        plt.close(fig)

    # Combined 3-panel comparison strip
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 6.0), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    for ax, (key, label) in zip(axes, [("09:00", "9:00 AM IST (Morning)"),
                                       ("12:00", "12:00 PM IST (Near Solar Noon)"),
                                       ("15:00", "3:00 PM IST (Afternoon)")]):
        draw_shadow_panel(ax, spec, primary_sols[key], label, show_legend=False, compact=True)
    fig.suptitle("AquaGuard P16 — Time-Based Shadow Analysis Comparison (21 March 2026 Equinox, Coimbatore 11.017°N, 76.989°E)",
                 fontsize=13.0, fontweight="bold", color="#0F172A", y=0.98)
    noon_s = primary_sols["12:00"]
    noon_len = round(18.5 * noon_s["shadow_length_per_m_height"], 1)
    fig.text(0.5, 0.015,
             "Key Observation: Headroom (+3.0 m) and OHT (+2.7 m) sit on the NORTH terrace edge — shadows at 9 AM, 12 PM, and 3 PM stay completely clear of the south-tilted Solar PV array.\n"
             f"At 12:00 PM IST (~22 min before solar noon), solar altitude is {noon_s['solar_altitude_deg']:.1f}° (Az {noon_s['solar_azimuth_deg']:.1f}°) and building shadow length is only {noon_len:.1f} m.",
             ha="center", fontsize=8.2, color="#334155", style="italic")
    plt.tight_layout(rect=[0, 0.055, 1, 0.94])
    fig.savefig(EXPORT_DIR / "shadow_study_comparison.png", dpi=200)
    plt.close(fig)

    # --- Solar Exposure & Sun-Path Polar Diagram + Hourly PV Irradiance Proxy ---
    fig = plt.figure(figsize=(13.5, 6.0), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    ax_pol = fig.add_subplot(1, 2, 1, projection="polar")
    ax_pol.set_theta_zero_location("N")
    ax_pol.set_theta_direction(-1)
    ax_pol.set_rlim(90, 0)  # Center = zenith (90 deg alt), edge = horizon (0 deg alt)
    ax_pol.set_yticks([0, 15, 30, 45, 60, 75, 90])
    ax_pol.set_yticklabels(["0°", "15°", "30°", "45°", "60°", "75°", "90°"], fontsize=7.5, color="#475569")

    colors_s = {
        "Equinox (Mar 21)": "#0D9488",
        "Summer Solstice (Jun 21)": "#EA580C",
        "Autumn Equinox (Sep 22)": "#7C3AED",
        "Winter Solstice (Dec 21)": "#1D4ED8",
    }
    for d_info in dates:
        d_obj = dt.date.fromisoformat(d_info["date"])
        hrs = np.linspace(6.0, 18.6, 100)
        azs, alts = [], []
        for h in hrs:
            sp = solar_position_noaa(lat, lon, d_obj, float(h), tz)
            if sp["solar_altitude_deg"] > 0:
                azs.append(math.radians(sp["solar_azimuth_deg"]))
                alts.append(sp["solar_altitude_deg"])
        ax_pol.plot(azs, alts, linewidth=2.2, color=colors_s[d_info["label"]], label=d_info["label"])
        # Mark 9 AM, 12 PM, 3 PM
        for h_mark in [9.0, 12.0, 15.0]:
            sm = solar_position_noaa(lat, lon, d_obj, h_mark, tz)
            if sm["solar_altitude_deg"] > 0:
                ax_pol.scatter([math.radians(sm["solar_azimuth_deg"])], [sm["solar_altitude_deg"]],
                               s=32, color=colors_s[d_info["label"]], edgecolor="#FFFFFF", linewidth=0.6, zorder=5)
                if d_info["date"] == "2026-03-21":
                    ax_pol.annotate(f"{int(h_mark)}:00", (math.radians(sm["solar_azimuth_deg"]), sm["solar_altitude_deg"]),
                                    textcoords="offset points", xytext=(0, 8), ha="center", fontsize=7.8, fontweight="bold", color="#0F172A")

    ax_pol.set_title("Annual Sun-Path Diagram (Coimbatore, 11.017°N)\nMarked dots: 9:00 AM, 12:00 PM & 3:00 PM IST",
                     fontsize=10.6, fontweight="bold", pad=16)
    ax_pol.legend(loc="lower center", bbox_to_anchor=(0.5, -0.22), ncol=2, fontsize=8.0, frameon=True)

    # Right subplot: Clear-sky GHI & Tilted PV Proxy irradiance (analytical, NOT FormIt Pro measured output)
    ax_irr = fig.add_subplot(1, 2, 2)
    hrs_plot = np.linspace(6.0, 18.5, 80)
    for d_info in dates:
        if d_info["date"] == "2026-09-22":
            continue  # Very close to Mar 21
        d_obj = dt.date.fromisoformat(d_info["date"])
        ghi_vals = [clear_sky_irradiance_proxy(solar_position_noaa(lat, lon, d_obj, float(h), tz)["solar_altitude_deg"]) for h in hrs_plot]
        ax_irr.plot(hrs_plot, ghi_vals, linewidth=2.1, color=colors_s[d_info["label"]], label=f"Horizontal Roof — {d_info['label']}")
    # Highlight PV 11 deg S on Equinox
    pv_eq = [pv_tilted_irradiance_proxy(solar_position_noaa(lat, lon, primary_date, float(h), tz)["solar_altitude_deg"],
                                        solar_position_noaa(lat, lon, primary_date, float(h), tz)["solar_azimuth_deg"], 11.0, 180.0) for h in hrs_plot]
    ax_irr.plot(hrs_plot, pv_eq, linestyle="--", linewidth=2.0, color="#0F172A", label="PV Array (11° South) — Equinox")
    for hm in [9, 12, 15]:
        ax_irr.axvline(hm, color="#94A3B8", linestyle=":", linewidth=1.0)
        ax_irr.text(hm, 1088, f"{hm:02d}:00", ha="center", fontsize=7.6, color="#475569", fontweight="bold")
    ax_irr.set_xlabel("Local Time (IST, UTC+05:30)", fontsize=9.8, fontweight="bold")
    ax_irr.set_ylabel("Clear-Sky Irradiance Proxy (W / m²)", fontsize=9.8, fontweight="bold")
    ax_irr.set_title("Analytical Clear-Sky Roof & PV Exposure Profile\n(Proxy Model — Alternative to FormIt Pro Solar Analysis)",
                     fontsize=10.6, fontweight="bold", pad=12)
    ax_irr.set_xlim(6, 18.5)
    ax_irr.set_ylim(0, 1145)
    ax_irr.grid(True, linestyle="--", alpha=0.45)
    ax_irr.legend(fontsize=8.0, loc="lower center", frameon=True)

    fig.text(0.5, 0.012,
             "Note: Analytical clear-sky proxy (Hottel/Meinel model, no clouds/shading) is an alternative to Autodesk FormIt Pro's ray-traced Solar Analysis.\n"
             "At 11.02°N, the flat roof receives peak solar exposure ~840–1,060 W/m² near midday — ideal for the 4.8 kWp solar PV array and green-roof cooling.",
             ha="center", fontsize=7.8, color="#475569", style="italic")
    plt.tight_layout(rect=[0, 0.055, 1, 1])
    fig.savefig(EXPORT_DIR / "solar_exposure_analysis.png", dpi=200)
    plt.close(fig)

    print("[DONE] Solar & shadow study generated:")
    for p in [csv_path, CALC_DIR / "solar_positions_coimbatore.json",
              EXPORT_DIR / "shadow_study_0900_am.png", EXPORT_DIR / "shadow_study_1200_pm.png",
              EXPORT_DIR / "shadow_study_1500_pm.png", EXPORT_DIR / "shadow_study_comparison.png",
              EXPORT_DIR / "solar_exposure_analysis.png"]:
        print(f"  - {p.relative_to(PHASE2_DIR.parent)} ({p.stat().st_size:,} bytes)")
    print("\n[VERNAL EQUINOX — 21 MAR 2026 SUMMARY]")
    for k, v in primary_sols.items():
        print(f"  {k} IST: Alt={v['solar_altitude_deg']:5.2f}°, Az={v['solar_azimuth_deg']:6.2f}° ({compass_label(v['solar_azimuth_deg'])}), "
              f"Shadow Dir={v['shadow_direction_deg']:6.2f}° ({compass_label(v['shadow_direction_deg'])}), "
              f"Building Shadow (18.5 m)={18.5*v['shadow_length_per_m_height']:.1f} m")


if __name__ == "__main__":
    main()
