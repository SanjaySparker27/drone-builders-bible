# Motors & Kv

Motor designation format: **StatorDiameter-StatorHeight × Kv**.

A "2207-1750" motor has a 22 mm stator diameter, 7 mm stator height, and 1750 Kv (rpm per volt).

## Stator size meaning

- **Larger diameter** = more torque, better for larger props.
- **Taller stator** = more torque output, more mass.
- **Wider stator + thinner wire** = higher Kv.
- **Narrower stator + thicker wire** = lower Kv, more efficient.

Stator mass scales roughly with the product of diameter and height, so a 2207 and a 2306 can weigh about the same while delivering different torque characters.

## Battery cell → Kv rule

Target roughly the same motor RPM across voltage changes. If a 4S build uses 2750 Kv, the equivalent 6S build should use:

```
Kv_6S = Kv_4S × (V_4S / V_6S)
      = 2750 × (14.8 / 22.2)
      = ~1830 Kv
```

The Python helper:

```python
from drone_calc.motor import kv_match

kv_match(kv=2750, v_from=14.8, v_to=22.2)  # → ~1830
```

## Motor class reference

| Motor Class | Stator Size | Typical Kv | Best Prop | Cell Count | Max Burst Current | Weight |
|---|---|---|---|---|---|---|
| Micro / cinewhoop | 1404-1606 | 3000-4500 | 3" | 4S | 20-30A | 5-10g |
| Sub-250g / 4" | 1606-1806 | 2700-3600 | 3.5-4" | 4S/6S | 30-40A | 10-18g |
| Race / 5" | 2207-2306 | 1750-2750 | 5" | 6S (4S legacy) | 40-55A | 28-35g |
| LR 6" | 2306-2407 | 1700-2400 | 6" | 6S | 40-50A | 32-40g |
| LR 7-8" | 2806-3115 | 1100-1700 | 7-8" | 6S | 50-70A | 55-90g |
| Cine / 10" | 3510-4108 | 380-700 | 9-10" | 6S-12S | 35-50A cont. | 80-180g |
| Heavy-lift / 13-18" | 4114-6010 | 170-400 | 13-18" | 12S | 40-80A cont. | 200-500g |
| Ag / 22"+ | 6012-9225 | 70-180 | 22-30" | 12S-24S | 60-120A cont. | 500g-2kg |

## Picking Kv in practice

- **For efficient cruise**, aim for hover at ~50% throttle — not 25%, not 75%.
- **Lower Kv on a bigger prop** → more efficient, longer flight.
- **Higher Kv** → punchier response, worse thermal performance.
- Rule: pick a Kv such that `motor_RPM_at_hover ≈ 0.4 × max_RPM`.
- Max RPM ≈ `Kv × V` (no-load). Loaded RPM is less — see the gyro-filter calculator, which uses `sqrt(hover_throttle)` to approximate propeller loading.

Python helpers:

```python
from drone_calc.motor import kv_to_rpm, rpm_to_freq_hz

rpm = kv_to_rpm(kv=1400, volts=23.4)    # unloaded max RPM
freq_hz = rpm_to_freq_hz(rpm)           # 1st harmonic of motor noise
```

## Heuristics by mission

| Mission | Kv tendency |
|---|---|
| Racing | Higher Kv for raw RPM, shorter prop pitch |
| Freestyle | Middle-of-class Kv, 3-blade prop, punch over top speed |
| Long-range | Lowest practical Kv for the pack, 2-blade prop |
| Cinema | Low Kv, big prop, moderate TWR (1.8-2.2:1) for smoothness |
| Heavy-lift / ag | Very low Kv, very big prop, very high torque; ESC continuous rating is the binding constraint |

## Hot-motor diagnosis

If motors are hot after a normal hover, the ranking of likely causes is:

1. **Wrong Kv for the pack** — motor running in an inefficient RPM band.
2. **Over-propped** — prop too big or pitch too fat for the stator.
3. **PID too aggressive** — especially Rate-D amplifying gyro noise into motor commands.
4. **Filters not set** — `INS_GYRO_FILTER` too high, no harmonic notch.
5. **Mechanical** — bent bell, tight bearing, bad solder joints causing phase imbalance.

The first diagnostic step after any hot motor is always to reduce Rate P/D by ~30% and re-check filters before touching the prop.

## Cell / Kv / prop pairings that work

| Stator | Kv | Cells | Prop |
|---|---|---|---|
| 2306 | 2400 | 6S | 5" |
| 2306 | 1700 | 6S | 6" |
| 2807 | 1300-1700 | 6S | 7-8" |
| 3115 | 1100-1500 | 6S | 8" |
| 4108 | 380-700 | 6S-12S | 9-10" |
| 5008 | 300-500 | 6S-12S | 13-15" |
| 6010 | 170-400 | 12S | 17-18" |
| 8318 / 9225 | 70-180 | 12S-24S | 22-30" |

These are starting points, not canonical builds. Check manufacturer data sheets for the exact prop / voltage / thrust operating point.

## Related

- [Frame sizes](frame-sizes.md) — the class your motor should land in.
- [Propellers](propellers.md) — matching blade count and pitch.
- [ESC](esc.md) — sizing the controller around motor burst current.
- [Calculators](calculators.md#gyro) — gyro filter frequencies derived from Kv and voltage.
