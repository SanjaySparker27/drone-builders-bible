# Log Analysis & Troubleshooting

When something goes wrong, the log tells the story. Every crash, every "it just felt off" flight, every unexpected failsafe has a timestamp and a matching log message. Your job is to read it.

This doc covers the two core reference tables — ArduPilot Event IDs and key log messages — plus the tools for pulling them apart.

## ArduPilot Event IDs (EV message)

The `EV` message carries numeric event codes. The common ones you will see in every log:

| Event ID | Meaning |
|---|---|
| `10` | ARMED |
| `11` | DISARMED |
| `15` | TAKEOFF / LAND_COMPLETE |
| `17` | LAND_COMPLETE_MAYBE |
| `18` | LAND_COMPLETE |
| `28` | NOT_LANDED (takeoff detected) |
| `54` | EKF FAILSAFE |
| `56` | EKF FAILSAFE RESOLVED |
| `57` | EKF RESET |
| `62` | PARAMETER CHANGE |

The full set is in the ArduPilot source (`libraries/AP_Logger/LogStructure.h`); the ones above cover ~95% of everyday log reading.

Sequence patterns worth recognising:

- `10 → 15 → 18 → 11` — clean flight (arm → takeoff → land → disarm).
- `54 → 57 → 56` — transient EKF wobble that resolved itself. Inspect `IMU`, `MAG`, `GPS`, and `VIBE` around the timestamps.
- `62` bursts mid-flight = live parameter changes (live-tune via transmitter). Normal during tuning, suspicious otherwise.

## Key log messages to analyse

| Message | What it carries | When to look at it |
|---|---|---|
| **CTUN** | Throttle Input (ThI), Output (ThO), Hover (ThH), Altitude (Alt), Climb Rate (CRt) | Main diagnosis for throttle / altitude issues |
| **RATE** | Rate controller desired vs actual | Oscillations show up as saw-tooth in `RDES` vs `R` |
| **ATT** | Attitude: Roll / Pitch / Yaw desired vs actual | Big deltas = loss of control |
| **IMU** | Raw gyro / accel | Look for clipping, temperature drift |
| **VIBE** | Vibration levels X / Y / Z | Target < 30, warn > 45, critical > 60 m/s² |
| **POWR** | Power rail voltages (Vcc, Vservo) | Brownouts show here |
| **BAT** | Battery V, I, remaining | Look for sudden V sag (under-rated pack) |
| **RCIN** | RC input channels | Diagnose RC loss or bad stick calibration |
| **RCOU** | Motor outputs | Unbalanced = mechanical issue (bent prop, loose motor) |
| **ESC** | Per-ESC RPM, temp, current | Requires bidir DShot |
| **MSG** | Text messages from firmware | Warnings, errors, param changes |

Reading order for a post-flight review:

1. `MSG` — surface warnings and failsafes first.
2. `EV` — arm / takeoff / land timestamps for context.
3. `CTUN` + `ATT` — overall stability, altitude tracking.
4. `RATE` — inner loop oscillations.
5. `VIBE` — physical health of the frame.
6. `BAT` + `POWR` — electrical.
7. `RCOU` — per-motor sanity.

## Tools

- **[ArduPilot Filter Review Tool](https://firmware.ardupilot.org/Tools/WebTools/FilterReview/)** — FFT analysis of gyro noise, notch filter recommendations.
- **[PlotJuggler](https://plotjuggler.io/)** — open-source log plotter; handles both `.bin` and `.ulg`.
- **[Flight Review (PX4)](https://logs.px4.io/)** — upload `.ulg` for automated analysis + hover throttle detection.
- **[UAV Log Viewer](https://plot.dronee.aero/)** — browser-based MAVLink log viewer (ArduPilot).
- **[Methodic Configurator](https://ardupilot.github.io/MethodicConfigurator/)** — guided step-by-step tuning for ArduPilot.
- **MAVExplorer** — CLI from `pymavlink`; scripts your own analysis.

For PX4-only users, Flight Review is the equivalent of the Filter Review Tool. For ArduPilot-only users, Mission Planner's built-in log viewer handles most routine debugging; use the Filter Review Tool whenever you touch a filter or notch.

## Post-crash debug workflow

1. **Pull the log immediately**. Do not fly again before pulling it — a second flight may overwrite or rotate it.
2. **Check the last RCIN, CTUN, ATT, MODE messages** before the crash timestamp.
3. **Correlate timestamps** to reconstruct the event:
   - What command was issued (RCIN)?
   - What did the FC output (RCOU, CTUN.ThO)?
   - What did the airframe actually do (ATT, IMU)?
4. Classify against the common crash patterns.

### Common crash patterns

| Symptom in log | Likely cause |
|---|---|
| `MOT_THST_HOVER` too high + full throttle on arm → flip | Hover value was guessed, `MOT_HOVER_LEARN ≠ 2` on first flight |
| EKF failsafe (`EV 54`) mid-flight, no recovery | Compass or GPS interference; check `MAG` and `GPS` |
| One `RCOU` channel at max, others falling | Mechanical: bent prop, loose motor, desynced ESC |
| `BAT.V` drops abruptly during aggressive throttle | Battery sag — pack under-rated for draw |
| `RCIN` goes flat / zero mid-flight | RC link lost; check `FS_THR_ENABLE` action |
| `ATT` desired vs actual diverging before impact | Pilot-induced oscillation or tune collapse |
| `VIBE` > 60 m/s² sustained | Mechanical resonance; tighten frame, balance props |

## Reading CTUN effectively

`CTUN` is the single most useful message for throttle / altitude behaviour:

- `ThI` — pilot throttle input (0-1).
- `ThO` — mixer throttle output (0-1). Compare to `ThI` to see whether the mixer is eating your input.
- `ThH` — the firmware's current estimate of hover throttle. Should settle close to `MOT_THST_HOVER` after `MOT_HOVER_LEARN` converges.
- `Alt` — estimated altitude (m, AGL if baro-only; otherwise fused).
- `DAlt` — desired altitude (AltHold / Loiter / Auto).
- `CRt` — climb rate (m/s).

The canonical "drone climbs when I let go of the stick" problem is `ThO > ThH` at stick-centre. Either `MOT_THST_HOVER` is miscalibrated or `ATC_THR_MIX_*` is starving throttle.

## Reading RATE for oscillations

Each axis has `RDES` (rate desired) and `R` (rate actual). In a clean flight:

- `R` tracks `RDES` closely.
- High-frequency jitter on `R` (sawtooth) with `RDES` smooth = rate-P or D too high.
- `R` lags `RDES` systematically = rate-P too low, or rate-I is saturating.
- Both signals oscillate in phase at ~1 Hz = angle-P too low, not a rate-loop issue.

Cross-reference with `ATT` to separate rate-loop from angle-loop symptoms.

## VIBE thresholds

| VIBE X/Y/Z (m/s²) | Status |
|---|---|
| < 30 | Healthy |
| 30-45 | Acceptable for most missions |
| 45-60 | Warning — tune will suffer |
| > 60 | Critical — fix mechanical issues before flying again |

Vibration feeds gyro noise feeds filter pressure feeds D-term loss. A well-balanced frame and props buy more performance than any filter config.

## Related

- [Tuning](tuning.md) — the workflow these logs validate.
- [ArduPilot parameters](ardupilot-params.md) — what to change after reading the log.
- [PX4 parameters](px4-params.md) — the PX4 side of the same coin.
