# AquaGuard (P16) — Phase 1 Wokwi Setup & Test Guide (Deliverable D1)

**Course:** `23IO601` – Smart Cities and Sustainable Technologies  
**Student Name:** Hariharan V S  
**Deliverable:** D1 (`13 / 50 marks`, `CO5 / K3, K6`)  

> **Data Integrity Notice:** No simulation readings, screenshots, or Wokwi links are fabricated in this folder. Follow the steps below to run the real simulation in your browser and capture genuine evidence.

---

## Files Prepared in `phase1/`

| File | Purpose |
| --- | --- |
| `sketch.ino` | Exact Arduino Uno program from **Project PDF Appendix A (Page 7)** |
| `diagram.json` | Wokwi circuit configuration matching **Project PDF Page 3** wiring table |
| `aquaguard_log_template.csv` | Empty CSV template (`time_ms,level_pct,pump,flow,night,leak`) — 0 rows |
| `analyze_wokwi_log.py` | Python helper that summarizes your real `aquaguard_log.csv` (runtime, leak alarm timestamp, Test 1–3 checks) |
| `WOKWI_SETUP_GUIDE.md` | This step-by-step guide |

---

## 1. Wiring Table (Exact Match to PDF Page 3)

| Component | Wokwi Part ID | Component Pin | Arduino Uno Pin | Purpose |
| --- | --- | --- | --- | --- |
| HC-SR04 Ultrasonic | `ultrasonic1` | `VCC` / `TRIG` / `ECHO` / `GND` | `5V` / `D2` / `D3` / `GND.2` | Tank level (`TANK_CM = 200`) |
| Relay Module | `relay1` | `VCC` / `GND` / `IN` | `5V` / `GND.3` / `D7` | Pump switch (`pumpOn`) |
| Potentiometer | `pot1` | `GND` / `SIG` / `VCC` | `GND.2` / `A0` / `5V` | Flow sensor stand-in (`0–1023`) |
| Slide Switch | `sw1` | `2` (middle) / `1` (left end) | `D4` / `GND.1` | Night window (`LOW = 1 AM–4 AM`) |
| Red LED + 220 Ω | `led1` + `r1` | `A` / `C → 220 Ω → GND` | `D6` / `GND.1` | Leak visual indicator |
| Piezo Buzzer | `bz1` | `2` (+) / `1` (−) | `D8` / `GND.1` | Leak alarm (`900 Hz, 200 ms`) |

*Note on buzzer polarity:* In Wokwi, `bz1:2` is the positive (red) signal pin and `bz1:1` is negative (black/GND). Wiring `bz1:2 → D8` and `bz1:1 → GND` follows Wokwi's official pin polarity while using the exact Arduino pins (`D8` & `GND`) specified in the PDF.

---

## 2. Load the Project Into Wokwi

