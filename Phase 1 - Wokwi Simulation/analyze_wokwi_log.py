"""
Analyze real AquaGuard Wokwi Serial Monitor CSV logs (aquaguard_log.csv).

Usage (Windows CMD):
    python phase1\\analyze_wokwi_log.py phase1\\aquaguard_log.csv

Expected CSV header (from PDF Appendix A sketch.ino):
    time_ms,level_pct,pump,flow,night,leak

Does NOT fabricate or fill missing readings. Exits gracefully if given an
empty template CSV.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

REQUIRED_COLS = ("time_ms", "level_pct", "pump", "flow", "night", "leak")


def analyze_csv(csv_path: Path) -> int:
    if not csv_path.exists():
        print(f"[ERROR] File not found: {csv_path}", file=sys.stderr)
        return 1

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = tuple(c.strip() for c in (reader.fieldnames or []))
        if fields != REQUIRED_COLS:
            print(f"[ERROR] Invalid header: {fields}", file=sys.stderr)
            print(f"        Expected: {REQUIRED_COLS}", file=sys.stderr)
            return 1

        rows = []
        for idx, raw in enumerate(reader, start=2):
            if not any((v or "").strip() for v in raw.values()):
                continue
            try:
                rows.append({
                    "time_ms": int(float(raw["time_ms"])),
                    "level_pct": int(float(raw["level_pct"])),
                    "pump": int(float(raw["pump"])),
                    "flow": int(float(raw["flow"])),
                    "night": int(float(raw["night"])),
                    "leak": int(float(raw["leak"])),
                })
            except (ValueError, TypeError) as exc:
                print(f"[WARN] Skipping malformed row {idx}: {raw} ({exc})")

    if not rows:
        print(f"[INFO] '{csv_path.name}' contains header only (0 simulation rows).")
        print("       Run Tests 1, 2, and 3 in Wokwi, copy Serial Monitor output to aquaguard_log.csv, then re-run.")
        return 0

    rows.sort(key=lambda r: r["time_ms"])
    n = len(rows)
    t_start_s = rows[0]["time_ms"] / 1000.0
    t_end_s = rows[-1]["time_ms"] / 1000.0
    duration_s = max(0.0, t_end_s - t_start_s)

    # Estimate pump ON duration using actual time deltas between consecutive samples
    pump_on_s = 0.0
    for i in range(n - 1):
        dt_s = max(0.0, (rows[i + 1]["time_ms"] - rows[i]["time_ms"]) / 1000.0)
        if rows[i]["pump"] == 1:
            pump_on_s += dt_s

    pump_on_samples = sum(1 for r in rows if r["pump"] == 1)
    min_level = min(r["level_pct"] for r in rows)
    max_level = max(r["level_pct"] for r in rows)
    max_flow = max(r["flow"] for r in rows)
    night_samples = sum(1 for r in rows if r["night"] == 1)
    leak_rows = [r for r in rows if r["leak"] == 1]

    # Check the 3 PDF verification tests from real log evidence
    test1_pass = any(r["level_pct"] <= 25 and r["pump"] == 1 for r in rows)
    test2_pass = any(r["level_pct"] >= 95 and r["pump"] == 0 for r in rows)
    test3_pass = len(leak_rows) > 0

    print("=== AQUAGUARD PHASE 1 — REAL WOKWI LOG SUMMARY ===")
    print(f"File analyzed:             {csv_path}")
    print(f"Total valid samples:       {n}")
    print(f"Log span:                  {t_start_s:.1f} s -> {t_end_s:.1f} s ({duration_s:.1f} s / {duration_s/60.0:.2f} min)")
    print(f"Tank level range:          {min_level}% to {max_level}%")
    print(f"Pump ON samples:           {pump_on_samples} ({pump_on_s:.1f} s / {pump_on_s/60.0:.2f} min estimated runtime)")
    print(f"Max flow reading (ADC):    {max_flow} / 1023")
    print(f"Night-mode samples:        {night_samples}")
    if leak_rows:
        first_leak = leak_rows[0]
        print(f"First leak alarm at:       {first_leak['time_ms']/1000.0:.2f} s (level={first_leak['level_pct']}%, flow={first_leak['flow']}, night={first_leak['night']})")
        print(f"Total leak-alarm samples:  {len(leak_rows)}")
    else:
        print("First leak alarm at:       NOT TRIGGERED in this log")

    print("\n--- PDF Test Verification Checklist ---")
    print(f"  Test 1 (Low <=25% -> Pump ON):      {'PASS' if test1_pass else 'NOT SEEN YET'}")
    print(f"  Test 2 (Full >=95% -> Pump OFF):    {'PASS' if test2_pass else 'NOT SEEN YET'}")
    print(f"  Test 3 (Night flow >5s -> Leak=1):  {'PASS' if test3_pass else 'NOT SEEN YET'}")
    return 0


def main() -> int:
    if len(sys.argv) < 2:
        default_path = Path(__file__).resolve().parent / "aquaguard_log.csv"
        print(f"Usage: python {Path(__file__).name} <path-to-aquaguard_log.csv>")
        if default_path.exists():
            return analyze_csv(default_path)
        return 1
    return analyze_csv(Path(sys.argv[1]))


if __name__ == "__main__":
    sys.exit(main())
