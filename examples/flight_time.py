"""Sweep cruise speed and print predicted range using drone_calc.

Run from the repo root with::

    PYTHONPATH=src python examples/flight_time.py
"""

from __future__ import annotations

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from drone_calc import calc_capacity, calc_flight


def main() -> int:
    pack = calc_capacity(chem="lipo", cells=6, p_count=1, cell_cap_mah=5000)
    print(f"pack            6S1P LiPo 5000 mAh")
    print(f"nominal         {pack.voltage_nominal_v:.1f} V "
          f"({pack.energy_wh:.1f} Wh)")
    print()
    print(f"{'speed m/s':>10} {'hover min':>10} {'cruise min':>12} "
          f"{'range km':>10}")
    for speed in (0, 10, 15, 20, 25, 30):
        r = calc_flight(
            cap_mah=5000, cells=6, usable_pct=80, hover_a=15, speed_ms=speed,
        )
        rng = "—" if speed == 0 else f"{r.range_km:.1f}"
        print(f"{speed:>10} {r.hover_min:>10.1f} {r.cruise_min:>12.1f} "
              f"{rng:>10}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
