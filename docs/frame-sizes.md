# Frame Sizes

Frame size is measured as the diagonal motor-to-motor distance (for X quads) or by prop size (colloquial). These are not identical — a 5" prop typically lives on a 220 mm frame. Use this matrix as a starting point for every downstream decision: motors, ESC, battery, flight time, and envelope.

## The Frame Size Matrix

| Prop / Frame | Typical AUW | Motor Stator | Kv Range (6S) | Battery | Use Case | Flight Time | Max Speed | Payload |
|---|---|---|---|---|---|---|---|---|
| 3" / 130mm | <250g | 1404-1606 | 3000-4500 (4S) | 4S 650-850mAh | Cinewhoop / indoor | 4-6 min | 80 km/h | 30g (GoPro Nano) |
| 4" / 175mm | 250-400g | 1606-1806 | 2700-3600 (4S/6S) | 4S 850-1300mAh | Freestyle / LR light | 5-8 min | 130 km/h | 50g |
| 5" / 220mm | 400-700g | 2207-2306 | 1800-2750 (4S/6S) | 6S 1050-1300mAh | Racing / freestyle | 4-7 min | 180+ km/h | 100g |
| 6" / 250mm | 500-900g | 2306-2407 | 1700-2400 (6S) | 6S 1300-1800mAh | Long-range FPV | 10-18 min | 140 km/h | 150g (HD cam) |
| 7" / 295mm | 700-1100g | 2806-2807 | 1300-1700 (6S) | 6S 1800-3000mAh | Long-range / mapping | 15-30 min | 130 km/h | 250g |
| 8" / 360mm | 900-1500g | 2807-3115 | 1100-1500 (6S) | 6S 3000-5000mAh | Heavy-LR / research | 25-40 min | 110 km/h | 400g |
| 10" / 450mm | 1.5-2.5kg | 3510-4108 | 380-700 (6S/12S) | 6S-12S 6000-10000mAh | Cinema / survey | 25-40 min | 80 km/h | 800g |
| 13-15" / 650mm | 2.5-5kg | 4114-5008 | 300-500 (6S-12S) | 6S-12S 10000-22000mAh | Pro cine / ag-spray light | 30-50 min | 60 km/h | 2-3kg |
| 17-18" / 900mm | 5-10kg | 5010-6010 | 170-400 (12S) | 12S 16000-30000mAh | Heavy-lift / delivery | 30-60 min | 50 km/h | 5-8kg |
| 22-30" / 1200-1800mm | 10-25kg+ | 6012-9225 | 70-180 (12S-24S) | 12S-24S 22-44Ah | Agriculture / heavy-lift | 15-30 min | 40 km/h | 10-25kg |

## Thrust-to-Weight (TWR) rule of thumb

| Use case | Target TWR |
|---|---|
| FPV freestyle | ≥ 5:1 |
| Racing | ≥ 7:1 |
| Long-range cruising | 2.5-3:1 |
| Cinema / heavy-lift | 1.8-2.2:1 |
| Minimum safe (any aircraft) | 1.8:1 |

Below 1.8:1 the drone cannot recover from descent-induced vortex ring state.

## Typical configurations by class

### Micro / cinewhoop (3")

- Sub-250g for many jurisdictions without registration.
- Ducted frames for indoor flying and bumper-tolerant cinema.
- 4S LiPo is the sweet spot; 3S only on the smallest builds.
- Typical stator: 1404-1606, 3000-4500 Kv.
- Expect 4-6 minutes of flight time with a GoPro Nano-class payload.

### Sub-250 / freestyle light (4")

- Transition size; worth testing both 2-blade and 3-blade props.
- Works on 4S or 6S; 6S with lower-Kv motors is generally more efficient.
- Still small enough to be indoor-friendly, big enough to carry HD gear.

### Race / freestyle (5")

- The most documented prop size in the hobby. Treat it as your reference build.
- 6S has displaced 4S as default in 2025+ except for legacy micros.
- 2207-2306 stators, 1750-2750 Kv, 40-55 A burst per motor.

### Long-range (6" / 7" / 8")

- Biblade (2-blade) props unlock the last efficiency win.
- Li-ion packs become practical from 7" upward; typical 2P-6P configs.
- 1100-1700 Kv on 6S; aim for motor RPM at hover ~40% of max.

### Cinema / survey (10"+)

- Carbon-fibre props, T-Motor / DJI-class motors.
- Often 12S for bigger frames to keep current (and wire AWG) manageable.
- Expect 25-40 minutes loaded with cinema payloads.

### Heavy-lift / agriculture (13"+)

- 12S-24S packs, folding CF props for portability.
- 40-120 A continuous per motor on the biggest ag platforms.
- TWR targets are lower (1.8-2.2:1) because stability beats agility.
- Bench-testing thrust on a stand is mandatory before first flight.

## How to size from scratch

1. Decide the mission: cinema payload mass, desired speed, endurance, or regulatory AUW cap.
2. Pick a prop / frame row from the matrix that matches the mission.
3. Pick motors from the stator / Kv column — see [docs/motors.md](motors.md).
4. Pick battery chemistry and capacity — see [docs/battery.md](battery.md).
5. Run the **Build Profiler** calculator to check TWR and hover throttle:

   ```bash
   drone-calc build -f <frame_g> -m <motor_g> -n <motors> -b <batt_g> -t <thrust_per_motor_g>
   ```

6. Iterate on pack size until TWR meets the target for your use case.

## Related

- [Propellers](propellers.md) — pitch, blade count, `MOT_THST_EXPO` recommendations.
- [Motors](motors.md) — stator-to-prop mapping and Kv selection rules.
- [Battery](battery.md) — chemistry per prop size, C-rating formula, the 50% rule.
