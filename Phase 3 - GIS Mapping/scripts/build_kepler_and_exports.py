"""
Build kepler.gl v1 configuration, kepler.gl full map bundle,
standalone interactive HTML map (Point + Hexbin + Tooltip + OSM tiles),
and high-resolution PNG cartographic export for AquaGuard Phase 3.

Uses ONLY verified real OpenStreetMap data from:
  data/coimbatore_water_infrastructure.geojson
  data/coimbatore_water_infrastructure.csv
"""

from __future__ import annotations

import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.collections import PolyCollection
from matplotlib.lines import Line2D

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CONFIG_DIR = BASE_DIR / "config"
EXPORTS_DIR = BASE_DIR / "exports"

GEOJSON_PATH = DATA_DIR / "coimbatore_water_infrastructure.geojson"
CSV_PATH = DATA_DIR / "coimbatore_water_infrastructure.csv"

# Consistent categorical palette across kepler.gl, HTML map, and PNG export
TYPE_COLORS: dict[str, str] = {
    "Water Tower": "#00D4FF",
    "Reservoir": "#3B82F6",
    "Water Storage Tank": "#F59E0B",
    "Water Well": "#10B981",
    "Drinking Water": "#A855F7",
    "Water Point": "#F43F5E",
}
DEFAULT_COLOR = "#94A3B8"

# Ordered for clean legends
TYPE_ORDER = [
    "Water Tower",
    "Reservoir",
    "Water Well",
    "Drinking Water",
    "Water Storage Tank",
    "Water Point",
]


def hex_to_rgb(h: str) -> list[int]:
    h = h.lstrip("#")
    return [int(h[i : i + 2], 16) for i in (0, 2, 4)]


def load_data() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    with GEOJSON_PATH.open("r", encoding="utf-8") as f:
        geojson = json.load(f)

    rows: list[dict[str, Any]] = []
    with CSV_PATH.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            r["latitude"] = float(r["latitude"])
            r["longitude"] = float(r["longitude"])
            rows.append(r)

    return geojson, rows


def build_keplergl_config(rows: list[dict[str, Any]], dataset_id: str = "coimbatore_water_infra") -> dict[str, Any]:
    lats = [r["latitude"] for r in rows]
    lons = [r["longitude"] for r in rows]
    center_lat = round(sum(lats) / len(lats), 6)
    center_lon = round(sum(lons) / len(lons), 6)

    # Ensure every type present in the data has a color mapping
    present_types = [t for t in TYPE_ORDER if any(r["infrastructure_type"] == t for r in rows)]
    for t in sorted({r["infrastructure_type"] for r in rows}):
        if t not in present_types:
            present_types.append(t)

    type_colors_rgb = [hex_to_rgb(TYPE_COLORS.get(t, DEFAULT_COLOR)) for t in present_types]

    # Hexbin color ramp (dark navy -> cyan -> teal -> yellow -> orange-red)
    hex_color_range = {
        "name": "AquaGuard Density",
        "type": "sequential",
        "category": "Custom",
        "colors": [
            "#1E3A8A",
            "#0284C7",
            "#06B6D4",
            "#10B981",
            "#FACC15",
            "#F97316",
        ],
    }

    point_color_range = {
        "name": "AquaGuard Infrastructure Types",
        "type": "qualitative",
        "category": "Custom",
        "colors": [TYPE_COLORS.get(t, DEFAULT_COLOR) for t in present_types],
        "colorMap": [[t, TYPE_COLORS.get(t, DEFAULT_COLOR)] for t in present_types],
    }

    config: dict[str, Any] = {
        "version": "v1",
        "config": {
            "visState": {
                "filters": [],
                "layers": [
                    {
                        "id": "water-infra-hexbin",
                        "type": "hexagon",
                        "config": {
                            "dataId": dataset_id,
                            "label": "Infrastructure Density (Hexbin)",
                            "color": [2, 132, 199],
                            "highlightColor": [252, 242, 26, 255],
                            "columns": {
                                "lat": "latitude",
                                "lng": "longitude",
                            },
                            "isVisible": True,
                            "visConfig": {
                                "opacity": 0.55,
                                "worldUnitSize": 1.2,
                                "resolution": 8,
                                "colorRange": hex_color_range,
                                "coverage": 0.9,
                                "sizeRange": [0, 500],
                                "percentile": [0, 100],
                                "elevationPercentile": [0, 100],
                                "elevationScale": 12,
                                "enableElevationZoomFactor": True,
                                "colorAggregation": "count",
                                "sizeAggregation": "count",
                                "enable3d": True,
                            },
                            "hidden": False,
                            "textLabel": [],
                        },
                        "visualChannels": {
                            "colorField": None,
                            "colorScale": "quantile",
                            "sizeField": None,
                            "sizeScale": "linear",
                        },
                    },
                    {
                        "id": "water-infra-points",
                        "type": "point",
                        "config": {
                            "dataId": dataset_id,
                            "label": "Water Infrastructure Points",
                            "color": [0, 212, 255],
                            "highlightColor": [255, 255, 255, 255],
                            "columns": {
                                "lat": "latitude",
                                "lng": "longitude",
                                "altitude": None,
                            },
                            "isVisible": True,
                            "visConfig": {
                                "radius": 11,
                                "fixedRadius": False,
                                "opacity": 0.92,
                                "outline": True,
                                "thickness": 1.5,
                                "strokeColor": [15, 23, 42],
                                "colorRange": point_color_range,
                                "strokeColorRange": {
                                    "name": "Dark Stroke",
                                    "type": "sequential",
                                    "category": "Custom",
                                    "colors": ["#0F172A"],
                                },
                                "radiusRange": [6, 20],
                                "filled": True,
                            },
                            "hidden": False,
                            "textLabel": [
                                {
                                    "field": {"name": "name", "type": "string"},
                                    "color": [226, 232, 240],
                                    "size": 10,
                                    "offset": [0, -14],
                                    "anchor": "middle",
                                    "alignment": "bottom",
                                    "outlineWidth": 2,
                                    "outlineColor": [15, 23, 42],
                                }
                            ],
                        },
                        "visualChannels": {
                            "colorField": {
                                "name": "infrastructure_type",
                                "type": "string",
                            },
                            "colorScale": "ordinal",
                            "strokeColorField": None,
                            "strokeColorScale": "quantile",
                            "sizeField": None,
                            "sizeScale": "linear",
                        },
                    },
                ],
                "interactionConfig": {
                    "tooltip": {
                        "fieldsToShow": {
                            dataset_id: [
                                {"name": "name", "format": None},
                                {"name": "infrastructure_type", "format": None},
                                {"name": "latitude", "format": ".6f"},
                                {"name": "longitude", "format": ".6f"},
                                {"name": "operator", "format": None},
                                {"name": "capacity", "format": None},
                                {"name": "source", "format": None},
                                {"name": "osm_id", "format": None},
                                {"name": "osm_url", "format": None},
                            ]
                        },
                        "compareMode": False,
                        "compareType": "absolute",
                        "enabled": True,
                    },
                    "brush": {"size": 0.5, "enabled": False},
                    "geocoder": {"enabled": False},
                    "coordinate": {"enabled": True},
                },
                "layerBlending": "normal",
                "splitMaps": [],
                "animationConfig": {"currentTime": None, "speed": 1},
            },
            "mapState": {
                "bearing": 0,
                "dragRotate": True,
                "latitude": center_lat,
                "longitude": center_lon,
                "pitch": 35,
                "zoom": 11.2,
                "isSplit": False,
            },
            "mapStyle": {
                "styleType": "dark",
                "topLayerGroups": {},
                "visibleLayerGroups": {
                    "label": True,
                    "road": True,
                    "border": False,
                    "building": True,
                    "water": True,
                    "land": True,
                    "3d building": False,
                },
                "threeDBuildingColor": [9.665468314072013, 17.18305478057247, 31.1442867897876],
                "mapStyles": {},
            },
        },
    }
    return config


