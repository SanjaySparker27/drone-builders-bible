# Tuning Workflow

The universal tuning sequence, regardless of autopilot stack. Shortcut this order and you will crash.

## The tuning order

1. **Bench check** — motor order, direction, no props, arming, ESC beeps.
2. **Initial params** — `MOT_THST_HOVER` low, `MOT_HOVER_LEARN = 2`, PIDs conservative.
3. **First hover (Stabilize, 30s)** — check motor temps after landing; hot motors = over-oscillation.
4. **Log analysis** — Filter Review tool → set `INS_GYRO_FILTER` and harmonic notch.
5. **Second hover** — verify post-filter gyro noise < −50 dBFS.
6. **Quicktune or AutoTune** — one axis at a time (Roll → Pitch → Yaw).
7. **Post-tune polish** — raise `ATC_THR_MIX_MAX` to 0.9, verify feel.
8. **Autonomous modes** — AltHold, Loiter, Auto (in that order).

Each step exists to protect the next one. Running AutoTune with noisy gyros wastes the flight; flying AltHold without a tuned rate loop will oscillate; flying Auto without a trusted AltHold will wander the mission off course.

## Pre-flight checklist

- [ ] Frame bolts torqued, no cracks.
- [ ] Motor screws Loctite'd, no wobble.
- [ ] Props balanced, correct rotation direction.
- [ ] ESC directions verified (bench test, no props).
- [ ] Battery strap tight, no rattles.
- [ ] FC accelerometer calibrated.
- [ ] Compass calibrated + declination set.
- [ ] Radio link tested at 50m ground range.
- [ ] Failsafe triggers tested (RTH on RX off).
- [ ] GPS lock (3D fix, ≥ 10 sats, HDOP < 1.5).
- [ ] Logging enabled.
- [ ] `MOT_THST_HOVER` set to SAFE STARTING VALUE (0.15-0.20 for most builds).

More drones die to skipped checklists than to bad tunes. Treat this as read-every-flight until it is muscle memory.

## Step 1 — Bench check

- Props off. Always.
- Power only from a bench supply or a low-C "arming pack" so you cannot accidentally go to full throttle.
- Verify motor order by spinning each output one at a time via the motor-test tab in Mission Planner / QGC.
- Verify motor direction per `FRAME_TYPE` / airframe config (reverse individual motors in ESC firmware, not in the FC).
- Listen for ESC beeps at arming; a single failed ESC will silent-fail and manifest as a flip on takeoff.

## Step 2 — Initial parameters

ArduPilot (see [docs/ardupilot-params.md](ardupilot-params.md)):

- `MOT_THST_HOVER = 0.15-0.20`.
- `MOT_HOVER_LEARN = 2`.
- `MOT_SPIN_ARM = 0.05`, `MOT_SPIN_MIN = 0.10`, `MOT_SPIN_MAX = 0.95`.
- `MOT_THST_EXPO` by prop size (0.55 for 5", 0.62 for 7", 0.65 for 10", 0.75 for 20"+).
- PIDs from `drone-calc pid --prop <in> --auw <g>`.
- `INS_GYRO_FILTER` starting value from `drone-calc gyro`.
- `ATC_THR_MIX_MAN = 0.1`.

PX4 (see [docs/px4-params.md](px4-params.md)):

- `SYS_AUTOSTART` set to the airframe ID first — it implicitly sets many defaults.
- `MPC_THR_HOVER = 0.3` as a placeholder; it is auto-learned.
- `THR_MDL_FAC` from the prop-size table (rescaled vs ArduPilot).
- `MC_ROLLRATE_P`, `MC_PITCHRATE_P` start from the PID calculator.
- `IMU_GYRO_CUTOFF` from the gyro calculator.

## Step 3 — First hover

- 30 seconds in Stabilize (or Manual on PX4).
- Do not chase trim — the drone can drift; focus is on hover stability, not position.
- Land and immediately feel each motor: warm is fine, *hot* is not. Hot motors after a 30s hover mean over-oscillation, bad filters, or over-propping.
- If one motor is visibly hotter than the others, there is a mechanical issue on that arm (bent prop, loose motor screw, bad solder joint).

