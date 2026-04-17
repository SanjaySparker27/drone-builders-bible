"""Sanity-check a 7-inch long-range quad using drone_calc.

Run from the repo root with::

    PYTHONPATH=src python examples/build_check.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Add src/ to sys.path so the example works without installing the package.
_SRC = Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from drone_calc import PRESETS, calc_build, calc_esc


def main() -> int:
    preset_name = "7lr"
    cfg = PRESETS[preset_name]
    build = calc_build(**cfg)
    print(f"preset          {preset_name}")
    print(f"auw             {build.auw_g:.0f} g")
    print(f"total thrust    {build.total_thrust_g:.0f} g")
    print(f"TWR             {build.twr:.2f}:1  ({build.twr_verdict})")
    print(f"hover / motor   {build.hover_per_motor_g:.0f} g "
          f"({build.hover_pct * 100:.1f}% throttle)")

    # Quick ESC sanity: assume each motor peaks at ~45 A on 6S.
    esc = calc_esc(motor_a=45, motor_count=cfg["motor_count"],
                   wire_len_mm=150, volts=22.2)
    print()
    print(f"ESC 4-in-1      ≥ {esc.esc_4in1_a} A")
    print(f"ESC (single)    ≥ {esc.esc_single_a} A each")
    print(f"pack wiring     {esc.awg}")
    print(f"peak pack draw  {esc.total_current_a:.0f} A ({esc.power_kw:.1f} kW)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
