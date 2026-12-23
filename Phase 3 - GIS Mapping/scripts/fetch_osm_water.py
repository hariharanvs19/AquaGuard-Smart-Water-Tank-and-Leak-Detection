"""
Fetch real water infrastructure data for Coimbatore, Tamil Nadu, India
from OpenStreetMap using the Overpass API.

Features:
- Queries multiple water-related OSM tags (water towers, storage tanks,
  water works, pumping stations, reservoirs, wells, drinking water, etc.)
- Falls back across public Overpass API mirrors and smaller bounding boxes
  if a server times out or is rate-limited.
- Preserves raw Overpass JSON for full reproducibility and auditability.
- Outputs GeoJSON and CSV strictly from real OpenStreetMap elements
  (never fabricates coordinates or attributes).
"""

from __future__ import annotations

import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

# Output paths (saved in project root directory)
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
DATA_DIR = BASE_DIR / "data"

# Overpass API endpoints (in order of preference)
OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.openstreetmap.ru/api/interpreter",
]

# Geographic bounding boxes (south, west, north, east)
# Primary: Coimbatore city & immediate metropolitan area
BBOX_FULL = (10.90, 76.85, 11.12, 77.08)
# Fallback (smaller core city bbox if full bbox times out)
BBOX_CORE = (10.95, 76.90, 11.07, 77.04)

USER_AGENT = "AquaGuard-StudentProject/1.0 (OpenStreetMap Overpass query; Coimbatore)"


def build_query(bbox: tuple[float, float, float, float], timeout_sec: int = 60) -> str:
    s, w, n, e = bbox
    return f"""
[out:json][timeout:{timeout_sec}];
(
  node["man_made"="water_tower"]({s},{w},{n},{e});
  way["man_made"="water_tower"]({s},{w},{n},{e});
  relation["man_made"="water_tower"]({s},{w},{n},{e});

  node["man_made"="water_works"]({s},{w},{n},{e});
  way["man_made"="water_works"]({s},{w},{n},{e});
  relation["man_made"="water_works"]({s},{w},{n},{e});

  node["man_made"="reservoir_covered"]({s},{w},{n},{e});
  way["man_made"="reservoir_covered"]({s},{w},{n},{e});

  node["man_made"="storage_tank"]["content"="water"]({s},{w},{n},{e});
  way["man_made"="storage_tank"]["content"="water"]({s},{w},{n},{e});

  node["man_made"="pumping_station"]["substance"="water"]({s},{w},{n},{e});
  way["man_made"="pumping_station"]["substance"="water"]({s},{w},{n},{e});
  node["man_made"="water_well"]({s},{w},{n},{e});
  way["man_made"="water_well"]({s},{w},{n},{e});

  node["amenity"="water_point"]({s},{w},{n},{e});
  node["amenity"="drinking_water"]({s},{w},{n},{e});

  node["landuse"="reservoir"]({s},{w},{n},{e});
  way["landuse"="reservoir"]({s},{w},{n},{e});
  node["water"="reservoir"]({s},{w},{n},{e});
  way["water"="reservoir"]({s},{w},{n},{e});
  relation["water"="reservoir"]({s},{w},{n},{e});

  node["utility"="water"]({s},{w},{n},{e});
  way["utility"="water"]({s},{w},{n},{e});
);
out center tags;
""".strip()


def classify_infrastructure(tags: dict[str, Any]) -> str:
    man_made = tags.get("man_made", "")
    amenity = tags.get("amenity", "")
    landuse = tags.get("landuse", "")
    water = tags.get("water", "")
    utility = tags.get("utility", "")

    if man_made == "water_tower":
        return "Water Tower"
    if man_made == "water_works":
        return "Water Works"
    if man_made == "reservoir_covered":
        return "Covered Reservoir"
    if man_made == "storage_tank":
        return "Water Storage Tank" if tags.get("content") == "water" else "Storage Tank"
    if man_made == "pumping_station":
        return "Water Pumping Station"
    if man_made == "water_well":
        return "Water Well"
    if amenity == "water_point":
        return "Water Point"
    if amenity == "drinking_water":
        return "Drinking Water"
    if landuse == "reservoir" or water == "reservoir":
        return "Reservoir"
    if utility == "water":
        return "Water Utility"
    return "Water Infrastructure"