## Step 4 — Log analysis

- Pull the `.bin` (ArduPilot) or `.ulg` (PX4) log.
- Upload to the [ArduPilot Filter Review Tool](https://firmware.ardupilot.org/Tools/WebTools/FilterReview/) or [Flight Review](https://logs.px4.io/).
- Identify the fundamental noise frequency from the FFT.
- Set `INS_HNTCH_FREQ` (or `IMU_GYRO_NF_FREQ` on PX4) to that frequency.
- Set `INS_HNTCH_BW` to roughly half the frequency (also what `drone-calc gyro` outputs).
- Enable RPM mode (`INS_HNTCH_MODE = 3` on AP, `IMU_GYRO_DYN_NOTCH = 1` on PX4) if bidir DShot + RPM telemetry is available.

## Step 5 — Second hover

- Repeat the 30-second hover. Pull the log.
- Target: post-filter gyro noise below −50 dBFS in the Filter Review tool.
- Motor temps should be meaningfully cooler than step 3.
- If the first-harmonic spike is gone but a second one remains, add the 2nd harmonic to `INS_HNTCH_HMNCS` (bitmask = 3 covers 1st + 2nd).

## Step 6 — Quicktune or AutoTune

ArduPilot:

- Quicktune (Lua script) is faster, interactive, and safer for new builds.
- AutoTune (built-in) is more thorough but requires already-decent PIDs and clean gyros.
- Run one axis at a time: Roll → Pitch → Yaw. Verify feel between axes.

PX4:

- QGC → Vehicle Setup → PID Tuning → "Start autotune".
- Requires ≥ 10 m altitude, clear space, good filters, already-decent PIDs.

If AutoTune fails, the root cause is almost always gyro noise. Go back to step 4 and tighten the filters before retrying.

## Step 7 — Post-tune polish

- Raise `ATC_THR_MIX_MAX` from `0.5` to `0.9`. This stops throttle from being starved when the aircraft needs authority to hold attitude.
- Lower `INS_GYRO_FILTER` incrementally if the D-term still looks noisy on the log.
- Check `MOT_HOVER_LEARN` has settled — the learned `MOT_THST_HOVER` should be stable across flights.

## Step 8 — Autonomous modes

- **AltHold first**. Hover in AltHold for 30s and check `CTUN.Alt` against `CTUN.DAlt`. Altitude should track within ±1 m without hunting.
- **Loiter next**. Verify the drone holds position in light wind. Toilet-bowling = compass issue; re-calibrate and set declination.
- **Auto last**. Small square mission, short legs, low altitude (after `FENCE_ALT_MAX` is set). Expand only after verifying each waypoint transition.

## Quick diagnosis

| Symptom | Likely cause | Fix |
|---|---|---|
| Hot motors after hover | Rate P/D too high, filters wrong | Reduce Rate P/D by 30%, check filters |
| Fast oscillation (yaw axis) | `ATC_RAT_YAW_P` too high | Reduce yaw rate P |
| Slow wobble (~1 Hz) | `ATC_ANG_*_P` too low | Raise angle P |
| Climbs when hovered | `MOT_THST_HOVER` too high | Lower it, or trust `MOT_HOVER_LEARN = 2` |
| Descends when hovered | `MOT_THST_HOVER` too low, or TWR < 1.8 | Raise hover, check prop / motor / pack |
| Tilts on takeoff | FC orientation wrong, motor mix error | Verify `AHRS_ORIENTATION`, motor test |
| Toilet bowl in Loiter | Compass mag interference | Re-calibrate, move compass from power wires |
| AutoTune fails | Noise too high | Fix filters first, then retry |

## Related

- [Calculators](calculators.md#gyro) — starting filter and PID values.
- [ArduPilot parameters](ardupilot-params.md) — the parameter reference.
- [PX4 parameters](px4-params.md) — PX4 equivalents.
- [Troubleshooting](troubleshooting.md) — log analysis and post-crash workflow.