1. Go to [https://wokwi.com/arduino](https://wokwi.com/arduino) and sign in with your Google account.
2. Under **Start from scratch**, select **Arduino Uno**.
3. Rename the project (top bar): **`AquaGuard_<RollNo>`**.
4. Open the **`sketch.ino`** tab → select all → replace with the entire contents of `phase1\sketch.ino`.
5. Open the **`diagram.json`** tab → select all → replace with the entire contents of `phase1\diagram.json`.
6. Check the preview canvas: confirm all **8 parts** appear (`Arduino Uno`, `HC-SR04`, `Relay`, `Potentiometer`, `Slide Switch`, `Red LED`, `220 Ω Resistor`, `Buzzer`) with clean wires.
7. Click the green **▶ Start Simulation** button.

*(If you ever edit wiring manually and the red LED doesn't light, confirm long leg `A` connects to `D6` and short leg `C` goes through `220 Ω` to `GND`, per PDF p. 6 Troubleshooting.)*

---

## 3. Run the 3 Required Tests (PDF Page 3)

Keep the **Serial Monitor** open at the bottom while running all three tests continuously (it prints one CSV line every second):

### Test 1 — Low Tank Triggers Pump ON
1. Click the **HC-SR04** ultrasonic sensor while simulation is running.
2. Drag the distance slider to **`180 cm`** (`level = 10%`, which is `≤ 25%`).
3. Wait 2–3 seconds and observe:
   - Serial Monitor shows `level_pct ≈ 10`, **`pump = 1`**.
   - **Relay module** switches ON (indicator LED glows).

### Test 2 — Full Tank Stops Pump Before Overflow
1. Move the **HC-SR04** distance slider down to **`15 cm`** (`level = 92–93%`; note integer math `100 - (15*100/200) = 93%`, so also drag to **`10 cm`** = **`95%`** to ensure `level >= FULL_PCT`!).
   - *Tip:* The PDF mentions `15 cm` ("above 95%"), while `sketch.ino` calculates `100 - (readCm() * 100 / 200)`. At **`10 cm`** (`95%`) or **`8 cm`** (`96%`), `pump` switches cleanly to **`0`**. Record the exact cm reading you used!
2. Wait 2–3 seconds and observe:
   - Serial Monitor shows `level_pct >= 95`, **`pump = 0`**.
   - **Relay module** switches OFF.

### Test 3 — Night-Time Leak Alarm
1. Click the **Slide Switch** (`sw1`) to flip it to the **left/GND position** (`night = 1`).
2. Click the **Potentiometer** (`pot1`) and turn it past a quarter turn (so `flow > 100`, e.g., `300–600`).
3. Keep it steady for **at least 6–8 seconds** (continuous flow `> 5000 ms`).
4. Observe:
   - Serial Monitor shows `night = 1`, `flow > 100`, and after ~5 s **`leak = 1`**.
   - **Red LED** lights up and **Piezo Buzzer** sounds.
5. **Bonus check:** Flip the slide switch back OFF (daytime) or turn potentiometer to `0` → confirm `leak` resets to `0`.

---

## 4. Save Serial Monitor Output as `aquaguard_log.csv`

1. Stop or pause after running all three tests.
2. Inside Wokwi's **Serial Monitor**, highlight all lines starting from the header:
   ```text
   time_ms,level_pct,pump,flow,night,leak
   ```
   down to the last logged reading.
3. Copy (`Ctrl+C`), open **Notepad**, paste (`Ctrl+V`), and delete any blank trailing lines.
4. Save as **`phase1\aquaguard_log.csv`** (choose *Save as type: All Files*, UTF-8).
5. Run the analyzer from Windows CMD inside `Phase 1 - Wokwi Simulation`:
   ```cmd
   python analyze_wokwi_log.py aquaguard_log.csv
   ```
   Verify all three tests report **`PASS`**, and note the exact **pump ON runtime** and **first leak alarm timestamp**.
6. Also paste the real rows from `aquaguard_log.csv` into Excel D4 (`phase4\AquaGuard_Phase4_Analysis.xlsx` → sheet `4_Wokwi_Log_Placeholder`, rows `12–511`). Summary KPIs update automatically!

---

## 5. Capture Screenshots & Generate Shareable Wokwi Link

1. **Screenshot (Required for D1):** While **Test 3** (or a clean view showing the Serial Monitor + Relay + lit Red LED) is active, press **`Win + Shift + S`** and capture the entire circuit canvas + Serial Monitor. Save as:
   - `phase1\wokwi_circuit_working.png`
   *(Optionally save one image each for Test 1, Test 2, and Test 3.)*
2. **Save & Share Link (Required for D1):**
   - Click **Save** at the top of Wokwi.
   - Click **Share** → copy the project URL (`https://wokwi.com/projects/...`).
   - Save the URL in `phase1\wokwi_link.txt` and insert it into the Final Report (Page 4, Section 3.3).

---

## 6. Checklist Before Closing Phase 1 (D1)

- [ ] `phase1\sketch.ino` loaded and compiles cleanly in Wokwi
- [ ] `phase1\diagram.json` displays all 8 parts cleanly
- [ ] Test 1 verified (`pump = 1` when tank `≤ 25%`)
- [ ] Test 2 verified (`pump = 0` when tank `≥ 95%`)
- [ ] Test 3 verified (`leak = 1`, Red LED + Buzzer ON after 5 s night flow)
- [ ] Real `phase1\aquaguard_log.csv` saved and checked with `analyze_wokwi_log.py`
- [ ] Real `aquaguard_log.csv` pasted into `phase4\AquaGuard_Phase4_Analysis.xlsx` sheet `4_Wokwi_Log_Placeholder`
- [ ] Working screenshot saved as `phase1\wokwi_circuit_working.png`
- [ ] Shareable Wokwi link saved & added to final report D5 (Page 4)