def build_keplergl_bundle(
    rows: list[dict[str, Any]],
    kepler_config: dict[str, Any],
    dataset_id: str = "coimbatore_water_infra",
) -> dict[str, Any]:
    """Create a complete kepler.gl v1 saved-map JSON bundle (datasets + config)."""
    fields = [
        {"name": "name", "type": "string", "format": ""},
        {"name": "latitude", "type": "real", "format": ""},
        {"name": "longitude", "type": "real", "format": ""},
        {"name": "infrastructure_type", "type": "string", "format": ""},
        {"name": "source", "type": "string", "format": ""},
        {"name": "osm_id", "type": "string", "format": ""},
        {"name": "operator", "type": "string", "format": ""},
        {"name": "capacity", "type": "string", "format": ""},
        {"name": "elevation", "type": "string", "format": ""},
        {"name": "description", "type": "string", "format": ""},
        {"name": "osm_url", "type": "string", "format": ""},
        {"name": "data_origin", "type": "string", "format": ""},
        {"name": "fetched_at_utc", "type": "string", "format": ""},
    ]
    all_data = [[r.get(f["name"], "") for f in fields] for r in rows]

    return {
        "datasets": [
            {
                "version": "v1",
                "data": {
                    "id": dataset_id,
                    "label": "Coimbatore Water Infrastructure (OSM)",
                    "color": [0, 212, 255],
                    "allData": all_data,
                    "fields": fields,
                },
            }
        ],
        "config": kepler_config["config"],
        "info": {
            "app": "kepler.gl",
            "created_at": rows[0]["fetched_at_utc"] if rows else "",
            "title": "AquaGuard Phase 3 - Coimbatore Water Infrastructure",
            "description": (
                "Verified real water towers, reservoirs, water storage tanks, wells, "
                "and drinking water points retrieved from OpenStreetMap via Overpass API."
            ),
        },
    }


def latlon_to_mercator(lat: float, lon: float) -> tuple[float, float]:
    r = 6378137.0
    x = r * math.radians(lon)
    lat_clamped = max(min(lat, 85.0511), -85.0511)
    y = r * math.log(math.tan(math.pi / 4.0 + math.radians(lat_clamped) / 2.0))
    return x, y


def compute_hexbins(
    xs: list[float], ys: list[float], radius_m: float
) -> dict[tuple[int, int], tuple[float, float, int]]:
    """Pointy-top axial-rounded hex binning in Web Mercator meters."""
    sqrt3 = math.sqrt(3.0)
    bins: dict[tuple[int, int], int] = Counter()
    for x, y in zip(xs, ys):
        q = (sqrt3 / 3.0 * x - 1.0 / 3.0 * y) / radius_m
        r = (2.0 / 3.0 * y) / radius_m
        s = -q - r
        rq, rr, rs = round(q), round(r), round(s)
        dq, dr, ds = abs(rq - q), abs(rr - r), abs(rs - s)
        if dq > dr and dq > ds:
            rq = -rr - rs
        elif dr > ds:
            rr = -rq - rs
        bins[(rq, rr)] += 1

    out: dict[tuple[int, int], tuple[float, float, int]] = {}
    for (rq, rr), count in bins.items():
        cx = radius_m * (sqrt3 * rq + sqrt3 / 2.0 * rr)
        cy = radius_m * (1.5 * rr)
        out[(rq, rr)] = (cx, cy, count)
    return out


def hex_corners(cx: float, cy: float, radius_m: float) -> list[tuple[float, float]]:
    pts = []
    for i in range(6):
        ang = math.radians(60 * i - 30)
        pts.append((cx + radius_m * math.cos(ang), cy + radius_m * math.sin(ang)))
    return pts