def extract_coords(el: dict[str, Any]) -> tuple[float, float] | None:
    if el.get("type") == "node" and "lat" in el and "lon" in el:
        return float(el["lat"]), float(el["lon"])
    center = el.get("center")
    if isinstance(center, dict) and "lat" in center and "lon" in center:
        return float(center["lat"]), float(center["lon"])
    return None


def is_water_related(tags: dict[str, Any]) -> bool:
    """Only keep storage tanks explicitly tagged with water-related content."""
    if tags.get("man_made") == "storage_tank":
        content = str(tags.get("content", "")).strip().lower()
        return content in {"water", "potable_water", "drinking_water", "rainwater"}
    return True


def fetch_overpass() -> tuple[dict[str, Any], str, tuple[float, float, float, float]]:
    attempts: list[tuple[str, tuple[float, float, float, float]]] = []
    for bbox in (BBOX_FULL, BBOX_CORE):
        for endpoint in OVERPASS_ENDPOINTS:
            attempts.append((endpoint, bbox))

    last_err: Exception | None = None
    headers = {"User-Agent": USER_AGENT}

    for endpoint, bbox in attempts:
        query = build_query(bbox, timeout_sec=60)
        print(f"Querying {endpoint} with bbox={bbox} ...")
        try:
            resp = requests.post(
                endpoint,
                data={"data": query},
                headers=headers,
                timeout=75,
            )
            if resp.status_code == 200:
                payload = resp.json()
                elements = payload.get("elements", [])
                print(f"Success! Received {len(elements)} raw OSM elements from {endpoint}.")
                return payload, endpoint, bbox
            print(f"HTTP {resp.status_code} from {endpoint}: {resp.text[:200]}")
            last_err = RuntimeError(f"HTTP {resp.status_code} from {endpoint}")
        except Exception as exc:
            print(f"Error from {endpoint}: {exc}")
            last_err = exc
        time.sleep(2)

    raise RuntimeError(f"All Overpass API attempts failed. Last error: {last_err}")


