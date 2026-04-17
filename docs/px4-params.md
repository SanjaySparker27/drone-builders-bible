# PX4 Parameter Equivalents

PX4 uses a different naming scheme but covers the same functions as ArduPilot. PX4 v1.14+ assumed. For the full parameter list, see https://docs.px4.io/main/en/advanced_config/parameter_reference.html

## ArduPilot → PX4 mapping

| ArduPilot | PX4 | Meaning | Typical Value |
|---|---|---|---|
| `FRAME_CLASS` | `CA_AIRFRAME` + `SYS_AUTOSTART` | Airframe selection | Quad X → `4001` |
| `MOT_PWM_TYPE` | `DSHOT_CONFIG` | ESC protocol | `300` (DShot300) |
| `MOT_THST_HOVER` | `MPC_THR_HOVER` | Hover throttle ratio | 0.2-0.5 (auto-learned) |
| `MOT_THST_EXPO` | `THR_MDL_FAC` | Thrust curve expo (0-1) | 0.3-0.5 (rescaled vs AP) |
| `MOT_SPIN_MIN` | `MPC_MANTHR_MIN` | Min manual throttle | `0.08` |
| `MOT_SPIN_MAX` | `PWM_MAIN_MAX` | Max PWM out (µs) | `2000` |
| `ATC_RAT_RLL_P` | `MC_ROLLRATE_P` | Rate P gain | 0.12-0.20 |
| `ATC_RAT_RLL_I` | `MC_ROLLRATE_I` | Rate I gain | 0.1-0.25 |
| `ATC_RAT_RLL_D` | `MC_ROLLRATE_D` | Rate D gain | 0.001-0.006 |
| `ATC_ANG_RLL_P` | `MC_ROLL_P` | Angle P gain | 6.0-7.0 |
| `INS_GYRO_FILTER` | `IMU_GYRO_CUTOFF` | Gyro low-pass (Hz) | 30 (large) to 100 (small) |
| `INS_HNTCH_ENABLE` | `IMU_GYRO_NF_FREQ` + `IMU_GYRO_NF_BW` | Static notch filter | Freq from FFT |
| `INS_HNTCH_MODE` (RPM) | `IMU_GYRO_DYN_NOTCH` + `ESC_RPM` | Dynamic RPM notch | Enable with bidir DShot |
| `BATT_MONITOR` | `BAT1_SOURCE` + `BAT_N_CELLS` | Battery source config | `0` = Power module |
| `BATT_CAPACITY` | `BAT1_CAPACITY` | Pack capacity (mAh) | matches pack |
| `BATT_LOW_VOLT` (per cell) | `BAT_LOW_THR` | Low voltage threshold (% SoC) | `0.15` (15%) |
| `BATT_CRT_VOLT` (per cell) | `BAT_CRIT_THR` | Critical voltage threshold | `0.07` (7%) |
| `ARMING_CHECK` | `COM_ARM_*` | Individual arm checks | Enable all |
| `FENCE_*` | `GF_*` / `GF_ACTION` | Geofence config | RTL action |
| `RTL_ALT` | `RTL_RETURN_ALT` | RTL cruise altitude (m) | 30-60 |
| `PILOT_SPEED_UP` | `MPC_Z_VEL_MAX_UP` | Max climb rate (m/s) | `2.5` |
| `PILOT_SPEED_DN` | `MPC_Z_VEL_MAX_DN` | Max descent rate (m/s) | `1.5` |

## PX4-specific categories

### Airframe

| Parameter | Purpose | Typical Value |
|---|---|---|
| `SYS_AUTOSTART` | Airframe autostart ID | `4001` (Generic Quad X) |
| `CA_AIRFRAME` | Control allocator airframe | `0` (multirotor) |
| `CA_ROTOR_COUNT` | Number of rotors | matches frame |

Set `SYS_AUTOSTART` first — it implicitly sets many other params. Manual overrides come after.

### Rate controller