def generate_png_export(geojson: dict[str, Any], rows: list[dict[str, Any]], out_path: Path) -> None:
    meta = geojson.get("metadata", {})
    s, w, n, e = meta.get("bbox_swne", [10.90, 76.85, 11.12, 77.08])

    xs, ys = zip(*(latlon_to_mercator(r["latitude"], r["longitude"]) for r in rows))
    min_x, min_y = latlon_to_mercator(s, w)
    max_x, max_y = latlon_to_mercator(n, e)

    # Dark kepler.gl-inspired cartographic theme
    bg = "#0B1120"
    panel_bg = "#111827"
    grid_col = "#1E293B"
    text_main = "#F1F5F9"
    text_muted = "#94A3B8"

    fig = plt.figure(figsize=(15.5, 9.0), dpi=200, facecolor=bg)
    gs = fig.add_gridspec(2, 2, width_ratios=[2.2, 1.05], height_ratios=[1.12, 1.0],
                          left=0.055, right=0.97, top=0.87, bottom=0.14, wspace=0.28, hspace=0.28)

    ax_map = fig.add_subplot(gs[:, 0])
    ax_bar = fig.add_subplot(gs[0, 1])
    ax_info = fig.add_subplot(gs[1, 1])

    # Title bar
    fig.text(
        0.06, 0.94,
        "AquaGuard Phase 3 — Coimbatore Water Infrastructure Map",
        fontsize=18, fontweight="bold", color=text_main,
    )
    fig.text(
        0.06, 0.905,
        "Verified OpenStreetMap Data (Overpass API)  •  Point Layer + Hexbin Density Layer  •  Coimbatore, Tamil Nadu, India",
        fontsize=10.5, color=text_muted,
    )

    # --- MAIN MAP ---
    ax_map.set_facecolor(panel_bg)
    # Pad bounds slightly so edge hexbins and markers are never clipped
    pad_x = (max_x - min_x) * 0.055
    pad_y = (max_y - min_y) * 0.055
    ax_map.set_xlim(min_x - pad_x, max_x + pad_x)
    ax_map.set_ylim(min_y - pad_y, max_y + pad_y)
    ax_map.set_aspect("equal", adjustable="box")

    # Hexbin density layer (1.15 km radius, Mercator-corrected at 11°N: cos(11°)=0.9816)
    hex_radius_m = 1150.0 / math.cos(math.radians(11.0))
    bins = compute_hexbins(list(xs), list(ys), hex_radius_m)
    max_count = max(c for _, _, c in bins.values()) if bins else 1
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list(
        "aquaguard_hex",
        ["#1E3A8A", "#0284C7", "#06B6D4", "#10B981", "#FACC15", "#F97316"],
    )

    polys = []
    face_colors = []
    for (cx, cy, count) in bins.values():
        polys.append(hex_corners(cx, cy, hex_radius_m * 0.92))
        norm_val = (count - 1) / max(max_count - 1, 1) if max_count > 1 else 0.35
        face_colors.append(cmap(norm_val))

    pc = PolyCollection(
        polys,
        facecolors=face_colors,
        edgecolors="#38BDF8",
        linewidths=0.65,
        alpha=0.52,
        zorder=2,
    )
    ax_map.add_collection(pc)

    # Add hex count badges for bins with >= 2 features
    for (cx, cy, count) in bins.values():
        if count >= 2:
            # Place badge clearly inside bottom of hex so point markers don't obscure it
            label_y = cy - hex_radius_m * 0.56 if count != 6 else cy + hex_radius_m * 0.50
            ax_map.text(
                cx, label_y, f"{count}",
                fontsize=7.3, color="#F8FAFC", ha="center", va="center",
                fontweight="bold", zorder=7,
                bbox=dict(boxstyle="round,pad=0.14", fc="#0F172A", ec="#475569", alpha=0.82, lw=0.5),
            )

    # Point layer grouped by type
    for t in TYPE_ORDER:
        subset = [r for r in rows if r["infrastructure_type"] == t]
        if not subset:
            continue
        sx, sy = zip(*(latlon_to_mercator(r["latitude"], r["longitude"]) for r in subset))
        color = TYPE_COLORS.get(t, DEFAULT_COLOR)
        size = 78 if t == "Water Tower" else 56
        marker = "o"
        ax_map.scatter(
            sx, sy, s=size, c=color, edgecolors="#0F172A", linewidths=1.1,
            alpha=0.95, zorder=5, marker=marker, label=f"{t} ({len(subset)})",
        )

    # Subtle labels for uniquely named water infrastructure
    labeled_seen: set[str] = set()
    label_offsets = {
        "Barathipark water tank": (-14, 12),
        "Ramakrishna Mills Water Tank": (-14, 13),
        "Cheran MaaNagar Water Tank": (11, -12),
        "Puliyakulam Water Tank": (10, -10),
        "Weir (constructed 1972)": (12, -14),
        "Unused Open Well": (12, 9),
    }
    for r in rows:
        name = r["name"]
        if name.startswith("Unnamed ") or name in ("Water Tank",):
            continue
        # Clean label for operator-named Siruvani node
        display_name = name
        if display_name in labeled_seen:
            continue
        labeled_seen.add(display_name)
        dx, dy = label_offsets.get(display_name, (7, 7))
        lx, ly = latlon_to_mercator(r["latitude"], r["longitude"])
        ax_map.annotate(
            display_name,
            (lx, ly),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=7.3,
            color="#E2E8F0",
            fontweight="medium",
            ha="left" if dx >= 0 else "right",
            bbox=dict(boxstyle="round,pad=0.2", fc="#0F172A", ec="#334155", alpha=0.82, lw=0.6),
            arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.6),
            zorder=6,
        )

    # Lat/Lon graticule ticks
    lat_ticks = [10.90, 10.95, 11.00, 11.05, 11.10]
    lon_ticks = [76.85, 76.90, 76.95, 77.00, 77.05]
    ax_map.set_xticks([latlon_to_mercator(11.0, lo)[0] for lo in lon_ticks])
    ax_map.set_xticklabels([f"{lo:.2f}°E" for lo in lon_ticks], color=text_muted, fontsize=8.5)
    ax_map.set_yticks([latlon_to_mercator(la, 76.95)[1] for la in lat_ticks])
    ax_map.set_yticklabels([f"{la:.2f}°N" for la in lat_ticks], color=text_muted, fontsize=8.5)
    ax_map.grid(True, color=grid_col, linestyle="--", linewidth=0.7, alpha=0.9, zorder=1)
    ax_map.set_xlabel("Longitude (WGS 84)", color=text_muted, fontsize=9, labelpad=6)
    ax_map.set_ylabel("Latitude (WGS 84)", color=text_muted, fontsize=9, labelpad=6)

    for sp in ax_map.spines.values():
        sp.set_edgecolor("#334155")
        sp.set_linewidth(1.0)

    # Legend on map
    legend_handles = [
        Line2D([0], [0], marker="o", color="w", label=f"{t} ({sum(1 for r in rows if r['infrastructure_type']==t)})",
               markerfacecolor=TYPE_COLORS.get(t, DEFAULT_COLOR), markeredgecolor="#0F172A",
               markersize=8, linestyle="None")
        for t in TYPE_ORDER
        if any(r["infrastructure_type"] == t for r in rows)
    ]
    leg = ax_map.legend(
        handles=legend_handles,
        title="Infrastructure Type",
        loc="upper left",
        frameon=True,
        facecolor="#0F172A",
        edgecolor="#334155",
        labelcolor=text_main,
        fontsize=8.2,
        title_fontsize=8.8,
        borderpad=0.7,
    )
    leg.get_title().set_color(text_main)

    # Horizontal colorbar cleanly placed underneath the map panel (no overlap with right panels)
    map_pos = ax_map.get_position()
    cax = fig.add_axes([map_pos.x0, 0.068, map_pos.width * 0.62, 0.018])
    sm = matplotlib.cm.ScalarMappable(
        cmap=cmap, norm=matplotlib.colors.Normalize(vmin=1, vmax=max(max_count, 2))
    )
    sm.set_array([])
    cbar = fig.colorbar(sm, cax=cax, orientation="horizontal")
    cbar.set_label("Features per Hexbin (1.15 km radius)", color=text_muted, fontsize=8.5, labelpad=4)
    cbar.set_ticks(list(range(1, max(max_count, 2) + 1)))
    cbar.ax.xaxis.set_tick_params(color=text_muted, labelcolor=text_muted, labelsize=8)
    cbar.outline.set_edgecolor("#334155")

    # Simple 5 km scale bar (at 11°N, 1 m ground = 1 / cos(11°) Mercator m)
    bar_len_merc = 5000.0 / math.cos(math.radians(11.0))
    bx0 = max_x - bar_len_merc - 900
    by0 = min_y + 300
    ax_map.plot([bx0, bx0 + bar_len_merc], [by0, by0], color=text_main, lw=2.5, zorder=7)
    ax_map.plot([bx0, bx0], [by0 - 250, by0 + 250], color=text_main, lw=1.6, zorder=7)
    ax_map.plot([bx0 + bar_len_merc, bx0 + bar_len_merc], [by0 - 250, by0 + 250], color=text_main, lw=1.6, zorder=7)
    ax_map.text(bx0 + bar_len_merc / 2.0, by0 + 500, "5 km", color=text_main,
                ha="center", va="bottom", fontsize=8, fontweight="bold", zorder=7)

    # North Arrow
    nx, ny = max_x - 800, max_y - 1900
    ax_map.annotate(
        "N", xy=(nx, ny + 1400), xytext=(nx, ny - 350),
        ha="center", va="center", color=text_main, fontsize=10, fontweight="bold",
        arrowprops=dict(arrowstyle="-|>", color=text_main, lw=1.8, mutation_scale=14),
        zorder=7,
    )

    # --- TOP RIGHT: COUNTS BAR CHART ---
    ax_bar.set_facecolor(panel_bg)
    counts = Counter(r["infrastructure_type"] for r in rows)
    ordered = [(t, counts.get(t, 0)) for t in TYPE_ORDER if counts.get(t, 0) > 0]
    ordered.reverse()  # largest at top
    labels = [x[0] for x in ordered]
    vals = [x[1] for x in ordered]
    colors = [TYPE_COLORS.get(t, DEFAULT_COLOR) for t in labels]

    bars = ax_bar.barh(labels, vals, color=colors, edgecolor="#0F172A", height=0.62, zorder=3)
    for b, v in zip(bars, vals):
        ax_bar.text(v + 0.4, b.get_y() + b.get_height() / 2.0, str(v),
                    va="center", ha="left", color=text_main, fontsize=9, fontweight="bold")
    ax_bar.set_xlim(0, max(vals) + 4)
    ax_bar.set_title("Verified Features by Type", color=text_main, fontsize=11, fontweight="bold", pad=10)
    ax_bar.tick_params(axis="x", colors=text_muted, labelsize=8.5)
    ax_bar.tick_params(axis="y", colors=text_main, labelsize=8.8)
    ax_bar.grid(axis="x", color=grid_col, linestyle="--", linewidth=0.6, zorder=1)
    for sp in ("top", "right"):
        ax_bar.spines[sp].set_visible(False)
    for sp in ("bottom", "left"):
        ax_bar.spines[sp].set_edgecolor("#334155")

    # --- BOTTOM RIGHT: DATA SUMMARY & QUALITY CARD ---
    ax_info.set_facecolor(panel_bg)
    ax_info.axis("off")
    rect = mpatches.FancyBboxPatch(
        (0.0, 0.0), 1.0, 1.0, boxstyle="round,pad=0.02,rounding_size=0.03",
        facecolor=panel_bg, edgecolor="#334155", linewidth=1.1, transform=ax_info.transAxes,
    )
    ax_info.add_patch(rect)

    top_bin = max(bins.values(), key=lambda x: x[2]) if bins else (0, 0, 0)
    osm_ts = meta.get("osm_timestamp_base", "Unknown")
    fetched = meta.get("fetched_at_utc", "Unknown")[:19].replace("T", " ") + " UTC"
    summary_lines = [
        ("DATASET & PROVENANCE", True),
        (f"• Source: OpenStreetMap (Overpass API)", False),
        (f"• Verified real features: {len(rows)}", False),
        (f"• Raw OSM elements fetched: 69", False),
        (f"• Excluded (non-water/unverified tanks): 24", False),
        (f"• Active hexbin cells: {len(bins)}  (max count: {top_bin[2]})", False),
        (f"• Bounding box: {s:.2f}°N–{n:.2f}°N, {w:.2f}°E–{e:.2f}°E", False),
        (f"• OSM base timestamp: {osm_ts}", False),
        (f"• Fetched at: {fetched}", False),
        ("", False),
        ("NOTES", True),
        ("• Zero fabricated coordinates included.", False),
        ("• BPCL fuel, LPG, debris, and untagged", False),
        ("  storage tanks excluded after tag audit.", False),
        ("• Apartment overlay awaits user-supplied", False),
        ("  real coordinates (template provided).", False),
    ]
    y_pos = 0.91
    for text, is_head in summary_lines:
        if not text:
            y_pos -= 0.03
            continue
        ax_info.text(
            0.055, y_pos, text,
            transform=ax_info.transAxes,
            fontsize=8.7 if not is_head else 9.2,
            fontweight="bold" if is_head else "normal",
            color="#38BDF8" if is_head else text_main,
            va="top",
        )
        y_pos -= 0.056

    # Footer
    fig.text(
        0.055, 0.015,
        "Data © OpenStreetMap contributors (ODbL)  |  Rendered with Python Matplotlib (Web Mercator EPSG:3857)  |  kepler.gl v1 config saved in config/keplergl_config.json",
        fontsize=8.3, color=text_muted,
    )

    fig.savefig(out_path, dpi=200, facecolor=bg)
    plt.close(fig)


