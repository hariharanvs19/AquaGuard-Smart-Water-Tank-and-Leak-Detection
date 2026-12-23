"""
Create a keyless copy of exports/keplergl_aquaguard_final.html using the free
OpenFreeMap Dark style (https://tiles.openfreemap.org/styles/dark) so no paid
or restricted API key is needed or exposed.

Does NOT modify exports/keplergl_aquaguard_final.html.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SRC_HTML = BASE_DIR / "exports" / "keplergl_aquaguard_final.html"
DST_HTML = BASE_DIR / "exports" / "keplergl_aquaguard_final_keyless.html"

FREE_STYLE_ID = "openfreemap-dark"
FREE_STYLE_OBJ = {
    "id": FREE_STYLE_ID,
    "label": "OpenFreeMap Dark (No API Key)",
    "url": "https://tiles.openfreemap.org/styles/dark",
    "icon": "",
    "layerGroups": [],
}


def main() -> int:
    html = SRC_HTML.read_text(encoding="utf-8")

    # 1. Remove embedded Mapbox token (replace with empty string — never expose tokens)
    new_html, n_tok = re.subn(
        r'window\.MAPBOX_TOKEN\s*=\s*"[^"]*";',
        'window.MAPBOX_TOKEN = "";',
        html,
        count=1,
    )
    assert n_tok == 1, f"Expected 1 MAPBOX_TOKEN assignment, replaced {n_tok}"

    # 2. Switch savedStyleType to free OpenFreeMap style
    new_html, n_st = re.subn(
        r'const savedStyleType\s*=\s*"[^"]*";',
        f'const savedStyleType = "{FREE_STYLE_ID}";',
        new_html,
        count=1,
    )
    assert n_st == 1, f"Expected 1 savedStyleType assignment, replaced {n_st}"

    # 3. Pre-seed custom OpenFreeMap style in initial reducer state
    custom_styles_js = json.dumps({FREE_STYLE_ID: FREE_STYLE_OBJ})
    target_reducer = "...(styleType ? {mapStyle: {styleType}} : {})"
    replacement_reducer = f"...(styleType ? {{mapStyle: {{styleType, mapStyles: {custom_styles_js}}}}} : {{}})"
    assert target_reducer in new_html, "Could not find reducer mapStyle seed line"
    new_html = new_html.replace(target_reducer, replacement_reducer, 1)

    # 4. Update embedded config's mapStyle to match OpenFreeMap Dark
    m_cfg = re.search(r"const config = (\{.*\});", new_html)
    assert m_cfg is not None, "Could not find embedded config JSON"
    cfg = json.loads(m_cfg.group(1))
    ms = cfg["config"]["mapStyle"]
    ms["styleType"] = FREE_STYLE_ID
    ms["mapStyles"] = {FREE_STYLE_ID: FREE_STYLE_OBJ}
    new_cfg_line = f"const config = {json.dumps(cfg, separators=(',', ':'), ensure_ascii=False)};"
    new_html = new_html[: m_cfg.start()] + new_cfg_line + new_html[m_cfg.end() :]

    # 5. Update document title & safety comment
    new_html = new_html.replace(
        "<title>kepler.gl embedded map</title>",
        "<title>AquaGuard Phase 3 — kepler.gl Map (Keyless OpenFreeMap Dark)</title>",
        1,
    )

    # 6. Sanity checks: ensure no Mapbox pk. token remains anywhere in output
    assert "pk.eyJ" not in new_html, "Security check failed: a Mapbox token still exists!"
    assert "tiles.openfreemap.org/styles/dark" in new_html

    DST_HTML.write_text(new_html, encoding="utf-8")
    print(f"[SAVED] Keyless HTML copy: {DST_HTML.relative_to(BASE_DIR)} ({DST_HTML.stat().st_size} bytes)")
    print("[PASS] Verified zero Mapbox 'pk.' tokens remain in keyless HTML copy")
    print("[PASS] OpenFreeMap Dark style configured (https://tiles.openfreemap.org/styles/dark)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