| Parameter | Purpose | Typical Value |
|---|---|---|
| `MC_ROLLRATE_P` | Roll rate P | 0.12-0.20 |
| `MC_ROLLRATE_I` | Roll rate I | 0.1-0.25 |
| `MC_ROLLRATE_D` | Roll rate D | 0.001-0.006 |
| `MC_PITCHRATE_P` | Pitch rate P | mirrors roll |
| `MC_PITCHRATE_I` | Pitch rate I | mirrors roll |
| `MC_PITCHRATE_D` | Pitch rate D | mirrors roll |
| `MC_YAWRATE_P` | Yaw rate P | 0.2-0.3 |
| `MC_YAWRATE_I` | Yaw rate I | = P |

### Angle controller

| Parameter | Purpose | Typical Value |
|---|---|---|
| `MC_ROLL_P` | Roll angle P | 6.0-7.0 |
| `MC_PITCH_P` | Pitch angle P | 6.0-7.0 |
| `MC_YAW_P` | Yaw angle P | 2.8-3.0 |

### Filters

| Parameter | Purpose | Typical Value |
|---|---|---|
| `IMU_GYRO_CUTOFF` | Gyro low-pass (Hz) | 30 (large) to 100 (small) |
| `IMU_GYRO_NF_FREQ` | Static notch centre (Hz) | from FFT |
| `IMU_GYRO_NF_BW` | Static notch BW (Hz) | freq × 0.5 |
| `IMU_GYRO_DYN_NOTCH` | Dynamic notch enable | `1` with bidir DShot |
| `IMU_DGYRO_CUTOFF` | D-term low-pass (Hz) | match or slightly lower than gyro cutoff |

### Battery

| Parameter | Purpose | Typical Value |
|---|---|---|
| `BAT1_SOURCE` | Battery source | `0` (power module) |
| `BAT1_N_CELLS` | Cell count | matches pack |
| `BAT1_CAPACITY` | Capacity (mAh) | matches pack |
| `BAT_LOW_THR` | Low SoC fraction | `0.15` |
| `BAT_CRIT_THR` | Critical SoC fraction | `0.07` |
| `BAT_EMERGEN_THR` | Emergency SoC fraction | `0.05` |

### Position / Hover

| Parameter | Purpose | Typical Value |
|---|---|---|
| `MPC_THR_HOVER` | Hover throttle ratio (auto-learned) | 0.2-0.5 |
| `MPC_MANTHR_MIN` | Minimum manual throttle | `0.08` |
| `MPC_Z_VEL_MAX_UP` | Max climb rate (m/s) | `2.5` |
| `MPC_Z_VEL_MAX_DN` | Max descent rate (m/s) | `1.5` |
| `MPC_XY_CRUISE` | Target cruise speed (m/s) | mission-dependent |

### ESC / PWM

| Parameter | Purpose | Typical Value |
|---|---|---|
| `DSHOT_CONFIG` | DShot rate (kHz) | `300` (DShot300) |
| `DSHOT_TEL_CFG` | DShot telemetry config | enable for RPM |
| `ESC_RPM` | Use ESC-reported RPM | `1` with bidir DShot |

### Safety

| Parameter | Purpose | Typical Value |
|---|---|---|
| `COM_ARM_*` | Per-check arming toggles | all enabled |
| `COM_RC_LOSS_T` | RC loss timeout (s) | `0.5` |
| `NAV_RCL_ACT` | Action on RC loss | `2` (RTL) |
| `NAV_DLL_ACT` | Action on data link loss | `2` (RTL) |
| `GF_ACTION` | Geofence violation action | `2` (RTL) |

## PX4 auto-tune workflow

PX4 includes a built-in auto-tuner accessed via QGroundControl → Vehicle Setup → PID Tuning → "Start autotune". It runs step inputs on each axis and optimizes gains. Available on `MC_*` axes.

This is PX4's analogue of ArduPilot's Quicktune Lua script and AutoTune mode:

1. Fly to a safe altitude (≥ 10 m) with clear space around you.
2. Ensure the build is mechanically sound (filters already set, first hover done).
3. Start auto-tune; expect step inputs on each axis — the drone will briefly oscillate.
4. Land, save parameters, re-fly to verify feel.

## Related

- [ArduPilot parameters](ardupilot-params.md) — equivalents on the ArduPilot side.
- [Tuning](tuning.md) — the universal workflow.
- [Troubleshooting](troubleshooting.md) — `.ulg` analysis via Flight Review.