def generate_interactive_html(geojson: dict[str, Any], rows: list[dict[str, Any]], out_path: Path) -> None:
    meta = geojson.get("metadata", {})
    data_json = json.dumps(rows, ensure_ascii=False)
    meta_json = json.dumps(meta, ensure_ascii=False)
    colors_json = json.dumps(TYPE_COLORS, ensure_ascii=False)
    order_json = json.dumps(TYPE_ORDER, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>AquaGuard Phase 3 — Coimbatore Water Infrastructure Map</title>
<style>
  :root {{
    --bg: #0b1120;
    --panel: #111827;
    --panel-border: #1e293b;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --accent: #00d4ff;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0; height: 100%; overflow: hidden;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg); color: var(--text);
  }}
  #app {{ display: flex; height: 100vh; width: 100vw; }}
  #sidebar {{
    width: 330px; min-width: 300px; background: var(--panel);
    border-right: 1px solid var(--panel-border);
    display: flex; flex-direction: column; overflow-y: auto; z-index: 10;
  }}
  .header {{
    padding: 16px 18px; border-bottom: 1px solid var(--panel-border);
    background: linear-gradient(135deg, #0f172a, #0b1a30);
  }}
  .header h1 {{ margin: 0 0 4px 0; font-size: 16px; letter-spacing: 0.2px; color: #f8fafc; }}
  .header p {{ margin: 0; font-size: 12px; color: var(--muted); line-height: 1.4; }}
  .badge {{
    display: inline-block; margin-top: 8px; padding: 2px 8px; border-radius: 999px;
    background: rgba(0, 212, 255, 0.12); border: 1px solid rgba(0, 212, 255, 0.35);
    color: var(--accent); font-size: 11px; font-weight: 600;
  }}
  .section {{ padding: 14px 18px; border-bottom: 1px solid var(--panel-border); }}
  .section h2 {{
    margin: 0 0 10px 0; font-size: 11px; text-transform: uppercase;
    letter-spacing: 0.9px; color: var(--muted);
  }}
  .toggle-row {{
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 8px; font-size: 13px; cursor: pointer;
  }}
  .toggle-row input {{ accent-color: var(--accent); width: 15px; height: 15px; cursor: pointer; }}
  .slider-row {{ margin-top: 10px; font-size: 12px; color: var(--muted); }}
  .slider-row input[type=range] {{ width: 100%; accent-color: var(--accent); margin-top: 4px; }}
  .type-item {{
    display: flex; align-items: center; justify-content: space-between;
    font-size: 12.5px; margin-bottom: 6px; cursor: pointer;
  }}
  .type-left {{ display: flex; align-items: center; gap: 8px; }}
  .swatch {{ width: 11px; height: 11px; border-radius: 50%; border: 1px solid #0f172a; }}
  .count {{ color: var(--muted); font-variant-numeric: tabular-nums; font-size: 12px; }}
  .stats-grid {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 8px;
  }}
  .stat-box {{
    background: #0f172a; border: 1px solid var(--panel-border); border-radius: 8px; padding: 9px 10px;
  }}
  .stat-val {{ font-size: 18px; font-weight: 700; color: var(--accent); }}
  .stat-lbl {{ font-size: 11px; color: var(--muted); }}
  .upload-btn {{
    display: block; width: 100%; padding: 8px 10px; border-radius: 8px;
    border: 1px dashed #38bdf8; background: rgba(56, 189, 248, 0.08);
    color: #bae6fd; font-size: 12px; text-align: center; cursor: pointer;
  }}
  .upload-btn:hover {{ background: rgba(56, 189, 248, 0.16); }}
  #apt-status {{ font-size: 11.5px; color: var(--muted); margin-top: 6px; line-height: 1.4; }}
  .meta-note {{ font-size: 11px; color: var(--muted); line-height: 1.45; }}
  #map-wrap {{ flex: 1; position: relative; overflow: hidden; background: #09101d; }}
  canvas {{ display: block; width: 100%; height: 100%; cursor: grab; }}
  canvas:active {{ cursor: grabbing; }}
  #controls {{
    position: absolute; top: 14px; right: 14px; display: flex; flex-direction: column; gap: 6px; z-index: 5;
  }}
  .ctrl-btn {{
    width: 34px; height: 34px; border-radius: 8px; background: rgba(17, 24, 39, 0.92);
    border: 1px solid #334155; color: var(--text); font-size: 16px; cursor: pointer;
    display: flex; align-items: center; justify-content: center;
  }}
  .ctrl-btn:hover {{ border-color: var(--accent); color: var(--accent); }}
  #tooltip {{
    position: absolute; pointer-events: none; display: none; z-index: 20;
    background: rgba(15, 23, 42, 0.96); border: 1px solid #38bdf8;
    border-radius: 9px; padding: 10px 12px; max-width: 300px;
    box-shadow: 0 12px 30px rgba(0,0,0,0.45); font-size: 12px; line-height: 1.45;
  }}
  #tooltip .tt-title {{ font-weight: 700; color: #f8fafc; margin-bottom: 4px; font-size: 13px; }}
  #tooltip .tt-type {{ font-weight: 600; margin-bottom: 6px; font-size: 11.5px; }}
  #tooltip .tt-row {{ display: flex; justify-content: space-between; gap: 10px; }}
  #tooltip .tt-k {{ color: var(--muted); }}
  #tooltip .tt-v {{ color: #e2e8f0; text-align: right; word-break: break-all; }}
  #scale-bar {{
    position: absolute; bottom: 14px; right: 14px; z-index: 5;
    background: rgba(15, 23, 42, 0.85); border: 1px solid #334155;
    border-radius: 6px; padding: 5px 10px; font-size: 11px; color: var(--muted);
  }}
  #bar-line {{ height: 3px; background: var(--text); margin-bottom: 3px; }}
  #legend-ramp {{
    position: absolute; bottom: 14px; left: 14px; z-index: 5;
    background: rgba(15, 23, 42, 0.85); border: 1px solid #334155;
    border-radius: 8px; padding: 8px 10px; font-size: 11px; color: var(--muted);
  }}
  .ramp {{
    width: 170px; height: 8px; border-radius: 4px; margin: 5px 0 3px 0;
    background: linear-gradient(90deg, #1e3a8a, #0284c7, #06b6d4, #10b981, #facc15, #f97316);
  }}
  .ramp-labels {{ display: flex; justify-content: space-between; font-size: 10px; }}
  #detail-card {{
    position: absolute; top: 14px; left: 14px; z-index: 15; display: none;
    background: rgba(15, 23, 42, 0.96); border: 1px solid #334155; border-radius: 10px;
    padding: 12px 14px; max-width: 310px; font-size: 12px; line-height: 1.45;
  }}
  #detail-card a {{ color: #38bdf8; text-decoration: none; }}
  #detail-card a:hover {{ text-decoration: underline; }}
  .close-btn {{
    float: right; cursor: pointer; color: var(--muted); font-size: 15px; line-height: 1;
    border: none; background: transparent;
  }}