def main() -> int:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = RAW_DIR / "overpass_coimbatore_water_raw.json"

    if "--from-raw" in sys.argv:
        with raw_path.open("r", encoding="utf-8") as f:
            raw_obj = json.load(f)
        meta = raw_obj["metadata"]
        endpoint = meta["endpoint"]
        bbox = tuple(meta["bbox_swne"])
        fetched_at = meta["fetched_at_utc"]
        payload = {
            "elements": raw_obj["elements"],
            "osm3s": {"timestamp_osm_base": meta.get("osm_timestamp_base")},
        }
        print(f"Loaded {len(payload['elements'])} raw elements from {raw_path}")
    else:
        payload, endpoint, bbox = fetch_overpass()
        fetched_at = datetime.now(timezone.utc).isoformat()
        with raw_path.open("w", encoding="utf-8") as f:
            json.dump(
                {
                    "metadata": {
                        "source": "OpenStreetMap via Overpass API",
                        "endpoint": endpoint,
                        "bbox_swne": list(bbox),
                        "fetched_at_utc": fetched_at,
                        "osm_timestamp_base": payload.get("osm3s", {}).get("timestamp_osm_base"),
                    },
                    "elements": payload.get("elements", []),
                },
                f,
                indent=2,
                ensure_ascii=False,
            )
        print(f"Saved raw Overpass data to {raw_path}")

    records: list[dict[str, Any]] = []
    features: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    skipped_non_water_tanks = 0
    skipped_no_coords = 0

    for el in payload.get("elements", []):
        osm_type = el.get("type", "")
        osm_id = el.get("id")
        uid = f"{osm_type}/{osm_id}"
        if uid in seen_ids:
            continue
        seen_ids.add(uid)

        tags = el.get("tags") or {}
        if not is_water_related(tags):
            skipped_non_water_tanks += 1
            continue

        coords = extract_coords(el)
        if coords is None:
            skipped_no_coords += 1
            continue

        lat, lon = coords
        infra_type = classify_infrastructure(tags)
        name = (
            tags.get("name")
            or tags.get("name:en")
            or tags.get("official_name")
            or f"Unnamed {infra_type} ({osm_type}/{osm_id})"
        )
        operator = tags.get("operator", "")
        capacity = tags.get("capacity", "")
        elevation = tags.get("ele", "")
        description = tags.get("description", "")
        source_tag = tags.get("source", "")
        source = f"OpenStreetMap (Overpass API) - {source_tag}" if source_tag else "OpenStreetMap (Overpass API)"

        props = {
            "osm_id": uid,
            "name": name,
            "infrastructure_type": infra_type,
            "latitude": round(lat, 7),
            "longitude": round(lon, 7),
            "operator": operator,
            "capacity": capacity,
            "elevation": elevation,
            "description": description,
            "source": source,
            "data_origin": "REAL_OSM_DATA",
            "fetched_at_utc": fetched_at,
            "osm_man_made": tags.get("man_made", ""),
            "osm_amenity": tags.get("amenity", ""),
            "osm_water": tags.get("water", ""),
            "osm_landuse": tags.get("landuse", ""),
            "osm_content": tags.get("content", ""),
            "osm_url": f"https://www.openstreetmap.org/{uid}",
        }
        records.append(props)
        features.append(
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [round(lon, 7), round(lat, 7)],
                },
                "properties": props,
            }
        )

    # Sort deterministically by infrastructure type then name
    records.sort(key=lambda r: (r["infrastructure_type"], r["name"], r["osm_id"]))
    features.sort(
        key=lambda ft: (
            ft["properties"]["infrastructure_type"],
            ft["properties"]["name"],
            ft["properties"]["osm_id"],
        )
    )

    geojson = {
        "type": "FeatureCollection",
        "name": "Coimbatore Water Infrastructure (OpenStreetMap)",
        "metadata": {
            "project": "AquaGuard - Phase 3",
            "location": "Coimbatore, Tamil Nadu, India",
            "source": "OpenStreetMap via Overpass API",
            "endpoint": endpoint,
            "bbox_swne": list(bbox),
            "fetched_at_utc": fetched_at,
            "osm_timestamp_base": payload.get("osm3s", {}).get("timestamp_osm_base"),
            "feature_count": len(features),
        },
        "features": features,
    }

    geojson_path = DATA_DIR / "coimbatore_water_infrastructure.geojson"
    with geojson_path.open("w", encoding="utf-8") as f:
        json.dump(geojson, f, indent=2, ensure_ascii=False)
    print(f"Saved GeoJSON ({len(features)} features) to {geojson_path}")

    csv_path = DATA_DIR / "coimbatore_water_infrastructure.csv"
    fieldnames = [
        "name",
        "latitude",
        "longitude",
        "infrastructure_type",
        "source",
        "osm_id",
        "operator",
        "capacity",
        "elevation",
        "description",
        "osm_url",
        "data_origin",
        "fetched_at_utc",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in records:
            writer.writerow({k: r.get(k, "") for k in fieldnames})
    print(f"Saved CSV ({len(records)} rows) to {csv_path}")

    # Summary breakdown
    counts: dict[str, int] = {}
    for r in records:
        counts[r["infrastructure_type"]] = counts.get(r["infrastructure_type"], 0) + 1

    print("\n--- Summary by Infrastructure Type ---")
    for k, v in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
        print(f"  {k}: {v}")
    print(f"Total verified real water features: {len(records)}")
    print(f"Excluded non-water / unverified storage tanks: {skipped_non_water_tanks}")
    print(f"Skipped elements without coordinates: {skipped_no_coords}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
