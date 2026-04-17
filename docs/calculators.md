# Calculators

The `drone-calc` CLI mirrors the 8 interactive calculators from the static site. Every formula is a direct port of the JavaScript reference implementation in `index.html.original`, so the numbers match. All math runs locally — no network requests, nothing is logged.

## Subcommand index

| Subcommand | What it computes |
|---|---|
| [`build`](#build) | Total AUW, thrust-to-weight ratio, hover throttle estimate |
| [`flight`](#flight) | Pack energy, hover endurance, cruise endurance, range |
| [`esc`](#esc) | 4-in-1 and single ESC min current, wire AWG, peak power |
| [`gyro`](#gyro) | Hover RPM, fundamental noise freq, `INS_GYRO_FILTER`, notch BW |
| [`pid`](#pid) | Initial `ATC_RAT_*` and `ATC_ANG_*` starting values |
| [`capacity`](#capacity) | Per-pack max / low / critical voltages, total capacity |
| [`range`](#range) | Theoretical RF range, safe range, min altitude, link budget |
| [`payload`](#payload) | Loaded AUW, new flight time, % of MTOW, efficiency loss |
| [`presets`](#presets) | Canned inputs for common builds |

## build

Build Profiler — AUW, TWR, hover throttle estimate.

| Flag | Short | Meaning |
|---|---|---|
| `--frame-g` | `-f` | Frame + FC + ESC + camera mass (g) |
| `--motor-g` | `-m` | Motor weight each (g) |
| `--motor-count` | `-n` | Number of motors |
| `--batt-g` | `-b` | Battery weight (g) |
| `--payload-g` | `-p` | Payload weight (g, default 0) |
| `--thrust-g` | `-t` | Thrust per motor at max (g) |

```bash
drone-calc build -f 550 -m 55 -n 4 -b 710 -t 1500
```

Expected output:

```
AUW: 1480 g
TWR: 4.05:1    [GOOD long-range]
Hover/motor: 370 g
MOT_THST_HOVER estimate: 0.25
```

Formula:

```
AUW        = frame + (motor × count) + batt + payload
total_thr  = thrust × count
TWR        = total_thr / AUW
hover/mot  = AUW / count
hover_pct  = (AUW / count) / thrust
```

TWR verdict bands:

| TWR | Verdict |
|---|---|
| < 1.8 | UNSAFE — add thrust |
| 1.8-2.5 | SAFE for cinema/cargo |
| 2.5-4 | GOOD long-range |
| 4-6 | GREAT freestyle |
| ≥ 6 | RACE-READY |

## flight

Flight Time & Energy Budget.

| Flag | Meaning |
|---|---|
| `--cap` | Battery capacity (mAh) |
| `--cells` | Cell count (S) |
| `--usable` | Usable percentage (safety margin) |
| `--hover-a` | Avg current at hover (A) |
| `--speed` | Cruise speed (m/s, `0` = hover only) |

```bash
drone-calc flight --cap 5000 --cells 6 --usable 80 --hover-a 15 --speed 15
```

Expected output:

```
Pack energy: 111.0 Wh
Hover endurance: 16.0 min
Cruise endurance: 29.1 min at 15 m/s
Range: 26.2 km
```

Formula:

```
V_nom      = cells × 3.7
Wh         = (cap / 1000) × V_nom
usable_Ah  = (cap / 1000) × (usable / 100)
hover_min  = (usable_Ah / hover_A) × 60
cruise_fac = 0.55 + max(0, speed - 15) × 0.015
cruise_min = (usable_Ah / (hover_A × cruise_fac)) × 60
range_km   = (speed × cruise_min × 60) / 1000
```

Cruise current is typically 0.5-0.7× hover current at best-L/D airspeed. Range halves on round-trip missions. Reserve 25-30% capacity for descent + loiter + safety.

## esc

ESC & Wire Sizing.

| Flag | Meaning |
|---|---|
| `--motor-a` | Motor max burst current (A) |
| `-n` | Number of motors |
| `--wire` | Main battery wire length (mm) |
| `--v` | Battery nominal voltage (V) |

```bash
drone-calc esc --motor-a 50 -n 4 --wire 120 --v 22.2
```

Expected output:

```
Min 4in1 ESC:    137 A (with 30% margin)
Min single ESC:  65 A each
Recommended AWG: 12 AWG (main battery wire)
Peak power draw: 4.4 kW at WOT
```

Formula:

```
esc_4in1   = ceil(motor_A × count × 0.3 × 1.2 + motor_A × 1.3)
esc_single = ceil(motor_A × 1.3)
total_A    = motor_A × count
power_kW   = (total_A × V) / 1000
```

AWG selection: <60 A → 14 AWG, 60-100 A → 12 AWG, 100-150 A → 10 AWG, 150-200 A → 8 AWG, ≥200 A → 6 AWG.

## gyro

Gyro Filter & Notch starting points.

| Flag | Meaning |
|---|---|
| `--prop` | Prop size (inches) |
| `--kv` | Motor Kv |
| `--v` | Battery voltage at hover (V) |
| `--hover` | Hover throttle (%) |

```bash
drone-calc gyro --prop 7 --kv 1400 --v 23.4 --hover 25
```

Expected output:

```
Motor hover RPM: 16380
Hover fundamental: 273 Hz
INS_GYRO_FILTER: 80 Hz
INS_HNTCH_BW: 137 Hz
```

Formula:

```
max_rpm     = kv × v
hover_rpm   = max_rpm × sqrt(hover_pct)
fund_freq   = hover_rpm / 60
gyro_filter = clamp(round(fund_freq × 1.8), 40, 120)
              # prop ≥ 13 → cap 40; prop ≥ 10 → cap 60; prop ≥ 7 → cap 80
hntch_bw    = round(fund_freq × 0.5)
```

These are **starting values**. After first hover, feed the log into the [ArduPilot Filter Review Tool](https://firmware.ardupilot.org/Tools/WebTools/FilterReview/) and refine. Target post-filter gyro noise: below −50 dBFS.

## pid

Initial PID Scaling — `ATC_RAT_*` start values.

| Flag | Meaning |
|---|---|
| `--prop` | Prop size (inches) |
| `--auw` | AUW (grams) |

```bash
drone-calc pid --prop 7 --auw 1260
```

Expected output:

```
ATC_RAT_RLL_P / PIT_P: 0.127
ATC_RAT_RLL_I / PIT_I: 0.127   (= P)
ATC_RAT_RLL_D / PIT_D: 0.0044
ATC_ANG_RLL_P / PIT_P: 4.5
```

Base Rate-P by prop size: ≤4" → 0.100, ≤5" → 0.135, ≤7" → 0.13, ≤10" → 0.11, ≤15" → 0.09, >15" → 0.07.

```
ref_mass = prop × prop × 20
mass_adj = (ref_mass / auw) ^ 0.25
rate_P   = base_rate_P × mass_adj
rate_D   = rate_P × 0.035
angle_P  = 6.0 if prop ≥ 10 else 4.5
```

Do a first hover in Stabilize with `ATC_THR_MIX_MAN = 0.1`, then run Quicktune or AutoTune.

## capacity

Cell Voltage States — `BATT_*` limits and total capacity.

| Flag | Meaning |
|---|---|
| `--chem` | `lipo` / `lihv` / `liion` |
| `--cells` | Cell count (S) |
| `--parallel` | Parallel groups (P) |
| `--cell-cap` | Cell capacity (mAh each) |

```bash
drone-calc capacity --chem lipo --cells 6 --parallel 1 --cell-cap 5000
```

Expected output:

```
MOT_BAT_VOLT_MAX: 25.20 V
BATT_LOW_VOLT:    20.40 V
BATT_CRT_VOLT:    19.80 V
BATT_CAPACITY:    5,000 mAh total
```

Per-cell limits:

| Chemistry | Max | Low | Crit |
|---|---|---|---|
| LiPo | 4.20 | 3.40 | 3.30 |
| Li-HV | 4.35 | 3.50 | 3.30 |
| Li-ion | 4.20 | 3.20 | 2.80 |

## range

Radio Range & Altitude Planning.

| Flag | Meaning |
|---|---|
| `--tx` | TX power (mW) |
| `--rx` | RX sensitivity (dBm, negative) |
| `--freq` | Frequency (MHz): 915, 868, 2400, or 5800 |
| `--ant` | Total antenna gain (dBi) |

```bash
drone-calc range --tx 1000 --rx -108 --freq 915 --ant 4
```

Expected output:

```
Theoretical max range: 52.1 km (LOS, no margin)
Safe operating range:   5.2 km (with 20dB margin)
Min altitude at max:    23.2 m (Fresnel 60%)
Link budget:            142 dB
```

Formula (free-space path loss):

```
tx_dBm       = 10 × log10(tx_mW)
link_budget  = tx_dBm - rx + antenna_gain
max_range_km = 10 ^ ((link_budget - 32.45 - 20 × log10(freq_MHz)) / 20)
safe_range_km= max_range_km × 10 ^ (-20/20)     # 20dB margin
min_alt_m    = 17.32 × sqrt(max_range_km / (4 × freq_GHz)) × 0.6
```

Regulatory limits (FCC, CE, ETSI) usually cap TX power below what the hardware can emit. Know your local rules.

## payload

Payload Impact on Flight Time.

| Flag | Meaning |
|---|---|
| `--auw` | Clean AUW, no payload (g) |
| `--time` | Clean flight time (min) |
| `--mtow` | Max take-off weight (g) |
| `--payload` | Payload (g) |

```bash
drone-calc payload --auw 1260 --time 25 --mtow 2000 --payload 400
```

Expected output:

```
Loaded AUW:     1660 g
Est. flight time: 17.5 min
% of MTOW used:  83%  (acceptable)
Efficiency loss: 30% vs clean
```

Formula:

```
total     = clean + payload
new_time  = clean_time × (clean / total) ^ 1.3
mtow_pct  = (total / mtow) × 100
loss_pct  = ((clean_time - new_time) / clean_time) × 100
```

Verdict: <60% MTOW comfortable, 60-85% acceptable, 85-100% at limit, >100% unsafe.

## presets

Canned inputs for common builds. Exposed as `PRESETS` in the library:

| Preset | Frame g | Motor g | Count | Batt g | Payload g | Thrust/motor g |
|---|---|---|---|---|---|---|
| `cinewhoop` | 130 | 8 | 4 | 90 | 30 | 180 |
| `5race` | 280 | 30 | 4 | 220 | 50 | 1400 |
| `7lr` | 550 | 55 | 4 | 710 | 0 | 1500 |
| `8heavy` | 700 | 85 | 4 | 1100 | 300 | 2400 |
| `15cine` | 1500 | 200 | 6 | 2500 | 1500 | 2800 |

```bash
drone-calc presets --name 7lr
drone-calc build --preset 7lr
```

## Library usage

Every subcommand has a library twin returning a typed dataclass:

```python
from drone_calc.weight import calc_build
from drone_calc.battery import calc_flight, calc_capacity
from drone_calc.esc import calc_esc
from drone_calc.tuning import calc_gyro, calc_pid
from drone_calc.radio import calc_range
from drone_calc.payload import calc_payload
from drone_calc.motor import kv_match, kv_to_rpm, rpm_to_freq_hz
from drone_calc import PRESETS

r = calc_build(frame_g=550, motor_g=55, motor_count=4, batt_g=710, single_motor_thrust_g=1500)
print(r.auw_g, r.twr, r.twr_verdict)
```

## Related

- [Frame sizes](frame-sizes.md) — the starting point for `build` inputs.
- [Tuning](tuning.md) — where `gyro` and `pid` outputs plug into the workflow.
- [Troubleshooting](troubleshooting.md) — verifying the numbers with logs.
