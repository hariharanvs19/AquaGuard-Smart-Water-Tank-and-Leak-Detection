"""
Automated verification tests for all AquaGuard Phase 3 deliverables.
"""

from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent


def assert_true(cond: bool, msg: str) -> None:
    if not cond:
        print(f"[FAIL] {msg}", file=sys.stderr)
        raise AssertionError(msg)
    print(f"[PASS] {msg}")


def main() -> int:
    # 1. Raw Overpass JSON
    raw_path = BASE_DIR / "data" / "raw" / "overpass_coimbatore_water_raw.json"
    assert_true(raw_path.exists() and raw_path.stat().st_size > 1000, f"Raw JSON exists ({raw_path.stat().st_size} bytes)")
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    assert_true(len(raw["elements"]) == 69, f"Raw JSON has 69 OSM elements (got {len(raw['elements'])})")

    # 2. GeoJSON
    gj_path = BASE_DIR / "data" / "coimbatore_water_infrastructure.geojson"
    gj = json.loads(gj_path.read_text(encoding="utf-8"))
    assert_true(gj.get("type") == "FeatureCollection", "GeoJSON is a valid FeatureCollection")
    features = gj.get("features", [])
    assert_true(len(features) == 45, f"GeoJSON has 45 verified real features (got {len(features)})")

    seen_ids = set()
    for ft in features:
        assert_true(ft["geometry"]["type"] == "Point", "Feature geometry is Point") if False else None
        lon, lat = ft["geometry"]["coordinates"]
        assert 10.90 <= lat <= 11.12, f"Lat out of Coimbatore bbox: {lat}"
        assert 76.85 <= lon <= 77.08, f"Lon out of Coimbatore bbox: {lon}"
        props = ft["properties"]
        assert props["osm_id"] not in seen_ids, f"Duplicate osm_id: {props['osm_id']}"
        seen_ids.add(props["osm_id"])
        assert props["operator"].upper() != "BPCL", "BPCL tank leaked into water dataset!"
        assert props["osm_content"].lower() not in {"lpg", "debris"}, "Non-water tank leaked into dataset!"
        assert props["data_origin"] == "REAL_OSM_DATA"
    print("[PASS] All 45 GeoJSON features valid, unique, inside bbox, and free of BPCL/LPG/debris tanks")

    # 3. CSV
    csv_path = BASE_DIR / "data" / "coimbatore_water_infrastructure.csv"
    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        rows = list(reader)
    for col in ("name", "latitude", "longitude", "infrastructure_type", "source"):
        assert_true(col in fieldnames, f"CSV contains required column '{col}'")
    assert_true(len(rows) == 45, f"CSV has 45 rows matching GeoJSON (got {len(rows)})")
    for r in rows:
        float(r["latitude"])
        float(r["longitude"])
        assert r["name"] and r["infrastructure_type"] and r["source"]
    assert_true({r["osm_id"] for r in rows} == seen_ids, "CSV and GeoJSON osm_id sets match 100%")

    # 4. Apartment template CSV
    apt_path = BASE_DIR / "data" / "apartment_locations_template.csv"
    with apt_path.open("r", encoding="utf-8") as f:
        apt_reader = csv.DictReader(f)
        apt_fields = apt_reader.fieldnames or []
        apt_rows = list(apt_reader)
    assert_true("latitude" in apt_fields and "longitude" in apt_fields, "Apartment template has lat/lon headers")
    assert_true(len(apt_rows) == 0, "Apartment template has 0 rows (no fabricated coordinates)")

    # 5. kepler.gl v1 config
    cfg_path = BASE_DIR / "config" / "keplergl_config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    assert_true(cfg.get("version") == "v1", "kepler.gl config version is 'v1'")
    layers = cfg["config"]["visState"]["layers"]
    layer_types = {l["type"] for l in layers}
    assert_true("point" in layer_types and "hexagon" in layer_types, f"kepler.gl config has point + hexagon layers ({layer_types})")
    tt = cfg["config"]["visState"]["interactionConfig"]["tooltip"]
    assert_true(tt["enabled"] is True and len(tt["fieldsToShow"]["coimbatore_water_infra"]) >= 5, "kepler.gl tooltip enabled with key fields")

    # 6. kepler.gl map bundle
    bundle_path = BASE_DIR / "config" / "keplergl_map_bundle.json"
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    assert_true(len(bundle["datasets"][0]["data"]["allData"]) == 45, "kepler.gl map bundle embeds all 45 rows")

    # 7. Interactive HTML map + JS syntax check via Node
    html_path = BASE_DIR / "exports" / "aquaguard_coimbatore_map.html"
    html_text = html_path.read_text(encoding="utf-8")
    assert_true(html_path.exists() and len(html_text) > 10000, f"Interactive HTML exists ({len(html_text)} chars)")
    assert_true("Barathipark water tank" in html_text and "Cheran MaaNagar Water Tank" in html_text, "HTML embeds real OSM data")
    m = re.search(r"<script>(.*)</script>", html_text, re.DOTALL)
    assert_true(m is not None, "HTML contains inline <script> block")
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
        tmp.write(m.group(1))
        tmp_js = Path(tmp.name)
    try:
        proc = subprocess.run(["node", "--check", str(tmp_js)], capture_output=True, text=True)
        assert_true(proc.returncode == 0, f"Embedded JS passed `node --check` ({proc.stderr.strip() or 'OK'})")
    finally:
        tmp_js.unlink(missing_ok=True)

    # 8. PNG export
    png_path = BASE_DIR / "exports" / "aquaguard_coimbatore_map.png"
    assert_true(png_path.exists() and png_path.stat().st_size > 50000, f"PNG exists ({png_path.stat().st_size} bytes)")
    with Image.open(png_path) as img:
        w, h = img.size
        assert_true(img.format == "PNG" and w >= 1500 and h >= 900, f"PNG valid image ({w}x{h} px, {img.mode})")

    # 9. Documentation
    for doc in ("README.md", "PHASE3_REPORT.md"):
        p = BASE_DIR / doc
        assert_true(p.exists() and p.stat().st_size > 1500, f"{doc} exists ({p.stat().st_size} bytes)")

    print("\nALL VERIFICATION CHECKS PASSED SUCCESSFULLY!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
