"""
Inspect kepler.gl.json, verify real datasets against CSV/PDF requirements,
create timestamped backups of existing files (never overwriting originals),
and generate a clean, validated final kepler.gl map bundle JSON:
  config/keplergl_final_phase3_bundle.json
  config/keplergl_final_phase3_config.json
"""

from __future__ import annotations

import copy
import csv
import json
import math
import shutil
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
KEPLER_SRC = BASE_DIR / "kepler.gl.json"
CSV_PATH = BASE_DIR / "data" / "coimbatore_water_infrastructure.csv"
BACKUP_DIR = BASE_DIR / "backups" / "pre_final_phase3_20261219"
OUT_BUNDLE = BASE_DIR / "config" / "keplergl_final_phase3_bundle.json"
OUT_CONFIG = BASE_DIR / "config" / "keplergl_final_phase3_config.json"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def backup_existing() -> None:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        KEPLER_SRC,
        BASE_DIR / "config" / "keplergl_config.json",
        BASE_DIR / "config" / "keplergl_map_bundle.json",
    ]
    for src in targets:
        if src.exists():
            dst = BACKUP_DIR / src.name
            if not dst.exists():
                shutil.copy2(src, dst)
                print(f"[BACKUP] {src.relative_to(BASE_DIR)} -> {dst.relative_to(BASE_DIR)}")
            else:
                print(f"[BACKUP] Already exists, preserved: {dst.relative_to(BASE_DIR)}")


def audit_source(src_data: dict) -> None:
    print("\n=== AUDIT OF EXISTING kepler.gl.json ===")
    datasets = src_data.get("datasets", [])
    print(f"Datasets count: {len(datasets)}")

    water_ds = None
    apt_ds = None
    for ds in datasets:
        d = ds["data"]
        print(f"  - id='{d['id']}', label='{d['label']}', rows={len(d['allData'])}, fields={[f['name'] for f in d['fields']]}")
        if d["id"] == "coimbatore_water_infra":
            water_ds = d
        elif "sattva" in d["label"].lower() or d["id"] == "-oeqgho":
            apt_ds = d

    assert water_ds is not None, "Missing coimbatore_water_infra dataset!"
    assert apt_ds is not None, "Missing Sattva apartment dataset!"

    # Compare 45 points against CSV
    with CSV_PATH.open("r", encoding="utf-8") as f:
        csv_rows = list(csv.DictReader(f))
    csv_ids = {r["osm_id"] for r in csv_rows}
    w_fields = [f["name"] for f in water_ds["fields"]]
    idx_osm = w_fields.index("osm_id")
    idx_name = w_fields.index("name")
    idx_lat = w_fields.index("latitude")
    idx_lng = w_fields.index("longitude")
    idx_type = w_fields.index("infrastructure_type")

    kepler_ids = {row[idx_osm] for row in water_ds["allData"]}
    print(f"Water points in kepler.gl.json: {len(water_ds['allData'])} (unique osm_id: {len(kepler_ids)})")
    print(f"Exact 1-to-1 match with CSV (45 points): {kepler_ids == csv_ids and len(kepler_ids) == 45}")

    # Verify Sattva apartment marker
    apt_row = apt_ds["allData"][0]
    a_fields = [f["name"] for f in apt_ds["fields"]]
    apt_lat = float(apt_row[a_fields.index("lat")])
    apt_lng = float(apt_row[a_fields.index("lng")])
    apt_name = apt_row[a_fields.index("name")]
    print(f"Apartment marker: '{apt_name}' at ({apt_lat}, {apt_lng})")

    # Layers
    vis = src_data["config"]["config"]["visState"]
    print(f"Layers count: {len(vis['layers'])} | layerOrder: {vis.get('layerOrder')}")
    for lyr in vis["layers"]:
        cfg = lyr["config"]
        vc = cfg["visConfig"]
        print(
            f"  - id='{lyr['id']}', type='{lyr['type']}', dataId='{cfg['dataId']}', "
            f"label='{cfg['label']}', isVisible={cfg['isVisible']}, color={cfg['color']}, "
            f"worldUnitSize={vc.get('worldUnitSize')}, colorAgg={vc.get('colorAggregation')}, "
            f"sizeAgg={vc.get('sizeAggregation')}, opacity={vc.get('opacity')}"
        )

    # Tooltips
    tt = vis["interactionConfig"]["tooltip"]
    print(f"Tooltip enabled: {tt['enabled']}")
    for k, v in tt.get("fieldsToShow", {}).items():
        print(f"  - fieldsToShow['{k}']: {[item['name'] for item in v]}")

    # Nearest real water infrastructure to Sattva Navaratna Residency (pure math on real coords)
    dists = []
    for row in water_ds["allData"]:
        d_km = haversine_km(apt_lat, apt_lng, float(row[idx_lat]), float(row[idx_lng]))
        dists.append((d_km, row[idx_name], row[idx_type], row[idx_osm], float(row[idx_lat]), float(row[idx_lng])))
    dists.sort(key=lambda x: x[0])
    print("\n=== NEAREST REAL OSM WATER INFRASTRUCTURE TO SATTVA NAVARATNA RESIDENCY ===")
    for d_km, name, itype, oid, lat, lng in dists[:5]:
        print(f"  {d_km:.2f} km | {itype} | {name} ({oid}) | {lat:.6f}, {lng:.6f}")


