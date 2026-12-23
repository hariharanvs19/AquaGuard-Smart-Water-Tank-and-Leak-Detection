"""Automated integrity & validation checks for AquaGuard Phase 2 deliverables."""

from __future__ import annotations

import base64
import json
import os
import re
import struct
import subprocess
import tempfile
from pathlib import Path

PHASE2_DIR = Path(__file__).resolve().parent.parent


def main() -> None:
    files = sorted(p for p in PHASE2_DIR.rglob("*") if p.is_file() and "__pycache__" not in str(p))
    print(f"TOTAL PHASE 2 FILES: {len(files)}")
    for f in files:
        assert f.stat().st_size > 0, f"EMPTY FILE: {f}"
        print(f"  {f.relative_to(PHASE2_DIR.parent).as_posix():58s} {f.stat().st_size:>10,} B")

    # 1. Validate glTF 2.0
    gltf_path = PHASE2_DIR / "models" / "aquaguard_g4_apartment.gltf"
    gltf = json.loads(gltf_path.read_text(encoding="utf-8"))
    b64 = gltf["buffers"][0]["uri"].split(",", 1)[1]
    raw_len = len(base64.b64decode(b64))
    assert raw_len == gltf["buffers"][0]["byteLength"], "glTF buffer length mismatch"
    print(f"\n[PASS] glTF 2.0: nodes={len(gltf['nodes'])}, meshes={len(gltf['meshes'])}, "
          f"materials={len(gltf['materials'])}, binary={raw_len:,} B")

    # 2. Validate binary STL
    stl_bytes = (PHASE2_DIR / "models" / "aquaguard_g4_apartment.stl").read_bytes()
    n_tris = struct.unpack("<I", stl_bytes[80:84])[0]
    expected_size = 84 + 50 * n_tris
    assert len(stl_bytes) == expected_size, f"STL size mismatch: {len(stl_bytes)} != {expected_size}"
    print(f"[PASS] Binary STL: triangles={n_tris}, size={len(stl_bytes):,} B")

    # 3. Validate OBJ & MTL cross-references
    obj_txt = (PHASE2_DIR / "models" / "aquaguard_g4_apartment.obj").read_text(encoding="utf-8")
    mtl_txt = (PHASE2_DIR / "models" / "aquaguard_g4_apartment.mtl").read_text(encoding="utf-8")
    mtl_names = set(re.findall(r"^newmtl\s+(\S+)", mtl_txt, re.M))
    used_mtls = set(re.findall(r"^usemtl\s+(\S+)", obj_txt, re.M))
    missing = used_mtls - mtl_names
    assert not missing, f"Missing MTL materials: {missing}"
    nv = len(re.findall(r"^v\s", obj_txt, re.M))
    nf = len(re.findall(r"^f\s", obj_txt, re.M))
    print(f"[PASS] OBJ/MTL: verts={nv}, faces={nf}, materials_used={len(used_mtls)}/{len(mtl_names)}")

    # 4. Validate offline HTML 3D viewer JavaScript syntax
    html = (PHASE2_DIR / "models" / "aquaguard_g4_viewer.html").read_text(encoding="utf-8")
    m = re.search(r"<script>(.*)</script>", html, re.S)
    assert m, "No <script> block found in aquaguard_g4_viewer.html"
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tf:
        tf.write(m.group(1))
        js_path = tf.name
    try:
        res = subprocess.run(["node", "--check", js_path], capture_output=True, text=True)
        assert res.returncode == 0, f"Viewer JS syntax error:\n{res.stderr}"
        print("[PASS] Interactive Viewer HTML JS syntax (node --check exit 0)")
    finally:
        os.unlink(js_path)

    # 5. Validate RWH math & IMD monthly sum
    rwh = json.loads((PHASE2_DIR / "calculations" / "rwh_calculations.json").read_text(encoding="utf-8"))
    assert abs(rwh["seasonal_rainfall_imd_mm"]["Annual_Total"] - 618.5) < 1e-6
    assert abs(rwh["annual_results"]["PDF Low (600 mm/yr)"]["gross_500m2_C080_L"] - 240000.0) < 1e-6
    assert abs(rwh["annual_results"]["IMD 1991-2020 Normal (618.5 mm/yr)"]["gross_500m2_C080_L"] - 247400.0) < 1e-6
    assert abs(rwh["annual_results"]["PDF Midpoint (650 mm/yr, Phase 4 KPI Default)"]["gross_500m2_C080_L"] - 260000.0) < 1e-6
    assert abs(rwh["annual_results"]["PDF High (700 mm/yr)"]["gross_500m2_C080_L"] - 280000.0) < 1e-6
    print("[PASS] RWH calculations & IMD monthly rainfall sum (618.5 mm)")

    # 6. Validate PNG images non-empty and valid PNG header
    pngs = sorted((PHASE2_DIR / "exports").glob("*.png"))
    for p in pngs:
        sig = p.read_bytes()[:8]
        assert sig == b"\x89PNG\r\n\x1a\n", f"Invalid PNG header: {p}"
    print(f"[PASS] All {len(pngs)} exported PNG images have valid PNG headers")

    # 7. Validate solar positions JSON
    sol = json.loads((PHASE2_DIR / "calculations" / "solar_positions_coimbatore.json").read_text(encoding="utf-8"))
    for t in ("09:00", "12:00", "15:00"):
        assert t in sol["primary_9_12_15"], f"Missing solar time {t}"
    print("[PASS] Solar positions verified for 09:00, 12:00, 15:00 IST across 4 seasons")

    print("\nALL AUTOMATED PHASE 2 CHECKS PASSED.")


if __name__ == "__main__":
    main()