</style>
</head>
<body>
<div id="app">
  <aside id="sidebar">
    <div class="header">
      <h1>AquaGuard — Phase 3 Map</h1>
      <p>Coimbatore Water Infrastructure<br/>Tamil Nadu, India</p>
      <span class="badge">REAL OPENSTREETMAP DATA</span>
    </div>

    <div class="section">
      <h2>Summary</h2>
      <div class="stats-grid">
        <div class="stat-box">
          <div class="stat-val" id="stat-visible">0</div>
          <div class="stat-lbl">Visible Features</div>
        </div>
        <div class="stat-box">
          <div class="stat-val" id="stat-hexbins">0</div>
          <div class="stat-lbl">Active Hexbins</div>
        </div>
      </div>
    </div>

    <div class="section">
      <h2>Map Layers</h2>
      <label class="toggle-row">
        <span>Point Layer (Infrastructure)</span>
        <input type="checkbox" id="toggle-points" checked />
      </label>
      <label class="toggle-row">
        <span>Hexbin Density Layer</span>
        <input type="checkbox" id="toggle-hex" checked />
      </label>
      <label class="toggle-row">
        <span>Named Labels</span>
        <input type="checkbox" id="toggle-labels" checked />
      </label>
      <label class="toggle-row">
        <span>OSM Basemap Tiles (Online)</span>
        <input type="checkbox" id="toggle-tiles" checked />
      </label>
      <div class="slider-row">
        Hexbin Radius: <strong id="hex-radius-val" style="color:#f1f5f9">1.15 km</strong>
        <input type="range" id="hex-radius" min="0.5" max="2.5" step="0.05" value="1.15" />
      </div>
    </div>

    <div class="section">
      <h2>Filter by Type</h2>
      <div id="type-filters"></div>
    </div>

    <div class="section">
      <h2>Apartment Overlay (Optional)</h2>
      <label class="upload-btn" for="apt-file">Load apartment_locations.csv</label>
      <input type="file" id="apt-file" accept=".csv" style="display:none" />
      <div id="apt-status">No apartment CSV loaded yet. Use <code>data/apartment_locations_template.csv</code> with real coordinates.</div>
    </div>

    <div class="section">
      <h2>Provenance & Notes</h2>
      <p class="meta-note" id="meta-info"></p>
      <p class="meta-note" style="margin-top:8px;">
        Standalone interactive HTML map matching the kepler.gl v1 configuration saved in
        <code>config/keplergl_config.json</code>. For native kepler.gl WebGL 3D view,
        drag <code>config/keplergl_map_bundle.json</code> onto <strong>kepler.gl/demo</strong>.
      </p>
    </div>
  </aside>

  <main id="map-wrap">
    <canvas id="map"></canvas>

    <div id="controls">
      <button class="ctrl-btn" id="btn-zoom-in" title="Zoom in">+</button>
      <button class="ctrl-btn" id="btn-zoom-out" title="Zoom out">−</button>
      <button class="ctrl-btn" id="btn-reset" title="Reset view">⌂</button>
    </div>

    <div id="legend-ramp">
      <div>Hexbin Density (count / cell)</div>
      <div class="ramp"></div>
      <div class="ramp-labels"><span>1</span><span id="ramp-max">max</span></div>
    </div>

    <div id="scale-bar">
      <div id="bar-line" style="width:80px"></div>
      <div id="bar-label">2 km</div>
    </div>

    <div id="tooltip"></div>
    <div id="detail-card"></div>
  </main>
</div>

<script>
const DATA = {data_json};
const META = {meta_json};
const TYPE_COLORS = {colors_json};
const TYPE_ORDER = {order_json};
const HEX_RAMP = ["#1e3a8a","#0284c7","#06b6d4","#10b981","#facc15","#f97316"];

const EARTH_R = 6378137;
const TILE_SIZE = 256;

function latLonToMerc(lat, lon) {{
  const x = EARTH_R * lon * Math.PI / 180;
  const clamped = Math.max(Math.min(lat, 85.0511), -85.0511);
  const y = EARTH_R * Math.log(Math.tan(Math.PI / 4 + (clamped * Math.PI / 180) / 2));
  return [x, y];
}}

function mercToWorldPx(mx, my, zoom) {{
  const scale = TILE_SIZE * Math.pow(2, zoom);
  const wx = (mx / (2 * Math.PI * EARTH_R) + 0.5) * scale;
  const wy = (0.5 - my / (2 * Math.PI * EARTH_R)) * scale;
  return [wx, wy];
}}

function worldPxToMerc(wx, wy, zoom) {{
  const scale = TILE_SIZE * Math.pow(2, zoom);
  const mx = (wx / scale - 0.5) * (2 * Math.PI * EARTH_R);
  const my = (0.5 - wy / scale) * (2 * Math.PI * EARTH_R);
  return [mx, my];
}}