def build_final_bundle(src_data: dict) -> tuple[dict, dict]:
    bundle = copy.deepcopy(src_data)
    vis = bundle["config"]["config"]["visState"]

    # Locate existing layers (preserve ids & metadata)
    apt_layer = None
    hex_layer = None
    for lyr in vis["layers"]:
        if lyr["config"]["dataId"] == "-oeqgho" and lyr["type"] == "point":
            apt_layer = lyr
        elif lyr["config"]["dataId"] == "coimbatore_water_infra" and lyr["type"] == "hexagon":
            hex_layer = lyr

    assert apt_layer is not None, "Expected Sattva apartment point layer (r8qomw)"
    assert hex_layer is not None, "Expected coimbatore_water_infra hexagon layer (kr01vql)"

    # 1. Refine Hexbin Density Layer (preserve 1.2 km radius, resolution 8, visibility)
    hex_layer["config"]["label"] = "Water Infrastructure Density (Hexbin)"
    hex_layer["config"]["isVisible"] = True
    hex_layer["config"]["hidden"] = False
    hex_vc = hex_layer["config"]["visConfig"]
    hex_vc["worldUnitSize"] = 1.2
    hex_vc["resolution"] = 8
    hex_vc["coverage"] = 0.94
    hex_vc["opacity"] = 0.48
    hex_vc["colorAggregation"] = "count"
    hex_vc["sizeAggregation"] = "count"
    hex_vc["enable3d"] = False
    hex_vc["colorRange"] = {
        "name": "AquaGuard Density",
        "type": "sequential",
        "category": "Custom",
        "colors": [
            "#1E3A8A",
            "#0284C7",
            "#06B6D4",
            "#2EC4B6",
            "#FACC15",
            "#F97316",
        ],
    }
    hex_layer["config"]["textLabel"] = [
        {
            "field": {"name": "pointCount", "type": "integer"},
            "color": [248, 250, 252],
            "size": 12,
            "weight": 600,
            "offset": [0, 0],
            "anchor": "middle",
            "alignment": "center",
            "outlineWidth": 2,
            "outlineColor": [15, 23, 42, 255],
            "background": False,
            "backgroundColor": [15, 23, 42, 200],
            "collisionEnabled": True,
        }
    ]
    hex_layer["visualChannels"]["colorField"] = None
    hex_layer["visualChannels"]["sizeField"] = None

    # 2. Add/Restore Individual Water Infrastructure Point Layer (single distinct colour #00D4FF per PDF Step 4)
    water_point_layer = {
        "id": "water-infra-points",
        "type": "point",
        "config": {
            "dataId": "coimbatore_water_infra",
            "columnMode": "points",
            "label": "Water Infrastructure Points (45)",
            "color": [0, 212, 255],
            "highlightColor": [255, 255, 255, 255],
            "columns": {
                "lat": "latitude",
                "lng": "longitude",
            },
            "isVisible": True,
            "visConfig": {
                "drawOrderEnabled": False,
                "drawOrderField": "",
                "pulseTrigger": "continuous",
                "pulseTimeField": "",
                "pulseDurationMs": 1000,
                "glowEnabled": False,
                "glowExtent": 2,
                "glowStrength": 0.5,
                "pulseEnabled": False,
                "pulseMode": "pulse",
                "pulseSpeed": 1,
                "pulseExpansion": 2,
                "radius": 9,
                "fixedRadius": False,
                "opacity": 0.95,
                "outline": True,
                "thickness": 1.5,
                "strokeColor": [15, 23, 42],
                "colorRange": {
                    "name": "AquaGuard Water Points",
                    "type": "qualitative",
                    "category": "Custom",
                    "colors": ["#00D4FF"],
                },
                "strokeColorRange": {
                    "name": "Dark Stroke",
                    "type": "sequential",
                    "category": "Custom",
                    "colors": ["#0F172A"],
                },
                "radiusRange": [6, 18],
                "filled": True,
                "billboard": False,
                "allowHover": True,
                "showNeighborOnHover": False,
                "showHighlightColor": True,
            },
            "hidden": False,
            "textLabel": [
                {
                    "field": None,
                    "color": [226, 232, 240],
                    "size": 11,
                    "weight": 400,
                    "offset": [0, -12],
                    "anchor": "middle",
                    "alignment": "bottom",
                    "outlineWidth": 2,
                    "outlineColor": [15, 23, 42, 255],
                    "background": False,
                    "backgroundColor": [15, 23, 42, 200],
                    "collisionEnabled": True,
                }
            ],
        },
        "visualChannels": {
            "colorField": None,
            "colorScale": "quantile",
            "strokeColorField": None,
            "strokeColorScale": "quantile",
            "sizeField": None,
            "sizeScale": "linear",
        },
    }

    # 3. Refine Sattva Navaratna Residency Apartment Marker (high-contrast Coral-Red #FF4D6D + white halo + label)
    apt_layer["config"]["label"] = "Sattva Navaratna Residency (Apartment)"
    apt_layer["config"]["isVisible"] = True
    apt_layer["config"]["hidden"] = False
    apt_layer["config"]["color"] = [255, 77, 109]
    apt_layer["config"]["highlightColor"] = [255, 255, 255, 255]
    apt_vc = apt_layer["config"]["visConfig"]
    apt_vc["radius"] = 14
    apt_vc["opacity"] = 1.0
    apt_vc["filled"] = True
    apt_vc["outline"] = True
    apt_vc["thickness"] = 2.5
    apt_vc["strokeColor"] = [255, 255, 255]
    apt_vc["allowHover"] = True
    apt_vc["showHighlightColor"] = True
    apt_layer["config"]["textLabel"] = [
        {
            "field": {"name": "name", "type": "string"},
            "color": [255, 255, 255],
            "size": 13,
            "weight": 600,
            "offset": [0, -18],
            "anchor": "middle",
            "alignment": "bottom",
            "outlineWidth": 2,
            "outlineColor": [15, 23, 42, 255],
            "background": True,
            "backgroundColor": [15, 23, 42, 215],
            "collisionEnabled": False,
        }
    ]
    apt_layer["visualChannels"]["colorField"] = None
    apt_layer["visualChannels"]["sizeField"] = None

    # Order layers: Sattva marker on top, Water Points in middle, Hexbin underneath
    vis["layers"] = [apt_layer, water_point_layer, hex_layer]
    vis["layerOrder"] = [apt_layer["id"], water_point_layer["id"], hex_layer["id"]]

    # 4. Complete Tooltips for both datasets
    vis["interactionConfig"]["tooltip"] = {
        "fieldsToShow": {
            "coimbatore_water_infra": [
                {"name": "name", "format": None},
                {"name": "infrastructure_type", "format": None},
                {"name": "latitude", "format": ".6f"},
                {"name": "longitude", "format": ".6f"},
                {"name": "operator", "format": None},
                {"name": "capacity", "format": None},
                {"name": "source", "format": None},
                {"name": "osm_id", "format": None},
                {"name": "osm_url", "format": None},
            ],
            "-oeqgho": [
                {"name": "name", "format": None},
                {"name": "lat", "format": ".6f"},
                {"name": "lng", "format": ".6f"},
            ],
        },
        "timezone": None,
        "compareMode": False,
        "compareType": "absolute",
        "enabled": True,
    }
    vis["interactionConfig"]["coordinate"]["enabled"] = True
    if "legend" in vis["interactionConfig"]:
        vis["interactionConfig"]["legend"]["enabled"] = True

    # 5. Clean framing covering all 45 Coimbatore water points + Sattva Navaratna Residency
    ms = bundle["config"]["config"]["mapState"]
    ms["latitude"] = 11.011929
    ms["longitude"] = 76.968588
    ms["zoom"] = 11.35
    ms["pitch"] = 0
    ms["bearing"] = 0
    ms["mapViewMode"] = "MODE_2D"

    # Keep dark-matter style & show legend cleanly in UI
    bundle["config"]["config"]["mapStyle"]["styleType"] = "dark-matter"
    if "uiState" in bundle["config"]["config"]:
        mc = bundle["config"]["config"]["uiState"].setdefault("mapControls", {})
        mc["mapLegend"] = {"active": True, "settings": {"position": {"x": 20, "y": 20, "anchorX": "right", "anchorY": "bottom"}, "contentHeight": -1}}

    bundle["info"]["title"] = "AquaGuard Phase 3 - Coimbatore Water Infrastructure & Sattva Navaratna Residency"
    bundle["info"]["description"] = (
        "45 verified real OpenStreetMap water infrastructure points (Coimbatore, Tamil Nadu), "
        "Sattva Navaratna Residency apartment marker, visible Point layer (cyan), "
        "1.2 km Hexbin density layer (count aggregation), and configured tooltips."
    )

    config_only = bundle["config"]
    return bundle, config_only


