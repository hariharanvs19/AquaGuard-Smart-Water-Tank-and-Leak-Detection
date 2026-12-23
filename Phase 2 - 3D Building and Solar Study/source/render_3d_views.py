"""
Render studio-grade, overlap-free architectural 3D perspectives, close-up views,
rooftop catchment plan, ground site plan, and South/East elevations directly from
building_spec.json and generate_phase2_model.py (Visual Polish v2).

Note: Alternative Python/Matplotlib architectural exports — NOT native Autodesk
FormIt screenshots. Exact building dimensions & Phase 2 calculations unchanged.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.collections import PolyCollection
from matplotlib.patches import Polygon as MplPolygon
import numpy as np

from generate_phase2_model import build_scene, MeshGroup

PHASE2_DIR = Path(__file__).resolve().parent.parent
SPEC_PATH = PHASE2_DIR / "source" / "building_spec.json"
EXPORT_DIR = PHASE2_DIR / "exports"


def shade_color_arch(rgb: List[float], normal: np.ndarray, sun_dir: np.ndarray,
                     sky_dir: np.ndarray, mat_name: str, cam_dir: np.ndarray) -> Tuple[float, float, float]:
    """Two-light architectural daylight shader: warm sun key + cool sky bounce + specular hint."""
    n_dot_s = max(0.0, float(np.dot(normal, sun_dir)))
    n_dot_sky = 0.5 + 0.5 * float(np.dot(normal, sky_dir))
    # Subtle warm/cool tinting
    key_tint = np.array([1.05, 1.02, 0.96])
    fill_tint = np.array([0.86, 0.92, 1.04])
    base = np.array(rgb, dtype=float)
    lit = base * (0.36 * fill_tint * n_dot_sky + 0.72 * key_tint * n_dot_s + 0.16)

    # Specular highlight for glossy materials (Glass, Solar_Panel, Water_Tank_Blue, Sump_Water)
    if mat_name in ("Glass", "Solar_Panel", "Water_Tank_Blue", "Sump_Water", "PV_Frame"):
        half_v = sun_dir + cam_dir
        hn = np.linalg.norm(half_v)
        if hn > 1e-6:
            half_v = half_v / hn
            spec = max(0.0, float(np.dot(normal, half_v))) ** (18.0 if mat_name != "PV_Frame" else 10.0)
            lit += np.array([0.32, 0.36, 0.40]) * spec

    if mat_name == "Lamp_Glow":
        lit = np.array([1.0, 0.90, 0.45])

    return tuple(float(min(1.0, max(0.0, c))) for c in lit)


def project_pt(pt: Tuple[float, float, float], elev_deg: float, azim_deg: float,
               center: Tuple[float, float, float] = (0.0, 2.0, 7.5)) -> Tuple[float, float, float]:
    """Orthonormal isometric projection centered on `center`."""
    cx, cy, cz = pt[0] - center[0], pt[1] - center[1], pt[2] - center[2]
    az = math.radians(azim_deg)
    el = math.radians(elev_deg)
    rx = cx * math.cos(az) - cy * math.sin(az)
    ry = cx * math.sin(az) + cy * math.cos(az)
    sx = rx
    sy = ry * math.sin(el) + cz * math.cos(el)
    depth = ry * math.cos(el) - cz * math.sin(el)  # larger = further away from camera
    return (sx, sy, depth)


def convex_hull(points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
    pts = sorted(set((round(p[0], 3), round(p[1], 3)) for p in points))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def collect_quads_and_tris(grp: MeshGroup):
    verts_3d = grp.verts
    tris = grp.tris
    i = 0
    while i < len(tris):
        if i + 1 < len(tris):
            t0, t1 = tris[i], tris[i + 1]
            if t0[0] == t1[0] and t0[2] == t1[1] and t0[1] == t0[0] + 1 and t0[2] == t0[0] + 2 and t1[2] == t0[0] + 3:
                yield [verts_3d[t0[0]], verts_3d[t0[1]], verts_3d[t0[2]], verts_3d[t1[2]]]
                i += 2
                continue
        t0 = tris[i]
        yield [verts_3d[t0[0]], verts_3d[t0[1]], verts_3d[t0[2]]]
        i += 1


def render_3d_view(groups: List[MeshGroup], palette: dict, elev: float, azim: float,
                   title: str, subtitle: str, out_path: Path, mode: str = "se",
                   center: Tuple[float, float, float] = (0.0, 2.0, 7.5),
                   sun_vec: Tuple[float, float, float] = (0.62, -0.45, 0.64),
                   crop_box: Tuple[float, float, float, float] | None = None) -> None:
    fig, ax = plt.subplots(figsize=(12.6, 8.6), dpi=200)
    # Soft studio sky background
    fig.patch.set_facecolor("#F8FAFC")
    ax.set_facecolor("#EBF3FA")

    sun_dir = np.array(sun_vec, dtype=float)
    sun_dir = sun_dir / np.linalg.norm(sun_dir)
    sky_dir = np.array([0.0, 0.0, 1.0])

    az_rad = math.radians(azim)
    el_rad = math.radians(elev)
    cam_dir = np.array([-math.sin(az_rad) * math.cos(el_rad),
                        -math.cos(az_rad) * math.cos(el_rad),
                        math.sin(el_rad)])

    # Depth buckets keep ground behind building, rear site items behind building,
    # front site items in front of building, and roof equipment crisp on roof!
    bldg_center_depth = project_pt((0.0, 2.0, 8.75), elev, azim, center)[2]
    layer_z = {
        "ground": 2,
        "shadow": 3,
        "site_back": 4,
        "body": 6,
        "facade_trim": 7,
        "facade_glass": 8,
        "pipe": 9,
        "roof_base": 10,
        "roof_equip": 11,
        "site_front": 12,
    }
    buckets = {k: [] for k in layer_z}

    for grp in groups:
        cfg = palette[grp.material]
        base_rgb = cfg["rgb"]
        alpha = cfg.get("alpha", 1.0)
        for poly_3d in collect_quads_and_tris(grp):
            p0, p1, p2 = np.array(poly_3d[0]), np.array(poly_3d[1]), np.array(poly_3d[2])
            n = np.cross(p1 - p0, p2 - p0)
            nl = np.linalg.norm(n)
            if nl < 1e-8:
                continue
            n = n / nl
            # Strict back-face cull on ALL opaque solids AND window boxes (each box has 6 outward faces!)
            if float(np.dot(n, cam_dir)) <= 0.0:
                continue

            # Skip facade windows/frames/accents mounted on hidden rear walls of the building
            if grp.layer in ("facade_trim", "facade_glass"):
                cx_p = sum(v[0] for v in poly_3d) / len(poly_3d)
                cy_p = sum(v[1] for v in poly_3d) / len(poly_3d)
                if cy_p <= -7.95 and cam_dir[1] >= 0.0:
                    continue
                if cy_p >= 11.95 and cam_dir[1] <= 0.0:
                    continue
                if cx_p >= 12.45 and cam_dir[0] <= 0.0:
                    continue
                if cx_p <= -12.45 and cam_dir[0] >= 0.0:
                    continue

            proj = [project_pt(v, elev, azim, center) for v in poly_3d]
            pts_2d = [(p[0], p[1]) for p in proj]
            depth = sum(p[2] for p in proj) / len(proj)

            # Classify site objects & exterior pipes into front vs rear (never draw hidden rear pipes through solid walls!)
            if grp.layer == "site":
                bucket_key = "site_front" if depth < bldg_center_depth + 4.5 else "site_back"
                if mode == "se" and max(v[1] for v in poly_3d) > 12.2:
                    bucket_key = "site_back"
                if mode == "se" and max(v[0] for v in poly_3d) < -12.6 and min(v[1] for v in poly_3d) > -14.0:
                    bucket_key = "site_back"
                if mode == "nw" and min(v[1] for v in poly_3d) < -8.5:
                    bucket_key = "site_back"
            elif grp.layer == "pipe":
                if min(v[2] for v in poly_3d) >= 17.4:
                    bucket_key = "roof_equip"
                elif mode == "nw" and max(v[0] for v in poly_3d) > 12.5:
                    bucket_key = "site_back"
                elif mode == "nw" and max(v[1] for v in poly_3d) < -8.0:
                    bucket_key = "site_back"
                elif mode == "se" and max(v[1] for v in poly_3d) > 12.1 and max(v[0] for v in poly_3d) < 12.5:
                    bucket_key = "site_back"
                elif mode == "se" and max(v[0] for v in poly_3d) < -12.5 and max(v[1] for v in poly_3d) > -7.0:
                    bucket_key = "site_back"
                elif mode == "roof_close" and min(v[2] for v in poly_3d) < 17.4 and max(v[0] for v in poly_3d) < -12.0:
                    bucket_key = "site_back"
                else:
                    bucket_key = "pipe"
            elif grp.layer == "roof_base":
                bucket_key = "roof_base"
            else:
                bucket_key = grp.layer

            sc = shade_color_arch(base_rgb, n, sun_dir, sky_dir, grp.material, cam_dir)
            if grp.material in ("Glass", "Solar_Panel", "Water_Tank_Blue", "Tank_Rib", "Sensor_Pod", "Sump_Cover", "Filter_Unit"):
                ec = (0.06, 0.12, 0.20, 0.55)
                lw = 0.52
            elif grp.material in ("Window_Frame", "PV_Frame", "Steel_Metal", "Gate_Metal"):
                ec = (0.08, 0.11, 0.15, 0.45)
                lw = 0.35
            elif grp.material in ("PVC_Pipe", "Supply_Pipe"):
                ec = (0.04, 0.25, 0.35, 0.45)
                lw = 0.38
            elif grp.layer == "ground":
                ec = (0.20, 0.22, 0.25, 0.16)
                lw = 0.25
            else:
                ec = (0.20, 0.22, 0.25, 0.26)
                lw = 0.30

            # Fine bias inside roof_equip / facade / pipe layers for exact crispness
            if grp.material == "Tank_Rib":
                depth -= 0.15
            elif grp.material == "Sensor_Pod":
                depth -= 0.40
            elif grp.material == "Solar_Panel":
                depth -= 0.25
            elif grp.material == "PV_Frame":
                depth -= 0.10
            elif grp.material == "Green_Shrub":
                depth -= 0.35
            elif grp.material == "Window_Frame":
                depth -= 0.08

            buckets[bucket_key].append((depth, pts_2d, (*sc, alpha), ec, lw))

    # Draw ground shadow cast by main G+4 building (grounded studio feel!)
    if mode in ("se", "nw", "rwh_close"):
        alt_approx = math.degrees(math.asin(max(0.1, sun_dir[2])))
        L = 18.5 / math.tan(math.radians(alt_approx))
        dx_sh, dy_sh = -sun_dir[0] / max(1e-4, math.hypot(sun_dir[0], sun_dir[1])) * L, -sun_dir[1] / max(1e-4, math.hypot(sun_dir[0], sun_dir[1])) * L
        sh_pts_3d = [(-12.5, -8.0, 0.06), (12.5, -8.0, 0.06), (12.5, 12.0, 0.06), (-12.5, 12.0, 0.06),
                     (-12.5 + dx_sh, -8.0 + dy_sh, 0.06), (12.5 + dx_sh, -8.0 + dy_sh, 0.06),
                     (12.5 + dx_sh, 12.0 + dy_sh, 0.06), (-12.5 + dx_sh, 12.0 + dy_sh, 0.06)]
        hull_xy = convex_hull([(p[0], p[1]) for p in sh_pts_3d])
        sh_proj = [(project_pt((hx, hy, 0.06), elev, azim, center)[0], project_pt((hx, hy, 0.06), elev, azim, center)[1]) for hx, hy in hull_xy]
        buckets["shadow"].append((0.0, sh_proj, (0.09, 0.14, 0.24, 0.20), (0, 0, 0, 0), 0.0))

    # Render buckets in exact z-order
    all_pts = []
    for key in sorted(layer_z, key=lambda k: layer_z[k]):
        items = buckets[key]
        if not items:
            continue
        items.sort(key=lambda x: x[0], reverse=True)
        coll = PolyCollection(
            [it[1] for it in items],
            facecolors=[it[2] for it in items],
            edgecolors=[it[3] for it in items],
            linewidths=[it[4] for it in items],
            zorder=layer_z[key],
        )
        ax.add_collection(coll)
        if key != "shadow":
            all_pts.extend([p for it in items for p in it[1]])

    if crop_box is not None:
        ax.set_xlim(crop_box[0], crop_box[1])
        ax.set_ylim(crop_box[2], crop_box[3])
        x_lo, x_hi, y_lo, y_hi = crop_box
    else:
        xs = [p[0] for p in all_pts]
        ys = [p[1] for p in all_pts]
        x_lo, x_hi = min(xs) - 7.5, max(xs) + 8.5
        y_lo, y_hi = min(ys) - 4.5, max(ys) + 7.0
        ax.set_xlim(x_lo, x_hi)
        ax.set_ylim(y_lo, y_hi)

    ax.set_aspect("equal")
    ax.axis("off")

    # Crisp leader-line callouts (always on top, zorder=25)
    callouts = []
    if mode == "se":
        callouts = [
            ((8.0, 7.0, 20.4), (13.8, 12.2, 24.8), "Overhead Tank (OHT)\n3×2×1.5 m = 9,000 L\n+ HC-SR04 Sensor Pod", "#0369A1"),
            ((0.0, 9.0, 20.6), (-3.8, 13.5, 25.2), "Stair & Lift Headroom\n(+3.0 m above roof)", "#334155"),
            ((-7.0, -2.0, 18.2), (-18.0, -4.5, 23.0), "Green Roof (40 m²)\nPlanter Bed + Shrubs", "#15803D"),
            ((4.5, -3.5, 18.1), (-10.0, -11.0, 17.5), "Solar PV Array\n12 Framed Panels, 11° S", "#1E3A8A"),
            ((12.9, 6.8, 10.5), (19.0, 7.5, 13.0), "Blue Rising Main\n(Sump → OHT)", "#1D4ED8"),
            ((12.74, -8.24, 9.2), (19.0, -7.2, 7.6), "PVC RWH Downpipe\n(Ø110, Clamped)", "#0E7490"),
            ((11.0, -9.9, 1.3), (18.8, -9.2, 3.8), "First-Flush + Dual\nRWH Filter", "#0F766E"),
            ((10.5, -12.7, 0.5), (4.5, -18.0, -2.2), "Underground Sump\n4×3×2.5 m = 30,000 L", "#0F4C81"),
            ((14.1, -12.7, 2.3), (15.5, -16.8, -2.2), "Pump Room +\nAquaGuard Panel", "#92400E"),
            ((15.8, -9.2, 0.45), (22.6, -9.2, 0.4), "Recharge Pit\n(Ø1.5 × 3 m)", "#0284C7"),
            ((0.0, -16.0, 1.2), (-12.5, -16.5, -1.2), "Main Gate\n(South Road)", "#991B1B"),
        ]
    elif mode == "nw":
        callouts = [
            ((8.0, 7.0, 20.4), (13.8, 12.0, 25.0), "OHT (9,000 L)\n+ HC-SR04 Pod", "#0369A1"),
            ((0.0, 9.0, 20.6), (1.0, 14.5, 25.5), "Stair & Lift Headroom", "#334155"),
            ((-7.0, -2.0, 18.2), (-16.8, -5.5, 22.8), "Green Roof (40 m²)\n+ Shrubs", "#15803D"),
            ((5.0, -3.8, 18.1), (12.0, -10.0, 22.2), "Solar PV Array\n(12 Panels, ~4.8 kWp)", "#1E3A8A"),
            ((-12.74, 12.24, 9.5), (-18.8, 14.5, 11.5), "PVC RWH\nDownpipe (Ø110)", "#0E7490"),
        ]
    elif mode == "roof_close":
        callouts = [
            ((8.0, 7.0, 20.5), (12.5, 10.5, 22.8), "OHT: 3.0 × 2.0 × 1.5 m = 9,000 L\nRibbed Tank + Ladder + Hatch", "#0369A1"),
            ((8.45, 7.0, 21.1), (13.2, 6.2, 22.1), "AquaGuard HC-SR04\nUltrasonic Sensor Pod", "#B91C1C"),
            ((0.0, 9.0, 20.5), (-4.0, 11.5, 22.8), "Stair & Lift Headroom\n(North Edge — Zero PV Shade)", "#334155"),
            ((-7.0, -2.0, 18.2), (-11.8, -5.2, 20.6), "Green Roof Zone\n8.0 × 5.0 m = 40.0 m²", "#15803D"),
            ((5.0, -3.8, 18.1), (10.5, -7.2, 19.6), "Solar PV Array (2×6)\n24 m², 11° S, ~4.8 kWp", "#1E3A8A"),
            ((12.74, -8.24, 17.6), (14.8, -8.5, 18.6), "Rainwater Hopper\n→ Ø110 Downpipe", "#0E7490"),
            ((12.92, 6.8, 19.2), (15.0, 4.5, 19.8), "Rising Main Inlet\n(from Sump)", "#1D4ED8"),
        ]
    elif mode == "rwh_close":
        callouts = [
            ((12.74, -8.24, 4.0), (14.4, -7.8, 5.4), "SE RWH Downpipe\n(DP-2, Ø110 PVC)", "#0E7490"),
            ((12.15, -9.75, 1.48), (16.5, -9.2, 3.3), "First-Flush Diverter\nStandpipe", "#0E7490"),
            ((11.0, -9.9, 1.3), (7.6, -8.8, 3.4), "Dual-Chamber RWH Filter\n(Sand + Gravel + Carbon)", "#0F766E"),
            ((10.5, -12.7, 0.55), (6.4, -14.8, 1.5), "Underground Sump\n4×3×2.5 m = 30,000 L\n(Water-Level Sight Strip)", "#0F4C81"),
            ((14.9, -13.6, 1.55), (15.4, -15.6, 0.4), "Pump Room +\nAquaGuard Control Box", "#92400E"),
            ((15.8, -9.2, 0.45), (18.6, -8.6, 1.9), "Overflow →\nGroundwater Recharge Pit\n(Ø1.5 m × 3.0 m)", "#0284C7"),
            ((12.92, -3.5, 2.3), (16.6, -2.5, 4.5), "Blue Rising Main\n(to Rooftop OHT)", "#1D4ED8"),
        ]

    for target3d, text3d, txt, clr in callouts:
        tx, ty, _ = project_pt(target3d, elev, azim, center)
        lx, ly, _ = project_pt(text3d, elev, azim, center)
        ax.annotate(
            txt, xy=(tx, ty), xytext=(lx, ly),
            ha="center", va="center", fontsize=7.3 if mode == "se" else 8.0, fontweight="bold", color=clr,
            bbox=dict(boxstyle="round,pad=0.28", facecolor="#FFFFFF", edgecolor=clr, alpha=0.95, linewidth=1.1),
            arrowprops=dict(arrowstyle="-|>", color=clr, lw=1.25, shrinkA=2, shrinkB=2),
            zorder=25,
        )

    # Compass North arrow (top right)
    span_x = x_hi - x_lo
    span_y = y_hi - y_lo
    na_x, na_y = x_hi - span_x * 0.08, y_hi - span_y * 0.12
    np0 = project_pt((0, 0, 0), elev, azim, center)
    np1 = project_pt((0, 5.0, 0), elev, azim, center)
    dx_n, dy_n = np1[0] - np0[0], np1[1] - np0[1]
    ln = math.hypot(dx_n, dy_n) or 1.0
    ar_len = span_x * 0.055
    dx_n, dy_n = dx_n / ln * ar_len, dy_n / ln * ar_len
    ax.annotate("", xy=(na_x + dx_n, na_y + dy_n), xytext=(na_x, na_y),
                arrowprops=dict(arrowstyle="-|>", color="#DC2626", lw=2.6, mutation_scale=16), zorder=26)
    ax.text(na_x + dx_n * 1.38, na_y + dy_n * 1.38, "N", fontsize=10.2, fontweight="bold", color="#991B1B",
            ha="center", va="center", zorder=26,
            bbox=dict(boxstyle="circle,pad=0.18", facecolor="#FFFFFF", edgecolor="#DC2626", linewidth=0.9, alpha=0.94))

    # Spec badge top-left (full views)
    if mode in ("se", "nw"):
        spec_badge = (
            "G+4 Apartment Block  •  5 × 3.5 m = 17.5 m\n"
            "Footprint: 25.0 × 20.0 m = 500 m² [ASSUMED]\n"
            "GFA: 2,500 m²  |  40 Flats  |  C = 0.80\n"
            "Site: 11.017056°N, 76.988619°E [USER DATA]"
        )
        ax.text(x_lo + span_x * 0.02, y_hi - span_y * 0.03, spec_badge,
                ha="left", va="top", fontsize=7.5, fontweight="bold", color="#0F172A",
                bbox=dict(boxstyle="round,pad=0.38", facecolor="#FFFFFF", edgecolor="#94A3B8", alpha=0.95), zorder=26)

    fig.suptitle(title, fontsize=13.4, fontweight="bold", color="#0F172A", y=0.972)
    fig.text(0.5, 0.930, subtitle, ha="center", fontsize=9.0, color="#475569")

    legend_handles = [
        patches.Patch(facecolor=palette["Concrete"]["hex"], edgecolor="#475569", label="Concrete (RCC)"),
        patches.Patch(facecolor=palette["Glass"]["hex"], edgecolor="#1E293B", label="Framed Glazing"),
        patches.Patch(facecolor=palette["Green_Roof"]["hex"], edgecolor="#166534", label="Green Roof (40 m²)"),
        patches.Patch(facecolor=palette["Solar_Panel"]["hex"], edgecolor="#0F172A", label="Solar PV (12 panels)"),
        patches.Patch(facecolor=palette["Water_Tank_Blue"]["hex"], edgecolor="#055CA8", label="OHT 9,000 L"),
        patches.Patch(facecolor=palette["Sensor_Pod"]["hex"], edgecolor="#991B1B", label="HC-SR04 Sensor"),
        patches.Patch(facecolor=palette["PVC_Pipe"]["hex"], edgecolor="#0E7490", label="RWH Downpipe/Filter"),
        patches.Patch(facecolor=palette["Supply_Pipe"]["hex"], edgecolor="#1E3A8A", label="Sump / Rising Main"),
    ]
    fig.legend(handles=legend_handles, loc="lower center", ncol=4, fontsize=8.0, frameon=True,
               facecolor="#FFFFFF", edgecolor="#CBD5E1", bbox_to_anchor=(0.5, 0.032))
    fig.text(0.5, 0.009,
             "Visual Polish v2 — Overlap-free Python 3D export from building_spec.json (NOT a native Autodesk FormIt screenshot).",
             ha="center", fontsize=7.6, color="#64748B", style="italic")

    plt.tight_layout(rect=[0, 0.088, 1, 0.915])
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def render_rooftop_plan(spec: dict, out_path: Path) -> None:
    b = spec["building"]; r = spec["rooftop_elements"]; gw = spec["ground_water_system"]
    ox0, ox1 = b["footprint_origin_in_plot"]["x_min"], b["footprint_origin_in_plot"]["x_max"]
    oy0, oy1 = b["footprint_origin_in_plot"]["y_min"], b["footprint_origin_in_plot"]["y_max"]

    fig, ax = plt.subplots(figsize=(11.5, 8.2), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#F8FAFC")

    ax.add_patch(patches.Rectangle((ox0, oy0), 25.0, 20.0, facecolor="#D9DEE0", edgecolor="#0F172A", linewidth=2.6))
    pt = b["parapet_thickness_m"]
    ax.add_patch(patches.Rectangle((ox0 + pt, oy0 + pt), 25.0 - 2 * pt, 20.0 - 2 * pt,
                                   facecolor="#EAEFF2", edgecolor="#64748B", linewidth=1.0, linestyle="--"))
    # Perimeter gutters
    ax.add_patch(patches.Rectangle((ox0 + pt, oy0 + pt), 25.0 - 2 * pt, 0.22, facecolor="#0DC0D1", edgecolor="#0E7490", linewidth=0.6, alpha=0.8))
    ax.add_patch(patches.Rectangle((ox1 - pt - 0.22, oy0 + pt), 0.22, 20.0 - 2 * pt, facecolor="#0DC0D1", edgecolor="#0E7490", linewidth=0.6, alpha=0.8))

    # Walkways
    ax.add_patch(patches.Rectangle((-3.0, 5.2), 9.4, 1.3, facecolor="#CBD5E1", edgecolor="#64748B", linewidth=0.8))
    ax.add_patch(patches.Rectangle((-3.0, -3.5), 0.9, 8.7, facecolor="#CBD5E1", edgecolor="#64748B", linewidth=0.8))

    for (tx, ty) in [(-12.1, -7.6), (12.1, -7.6), (-12.1, 11.6), (12.1, 11.6)]:
        ax.annotate("", xy=(tx, ty), xytext=(tx * 0.55, 2.0 + (ty - 2.0) * 0.55),
                    arrowprops=dict(arrowstyle="-|>", color="#0284C7", lw=1.4, ls="--", alpha=0.72))

    dp_coords = [(ox0 - 0.24, oy0 - 0.24), (ox1 + 0.24, oy0 - 0.24), (ox0 - 0.24, oy1 + 0.24), (ox1 + 0.24, oy1 + 0.24)]
    for dx, dy in dp_coords:
        ax.add_patch(patches.Circle((dx, dy), 0.36, facecolor="#0DC0D1", edgecolor="#0E7490", linewidth=1.3, zorder=8))
    ax.text(-12.7, -9.0, "DP-1\nØ110", ha="center", va="top", fontsize=7.2, color="#0E7490", fontweight="bold")
    ax.text(12.7, -9.0, "DP-2 (to Filter/Sump)\nØ110", ha="center", va="top", fontsize=7.2, color="#0E7490", fontweight="bold")
    ax.text(-12.7, 12.9, "DP-3\nØ110", ha="center", va="bottom", fontsize=7.2, color="#0E7490", fontweight="bold")
    ax.text(12.7, 12.9, "DP-4\nØ110", ha="center", va="bottom", fontsize=7.2, color="#0E7490", fontweight="bold")

    gr = r["green_roof"]
    ax.add_patch(patches.Rectangle((gr["x_min"], gr["y_min"]), gr["length_ew_m"], gr["width_ns_m"],
                                   facecolor="#3D9942", edgecolor="#14532D", linewidth=1.6, hatch="//", alpha=0.90, zorder=4))
    for sx, sy, sr in [(-9.7, -3.2, 0.55), (-7.0, -3.1, 0.50), (-4.4, -3.2, 0.52),
                       (-9.5, -0.8, 0.52), (-6.8, -0.7, 0.58), (-4.5, -0.9, 0.48)]:
        ax.add_patch(patches.Circle((sx, sy), sr, facecolor="#267833", edgecolor="#14532D", linewidth=0.7, zorder=5))
    ax.text(gr["x_min"] + 4.0, gr["y_min"] + 2.5, "GREEN ROOF ZONE\n8.0 m × 5.0 m = 40.0 m²\n(Cool Roof + Runoff Buffer)",
            ha="center", va="center", fontsize=8.0, fontweight="bold", color="#FFFFFF",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#14532D", alpha=0.80, edgecolor="none"), zorder=6)

    hr = r["headroom"]
    ax.add_patch(patches.Rectangle((hr["x_min"], hr["y_min"]), hr["length_ew_m"], hr["width_ns_m"],
                                   facecolor="#94A3B8", edgecolor="#0F172A", linewidth=1.6, zorder=5))
    ax.text(hr["x_min"] + 2.5, hr["y_min"] + 2.0, "STAIR & LIFT\nHEADROOM\n5.0 × 4.0 m = 20 m²\n(+3.0 m above roof)",
            ha="center", va="center", fontsize=7.4, fontweight="bold", color="#0F172A", zorder=6)

    ot = r["overhead_tank"]
    ax.add_patch(patches.Rectangle((ot["x_min"], ot["y_min"]), ot["length_ew_m"], ot["width_ns_m"],
                                   facecolor="#0A8FE6", edgecolor="#055CA8", linewidth=2.0, zorder=5))
    ax.add_patch(patches.Circle((ot["x_min"] + 0.65, ot["y_min"] + 1.0), 0.30, facecolor="#055CA8", edgecolor="#FFFFFF", linewidth=0.9, zorder=7))
    ax.add_patch(patches.Rectangle((ot["x_min"] + 1.61, ot["y_min"] + 0.66), 0.68, 0.68,
                                   facecolor="#ED4230", edgecolor="#FFFFFF", linewidth=1.0, zorder=7))
    # Rising main inlet pipe into OHT
    ax.plot([ox1 + 0.42, ot["x_min"] + ot["length_ew_m"] - 0.35], [6.8, 6.8], color="#1763D1", linewidth=3.2, zorder=8)
    ax.text(ot["x_min"] + 1.5, ot["y_min"] - 0.38, "OHT: 3.0 × 2.0 × 1.5 m\n9,000 L + Hatch + HC-SR04 Pod",
            ha="center", va="top", fontsize=7.4, fontweight="bold", color="#0C4A6E", zorder=7)

    sp = r["solar_pv"]
    for ry in sp["row_y_positions"]:
        for ci in range(sp["cols"]):
            px = sp["start_x"] + ci * sp["col_spacing_x_m"]
            ax.add_patch(patches.Rectangle((px, ry), sp["panel_length_m"], sp["panel_width_m"],
                                           facecolor="#14387D", edgecolor="#C7CFD6", linewidth=1.0, zorder=5))
            ax.plot([px + sp["panel_length_m"] * 0.5, px + sp["panel_length_m"] * 0.5], [ry, ry + sp["panel_width_m"]],
                    color="#C7CFD6", linewidth=0.7, zorder=6)
    ax.text(sp["start_x"] + 6.4, -5.65, "SOLAR PV: 12 Framed Panels (2×6), 24 m², 11° S (~4.8 kWp)",
            ha="center", va="top", fontsize=7.3, fontweight="bold", color="#1E3A8A")

    ax.annotate("", xy=(ox1, oy1 + 2.4), xytext=(ox0, oy1 + 2.4), arrowprops=dict(arrowstyle="<->", color="#0F172A", lw=1.6))
    ax.text(0.0, oy1 + 2.75, "25.00 m (East – West Gross Length)", ha="center", va="bottom", fontsize=9.8, fontweight="bold")
    ax.annotate("", xy=(ox0 - 2.3, oy1), xytext=(ox0 - 2.3, oy0), arrowprops=dict(arrowstyle="<->", color="#0F172A", lw=1.6))
    ax.text(ox0 - 2.7, 2.0, "20.00 m (North – South Gross Width)", ha="right", va="center", rotation=90, fontsize=9.8, fontweight="bold")
    ax.annotate("N", xy=(15.5, 13.5), xytext=(15.5, 9.8), ha="center", va="bottom", fontsize=11, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color="#DC2626", lw=2.2))

    summary_txt = (
        "ROOF CATCHMENT SUMMARY\n"
        "──────────────────────────\n"
        "Gross Roof Footprint : 500.0 m²\n"
        "  (25.0 m × 20.0 m, ASSUMED)\n"
        "Less Headroom        : −20.0 m²\n"
        "Less OHT Plinth      :  −6.0 m²\n"
        "Net Open RCC Slab    : 474.0 m²\n"
        "Green Roof Zone      :  40.0 m²\n"
        "Solar PV Modules     :  24.0 m²\n"
        "──────────────────────────\n"
        "RWH @ 650 mm (PDF Mid, C=0.8):\n"
        "  Gross: 260,000 L/yr (260.0 kL)\n"
        "  Net  : 246,480 L/yr (246.5 kL)\n"
        "RWH @ 618.5 mm (IMD Normal):\n"
        "  Gross: 247,400 L/yr (247.4 kL)"
    )
    ax.text(-11.8, 10.6, summary_txt, fontsize=7.6, va="top", ha="left", family="monospace",
            bbox=dict(boxstyle="round,pad=0.4", facecolor="#FFFBEB", edgecolor="#F59E0B", linewidth=1.2), zorder=10)

    ax.set_xlim(-17.5, 17.5)
    ax.set_ylim(-11.5, 16.5)
    ax.set_aspect("equal")
    ax.set_title("Rooftop Catchment, Gutters, Drainage & Equipment Plan (Elevation +17.5 m)\n"
                 "AquaGuard P16 — G+4 Apartment Block (Visual Polish v2, Exact Dimensions Unchanged)",
                 fontsize=12.0, fontweight="bold", color="#0F172A", pad=10)
    ax.set_xlabel("East – West (metres)", fontsize=9.5)
    ax.set_ylabel("North – South (metres)", fontsize=9.5)
    ax.grid(True, linestyle=":", color="#CBD5E1", alpha=0.6)
    plt.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def render_site_plan(spec: dict, out_path: Path) -> None:
    s = spec["site"]; gw = spec["ground_water_system"]
    pw = s["plot_length_ew_m"] / 2.0
    pd_s, pd_n = -16.0, -16.0 + s["plot_width_ns_m"]

    fig, ax = plt.subplots(figsize=(11.5, 8.6), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#F1F5F9")

    ax.add_patch(patches.Rectangle((-pw, pd_s), s["plot_length_ew_m"], s["plot_width_ns_m"],
                                   facecolor="#E7E2D4", edgecolor="#334155", linewidth=3.0))
    ax.add_patch(patches.Rectangle((-pw + 0.35, pd_s + 0.35), 13.7, 5.8, facecolor="#BBF7D0", edgecolor="#16A34A", linewidth=0.8))
    ax.add_patch(patches.Rectangle((-pw + 0.35, -8.0), 6.2, 21.0, facecolor="#BBF7D0", edgecolor="#16A34A", linewidth=0.8))
    ax.add_patch(patches.Rectangle((13.85, -7.8), 5.8, 25.4, facecolor="#BBF7D0", edgecolor="#16A34A", linewidth=0.8))
    ax.add_patch(patches.Rectangle((-5.5, pd_s + 0.2), 11.0, 6.3, facecolor="#64748B", edgecolor="#475569", linewidth=0.8))
    ax.add_patch(patches.Rectangle((-13.6, -9.5), 27.2, 1.5, facecolor="#64748B", edgecolor="#475569", linewidth=0.6))
    ax.text(0, -12.3, "DRIVEWAY / ENTRY\n(Parking Apron)", ha="center", va="center", fontsize=8.0, fontweight="bold", color="#FFFFFF")

    ax.add_patch(patches.Rectangle((-12.5, -8.0), 25.0, 20.0, facecolor="#E8E3D9", edgecolor="#0F172A", linewidth=2.2))
    ax.text(0, 2.0, "G+4 APARTMENT BLOCK\n(40 Flats, 5 Levels × 3.5 m = 17.5 m)\nFootprint: 25.0 m × 20.0 m = 500.0 m²\nGFA: 2,500.0 m²  [ASSUMED DESIGN]",
            ha="center", va="center", fontsize=9.2, fontweight="bold", color="#0F172A")

    su = gw["underground_sump"]
    ax.add_patch(patches.Rectangle((su["x_min"], su["y_min"]), su["length_ew_m"], su["width_ns_m"],
                                   facecolor="#38BDF8", edgecolor="#0369A1", linewidth=1.8))
    ax.text(su["x_min"] + 2.0, su["y_min"] + 1.5, "SUMP\n4×3×2.5 m\n30,000 L", ha="center", va="center", fontsize=6.4, fontweight="bold", color="#0C4A6E")

    pr = gw["pump_room"]
    ax.add_patch(patches.Rectangle((pr["x_min"], pr["y_min"]), pr["length_ew_m"], pr["width_ns_m"],
                                   facecolor="#FDE68A", edgecolor="#92400E", linewidth=1.4))
    ax.text(pr["x_min"] + 1.1, pr["y_min"] + 0.9, "Pump\nRm", ha="center", va="center", fontsize=6.3, fontweight="bold", color="#78350F")

    fu = gw["filter_unit"]
    ax.add_patch(patches.Rectangle((fu["x_min"], fu["y_min"]), fu["length_ew_m"], fu["width_ns_m"],
                                   facecolor="#14B8A6", edgecolor="#115E59", linewidth=1.4))
    ax.text(fu["x_min"] + 0.8, fu["y_min"] + 0.6, "RWH\nFilter", ha="center", va="center", fontsize=6.3, fontweight="bold", color="#FFFFFF")

    rp = gw["recharge_pit"]
    ax.add_patch(patches.Circle((rp["center_x"], rp["center_y"]), rp["diameter_m"] / 2.0,
                                facecolor="#3894D6", edgecolor="#1E3A8A", linewidth=1.4))
    ax.text(rp["center_x"], rp["center_y"] + 1.15, "Recharge Pit\n(Ø1.5 m × 3 m)", ha="center", va="bottom", fontsize=6.8, fontweight="bold", color="#1E3A8A")

    # Piping schematic
    ax.plot([12.74, 12.74, 11.8], [-8.24, -9.75, -9.75], color="#0DC0D1", linewidth=2.6)
    ax.plot([11.0, 11.0], [-10.5, -11.2], color="#0DC0D1", linewidth=2.6)
    ax.plot([12.5, 13.0], [-12.7, -12.7], color="#1763D1", linewidth=2.4)
    ax.plot([13.4, 13.4, 12.92, 12.92], [-11.8, -8.0, -8.0, 6.8], color="#1763D1", linewidth=2.4)
    ax.annotate("", xy=(15.05, -9.2), xytext=(12.5, -11.2), arrowprops=dict(arrowstyle="-|>", color="#1763D1", lw=1.6, ls="--"))

    for tx, ty, rad in [(-16.2, -12.6, 1.9), (-16.8, -4.8, 1.65), (-16.2, 13.8, 1.95), (16.4, 13.2, 1.85)]:
        ax.add_patch(patches.Circle((tx, ty), rad, facecolor="#2E823B", edgecolor="#14532D", linewidth=1.0, alpha=0.76))

    ax.plot([-2.5, 2.5], [pd_s, pd_s], color="#DC2626", linewidth=5.0)
    ax.text(0, pd_s - 0.9, "MAIN ENTRANCE GATE (5.0 m wide, South Road Frontage)", ha="center", va="top",
            fontsize=8.6, fontweight="bold", color="#991B1B")

    ax.annotate("", xy=(pw, pd_n + 1.4), xytext=(-pw, pd_n + 1.4), arrowprops=dict(arrowstyle="<->", color="#0F172A", lw=1.5))
    ax.text(0, pd_n + 1.75, "40.0 m Plot Width (East – West)", ha="center", va="bottom", fontsize=9.4, fontweight="bold")
    ax.annotate("", xy=(-pw - 1.5, pd_n), xytext=(-pw - 1.5, pd_s), arrowprops=dict(arrowstyle="<->", color="#0F172A", lw=1.5))
    ax.text(-pw - 1.9, 1.0, "34.0 m Plot Depth (North – South)", ha="right", va="center", rotation=90, fontsize=9.4, fontweight="bold")
    ax.annotate("N", xy=(22.0, 15.5), xytext=(22.0, 11.2), ha="center", va="bottom", fontsize=11.5, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color="#DC2626", lw=2.3))

    ax.text(-19.5, 16.9,
            f"Site Pin (USER DATA from Phase 3): Sattva Navaratna Residency\nLat: {s['latitude_deg']}°N  |  Lon: {s['longitude_deg']}°E  (Coimbatore, TN)",
            fontsize=7.9, va="top", ha="left", fontweight="bold", color="#0F172A",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#DCFCE7", edgecolor="#16A34A", linewidth=1.0))

    ax.set_xlim(-24.5, 24.5)
    ax.set_ylim(-19.5, 21.5)
    ax.set_aspect("equal")
    ax.set_title("Site Layout Plan — Building, Sump Near Gate, RWH Filter, Rising Main & Recharge Pit\n"
                 "Plot: 40.0 m × 34.0 m = 1,360 m² (ASSUMED Context)  |  Sattva Coordinates (REAL, Phase 3)",
                 fontsize=11.8, fontweight="bold", color="#0F172A", pad=10)
    ax.set_xlabel("East – West (metres)", fontsize=9.5)
    ax.set_ylabel("North – South (metres)", fontsize=9.5)
    ax.grid(True, linestyle=":", color="#CBD5E1", alpha=0.6)
    plt.tight_layout()
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def render_elevations(spec: dict, out_path: Path) -> None:
    b = spec["building"]
    fh = b["floor_to_floor_height_m"]
    H = b["structural_height_m"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 7.6), dpi=200, gridspec_kw={"width_ratios": [1.22, 1.0]})
    fig.patch.set_facecolor("#FFFFFF")

    def draw_elev(ax, width_m: float, x_label: str, title: str, is_south: bool):
        ax.set_facecolor("#E3F2FD")
        ax.add_patch(patches.Rectangle((-width_m / 2 - 4, -3.0), width_m + 8, 3.0, facecolor="#C7BEA9", edgecolor="#475569", linewidth=1.0))
        ax.axhline(0, color="#0F172A", linewidth=2.2)

        # Stacked floor walls + crisp slab bands (matches v2 model!)
        for lvl in range(b["levels"]):
            zl = lvl * fh
            ax.add_patch(patches.Rectangle((-width_m / 2, zl), width_m, fh - 0.25, facecolor="#E8E3D9", edgecolor="#475569", linewidth=0.9))
            ax.add_patch(patches.Rectangle((-width_m / 2 - 0.26, zl + fh - 0.25), width_m + 0.52, 0.25, facecolor="#6E7A8A", edgecolor="#0F172A", linewidth=0.9))
            bays = [(-10.8, 2.2), (-7.2, 2.2), (-4.5, 1.5), (2.3, 1.5), (5.0, 2.2), (8.6, 2.2)] if is_south else [(-6.2, 2.4), (-1.6, 2.4), (3.0, 2.4), (7.6, 2.4)]
            for bx, bw in bays:
                if is_south and lvl == 0 and bx in (-4.5, 2.3):
                    continue
                ax.add_patch(patches.Rectangle((bx - 0.08, zl + 0.80), bw + 0.16, 1.96, facecolor="#2E3845", edgecolor="#0F172A", linewidth=0.6))
                ax.add_patch(patches.Rectangle((bx, zl + 0.88), bw, 1.80, facecolor="#3D9CDB", edgecolor="#1E293B", linewidth=0.6))
                ax.plot([bx + bw / 2, bx + bw / 2], [zl + 0.88, zl + 2.68], color="#2E3845", linewidth=0.9)
                ax.plot([bx, bx + bw], [zl + 1.78, zl + 1.78], color="#2E3845", linewidth=0.8)
            if is_south:
                if lvl == 0:
                    ax.add_patch(patches.Rectangle((-1.85, 0.24), 3.70, 2.81, facecolor="#3D9CDB", edgecolor="#2E3845", linewidth=1.4))
                    ax.add_patch(patches.Rectangle((-2.85, 3.22), 5.70, 0.30, facecolor="#C2613D", edgecolor="#7C2D12", linewidth=0.9))
                else:
                    ax.add_patch(patches.Rectangle((-1.35, zl + 0.88), 2.70, 1.80, facecolor="#3D9CDB", edgecolor="#2E3845", linewidth=1.0))
            ax.text(-width_m / 2 - 0.8, zl + fh / 2.0, f"L{lvl}\n({zl:.1f}–{zl+fh:.1f}m)", ha="right", va="center", fontsize=7.0, fontweight="bold", color="#334155")

        # Parapet
        ax.add_patch(patches.Rectangle((-width_m / 2, H), width_m, 1.0, facecolor="#E8E3D9", edgecolor="#0F172A", linewidth=1.2))
        ax.add_patch(patches.Rectangle((-width_m / 2 - 0.06, H + 1.0), width_m + 0.12, 0.08, facecolor="#6E7A8A", edgecolor="#0F172A", linewidth=0.8))

        if is_south:
            # Terracotta fins
            ax.add_patch(patches.Rectangle((-2.65, 0), 0.40, H + 0.55, facecolor="#C2613D", edgecolor="#7C2D12", linewidth=0.8))
            ax.add_patch(patches.Rectangle((2.25, 0), 0.40, H + 0.55, facecolor="#C2613D", edgecolor="#7C2D12", linewidth=0.8))
            # Headroom, OHT + ribs + sensor + green roof
            ax.add_patch(patches.Rectangle((-2.5, H), 5.0, 3.0, facecolor="#E8E3D9", edgecolor="#0F172A", linewidth=1.3))
            ax.text(0, H + 3.25, "Headroom\n+20.5 m", ha="center", va="bottom", fontsize=7.2, fontweight="bold")
            ax.add_patch(patches.Rectangle((6.5, H), 3.0, 1.2, facecolor="#66707D", edgecolor="#0F172A", linewidth=0.9))
            ax.add_patch(patches.Rectangle((6.5, H + 1.2), 3.0, 1.5, facecolor="#0A8FE6", edgecolor="#055CA8", linewidth=1.4))
            for rz in [H + 1.52, H + 1.95, H + 2.38]:
                ax.plot([6.45, 9.55], [rz, rz], color="#055CA8", linewidth=1.6)
            ax.add_patch(patches.Rectangle((8.11, H + 2.7), 0.68, 0.45, facecolor="#ED4230", edgecolor="#7F1D1D", linewidth=0.8))
            ax.text(8.0, H + 3.35, "OHT 9,000 L\n+20.2 m", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#0369A1")
            ax.add_patch(patches.Rectangle((-11.0, H + 1.0), 8.0, 0.25, facecolor="#3D9942", edgecolor="#14532D", linewidth=0.8))
            # Corner cyan RWH downpipes
            ax.plot([-12.74, -12.74], [0.2, H + 0.25], color="#0DC0D1", linewidth=3.4)
            ax.plot([12.74, 12.74], [0.2, H + 0.25], color="#0DC0D1", linewidth=3.4)
            # Underground sump below grade
            ax.add_patch(patches.Rectangle((8.5, -2.5), 4.0, 2.5, facecolor="#0FB8F0", edgecolor="#0369A1", linewidth=1.5, linestyle="--", alpha=0.85))
            ax.text(10.5, -1.25, "Sump\n30 kL", ha="center", va="center", fontsize=6.8, fontweight="bold", color="#0C4A6E")
        else:
            # East side: South LEFT (-10), North RIGHT (+10)
            ax.add_patch(patches.Rectangle((5.0, H), 4.0, 3.0, facecolor="#E8E3D9", edgecolor="#0F172A", linewidth=1.3))
            ax.add_patch(patches.Rectangle((4.0, H), 2.0, 1.2, facecolor="#66707D", edgecolor="#0F172A", linewidth=0.9))
            ax.add_patch(patches.Rectangle((4.0, H + 1.2), 2.0, 1.5, facecolor="#0A8FE6", edgecolor="#055CA8", linewidth=1.4))
            ax.text(5.0, H + 3.25, "OHT (1.5 m)", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#0369A1")
            for ry_off in [-7.2, -3.8]:
                ax.plot([ry_off, ry_off + 1.15], [H + 1.05, H + 1.32], color="#14387D", linewidth=4.2)
            ax.text(-5.2, H + 1.65, "PV 11° S", ha="center", va="bottom", fontsize=7.0, fontweight="bold", color="#1E3A8A")
            # Downpipes + Royal-blue Rising Main
            ax.plot([-10.24, -10.24], [0.2, H + 0.25], color="#0DC0D1", linewidth=3.4)
            ax.plot([10.24, 10.24], [0.2, H + 0.25], color="#0DC0D1", linewidth=3.4)
            ax.plot([4.8, 4.8], [0.45, H + 2.85], color="#1763D1", linewidth=2.8)
            ax.add_patch(patches.Rectangle((-14.2, -2.5), 3.0, 2.5, facecolor="#0FB8F0", edgecolor="#0369A1", linewidth=1.5, linestyle="--", alpha=0.85))
            ax.text(-12.7, -1.25, "Sump\n30 kL", ha="center", va="center", fontsize=6.6, fontweight="bold", color="#0C4A6E")

        ax.annotate("", xy=(width_m / 2 + 1.6, H), xytext=(width_m / 2 + 1.6, 0),
                    arrowprops=dict(arrowstyle="<->", color="#991B1B", lw=1.6))
        ax.text(width_m / 2 + 1.95, H / 2.0, "17.5 m\n(5 × 3.5 m\nRoof Slab)", va="center", ha="left", fontsize=7.6, fontweight="bold", color="#991B1B")
        ax.set_xlim(-width_m / 2 - 4.8, width_m / 2 + 5.6)
        ax.set_ylim(-3.2, 24.8)
        ax.set_aspect("equal")
        ax.set_xlabel(x_label, fontsize=9.2, fontweight="bold")
        ax.set_ylabel("Height relative to Ground (m)", fontsize=9.2, fontweight="bold")
        ax.set_title(title, fontsize=11.0, fontweight="bold", color="#0F172A", pad=8)
        ax.grid(axis="y", linestyle=":", color="#94A3B8", alpha=0.55)

    draw_elev(ax1, 25.0, "West  ←  East–West (m)  →  East", "South (Front) Elevation — 25.0 m Wide", is_south=True)
    draw_elev(ax2, 20.0, "South  ←  South–North (m)  →  North", "East (Side) Elevation — 20.0 m Deep", is_south=False)
    fig.suptitle("AquaGuard P16 — Architectural Elevations (Visual Polish v2, Floor-to-Floor = 3.5 m)",
                 fontsize=12.8, fontweight="bold", color="#0F172A", y=0.98)
    fig.text(0.5, 0.014,
             "Cyan lines = Ø110 PVC rainwater downpipes  |  Blue vertical line = Sump→OHT rising main  |  Dashed below grade = 30,000 L sump.\n"
             "Key Elevations: Ground = 0.0 m  |  Roof slab = +17.5 m  |  Parapet = +18.5 m  |  OHT top = +20.2 m  |  Headroom top = +20.5 m.",
             ha="center", fontsize=7.9, color="#475569", style="italic")
    plt.tight_layout(rect=[0, 0.105, 1, 0.94])
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def main() -> None:
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    groups = build_scene(spec)
    palette = spec["materials_palette"]

    render_3d_view(
        groups, palette, elev=29, azim=-46, mode="se",
        title="AquaGuard P16 — G+4 Apartment 3D Model (South-East Hero View)",
        subtitle="Visual Polish v2 • Overlap-Free Slabs & Framed Glazing • OHT 9,000 L • Sump 30,000 L • RWH Filter • PV & Green Roof",
        out_path=EXPORT_DIR / "view_3d_isometric_se.png",
    )
    render_3d_view(
        groups, palette, elev=31, azim=134, mode="nw",
        title="AquaGuard P16 — G+4 Apartment 3D Model (North-West Rear View)",
        subtitle="Rear Facade, Stair/Lift Headroom, OHT + HC-SR04 Pod, Framed Solar PV, Green Roof & PVC Downpipes",
        out_path=EXPORT_DIR / "view_3d_isometric_nw.png",
    )
    render_3d_view(
        groups, palette, elev=34, azim=-40, mode="roof_close",
        center=(1.0, 1.5, 18.2),
        title="AquaGuard P16 — Rooftop Close-Up (Tank, Solar PV, Green Roof & Gutters)",
        subtitle="Exact Dimensions: OHT 3×2×1.5 m (9,000 L) • Green Roof 40 m² • Solar PV 12 Panels (24 m², 11° S) • Headroom 20 m²",
        out_path=EXPORT_DIR / "view_3d_rooftop_closeup.png",
        crop_box=(-16.5, 19.5, -10.5, 12.0),
    )
    render_3d_view(
        groups, palette, elev=24, azim=-36, mode="rwh_close",
        center=(12.8, -10.6, 1.5),
        title="AquaGuard P16 — Rainwater Collection, Filter, Pump Room & Sump Close-Up",
        subtitle="DP-2 (Ø110 PVC) → First-Flush Diverter → Dual-Chamber Filter → 30,000 L Sump → Rising Main & Recharge Pit",
        out_path=EXPORT_DIR / "view_3d_rwh_closeup.png",
        crop_box=(-8.5, 10.5, -4.5, 7.2),
    )
    render_rooftop_plan(spec, EXPORT_DIR / "view_rooftop_plan.png")
    render_site_plan(spec, EXPORT_DIR / "view_site_plan.png")
    render_elevations(spec, EXPORT_DIR / "view_elevation_south_east.png")

    print("[DONE] Upgraded v2 architectural views exported:")
    for fname in ["view_3d_isometric_se.png", "view_3d_isometric_nw.png",
                  "view_3d_rooftop_closeup.png", "view_3d_rwh_closeup.png",
                  "view_rooftop_plan.png", "view_site_plan.png", "view_elevation_south_east.png"]:
        p = EXPORT_DIR / fname
        print(f"  - {p.relative_to(PHASE2_DIR.parent)} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
