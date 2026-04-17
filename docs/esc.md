# ESC Sizing & Protocols

ESC continuous current rating must exceed motor continuous draw with comfortable margin. ESC protocol affects everything from latency to RPM telemetry.

## ESC sizing rule

```
ESC_A ≥ motor_max_burst_A × 1.3
ESC_A ≥ 4 × motor_cont_A × 1.2   # for 4-in-1

// Example: 2807 @ 50A burst
// Min ESC: 50 × 1.3 = 65A
// Use 70A or 80A 4-in-1
```

The CLI `drone-calc esc` implements this with a little more nuance:

```
esc_4in1 = ceil(motor_A × count × 0.3 × 1.2 + motor_A × 1.3)
esc_single = ceil(motor_A × 1.3)
total_A = motor_A × count
power_kW = (total_A × V) / 1000
```

Rule: size the 4-in-1 so it can survive one motor at full burst while the others sit at cruise — not all four at burst simultaneously, which rarely happens for more than a fraction of a second.

## 4-in-1 vs single ESCs

| | 4-in-1 | Single ESC |
|---|---|---|
| Weight | Lower (shared PCB, shared caps) | Higher (four sets of components) |
| Wiring | Clean stack with FC | Four separate motor + signal harnesses |
| Heat | Concentrated; needs airflow | Distributed along the arms |
| Failure mode | One failure takes the aircraft | Isolated; can sometimes land on 3 |
| Typical use | 3" to 10" FPV, cine, LR | 13"+ heavy-lift, agriculture |
| Ratings | Usually 35-80A (sum of four) | 20-100+ A each |

For anything under 10", 4-in-1 is the default. Above that, the wire gauge and current levels get uncomfortable on a single PCB and isolated ESCs win.

## Firmware options

- **AM32** — open source, preferred for 2025+ builds.
- **BLHeli_32** — legacy, closed source, end-of-life.
- **BLHeli_S** — 8-bit, budget boards only.
- **Bluejay** — open-source fork of BLHeli_S, modern firmware on old hardware.
- **SimonK** — deprecated.

New builds should default to AM32 when the hardware supports it, Bluejay otherwise.

## Protocol table

| Protocol | Speed | Bidir Support | ESC Calibration? | Use When |
|---|---|---|---|---|
| PWM | Slow (490Hz) | No | Yes | Legacy only |
| OneShot125 | 4kHz | No | Yes | Older boards |
| DShot150 | Slow digital | Yes* | No | F1/F3 FC only |
| DShot300 | Medium digital | Yes | No | SAFE DEFAULT for all modern builds |
| DShot600 | Fast digital | Yes | No | F7/H7 with short ESC wires |
| DShot1200 | Fastest | Yes | No | Only H7+ with very short wires |

`*` DShot150 bidirectional is technically supported but flaky on most hardware.

## DShot + bidirectional = RPM telemetry

Enable `SERVO_BLH_BDMASK = 15` on ArduPilot (or DShot + `ESC_RPM` on PX4) to unlock RPM-based harmonic notch filters. This is the single biggest modern tuning upgrade. Without RPM telemetry your notch filter is a guess; with it, the filter follows motor RPM in real time and kills prop-induced noise at its source.

## ESC parameters cheatsheet

Common ESC-level settings (set via the 4-in-1 config tool, not in the flight controller):

| Setting | Typical value | Notes |
|---|---|---|
| Motor timing | Auto or 16-24° | Higher = more torque but hotter; AM32 auto-timing works on most setups |
| Startup power | Medium (1.0-1.5) | Too low stalls on arm; too high bangs the motor |
| Demag compensation | Medium / high | High only if you see desync on sudden throttle |
| PWM frequency | 24 kHz | Default; higher is quieter but wastes switching energy |
| Low-voltage cutoff | Off | Let the FC handle it — the ESC doesn't know your mission |
| Bidirectional DShot | On | Required for RPM telemetry |

## Wire gauge

The CLI picks AWG by total continuous current:

| Total A | Main battery AWG |
|---|---|
| < 60 A | 14 AWG |
| 60-100 A | 12 AWG |
| 100-150 A | 10 AWG |
| 150-200 A | 8 AWG |
| > 200 A | 6 AWG |

Short, fat main battery wire is always better than long, thin wire for voltage sag. On big builds, the XT90 or AS150 connector is often the weakest link; solder it well.

## Capacitors

All 6S+ builds need a low-ESR electrolytic cap (typically 35V 470-1000 µF) across the main battery leads near the ESC. Without it, voltage spikes from motor switching can kill FETs, the FC's BEC, or the gyro. Never skip this.

## Related

- [Motors](motors.md) — burst current rating feeds the ESC sizing rule.
- [Battery](battery.md) — C-rating must sustain the ESC's peak demand.
- [Calculators](calculators.md#esc) — `drone-calc esc` subcommand.
- [ArduPilot parameters](ardupilot-params.md) — `MOT_PWM_TYPE`, `SERVO_BLH_*`.
- [PX4 parameters](px4-params.md) — `DSHOT_CONFIG`, `ESC_RPM`.
