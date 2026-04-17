# Propellers

Props are the biggest efficiency lever in your build. Diameter × pitch × blade count defines the thrust envelope, efficiency, noise, and motor current draw. Everything else — motor, ESC, pack — exists to serve the prop.

## Prop naming decoded

Example: **5147-3**

- **51** = 5.1" diameter
- **47** = 4.7" pitch (theoretical forward travel per rotation)
- **-3** = 3 blades

Alternate notation: **5x4.3x3** means the same 5" diameter, 4.3" pitch, 3 blades.

**Pitch ratio** = pitch / diameter.

- `> 1.0` → "speed" prop (more pitch than diameter).
- `< 0.7` → "torque / thrust" prop (short pitch, high grip).
- In between is the normal freestyle / LR zone.

## Diameter vs pitch

- **Diameter** sets the raw thrust ceiling for a given RPM — bigger prop moves more air.
- **Pitch** sets how aggressively that air is moved per revolution. Higher pitch trades efficiency and smoothness for top speed and punch.
- Raising pitch without raising torque (motor or pack) will starve the motor; RPM drops, efficiency tanks, heat climbs.
- The cleanest upgrade path on an underperforming build is usually **smaller pitch, bigger diameter**, not the other way round.

## Blade count trade-offs

| Blade count | Character |
|---|---|
| 2-blade | Most efficient, quieter |
| 3-blade | Best compromise (default) |
| 4-blade | More grip, noisier, higher current |
| 5-blade+ | Specialty; worst efficiency |

Rules of thumb:

- **Long-range** wants 2-blade. Biblade props are the efficiency king on 6", 7", and 8".
- **Freestyle** wants 3-blade. Best compromise between grip and efficiency.
- **Ducted cinewhoops** want 3-blade triblade props because the duct improves static thrust and the extra blade helps at low pitch ratios.
- **4-blade** only when you need bite at the expense of everything else (e.g., racing with fat pitch under load).

## Prop × frame size reference

| Prop Size | Typical Pitch | Blade Count | Expected Thrust / Motor @ Hover | THST_EXPO | Notes |
|---|---|---|---|---|---|
| 3" | 2.0-3.0 | 3-blade | 90-160g | 0.50 | Use triblade for ducted cinewhoops |
| 4" | 2.5-4.0 | 2-3 blade | 180-280g | 0.55 | Transition size; test both blade counts |
| 5" | 4.0-5.1 | 3-blade | 300-500g | 0.55 | Most documented size; reference build |
| 6" | 4.0-4.5 | 2-3 blade | 450-650g | 0.60 | Biblade = LR efficiency king |
| 7" | 3.5-4.3 | 2-3 blade | 600-900g | 0.62 | Biblade preferred for range |
| 8" | 3.5-4.5 | 2-3 blade | 800-1200g | 0.65 | Heavy hauling territory |
| 10" | 4.5-6.0 | 2-blade | 1.2-1.8kg | 0.68 | Cine CF props; T-Motor / DJI standard |
| 13-15" | 4.5-5.5 | 2-blade | 2-4kg | 0.72 | Folding CF for portability |
| 17-18" | 5.5-6.0 | 2-blade | 4-7kg | 0.74 | Only CF / carbon-hybrid |
| 22"+ | 6.0-8.0 | 2-blade | 8kg+ | 0.75 | CF; bench-test mandatory |

## Thrust Expo (`MOT_THST_EXPO` / `MPC_THR_HOVER`)

This parameter compensates for the non-linear relationship between throttle command and actual thrust. Motors deliver more percent-thrust-per-percent-throttle near hover than at low or high throttle. Wrong expo means oscillations at certain stick positions.

- Manufacturer-quoted curves are usually wrong for your specific motor + prop + pack combination.
- If you have a thrust stand, measure the curve directly.
- If you do not, interpolate from the table above, then refine after first hover using the Filter Review tool.
- PX4's `THR_MDL_FAC` is the equivalent parameter with a rescaled 0-1 domain; see [docs/px4-params.md](px4-params.md).

## Choosing a prop for a mission

1. Start from the frame / prop row in [docs/frame-sizes.md](frame-sizes.md).
2. Pick pitch by mission: low pitch for LR efficiency and smooth cine, high pitch for speed.
3. Pick blade count by mission: 2 for range, 3 for all-round, 4 for grip under load.
4. Run the **Build Profiler** with the expected hover thrust per motor to check TWR.
5. Check the **Gyro Filter** calculator — prop diameter feeds back into `INS_GYRO_FILTER` and the harmonic notch bandwidth.

## Balancing and quality

- Unbalanced props drive vibrations, which drive gyro noise, which forces you to drop the low-pass filter, which drops effective PID D-term, which makes the drone feel worse.
- Cheap injection-moulded props can have 5-10% weight variance between blades; cull the batch before flying.
- Visually inspect for hairline cracks after any crash; compound cracks go catastrophic under full throttle.
- CF props need torque checked — brass hubs can work loose.

## Related

- [Motors](motors.md) — the Kv / prop-size pairing.
- [Calculators](calculators.md#gyro) — gyro filter and hover RPM.
- [Tuning](tuning.md) — where filters sit in the workflow.
