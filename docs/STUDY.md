# Drone Builder's Bible — Study Document

Source: `index.html.original` (88 KB, 2184 lines) — "ROTARY-WING REFERENCE // Drone Builder's Bible", v1.0 / 2026.

The document is a single-page interactive reference for multirotor sizing, component selection, firmware configuration (ArduPilot and PX4), tuning, and log analysis. It covers airframes from 3-inch cine-whoops to 30-inch agricultural / heavy-lift platforms. It advertises "11 sections", "8 live calculators", "3" → 30" prop coverage", "ArduPilot + PX4 both stacks" and notes that "All values assume fresh LiPo unless stated."

The page is organized into an intro plus ten numbered sections. This study walks each one, pulls out every rule, formula, constant, and table, and calls out the author's assumptions and gotchas.

---

## § 00 — How to Use this Document (Intro)

Philosophy statements baked into the page:

- "Every table, formula, and parameter is a *starting point* — not a guarantee." Real-world behavior depends on frame stiffness, mass distribution, prop quality, ESC firmware, etc.
- **Reading convention:** parameter names default to ArduPilot. PX4 equivalents live in their own section. Units throughout: grams, millimetres, millimetres (prop pitch), volts, amps, minutes, metres.
- **Safety first rule:** before a first flight after config changes — remove props, bench-test motor direction, verify failsafes, and test radio link on the ground from 50 m away. "More drones die to skipped checklists than bad tunes."
- **Start conservative rule:** set `MOT_THST_HOVER` LOW (0.15–0.20) and set `MOT_HOVER_LEARN = 2` so firmware learns the real value. Starting high = rocket launch on first takeoff.

---

## § 01 — The Frame Size Matrix

Frames are measured as motor-to-motor diagonal (mm) for X-quads, or by prop size (inches). A 5" prop typically lives on a 220 mm frame — the two numbers are *not* interchangeable.

The main matrix (every row in `frame_sizes.json`) ties together prop size, typical all-up weight (AUW), motor stator size, Kv range, battery, use case, flight time, top speed, and payload. Ten canonical size classes from 3"/130 mm to 22–30"/1200–1800 mm.

### Thrust-to-Weight rules of thumb

| Use case | TWR |
|---|---|
| Racing | ≥ 7:1 |
| FPV freestyle | ≥ 5:1 |
| Long-range cruising | 2.5–3:1 |
| Cinema / heavy-lift | 1.8–2.2:1 |
| Minimum safe (any aircraft) | 1.8:1 |

Below 1.8:1, the aircraft cannot recover from descent-induced *vortex ring state*. This hard floor explains why the calculators flag anything under 1.8 as "UNSAFE."

### Gotchas

