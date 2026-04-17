# Battery Chemistry, Sizing & C-Rating

Battery selection is where builds live or die. Get the capacity wrong = bricked build. Get the C-rating wrong = mid-air voltage sag crash.

## Chemistry comparison

### LiPo (Li-Po)

- 3.7 V nominal / 4.2 V full / 3.3 V min.
- High discharge C (80-150C) → FPV.
- Energy density: 150-200 Wh/kg.
- Lifespan: 150-300 cycles.
- Most used for FPV and mid-size builds.

### Li-ion

- 3.6-3.7 V nominal / 4.2 V full.
- Low C (2-10C) → long-range only.
- Energy density: 230-290 Wh/kg.
- Lifespan: 500-1000 cycles.
- Common cells: Molicel P42A, P45B, Samsung 50S.

### Li-HV

- 3.8 V nominal / 4.35 V full / 3.3 V min.
- ~5% more energy than standard LiPo.
- Needs an HV-capable charger.
- Otherwise behaves like LiPo.

## Cell voltage cheatsheet

The Cell Voltage calculator (CLI: `drone-calc capacity`) uses these limits:

| Chemistry | Max (V/cell) | Low warn (V/cell) | Critical / auto-land (V/cell) |
|---|---|---|---|
| LiPo | 4.20 | 3.40 | 3.30 |
| Li-HV | 4.35 | 3.50 | 3.30 |
| Li-ion | 4.20 | 3.20 | 2.80 |

Multiply by cell count (S) to get the pack limits you plug into `MOT_BAT_VOLT_MAX`, `BATT_LOW_VOLT`, and `BATT_CRT_VOLT`.

## Understanding C-rating

```
Max continuous current (A) = Capacity (Ah) × C-Rating
Example: 1500mAh × 80C = 120A continuous

// BUT: marketing C-ratings are often 2-3× inflated.
// Real-world continuous ≈ advertised C × ~0.4 to 0.6
// Burst C ≈ advertised × ~0.7
```

In practice, assume roughly **half of the printed C-rating** is the number you can count on under sustained draw. The rest is marketing — and heat.

## Chemistry by prop size

| Prop Size | Recommended Chemistry | Typical Capacity | Cells (S) | Min C-Rating | Weight Range | Est. Flight Time |
|---|---|---|---|---|---|---|
| 3" | LiPo | 450-850 mAh | 3S-4S | 70C | 55-90g | 4-6 min |
| 4" | LiPo | 850-1300 mAh | 4S-6S | 70C | 90-160g | 5-8 min |
| 5" freestyle | LiPo | 1050-1500 mAh | 6S | 75C | 180-240g | 4-7 min |
| 6" LR | LiPo or Li-ion | 1300-1800 mAh LP / 2500-4000 Li-ion | 6S | 40C LP / 2C Li-ion | 200-400g | 10-25 min |
| 7" LR | Li-ion | 3000-5000 mAh | 6S (2P-4P) | 2-5C | 400-650g | 25-45 min |
| 8" LR | Li-ion | 5000-8000 mAh | 6S (4P-6P) | 2-5C | 600-1000g | 30-60 min |
| 10" cine | LiPo / Li-ion | 6000-10000 mAh | 6S-12S | 25C+ LP | 600-1500g | 15-30 min |
| 13-15" | Li-ion / LiPo | 10-22 Ah | 6S-12S | 15-25C | 1.5-4kg | 25-50 min |
| 17"+ heavy | Li-ion / LiPo TP | 16-44 Ah | 12S | 15-25C | 4-10kg | 20-60 min |

## The 50% rule

Battery weight should be ~30-50% of AUW for optimal flight time. More = diminishing returns. Less = suboptimal energy density.

On long-range builds, plot flight time versus battery mass — the curve peaks and then flattens around 40% of AUW. Past that point, the extra cells you are hauling cost you more in hover current than they give you in capacity.

## Voltage sag

Voltage sag is the internal-resistance voltage drop under load. At 100 A draw on a 6S pack, a realistic sag of 0.5 V/cell drops the pack from 25.2 V to 22.2 V — the motor sees less RPM, draws more current to compensate, and the sag feeds itself. Under-rated packs sag hard enough to trigger `BATT_CRT_VOLT` mid-climb.

Symptoms in logs:

- **BAT** message: sudden drop in `V` during aggressive manoeuvres, recovering after throttle is released.
- **CTUN**: `ThO` pinned at max without matching altitude / climb rate.
- **MSG**: `Battery 1 is critical` or `Failsafe triggered` at unexpected SoC.

Fix: either uprate the pack (higher real-world C, parallel cells for Li-ion), drop continuous current (smaller prop, lower pitch, fewer motors), or shorten and fatten the main battery wire — see [docs/esc.md](esc.md) and the ESC sizing calculator.

## Pack safety

- **Charging**: balance-charge at 1C unless the manufacturer says otherwise. Never leave packs unattended.
- **Storage**: 3.80 V/cell for LiPo, 3.60 V/cell for Li-ion. Do not store packs at full charge or below critical voltage.
- **Physical**: puffed, dented, or impacted packs are compromised. Discharge in a salt-water bath and dispose through proper channels.
- **Transport**: fire-proof LiPo bag. Carry-on only on commercial flights; terminals taped.
- **Field**: never fly a pack below `BATT_CRT_VOLT`. A single over-discharge can end a Li-ion cell permanently.

## Calculating energy and endurance

The Flight Time calculator (CLI: `drone-calc flight`) uses:

```
V_nom = cells × 3.7          # LiPo nominal voltage
Wh    = (mAh / 1000) × V_nom # pack energy
usable_Ah = (mAh / 1000) × usable_pct
hover_min = (usable_Ah / hover_A) × 60
cruise_factor = 0.55 + max(0, speed - 15) × 0.015   # > 15 m/s adds drag
cruise_min = (usable_Ah / (hover_A × cruise_factor)) × 60
range_km  = (speed × cruise_min × 60) / 1000
```

Cruise current is typically 0.5-0.7× hover current at best-L/D airspeed (~8-15 m/s for small drones). Range halves on round-trip mission planning. Always reserve 25-30% capacity for descent, loiter, and safety.

## Related

- [ESC](esc.md) — ESC sizing picks up from motor burst current which is bounded by pack C-rating.
- [Calculators](calculators.md#flight) — flight time and range estimator.
- [ArduPilot parameters](ardupilot-params.md#battery) — `BATT_*` cheatsheet.
- [PX4 parameters](px4-params.md) — `BAT1_*`, `BAT_LOW_THR`, `BAT_CRIT_THR`.
