# ArduPilot Parameter Cheatsheet

Flagship parameters grouped by function. ArduPilot Copter 4.5+ assumed.

Parameters below are the ones you will touch on nearly every build. Full reference: https://ardupilot.org/copter/docs/parameters.html

## Frame & Motors

| Parameter | Purpose | Typical Value | Notes |
|---|---|---|---|
| `FRAME_CLASS` | Airframe class | `1` (Quad) | 1 = Quad • 2 = Hexa • 3 = Octa • 4 = OctaQuad • 5 = Y6 • 6 = Heli • 12 = Dodeca |
| `FRAME_TYPE` | Motor layout | `1` (X) | 1 = X (standard) • 0 = Plus • 2 = V • 3 = H • 12 = BetaFlightX (if wired like an FPV quad) |
| `MOT_PWM_TYPE` | ESC protocol | `6` (DShot300) | 0 = PWM • 1 = OneShot • 2 = OneShot125 • 4 = Brushed16kHz • **6 = DShot300 (recommended default)** • 7 = DShot600 |
| `SERVO_BLH_AUTO` | BLHeli passthrough | `1` | Enables ESC config via passthrough |
| `SERVO_BLH_BDMASK` | Bidirectional DShot bitmask | `15` | `15` = bidir on outputs 1-4 for RPM telemetry |

## Thrust & Hover

| Parameter | Purpose | Typical Value | Notes |
|---|---|---|---|
| `MOT_THST_HOVER` | Throttle at which aircraft hovers | `0.15-0.20` start | Range 0.0-1.0. Start LOW. Getting this wrong = crash on first flight. Auto-learns with `MOT_HOVER_LEARN=2` after ~30s steady hover |
| `MOT_THST_EXPO` | Thrust curve non-linearity | 0.55 / 0.62 / 0.65 / 0.75 | 0.55 for 5" • 0.62 for 7" • 0.65 for 10" • 0.75 for 20"+ |
| `MOT_SPIN_ARM` | Spin speed on arming | `0.05` | Just enough to confirm motors are alive |
| `MOT_SPIN_MIN` | Lowest usable spin | `0.10` | Below this the ESC cannot hold speed reliably |
| `MOT_SPIN_MAX` | Upper limit before thrust plateau | `0.95` | Calibrate from actual ESC response |
| `MOT_BAT_VOLT_MAX` | Max pack voltage (cells × 4.2) | LiPo 6S: `25.2` | Enables thrust compensation across pack discharge |
| `MOT_BAT_VOLT_MIN` | Min pack voltage (cells × 3.3) | LiPo 6S: `19.8` | Pairs with `MOT_BAT_VOLT_MAX` |
| `MOT_HOVER_LEARN` | Auto-learn hover throttle | `2` (learn + save) | 0 = off • 1 = learn only • **2 = learn and save to EEPROM**. Always 2 for new builds |

## PIDs (Rate + Angle)