function hexToRgb(hex) {{
  const h = hex.replace("#", "");
  return [parseInt(h.slice(0,2),16), parseInt(h.slice(2,4),16), parseInt(h.slice(4,6),16)];
}}

function interpolateColor(t) {{
  t = Math.max(0, Math.min(1, t));
  const scaled = t * (HEX_RAMP.length - 1);
  const i = Math.floor(scaled);
  const f = scaled - i;
  const c0 = hexToRgb(HEX_RAMP[i]);
  const c1 = hexToRgb(HEX_RAMP[Math.min(i + 1, HEX_RAMP.length - 1)]);
  const r = Math.round(c0[0] + (c1[0] - c0[0]) * f);
  const g = Math.round(c0[1] + (c1[1] - c0[1]) * f);
  const b = Math.round(c0[2] + (c1[2] - c0[2]) * f);
  return `rgb(${{r}},${{g}},${{b}})`;
}}

// Precompute Mercator coordinates
const POINTS = DATA.map(d => {{
  const [mx, my] = latLonToMerc(Number(d.latitude), Number(d.longitude));
  return {{ ...d, mx, my }};
}});

let APARTMENTS = [];

// Initial view centered on data
const initBbox = META.bbox_swne || [10.90, 76.85, 11.12, 77.08];
const initCenterLat = (initBbox[0] + initBbox[2]) / 2;
const initCenterLon = (initBbox[1] + initBbox[3]) / 2;
const [initMx, initMy] = latLonToMerc(initCenterLat, initCenterLon);

let view = {{ cx: initMx, cy: initMy, zoom: 11.6 }};
let activeTypes = new Set(TYPE_ORDER);
let showPoints = true;
let showHex = true;
let showLabels = true;
let showTiles = true;
let hexRadiusKm = 1.15;
let hoverItem = null;

// Tile cache
const tileCache = new Map();
function getTile(z, x, y) {{
  const key = `${{z}}/${{x}}/${{y}}`;
  if (tileCache.has(key)) return tileCache.get(key);
  const img = new Image();
  img.crossOrigin = "anonymous";
  const rec = {{ img, loaded: false, failed: false }};
  img.onload = () => {{ rec.loaded = true; draw(); }};
  img.onerror = () => {{ rec.failed = true; }};
  // CartoDB Dark Matter tiles for clean dark kepler.gl aesthetic (falls back gracefully when offline)
  img.src = `https://a.basemaps.cartocdn.com/dark_all/${{z}}/${{x}}/${{y}}.png`;
  tileCache.set(key, rec);
  return rec;
}}

// Sidebar setup
const typeFiltersEl = document.getElementById("type-filters");
const counts = {{}};
POINTS.forEach(p => {{ counts[p.infrastructure_type] = (counts[p.infrastructure_type] || 0) + 1; }});
TYPE_ORDER.forEach(t => {{
  if (!counts[t]) return;
  const lbl = document.createElement("label");
  lbl.className = "type-item";
  lbl.innerHTML = `<span class="type-left"><input type="checkbox" checked data-type="${{t}}" /><span class="swatch" style="background:${{TYPE_COLORS[t]||'#94a3b8'}}"></span><span>${{t}}</span></span><span class="count">${{counts[t]}}</span>`;
  lbl.querySelector("input").addEventListener("change", e => {{
    if (e.target.checked) activeTypes.add(t); else activeTypes.delete(t);
    draw();
  }});
  typeFiltersEl.appendChild(lbl);
}});

document.getElementById("meta-info").innerHTML =
  `Source: <strong>${{META.source || "OpenStreetMap (Overpass API)"}}</strong><br/>` +
  `Features: <strong>${{POINTS.length}}</strong> verified real records<br/>` +
  `OSM Base: ${{META.osm_timestamp_base || "N/A"}}<br/>` +
  `Fetched: ${{(META.fetched_at_utc || "").slice(0,19).replace("T"," ")}} UTC`;

// Canvas
const canvas = document.getElementById("map");
const ctx = canvas.getContext("2d");
const tooltip = document.getElementById("tooltip");
const detailCard = document.getElementById("detail-card");

function resize() {{
  const dpr = window.devicePixelRatio || 1;
  const w = canvas.parentElement.clientWidth;
  const h = canvas.parentElement.clientHeight;
  canvas.width = w * dpr;
  canvas.height = h * dpr;
  canvas.style.width = w + "px";
  canvas.style.height = h + "px";
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  draw();
}}

function mercToScreen(mx, my) {{
  const w = canvas.parentElement.clientWidth;
  const h = canvas.parentElement.clientHeight;
  const [cwx, cwy] = mercToWorldPx(view.cx, view.cy, view.zoom);
  const [wx, wy] = mercToWorldPx(mx, my, view.zoom);
  return [w / 2 + (wx - cwx), h / 2 + (wy - cwy)];
}}

function computeHexbins(pts, radiusM) {{
  const sqrt3 = Math.sqrt(3);
  const map = new Map();
  for (const p of pts) {{
    const q = (sqrt3 / 3 * p.mx - 1 / 3 * p.my) / radiusM;
    const r = (2 / 3 * p.my) / radiusM;
    const s = -q - r;
    let rq = Math.round(q), rr = Math.round(r), rs = Math.round(s);
    const dq = Math.abs(rq - q), dr = Math.abs(rr - r), ds = Math.abs(rs - s);
    if (dq > dr && dq > ds) rq = -rr - rs;
    else if (dr > ds) rr = -rq - rs;
    const key = `${{rq}},${{rr}}`;
    map.set(key, (map.get(key) || 0) + 1);
  }}
  const bins = [];
  for (const [key, count] of map.entries()) {{
    const [rq, rr] = key.split(",").map(Number);
    const cx = radiusM * (sqrt3 * rq + (sqrt3 / 2) * rr);
    const cy = radiusM * (1.5 * rr);
    bins.push({{ cx, cy, count }});
  }}
  return bins;
}}

function drawGraticule(w, h) {{
  ctx.strokeStyle = "rgba(51, 65, 85, 0.45)";
  ctx.lineWidth = 1;
  ctx.font = "10px -apple-system, sans-serif";
  ctx.fillStyle = "rgba(148, 163, 184, 0.7)";
  for (let lat = 10.80; lat <= 11.25; lat += 0.05) {{
    const [, my] = latLonToMerc(lat, initCenterLon);
    const [, sy] = mercToScreen(initMx, my);
    if (sy < -10 || sy > h + 10) continue;
    ctx.beginPath(); ctx.moveTo(0, sy); ctx.lineTo(w, sy); ctx.stroke();
    ctx.fillText(lat.toFixed(2) + "°N", 8, sy - 4);
  }}
  for (let lon = 76.75; lon <= 77.20; lon += 0.05) {{
    const [mx] = latLonToMerc(initCenterLat, lon);
    const [sx] = mercToScreen(mx, initMy);
    if (sx < -10 || sx > w + 10) continue;
    ctx.beginPath(); ctx.moveTo(sx, 0); ctx.lineTo(sx, h); ctx.stroke();
    ctx.fillText(lon.toFixed(2) + "°E", sx + 4, h - 8);
  }}
}}