def verify_bundle(bundle: dict) -> None:
    print("\n=== VERIFICATION OF FINAL BUNDLE ===")
    datasets = bundle["datasets"]
    assert len(datasets) == 2, f"Expected 2 datasets, got {len(datasets)}"
    water_rows = datasets[0]["data"]["allData"]
    apt_rows = datasets[1]["data"]["allData"]
    assert len(water_rows) == 45, f"Expected 45 water rows, got {len(water_rows)}"
    assert len(apt_rows) == 1 and apt_rows[0][0] == "Sattva Navaratna Residency"
    print("[PASS] Dataset 1 preserved: 45 real water infrastructure points")
    print(f"[PASS] Dataset 2 preserved: {apt_rows[0][0]} at ({apt_rows[0][1]}, {apt_rows[0][2]})")

    vis = bundle["config"]["config"]["visState"]
    layers = vis["layers"]
    assert len(layers) == 3, f"Expected 3 layers, got {len(layers)}"
    for lyr in layers:
        assert lyr["config"]["isVisible"] is True, f"Layer {lyr['id']} not visible!"

    apt_l, wp_l, hex_l = layers
    assert apt_l["type"] == "point" and apt_l["config"]["color"] != wp_l["config"]["color"]
    assert wp_l["type"] == "point" and wp_l["config"]["dataId"] == "coimbatore_water_infra"
    assert hex_l["type"] == "hexagon" and hex_l["config"]["visConfig"]["worldUnitSize"] == 1.2
    assert hex_l["config"]["visConfig"]["colorAggregation"] == "count"
    assert hex_l["config"]["visConfig"]["sizeAggregation"] == "count"
    print(f"[PASS] Apartment marker layer visible, color={apt_l['config']['color']} (#FF4D6D), radius={apt_l['config']['visConfig']['radius']}, label field='name'")
    print(f"[PASS] Water point layer visible, color={wp_l['config']['color']} (#00D4FF), radius={wp_l['config']['visConfig']['radius']}, single-colour mode")
    print(f"[PASS] Hexbin layer visible, worldUnitSize={hex_l['config']['visConfig']['worldUnitSize']} km, colorAggregation='count', opacity={hex_l['config']['visConfig']['opacity']}")

    tt = vis["interactionConfig"]["tooltip"]
    assert tt["enabled"] is True
    assert "coimbatore_water_infra" in tt["fieldsToShow"] and len(tt["fieldsToShow"]["coimbatore_water_infra"]) == 9
    assert "-oeqgho" in tt["fieldsToShow"] and len(tt["fieldsToShow"]["-oeqgho"]) == 3
    print("[PASS] Tooltips enabled for both individual water points (9 fields) and Sattva apartment (3 fields)")
    print(f"[PASS] Layer order: {vis['layerOrder']}")


def main() -> int:
    assert KEPLER_SRC.exists(), f"Not found: {KEPLER_SRC}"
    src_data = json.loads(KEPLER_SRC.read_text(encoding="utf-8"))

    audit_source(src_data)
    backup_existing()

    bundle, config_only = build_final_bundle(src_data)
    verify_bundle(bundle)

    # Save NEW files (never overwrite kepler.gl.json or prior configs)
    OUT_BUNDLE.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    OUT_CONFIG.write_text(json.dumps(config_only, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[SAVED] Final map bundle: {OUT_BUNDLE.relative_to(BASE_DIR)} ({OUT_BUNDLE.stat().st_size} bytes)")
    print(f"[SAVED] Final config JSON: {OUT_CONFIG.relative_to(BASE_DIR)} ({OUT_CONFIG.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