| Parameter | Purpose | Typical Value | Notes |
|---|---|---|---|
| `ATC_RAT_RLL_P` | Roll rate P gain | `0.135` (5") | Scales with prop size. See Calculator 05. Too high = oscillation; too low = sluggish |
| `ATC_RAT_PIT_P` | Pitch rate P gain | `0.135` (5") | Usually mirrors roll |
| `ATC_RAT_YAW_P` | Yaw rate P gain | `0.18` | Yaw authority is lower; higher P is normal |
| `ATC_RAT_RLL_I` | Roll rate I gain | = P | Convention: keep equal to P. Handles steady-state error (wind, asymmetry) |
| `ATC_RAT_PIT_I` | Pitch rate I gain | = P | As above |
| `ATC_RAT_RLL_D` | Roll rate D gain | `0.002-0.012` | Damps rapid changes. D amplifies noise — requires clean gyro data |
| `ATC_RAT_PIT_D` | Pitch rate D gain | `0.002-0.012` | As above |
| `ATC_ANG_RLL_P` | Roll angle P (outer loop) | `4.5` default, 6-8 on large | Controls how aggressively attitude is corrected |
| `ATC_ANG_PIT_P` | Pitch angle P | `4.5` / 6-8 | As above |
| `ATC_ANG_YAW_P` | Yaw angle P | `4.5` | Yaw heading hold |
| `ATC_THR_MIX_MAN` | Attitude vs throttle priority (manual) | `0.1` | Conservative on first hover |
| `ATC_THR_MIX_MAX` | Attitude vs throttle priority (max) | `0.5` default / `0.9` tuned | Raising `MAX` stops throttle from being starved to hold attitude |

## Filters & Notch

| Parameter | Purpose | Typical Value | Notes |
|---|---|---|---|
| `INS_GYRO_FILTER` | Gyro low-pass (Hz) | 20 for 10"+, 60-100 for small | 20Hz default is only for 10"+ props. Small fast aircraft need higher. Use Calculator 04 |
| `INS_HNTCH_ENABLE` | Harmonic notch enable | `1` | Pair with bidir DShot for best results |
| `INS_HNTCH_MODE` | Notch tracking mode | `3` (RPM-tracked) | MODE=3 requires bidir DShot + RPM telemetry. MODE=1 (throttle-tracked) is fallback |
| `INS_HNTCH_FREQ` | Fundamental noise freq (Hz) | from FFT | Start 80 for small builds; auto-tracks in MODE=3 |
| `INS_HNTCH_BW` | Notch bandwidth (Hz) | `40` small / `freq × 0.5` | Wider = kills more noise but costs phase |
| `INS_HNTCH_REF` | Reference level | `1.0` for RPM mode | Only used in throttle mode otherwise |
| `INS_HNTCH_HMNCS` | Harmonics bitmask | `3` (1st + 2nd) | 1 = fundamental • 2 = 2nd • 3 = both. Most builds use 3 |
| `INS_LOG_BAT_MASK` | Batch IMU logging | `1` during setup | Enables post-flight FFT analysis in Filter Review tool |

## Battery

| Parameter | Purpose | Typical Value | Notes |
|---|---|---|---|
| `BATT_MONITOR` | Battery sensor type | `4` (volt+current) | 0 = disabled • 3 = volt only • **4 = volt+current (most common)** • 8 = SMBus • 16 = BLHeli ESC telem |
| `BATT_CAPACITY` | Total pack capacity (mAh) | matches pack | Used for coulomb counting |
| `BATT_VOLT_MULT` | Voltage divider scaling | from calibration | Calibrate against a multimeter |
| `BATT_AMP_PERVLT` | Current sensor scaling | from calibration | Same — getting these wrong = false or missing failsafes |
| `BATT_LOW_VOLT` | Low voltage warning | LiPo 6S: `20.4` / Li-ion 6S: `18.6` | LiPo: 3.4/cell. Li-ion: 3.1/cell |
| `BATT_CRT_VOLT` | Critical voltage (auto-land) | LiPo 6S: `19.8` / Li-ion 6S: `17.4` | LiPo: 3.3/cell. Li-ion: 2.9/cell |
| `BATT_FS_LOW_ACT` | Action on low voltage | `2` (RTL) or `3` (SmartRTL) | 0 = none • 1 = land • 2 = RTL • 3 = SmartRTL • 4 = SmartRTL-or-Land • 5 = Terminate |
| `BATT_FS_CRT_ACT` | Action on critical voltage | `1` (land) | More aggressive than low; prefer Land over RTL at critical |

## Failsafes & Safety

| Parameter | Purpose | Typical Value | Notes |
|---|---|---|---|
| `ARMING_CHECK` | Pre-arm bitmask | `1` (all checks) | **1 = all checks (recommended)**. Disabling checks ships broken hardware into the sky |
| `FENCE_ENABLE` | Geofence enable | `1` | Pair with `FENCE_TYPE`, `FENCE_RADIUS`, `FENCE_ALT_MAX` |
| `FENCE_TYPE` | Fence type bitmask | `7` (alt+circle+poly) | Enable all three for recreational missions |
| `FENCE_RADIUS` | Fence radius (m) | `300` | Tune to mission |
| `FENCE_ALT_MAX` | Max altitude (m) | `120` | Match your jurisdiction |
| `FS_THR_ENABLE` | Throttle failsafe on radio loss | `1` (enable, RTL) | Test before flying out-of-sight |
| `FS_EKF_ACTION` | EKF failsafe action | `1` (land) | Triggered by state estimator failure |
| `RTL_ALT` | RTL cruise altitude (cm) | `3000` = 30 m | Must be above tree line for your area |
| `RTL_ALT_FINAL` | Final RTL altitude before land | `0` | 0 = land at home. Raise for AltHold hold-above-home |
| `PILOT_SPEED_UP` | Max climb rate in AltHold (cm/s) | `250` | Default. Lower makes the drone feel sluggish |
| `PILOT_SPEED_DN` | Max descent rate in AltHold (cm/s) | `150` | Default. Setting this too low means the drone can barely descend even at min throttle |

## How these map to the tuning workflow

Every parameter above appears in [docs/tuning.md](tuning.md) at a specific step. The short version:

1. Frame + motors: `FRAME_CLASS`, `FRAME_TYPE`, `MOT_PWM_TYPE`, `SERVO_BLH_BDMASK`.
2. Thrust floor: `MOT_THST_HOVER`, `MOT_HOVER_LEARN`, `MOT_SPIN_*`.
3. First hover → log → set `INS_GYRO_FILTER`, `INS_HNTCH_*`.
4. Quicktune or AutoTune → `ATC_RAT_*`, `ATC_ANG_*`.
5. Polish: `ATC_THR_MIX_MAX`.
6. Failsafes + fence: `BATT_FS_*`, `FS_THR_ENABLE`, `FS_EKF_ACTION`, `FENCE_*`, `RTL_ALT`.

## Related

- [PX4 parameters](px4-params.md) — same functions, different names.
- [Tuning](tuning.md) — step-by-step workflow.
- [Troubleshooting](troubleshooting.md) — which params to inspect when logs go bad.