function drawTiles(w, h) {{
  const z = Math.max(2, Math.min(18, Math.round(view.zoom)));
  const factor = Math.pow(2, view.zoom - z);
  const ts = TILE_SIZE * factor;
  const maxTile = Math.pow(2, z);
  const [cwx, cwy] = mercToWorldPx(view.cx, view.cy, view.zoom);
  const minTx = Math.floor((cwx - w / 2) / ts);
  const maxTx = Math.floor((cwx + w / 2) / ts);
  const minTy = Math.floor((cwy - h / 2) / ts);
  const maxTy = Math.floor((cwy + h / 2) / ts);

  ctx.save();
  ctx.globalAlpha = 0.88;
  for (let ty = minTy; ty <= maxTy; ty++) {{
    if (ty < 0 || ty >= maxTile) continue;
    for (let tx = minTx; tx <= maxTx; tx++) {{
      const wxWrapped = ((tx % maxTile) + maxTile) % maxTile;
      const tile = getTile(z, wxWrapped, ty);
      if (tile.loaded) {{
        const dx = w / 2 + (tx * ts - cwx);
        const dy = h / 2 + (ty * ts - cwy);
        ctx.drawImage(tile.img, dx, dy, ts + 0.5, ts + 0.5);
      }}
    }}
  }}
  ctx.restore();
}}

function updateScaleBar() {{
  const cosLat = Math.cos(11.0 * Math.PI / 180);
  const groundMPerPx = (2 * Math.PI * EARTH_R * cosLat) / (TILE_SIZE * Math.pow(2, view.zoom));
  const targetPx = 90;
  const rawM = targetPx * groundMPerPx;
  const niceSteps = [200, 500, 1000, 2000, 5000, 10000, 20000];
  let best = niceSteps[0];
  for (const s of niceSteps) {{
    if (Math.abs(s - rawM) < Math.abs(best - rawM)) best = s;
  }}
  const px = best / groundMPerPx;
  document.getElementById("bar-line").style.width = Math.max(30, Math.round(px)) + "px";
  document.getElementById("bar-label").textContent = best >= 1000 ? `${{best / 1000}} km` : `${{best}} m`;
}}

function draw() {{
  const w = canvas.parentElement.clientWidth;
  const h = canvas.parentElement.clientHeight;
  ctx.fillStyle = "#09101d";
  ctx.fillRect(0, 0, w, h);

  if (showTiles) drawTiles(w, h);
  drawGraticule(w, h);

  const visible = POINTS.filter(p => activeTypes.has(p.infrastructure_type));
  document.getElementById("stat-visible").textContent = visible.length;

  // Hexbin layer
  const radiusM = (hexRadiusKm * 1000) / Math.cos(11.0 * Math.PI / 180);
  const bins = computeHexbins(visible, radiusM);
  document.getElementById("stat-hexbins").textContent = bins.length;
  const maxC = bins.reduce((m, b) => Math.max(m, b.count), 1);
  document.getElementById("ramp-max").textContent = maxC;

  if (showHex) {{
    for (const b of bins) {{
      const norm = maxC > 1 ? (b.count - 1) / (maxC - 1) : 0.35;
      ctx.beginPath();
      for (let i = 0; i < 6; i++) {{
        const ang = (60 * i - 30) * Math.PI / 180;
        const [sx, sy] = mercToScreen(
          b.cx + radiusM * 0.92 * Math.cos(ang),
          b.cy + radiusM * 0.92 * Math.sin(ang)
        );
        if (i === 0) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
      }}
      ctx.closePath();
      ctx.fillStyle = interpolateColor(norm);
      ctx.globalAlpha = 0.45;
      ctx.fill();
      ctx.globalAlpha = 0.7;
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 1;
      ctx.stroke();
      ctx.globalAlpha = 1;
      if (b.count >= 2) {{
        const [cx, cy] = mercToScreen(b.cx, b.cy);
        ctx.fillStyle = "rgba(241,245,249,0.85)";
        ctx.font = "bold 11px -apple-system, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText(String(b.count), cx, cy + 4);
      }}
    }}
  }}

  // Points layer
  if (showPoints) {{
    const drawnLabels = new Set();
    for (const p of visible) {{
      const [sx, sy] = mercToScreen(p.mx, p.my);
      const isHover = hoverItem && hoverItem.osm_id === p.osm_id;
      const r = isHover ? 9.5 : (p.infrastructure_type === "Water Tower" ? 6.5 : 5.5);
      ctx.beginPath();
      ctx.arc(sx, sy, r, 0, Math.PI * 2);
      ctx.fillStyle = TYPE_COLORS[p.infrastructure_type] || "#94a3b8";
      ctx.fill();
      ctx.lineWidth = isHover ? 2.5 : 1.5;
      ctx.strokeStyle = isHover ? "#ffffff" : "#0f172a";
      ctx.stroke();

      if (showLabels && !p.name.startsWith("Unnamed ") && p.name !== "Water Tank" && !drawnLabels.has(p.name)) {{
        drawnLabels.add(p.name);
        ctx.font = "11px -apple-system, sans-serif";
        ctx.textAlign = "left";
        ctx.fillStyle = "#0f172a";
        ctx.fillText(p.name, sx + 10, sy - 5);
        ctx.fillStyle = "#e2e8f0";
        ctx.fillText(p.name, sx + 9, sy - 6);
      }}
    }}
  }}

  // User-uploaded apartment points
  for (const a of APARTMENTS) {{
    const [sx, sy] = mercToScreen(a.mx, a.my);
    ctx.beginPath();
    ctx.moveTo(sx, sy - 8);
    ctx.lineTo(sx + 7, sy + 6);
    ctx.lineTo(sx - 7, sy + 6);
    ctx.closePath();
    ctx.fillStyle = "#facc15";
    ctx.fill();
    ctx.strokeStyle = "#0f172a";
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }}

  updateScaleBar();
}}

// Hit testing
function findNearest(x, y) {{
  let best = null;
  let bestD = 14;
  for (const a of APARTMENTS) {{
    const [sx, sy] = mercToScreen(a.mx, a.my);
    const d = Math.hypot(sx - x, sy - y);
    if (d < bestD) {{ bestD = d; best = {{ ...a, _isApartment: true }}; }}
  }}
  if (showPoints) {{
    for (const p of POINTS) {{
      if (!activeTypes.has(p.infrastructure_type)) continue;
      const [sx, sy] = mercToScreen(p.mx, p.my);
      const d = Math.hypot(sx - x, sy - y);
      if (d < bestD) {{ bestD = d; best = p; }}
    }}
  }}
  return best;
}}