- The table reports Kv "on 6S" but also shows 4S-era numbers for small props (3"–5") in parentheses. Reader must know which voltage their build runs.
- Flight-time colour coding flips from green (small, power-dense LiPo builds) to warn (13"+ cinema) to err (ag heavy-lift) — a visual reminder that high-capacity builds trade flight time for payload.

---

## § 02 — Propeller Selection

### Naming conventions

- `51466` style: `51` diameter (5.1"), `47` pitch (4.7") — pitch is the theoretical forward travel per rotation — `-3` or `3` blade count. (The HTML example uses `5147-3`.)
- Alternate notation `5x4.3x3` = 5" diameter × 4.3" pitch × 3 blades.
- **Pitch ratio** = pitch / diameter. >1.0 = speed prop, <0.7 = torque / thrust prop.

### Blade count trade-offs

| Blades | Verdict |
|---|---|
| 2 | Most efficient, quietest |
| 3 | Best compromise (default) |
| 4 | More grip, louder, higher current |
| 5+ | Specialty; worst efficiency |

### Thrust-expo table (`MOT_THST_EXPO` / `MPC_THR_HOVER`)

A per-prop-size sweet spot, required because throttle-to-thrust is non-linear (more %thrust-per-%throttle near hover than at the extremes).

| Prop | Pitch | Blade count | Hover thrust / motor | THST_EXPO |
|---|---|---|---|---|
| 3" | 2.0–3.0 | 3 | 90–160 g | 0.50 |
| 4" | 2.5–4.0 | 2–3 | 180–280 g | 0.55 |
| 5" | 4.0–5.1 | 3 | 300–500 g | 0.55 |
| 6" | 4.0–4.5 | 2–3 | 450–650 g | 0.60 |
| 7" | 3.5–4.3 | 2–3 | 600–900 g | 0.62 |
| 8" | 3.5–4.5 | 2–3 | 800–1200 g | 0.65 |
| 10" | 4.5–6.0 | 2 | 1.2–1.8 kg | 0.68 |
| 13–15" | 4.5–5.5 | 2 | 2–4 kg | 0.72 |
| 17–18" | 5.5–6.0 | 2 | 4–7 kg | 0.74 |
| 22"+ | 6.0–8.0 | 2 | 8 kg+ | 0.75 |

**Gotcha:** "Manufacturer data is usually wrong; use a thrust stand if possible." The author recommends interpolating from the table only as a fallback. Wrong expo produces oscillations at specific stick positions.

---

## § 03 — Motor Sizing & Kv

Motor naming: **`StatorDiameter - StatorHeight × Kv`**. A `2207-1750` = 22 mm stator diameter, 7 mm stator height, 1750 Kv (rpm/V).

### Stator rules

- **Larger diameter** → more torque, better for big props.
- **Taller stator** → more torque, more mass.
- **Wider stator + thinner wire** → higher Kv.
- **Narrower stator + thicker wire** → lower Kv, higher efficiency.

### Cell-count → Kv rule (voltage matching)

To preserve roughly the same motor RPM when moving from 4S to 6S:

```
Kv_6S = Kv_4S × (V_4S / V_6S)
      = 2750 × (14.8 / 22.2)
      ≈ 1830 Kv
```

Author uses nominal cell voltage 3.7 V (so 4S = 14.8 V, 6S = 22.2 V).

### Motor-class table (captured verbatim in `motors.json`)

| Class | Stator | Kv | Best prop | Cells | Burst I | Weight |
|---|---|---|---|---|---|---|
| Micro / cinewhoop | 1404–1606 | 3000–4500 | 3" | 4S | 20–30 A | 5–10 g |
| Sub-250 g / 4" | 1606–1806 | 2700–3600 | 3.5–4" | 4S/6S | 30–40 A | 10–18 g |
| Race 5" | 2207–2306 | 1750–2750 | 5" | 6S (4S legacy) | 40–55 A | 28–35 g |
| LR 6" | 2306–2407 | 1700–2400 | 6" | 6S | 40–50 A | 32–40 g |
| LR 7–8" | 2806–3115 | 1100–1700 | 7–8" | 6S | 50–70 A | 55–90 g |
| Cine 10" | 3510–4108 | 380–700 | 9–10" | 6S–12S | 35–50 A cont. | 80–180 g |
| Heavy-lift 13–18" | 4114–6010 | 170–400 | 13–18" | 12S | 40–80 A cont. | 200–500 g |
| Ag 22"+ | 6012–9225 | 70–180 | 22–30" | 12S–24S | 60–120 A cont. | 500 g–2 kg |

### Practical Kv heuristic

Aim for hover at **~50% throttle, not 25 % or 75 %.** Rule:
```
motor_RPM_at_hover ≈ 0.4 × max_RPM
```
Lower Kv on a bigger prop → more efficient and longer flight. Higher Kv → punchier response, worse thermals.

### Gotchas

- "4S vs 6S motor Kv matching": a motor labelled "2750 Kv" is implicitly for 4S use; the same class for 6S would be ~1830 Kv. Mixing up cell counts burns motors.
- The table collapses "Best prop" with "Cell count" — users must cross-reference both to avoid overspinning.

---

## § 04 — Battery Chemistry, Sizing, C-Rating

### Chemistry cards

| Chemistry | Nominal / full / min | C | Energy density | Lifespan | Best use |
|---|---|---|---|---|---|
| **LiPo** | 3.7 / 4.2 / 3.3 V | 80–150 C | 150–200 Wh/kg | 150–300 cycles | FPV & mid-size |
| **Li-ion** | 3.6–3.7 / 4.2 / — V | 2–10 C | 230–290 Wh/kg | 500–1000 cycles | Long-range only (Molicel P42A/P45B, Samsung 50S) |
| **Li-HV** | 3.8 / 4.35 / 3.3 V | — | ~5 % more than LiPo | — | Behaves like LiPo but needs HV-capable charger |

### C-rating formula

```
Max continuous current (A) = Capacity (Ah) × C-rating
Example: 1.5 Ah × 80 C = 120 A continuous
```

**Reality check (biggest gotcha in the whole section):**
- "Marketing C-ratings are often 2–3× inflated."
- Real continuous C ≈ advertised × 0.4–0.6
- Burst C ≈ advertised × 0.7

So a pack labelled 80 C really delivers ~32–48 A / Ah continuous.

### Recommended battery table

Captured verbatim in `batteries.json`. Key points:

- 3"–5" always LiPo.
- 6" LR is a transition zone (LiPo *or* Li-ion, depending on optimizing for punch vs flight time).
- 7" LR and 8" LR default to Li-ion with 2P–6P parallel groups.
- 10" cine straddles both (short hops = LiPo, long cinema takes = Li-ion).
- 13"+ heavy-lift uses Li-ion or high-capacity LiPo TP ("Tattu Plus").

### The 50% rule

Battery mass should be 30–50 % of AUW for optimal flight time. Plotting flight-time vs battery mass yields a peak around **~40 % of AUW**. Going heavier than that gives diminishing returns.

### Gotchas

- **80 % LiPo cutoff**: the flight-time calculator (see Calc 02) assumes 80 % usable capacity by default. Pulling a LiPo below ~3.3 V/cell under load shortens lifespan dramatically; 80 % reserves margin for sag and descent.
- Li-ion voltage curve is flatter, so SoC estimation via voltage alone is unreliable — the ArduPilot section recommends `BATT_MONITOR = 4` (volt + current) for coulomb counting.

---

## § 05 — ESC Sizing & Protocols

### Sizing rules

```
ESC_A ≥ motor_max_burst_A × 1.3           (single / per motor)
ESC_A ≥ 4 × motor_cont_A × 1.2            (for 4-in-1)
```
Example: 2807-class motor @ 50 A burst → min ESC = 50 × 1.3 = 65 A → use 70 A or 80 A 4-in-1.

### Firmware options

- **AM32** — open source, preferred default in 2025+.
- **BLHeli_32** — legacy, closed, end-of-life.
- **BLHeli_S** — 8-bit, budget boards only.
- **Bluejay** — open fork of BLHeli_S.
- **SimonK** — deprecated.

### Protocol table (`esc.json`)

| Protocol | Speed | Bidir | ESC calibration | Use when |
|---|---|---|---|---|
| PWM | 490 Hz (slow) | No | Yes | Legacy only |
| OneShot125 | 4 kHz | No | Yes | Older boards |
| DShot150 | Slow digital | Yes* | No | F1/F3 FC only |
| DShot300 | Medium digital | Yes | No | **Safe default for all modern builds** |
| DShot600 | Fast digital | Yes | No | F7/H7 with short ESC wires |
| DShot1200 | Fastest | Yes | No | H7+ with very short wires |

### Bidirectional DShot

Enables RPM telemetry back to the FC — the single biggest modern tuning upgrade because it feeds an RPM-tracked dynamic harmonic notch. ArduPilot: set `SERVO_BLH_BDMASK = 15`. PX4: DShot + `ESC_RPM`.

---

## § 06 — Interactive Calculators (8 total)

All math is client-side; "no network requests, nothing is logged." Every calculator below is derived verbatim from the `<script>` block at lines 1912–2181.

### Calc 01 — Build Profiler (`calcBuild`, line 1937)

**Inputs:** `b_frame`, `b_motor` (grams/motor), `b_motor_count`, `b_batt`, `b_payload`, `b_thrust` (max thrust per motor, g).

**Formulas:**
```
auw            = frame + (motor × count) + batt + payload
totalThrust    = thrust × count
twr            = totalThrust / auw
hoverPerMotor  = auw / count
hoverPct       = hoverPerMotor / thrust
```

**Verdict bands** on TWR:
- `< 1.8` → ⚠ UNSAFE — add thrust
- `< 2.5` → ○ SAFE for cinema/cargo
- `< 4.0` → ✓ GOOD long-range
- `< 6.0` → ✓ GREAT freestyle
- `≥ 6.0` → ✓ RACE-READY

**Presets** (for rapid what-iffing):
- `cinewhoop`: 130 g frame, 8 g motor, 4 motors, 90 g batt, 30 g payload, 180 g thrust/motor
- `5race`: 280, 30, 4, 220, 50, 1400
- `7lr`: 550, 55, 4, 710, 0, 1500
- `8heavy`: 700, 85, 4, 1100, 300, 2400
- `15cine`: 1500, 200, 6, 2500, 1500, 2800 (hex, not quad)

**Plain English:** Add the masses. Divide total available thrust by weight for TWR. Divide weight across motors and turn that into a % of each motor's max thrust — that's your hover-throttle estimate.

**Assumptions:** thrust curve is "roughly quadratic"; the firmware's `MOT_HOVER_LEARN` will refine the guess after ~30 s of steady hover. The calc does not model motor derating from current limiting or ESC saturation.

### Calc 02 — Flight Time & Energy Budget (`calcFlight`, line 1982)

**Inputs:** `f_cap` (mAh), `f_cells` (S), `f_usable` (%), `f_hover_a` (A), `f_speed` (m/s; 0 = hover only).

**Formulas:**
```
voltNom      = cells × 3.7
Wh           = (cap/1000) × voltNom
usableAh     = (cap/1000) × usable
hoverMin     = (usableAh / hoverA) × 60
cruiseFactor = 0.55 + max(0, (speed - 15)) × 0.015   // when speed > 0, else 1.0
cruiseA      = hoverA × cruiseFactor
cruiseMin    = (usableAh / cruiseA) × 60             // when speed > 0
rangeKm      = (speed × cruiseMin × 60) / 1000
```

**Non-obvious constants:**
- `0.55` = base cruise-current coefficient. At best-L/D airspeed (≈8–15 m/s for small drones), a multirotor pulls 50–70 % of hover current; the author picks 0.55.
- `0.015` / m/s above 15 = linear penalty for speeds past peak efficiency; above 15 m/s drag grows faster than the savings from forward-flight-induced lift.
- Default `usable = 80 %`, aligning with the "never drain a LiPo below 20 %" rule.

**Interpretation:**
- `hoverMin` — maximum endurance with zero translation.
- `cruiseMin` — endurance at the specified forward speed.
- `rangeKm` — one-way distance at cruise (halves for round-trip missions).

**Notes the doc adds:** cruise current typically 0.5–0.7× hover current; always reserve 25–30 % capacity for descent + loiter + safety.

### Calc 03 — ESC & Wire Sizing (`calcESC`, line 2007)

**Inputs:** `e_motor_a` (burst A / motor), `e_count` (motors), `e_wire_len` (mm — unused in output), `e_volts` (nominal pack V).

**Formulas:**
```
esc4in1  = ceil(mA × count × 0.3 × 1.2 + mA × 1.3)
escSingle = ceil(mA × 1.3)
totalA   = mA × count
power    = totalA × v
```

**AWG selection (step function on totalA):**
- `< 60 A` → 14 AWG
- `< 100 A` → 12 AWG
- `< 150 A` → 10 AWG
- `< 200 A` → 8 AWG
- `≥ 200 A` → 6 AWG

**Unpacking `esc4in1`:** The formula approximates the aggregate 4-in-1 current rating needed. The `mA × count × 0.3 × 1.2` term treats ~30 % of sum-of-all-motors draw as a simultaneous baseline (typical in flight the quad isn't asking all motors for burst at once), with a 20 % margin; the additional `mA × 1.3` bumps capacity to survive the worst single-motor burst. The Ceil ensures an integer-Amp rating.

**Simplification:** wire length is captured but not used in the math shown — voltage drop is not modelled, only AWG is guessed from current.

### Calc 04 — Gyro Filter & Notch Starting Points (`calcGyro`, line 2033)

**Inputs:** `g_prop` (inches), `g_kv`, `g_v` (hover voltage), `g_hover` (%).

**Formulas:**
```
maxRpm    = kv × v
hoverRpm  = maxRpm × sqrt(hover)        // loads non-linearly
fundFreq  = hoverRpm / 60               // Hz of 1st harmonic
gyroFilt  = round(clamp(fundFreq × 1.8, 40, 120))
hntchBw   = round(fundFreq × 0.5)
```

**Per-prop cap on `gyroFilt`:**
- `prop ≥ 13"` → cap at 40 Hz
- `prop ≥ 10"` → cap at 60 Hz
- `prop ≥ 7"` → cap at 80 Hz
- otherwise no extra cap (still clamped to [40, 120])

**Non-obvious constants:**
- `sqrt(hover)` — models propeller loading: thrust is roughly proportional to RPM², so RPM at a given throttle is proportional to √(throttle). Hover at 25 % throttle → 50 % of max RPM.
- `× 1.8` (comment says "2.5× for safety, actually 1.8") — the low-pass cutoff is set well above the fundamental to avoid phase lag in the PID loop but low enough to attenuate blade-pass harmonics.
- Clamp `[40, 120]` — 40 Hz floor keeps filter above payload/airframe resonance on big props; 120 Hz ceiling caps filtering lag on small fast quads.
- `× 0.5` for notch bandwidth — a reasonable half-width for the fundamental harmonic.

**Interpretation:** these are *starting* numbers; after the first hover the reader should feed the `.bin` log into ArduPilot's Filter Review tool and refine. Target post-filter gyro noise: **below −50 dBFS**.

### Calc 05 — Initial PID Scaling (`calcPID`, line 2059)

**Inputs:** `p_prop` (inches), `p_auw` (g).

**Base Rate P by prop size:**
```
prop ≤ 4   → rateP = 0.100
prop ≤ 5   → rateP = 0.135
prop ≤ 7   → rateP = 0.130
prop ≤ 10  → rateP = 0.110
prop ≤ 15  → rateP = 0.090
prop > 15  → rateP = 0.070
```

**Mass adjustment:**
```
refMass  = prop × prop × 20                 // rough ref-mass heuristic, g
massAdj  = (refMass / auw)^0.25
rateP    = rateP × massAdj
rateD    = rateP × 0.035
angleP   = 6.0 if prop ≥ 10 else 4.5
```

**Constants decoded:**
- `refMass = prop² × 20` — heuristic reference mass for a given prop size. For 5": 500 g. For 7": 980 g. For 10": 2000 g. Matches typical AUW targets.
- `(ratio)^0.25` — gentle correction. Heavier-than-reference → proportionally lower gains because response is slower; exponent 0.25 keeps the correction from blowing up for light/heavy outliers.
- `rateD = rateP × 0.035` — a common rule-of-thumb D/P ratio.
- `angleP` bifurcates at 10" because larger copters need a more aggressive outer-loop angle gain to keep up.

**Guidance:** first hover in *Stabilize* mode with `ATC_THR_MIX_MAN = 0.1`, then run *Quicktune* or *AutoTune*.

### Calc 06 — Cell Voltage States (`calcCell`, line 2088)

**Inputs:** `c_chem` (lipo|lihv|liion), `c_cells` (S), `c_p` (parallel groups), `c_cell_cap` (mAh/cell).

**Chemistry limits:**
```
lipo  → max 4.20, low 3.40, crit 3.30
lihv  → max 4.35, low 3.50, crit 3.30
liion → max 4.20, low 3.20, crit 2.80
```

**Outputs (all per pack):**
```
c_max      = cells × max     // MOT_BAT_VOLT_MAX
c_low      = cells × low     // BATT_LOW_VOLT (warn / land)
c_crit     = cells × crit    // BATT_CRT_VOLT (auto-land)
c_cap_total = cellCap × p    // BATT_CAPACITY in mAh
```

**Gotcha:** Li-ion sets `crit` at 2.80 V/cell (substantially lower than LiPo's 3.30) — Li-ion can safely discharge deeper, but the "low" threshold of 3.20 V still preserves cycle life. LiPo and LiPo-HV share 3.30 V crit because going deeper kills cells.

### Calc 07 — Radio Range & Altitude Planning (`calcRF`, line 2108)

**Inputs:** `r_tx` (mW), `r_rx` (dBm sensitivity), `r_freq` (MHz; 915/868/2400/5800), `r_ant` (dBi total).

**Formulas:**
```
txDbm       = 10 × log10(tx_mW)
linkBudget  = txDbm − rx + ant                       // dB
maxRangeKm  = 10^((linkBudget − 32.45 − 20·log10(f_MHz)) / 20)
safeRangeKm = maxRangeKm × 10^(-20/20)              // 20 dB margin
freqGhz     = f_MHz / 1000
minAlt      = 17.32 × sqrt(maxRangeKm / (4 × freqGhz)) × 0.6   // metres, 60% Fresnel
```

**Formula notes:**
- `32.45` — FSPL constant (dB) for distance in km and frequency in MHz.
- `-20 dB` safe-margin factor — cuts the theoretical range by 10× (20 dB = 100× power loss in free space).
- **Fresnel zone** formula `F1 = 17.32 × √(d / (4 × f_GHz))` — requires ≥60 % of the first Fresnel radius clear of obstructions, otherwise diffraction losses eat the link.

**Simplifications / gotchas the doc flags:**
- "Real-world LOS performance depends on interference, terrain reflections, antenna polarization match, and MCS rate."
- Regulatory limits (FCC / CE / ETSI) often cap TX power below the hardware's potential — know local rules.
- No multipath, fading, or atmospheric loss modelling.

### Calc 08 — Payload Impact on Flight Time (`calcPayload`, line 2135)

**Inputs:** `pl_auw` (clean AUW, g), `pl_time` (clean flight time, min), `pl_mtow` (max takeoff weight, g), `pl_pl` (payload, g).

**Formulas:**
```
total    = clean + pl
newTime  = cleanTime × (clean / total)^1.3
mtowPct  = (total / mtow) × 100
loss     = ((cleanTime − newTime) / cleanTime) × 100
```

**Verdict bands on `mtowPct`:**
- `< 60 %` → ✓ comfortable margin
- `< 85 %` → ○ acceptable
- `≤ 100 %` → ⚠ at limit — reduce TWR loss
- `> 100 %` → × EXCEEDS MTOW — unsafe

**Constant `1.3`:** from physics, hover power ~ mass^1.5 and battery energy is fixed, so flight time ~ mass^-1.5. The author rounds down to `-1.3` because battery sag grows under heavier load and cuts usable energy, pushing the effective exponent closer to -1.3 in practice.

---

## § 07 — ArduPilot Parameter Cheatsheet

Flagship parameters grouped into six tabs. Copter 4.5+ assumed. Every param is captured as-is in `ardupilot_params.json`.

### Frame & Motors

- `FRAME_CLASS`: 1 Quad / 2 Hexa / 3 Octa / 4 OctaQuad / 5 Y6 / 6 Heli / 12 Dodeca.
- `FRAME_TYPE`: 1 X (standard) / 0 Plus / 2 V / 3 H / 12 BetaFlightX.
- `MOT_PWM_TYPE`: 0 PWM / 1 OneShot / 2 OneShot125 / 4 Brushed16kHz / **6 DShot300 (recommended default)** / 7 DShot600.
- `SERVO_BLH_AUTO / BDMASK`: AUTO=1 enables BLHeli passthrough. BDMASK=15 → bidirectional DShot on outputs 1–4 for RPM telemetry.

### Thrust / Hover

- `MOT_THST_HOVER` (CRITICAL): throttle at which aircraft hovers (0–1). Start LOW (0.15–0.20). Wrong = crash on first flight.
- `MOT_THST_EXPO`: 0.55 for 5" / 0.62 for 7" / 0.65 for 10" / 0.75 for 20"+.
- `MOT_SPIN_ARM / MIN / MAX`: 0.05 / 0.10 / 0.95 typical.
- `MOT_BAT_VOLT_MAX / MIN`: cells × 4.2 / cells × 3.3 (LiPo). 6S = 25.2 / 19.8.
- `MOT_HOVER_LEARN`: 0 off / 1 learn only / **2 learn and save** (use 2).

### PIDs

- `ATC_RAT_{RLL/PIT/YAW}_P`: default 0.135 roll/pitch, 0.18 yaw. Scale with prop.
- `ATC_RAT_*_I`: keep equal to P.
- `ATC_RAT_*_D`: 0.002–0.012 typical. D amplifies noise — needs clean gyro.
- `ATC_ANG_*_P`: outer-loop angle gain. Default 4.5, large aircraft 6–8.
- `ATC_THR_MIX_MAN / MAX`: 0.1 / 0.5 default, bump MAX to 0.9 after a good tune.

### Filters & Notch

- `INS_GYRO_FILTER` (CRITICAL): low-pass cutoff. 20 Hz default only good for 10"+ props. Small fast craft need 60–100 Hz.
- `INS_HNTCH_ENABLE / MODE`: ENABLE=1, MODE=3 (RPM-tracked) preferred; MODE=1 throttle-tracked fallback.
- `INS_HNTCH_FREQ / BW / REF`: FREQ from FFT, BW = notch width, REF = 1.0 for RPM mode. Starting 80 / 40.
- `INS_HNTCH_HMNCS`: bitmask of harmonics. 3 = fundamental + 2nd (most builds).
- `INS_LOG_BAT_MASK = 1`: enable batch IMU logging for FFT.

### Battery

- `BATT_MONITOR`: 0 off / 3 volt / **4 volt+current** / 8 SMBus / 16 BLHeli telem.
- `BATT_CAPACITY`: mAh (for coulomb counting).
- `BATT_VOLT_MULT / AMP_PERVLT`: analog-sensor scaling; calibrate with a multimeter.
- `BATT_LOW_VOLT / CRT_VOLT`: LiPo 6S → 20.4 / 19.8; Li-ion 6S → 18.6 / 17.4.
- `BATT_FS_LOW_ACT / FS_CRT_ACT`: 0 none / 1 land / 2 RTL / 3 SmartRTL / 4 SmartRTL-or-Land / 5 Terminate.

### Failsafe & Safety

- `ARMING_CHECK = 1` → all checks (recommended).
- `FENCE_ENABLE / TYPE / RADIUS / ALT_MAX`: 1 / 7 / 300 m / 120 m for recreational.
- `FS_THR_ENABLE / FS_EKF_ACTION`: RC failsafe and EKF failsafe. Always test before flying OOS.
- `RTL_ALT / RTL_ALT_FINAL`: cm. 3000 = 30 m. Must clear trees.
- `PILOT_SPEED_UP / DN`: climb / descend rate in AltHold (cm/s). Default 250 / 150. **Setting PILOT_SPEED_DN = 100 can leave the drone unable to descend even at min throttle** — the doc highlights this as a real-world crash cause.

---

## § 08 — PX4 Parameter Equivalents

A one-to-one map from ArduPilot parameter names to PX4 (v1.14+) equivalents, with a "typical value" column. All rows are captured in `px4_params.json`. Highlights:

- `FRAME_CLASS` → `CA_AIRFRAME + SYS_AUTOSTART` (e.g. Quad X = 4001).
- `MOT_PWM_TYPE` → `DSHOT_CONFIG` (300 = DShot300).
- `MOT_THST_HOVER` → `MPC_THR_HOVER` (0.2–0.5, auto-learned).
- `MOT_THST_EXPO` → `THR_MDL_FAC` — note: 0.3–0.5 rescaled vs ArduPilot's 0.5–0.75 range; the same physical curve but PX4 uses a different mathematical parameterization.
- PX4 has a built-in auto-tuner (QGroundControl → Vehicle Setup → PID Tuning → Start autotune) — similar to ArduPilot's Quicktune Lua script.
- `BATT_LOW_VOLT` / `CRT_VOLT` map to PX4's **SoC-percentage** thresholds `BAT_LOW_THR` / `BAT_CRIT_THR` (0.15 / 0.07), not voltages — a conceptual difference worth flagging.

---

## § 09 — Tuning Workflow

### The Tuning Order (ordered array in `tuning_workflow.json`)

1. **Bench check** — motor order, direction, no props, arming, ESC beeps.
2. **Initial params** — `MOT_THST_HOVER` low, `HOVER_LEARN=2`, conservative PIDs.
3. **First hover (Stabilize, 30 s)** — check motor temps after landing. Hot = over-oscillation.
4. **Log analysis** — Filter Review tool → set `INS_GYRO_FILTER` and harmonic notch.
5. **Second hover** — verify post-filter gyro noise < −50 dBFS.
6. **Quicktune or AutoTune** — one axis at a time (Roll → Pitch → Yaw).
7. **Post-tune polish** — raise `ATC_THR_MIX_MAX` to 0.9, verify feel.
8. **Autonomous modes** — AltHold → Loiter → Auto.

### Pre-Flight Checklist

- Frame bolts torqued, no cracks.
- Motors screws Loctite'd, no wobble.
- Props balanced, correct rotation.
- ESC directions verified on bench.
- Battery strap tight, no rattles.
- FC accelerometer calibrated.
- Compass calibrated + declination set.
- Radio link tested at 50 m ground range.
- Failsafe triggers tested (RTH on RX off). *(warn)*
- GPS lock (3D, ≥10 sats, HDOP < 1.5).
- Logging enabled.
- `MOT_THST_HOVER` set to safe starting value. *(danger)*

### Quick Diagnosis

- Hot motors after hover → reduce Rate P/D by 30 %, check filters.
- Fast oscillation (yaw) → reduce `ATC_RAT_YAW_P`.
- Slow wobble (~1 Hz) → raise `ATC_ANG_*_P`.
- Climbs when hovered → `MOT_THST_HOVER` too high.
- Descends when hovered → `MOT_THST_HOVER` too low or TWR < 1.8.
- Tilts on takeoff → FC orientation wrong, or motor-mix error.
- Toilet bowl in Loiter → compass mag interference, re-calibrate.
- AutoTune fails → noise too high, fix filters first.

---

## § 10 — Log Analysis & Troubleshooting

### ArduPilot Event IDs (EV message)

| Code | Event |
|---|---|
| 10 | ARMED |
| 11 | DISARMED |
| 15 | TAKEOFF / LAND_COMPLETE |
| 17 | LAND_COMPLETE_MAYBE |
| 18 | LAND_COMPLETE |
| 28 | NOT_LANDED (takeoff detected) |
| 54 | EKF FAILSAFE |
| 56 | EKF FAILSAFE RESOLVED |
| 57 | EKF RESET |
| 62 | PARAMETER CHANGE |

### Key Log Messages

- `CTUN` — throttle In/Out/Hover, altitude, climb rate. Main diagnosis for throttle/altitude.
- `RATE` — desired vs actual rate. Oscillations show as saw-tooth.
- `ATT` — roll/pitch/yaw desired vs actual. Big deltas = loss of control.
- `IMU` — raw gyro/accel. Look for clipping, temperature drift.
- `VIBE` — vibration X/Y/Z. Target < 30, warn > 45, critical > 60 m/s².
- `POWR` — rail voltages Vcc/Vservo. Brownouts show here.
- `BAT` — V, I, remaining. Watch for sudden V sag (under-rated pack).
- `RCIN` — RC channels. Diagnose RC loss, bad calibration.
- `RCOU` — motor outputs. Unbalanced = mechanical (bent prop, loose motor).
- `ESC` — per-ESC RPM/temp/current (needs bidir DShot).
- `MSG` — text messages: warnings, errors, param changes.

### Tools & Where to Upload Logs

- [ArduPilot Filter Review Tool](https://firmware.ardupilot.org/Tools/WebTools/FilterReview/) — FFT analysis + notch recommendations.
- [PlotJuggler](https://plotjuggler.io/) — open-source log plotter (.bin and .ulg).
- [Flight Review (PX4)](https://logs.px4.io/) — automated .ulg analysis + hover throttle detection.
- [UAV Log Viewer](https://plot.dronee.aero/) — browser-based MAVLink (ArduPilot).
- [Methodic Configurator](https://ardupilot.github.io/MethodicConfigurator/) — guided step-by-step tuning.
- `MAVExplorer` — CLI from pymavlink.

### Post-Crash Debug Workflow

1. Pull log immediately — do not fly again.
2. Check last `RCIN`, `CTUN`, `ATT`, `MODE` messages before the crash.
3. Correlate timestamps: what was commanded, what did the FC output, what did the airframe do?
4. Common root causes:
   - `MOT_THST_HOVER` wrong → rocket on takeoff.
   - Failed EKF.
   - Mechanical (one ESC at max, others falling).
   - Battery sag.
   - Pilot-induced oscillation.

---

## Cross-cutting Assumptions & Simplifications

The author makes several consistent assumptions across the page. Gather them here so a reader knows where reality will bite:

1. **Thrust curve ≈ quadratic** — underpins both the hover-% estimate in Calc 01 and the `sqrt(hover)` term in Calc 04. Real props deviate; that is why `MOT_HOVER_LEARN = 2` is mandatory.
2. **Usable battery capacity ≈ 80 %** — default in Calc 02 and the tuning-order advice to reserve 25–30 % for descent + loiter.
3. **Nominal cell voltage = 3.7 V** — used across all energy calcs (Wh = Ah × cells × 3.7). Under-counts Li-HV by ~2–3 %.
4. **Manufacturer C-ratings are inflated 2–3×** — explicitly flagged; real continuous C ≈ advertised × 0.4–0.6.
5. **Cruise current = 0.55× hover at 15 m/s**, with linear penalty past 15 m/s. Good for typical quads; fixed-pitch VTOLs would deviate.
6. **Gyro filter = 1.8× fundamental, clamped [40, 120] Hz, with per-prop caps** — clamps reflect airframe resonance floors (40 Hz) and phase-lag ceilings (120 Hz).
7. **PID Rate P scales with prop size and `(refMass/auw)^0.25`** — gentle, not aggressive, scaling. Assumes a reference mass of `prop² × 20 g`.
8. **Flight time ∝ mass^-1.3** — rounded from theoretical -1.5 to absorb battery-sag effects under load.
9. **FSPL + 20 dB safety margin** for radio range; **60 % Fresnel clearance** for min altitude. No multipath, fading, or weather.
10. **ArduPilot-first nomenclature** with a one-to-one PX4 mapping — which occasionally blurs differences (e.g. voltage thresholds vs SoC thresholds, or `THR_MDL_FAC`'s different numeric range vs `MOT_THST_EXPO`).

## Gotchas Worth Repeating

- **Start `MOT_THST_HOVER` LOW (0.15–0.20)** with `MOT_HOVER_LEARN = 2`.
- **TWR < 1.8 is not flyable** — vortex ring state becomes unrecoverable.
- **C-rating is marketing fiction** — derate by 40–60 %.
- **Bidir DShot + RPM-tracked dynamic notch is the single biggest modern tuning upgrade.**
- **Never trust `WebSearch/WebFetch` to verify offers** — wait, wrong project; actual page gotcha: *"Never trust manufacturer data; use a thrust stand."*
- **4S vs 6S Kv matching:** a 2750 Kv motor on 6S spins 37 % faster than on 4S and will burn.
- **PILOT_SPEED_DN = 100 cm/s** (or lower) makes descent nearly impossible in AltHold — the doc flags this as a real crash cause.
- **Filter before Tune:** AutoTune will fail if gyro noise is above −50 dBFS.
- **Motor temp after first hover** is the cheapest health check you have — hot motors mean over-oscillation before you even look at the log.