// Drag & zoom
let dragging = false, lastX = 0, lastY = 0;
canvas.addEventListener("mousedown", e => {{ dragging = true; lastX = e.clientX; lastY = e.clientY; }});
window.addEventListener("mouseup", () => {{ dragging = false; }});
window.addEventListener("mousemove", e => {{
  const rect = canvas.getBoundingClientRect();
  const mx = e.clientX - rect.left;
  const my = e.clientY - rect.top;
  if (dragging) {{
    const dx = e.clientX - lastX;
    const dy = e.clientY - lastY;
    lastX = e.clientX; lastY = e.clientY;
    const [cwx, cwy] = mercToWorldPx(view.cx, view.cy, view.zoom);
    const [ncx, ncy] = worldPxToMerc(cwx - dx, cwy - dy, view.zoom);
    view.cx = ncx; view.cy = ncy;
    draw();
    return;
  }}
  if (mx >= 0 && my >= 0 && mx <= rect.width && my <= rect.height) {{
    const hit = findNearest(mx, my);
    hoverItem = hit;
    if (hit) {{
      canvas.style.cursor = "pointer";
      tooltip.style.display = "block";
      tooltip.style.left = Math.min(rect.width - 310, mx + 14) + "px";
      tooltip.style.top = Math.min(rect.height - 170, my + 14) + "px";
      if (hit._isApartment) {{
        tooltip.innerHTML = `<div class="tt-title">${{hit.name}}</div>
          <div class="tt-type" style="color:#facc15">Apartment (User CSV)</div>
          <div class="tt-row"><span class="tt-k">Coordinates</span><span class="tt-v">${{Number(hit.latitude).toFixed(6)}}, ${{Number(hit.longitude).toFixed(6)}}</span></div>
          <div class="tt-row"><span class="tt-k">Area</span><span class="tt-v">${{hit.area_locality || "—"}}</span></div>`;
      }} else {{
        const c = TYPE_COLORS[hit.infrastructure_type] || "#94a3b8";
        tooltip.innerHTML = `<div class="tt-title">${{hit.name}}</div>
          <div class="tt-type" style="color:${{c}}">${{hit.infrastructure_type}}</div>
          <div class="tt-row"><span class="tt-k">Latitude</span><span class="tt-v">${{Number(hit.latitude).toFixed(6)}}</span></div>
          <div class="tt-row"><span class="tt-k">Longitude</span><span class="tt-v">${{Number(hit.longitude).toFixed(6)}}</span></div>
          <div class="tt-row"><span class="tt-k">Operator</span><span class="tt-v">${{hit.operator || "Not tagged"}}</span></div>
          <div class="tt-row"><span class="tt-k">Source</span><span class="tt-v">${{hit.source}}</span></div>
          <div class="tt-row"><span class="tt-k">OSM ID</span><span class="tt-v">${{hit.osm_id}}</span></div>`;
      }}
    }} else {{
      canvas.style.cursor = "grab";
      tooltip.style.display = "none";
    }}
    draw();
  }}
}});

canvas.addEventListener("click", e => {{
  const rect = canvas.getBoundingClientRect();
  const hit = findNearest(e.clientX - rect.left, e.clientY - rect.top);
  if (!hit || hit._isApartment) {{ detailCard.style.display = "none"; return; }}
  detailCard.style.display = "block";
  detailCard.innerHTML = `<button class="close-btn" onclick="this.parentElement.style.display='none'">×</button>
    <div style="font-weight:700;font-size:13px;margin-bottom:4px;">${{hit.name}}</div>
    <div style="color:${{TYPE_COLORS[hit.infrastructure_type]||'#94a3b8'}};font-weight:600;margin-bottom:6px;">${{hit.infrastructure_type}}</div>
    <div><strong>Coords:</strong> ${{Number(hit.latitude).toFixed(6)}}, ${{Number(hit.longitude).toFixed(6)}}</div>
    <div><strong>Operator:</strong> ${{hit.operator || "Not tagged"}}</div>
    <div><strong>Capacity:</strong> ${{hit.capacity || "Not tagged"}}</div>
    <div><strong>OSM ID:</strong> ${{hit.osm_id}}</div>
    <div style="margin-top:6px;"><a href="${{hit.osm_url}}" target="_blank" rel="noopener">Open in OpenStreetMap ↗</a></div>`;
}});

canvas.addEventListener("wheel", e => {{
  e.preventDefault();
  const delta = e.deltaY < 0 ? 0.35 : -0.35;
  view.zoom = Math.max(9, Math.min(17, view.zoom + delta));
  draw();
}}, {{ passive: false }});

document.getElementById("btn-zoom-in").onclick = () => {{ view.zoom = Math.min(17, view.zoom + 0.5); draw(); }};
document.getElementById("btn-zoom-out").onclick = () => {{ view.zoom = Math.max(9, view.zoom - 0.5); draw(); }};
document.getElementById("btn-reset").onclick = () => {{ view = {{ cx: initMx, cy: initMy, zoom: 11.6 }}; draw(); }};

document.getElementById("toggle-points").onchange = e => {{ showPoints = e.target.checked; draw(); }};
document.getElementById("toggle-hex").onchange = e => {{ showHex = e.target.checked; draw(); }};
document.getElementById("toggle-labels").onchange = e => {{ showLabels = e.target.checked; draw(); }};
document.getElementById("toggle-tiles").onchange = e => {{ showTiles = e.target.checked; draw(); }};
document.getElementById("hex-radius").oninput = e => {{
  hexRadiusKm = parseFloat(e.target.value);
  document.getElementById("hex-radius-val").textContent = hexRadiusKm.toFixed(2) + " km";
  draw();
}};

// Optional user apartment CSV loader
document.getElementById("apt-file").addEventListener("change", e => {{
  const file = e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {{
    const lines = reader.result.split(/\\r?\\n/).filter(l => l.trim());
    if (lines.length < 2) {{
      document.getElementById("apt-status").textContent = "CSV has header only — no apartment rows found.";
      return;
    }}
    const headers = lines[0].split(",").map(h => h.trim());
    const idxLat = headers.indexOf("latitude");
    const idxLon = headers.indexOf("longitude");
    const idxName = headers.indexOf("apartment_name");
    const idxArea = headers.indexOf("area_locality");
    if (idxLat < 0 || idxLon < 0) {{
      document.getElementById("apt-status").textContent = "Missing latitude/longitude columns.";
      return;
    }}
    const loaded = [];
    for (let i = 1; i < lines.length; i++) {{
      const cols = lines[i].split(",").map(c => c.trim());
      const lat = parseFloat(cols[idxLat]);
      const lon = parseFloat(cols[idxLon]);
      if (isFinite(lat) && isFinite(lon)) {{
        const [mx, my] = latLonToMerc(lat, lon);
        loaded.push({{ name: cols[idxName] || `Apartment #${{i}}`, area_locality: cols[idxArea] || "", latitude: lat, longitude: lon, mx, my }});
      }}
    }}
    APARTMENTS = loaded;
    document.getElementById("apt-status").textContent = `Loaded ${{loaded.length}} real apartment location(s) (yellow triangles).`;
    draw();
  }};
  reader.readAsText(file);
}});

window.addEventListener("resize", resize);
resize();
</script>
</body>
</html>
"""
    out_path.write_text(html, encoding="utf-8")


def main() -> int:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

    geojson, rows = load_data()
    if not rows:
        print("Error: No rows found in CSV.", file=sys.stderr)
        return 1

    kepler_cfg = build_keplergl_config(rows)
    cfg_path = CONFIG_DIR / "keplergl_config.json"
    with cfg_path.open("w", encoding="utf-8") as f:
        json.dump(kepler_cfg, f, indent=2, ensure_ascii=False)
    print(f"Saved kepler.gl config to {cfg_path}")

    bundle = build_keplergl_bundle(rows, kepler_cfg)
    bundle_path = CONFIG_DIR / "keplergl_map_bundle.json"
    with bundle_path.open("w", encoding="utf-8") as f:
        json.dump(bundle, f, indent=2, ensure_ascii=False)
    print(f"Saved kepler.gl full map bundle to {bundle_path}")

    html_path = EXPORTS_DIR / "aquaguard_coimbatore_map.html"
    generate_interactive_html(geojson, rows, html_path)
    print(f"Saved interactive HTML map to {html_path}")

    png_path = EXPORTS_DIR / "aquaguard_coimbatore_map.png"
    generate_png_export(geojson, rows, png_path)
    print(f"Saved PNG map export to {png_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
