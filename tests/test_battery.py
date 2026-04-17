"""Tests for drone_calc.battery."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

_SRC = Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from drone_calc import calc_capacity, calc_flight  # noqa: E402


class FlightGoldenTests(unittest.TestCase):
    def test_panel_defaults_15ms(self) -> None:
        # cap=5000, cells=6, usable=80, hover=15A, speed=15 m/s
        r = calc_flight(
            cap_mah=5000, cells=6, usable_pct=80, hover_a=15, speed_ms=15,
        )
        self.assertAlmostEqual(r.pack_voltage_nominal_v, 22.2, places=6)
        self.assertAlmostEqual(r.energy_wh, 111.0, places=3)
        self.assertAlmostEqual(r.usable_ah, 4.0, places=6)
        self.assertAlmostEqual(r.hover_min, 16.0, places=3)
        # cruise_factor @ 15 m/s = 0.55 + max(0, 0)*0.015 = 0.55
        self.assertAlmostEqual(r.cruise_current_a, 15 * 0.55, places=6)
        self.assertAlmostEqual(r.cruise_min, (4.0 / (15 * 0.55)) * 60, places=6)
        # range_km = 15 * cruise_min * 60 / 1000
        expected_range = 15 * (4.0 / (15 * 0.55)) * 60 * 60 / 1000
        self.assertAlmostEqual(r.range_km, expected_range, places=6)

    def test_cruise_speedup_above_15(self) -> None:
        # At 25 m/s, cruise_factor = 0.55 + 10*0.015 = 0.70
        r = calc_flight(
            cap_mah=4000, cells=4, usable_pct=80, hover_a=10, speed_ms=25,
        )
        self.assertAlmostEqual(r.cruise_current_a, 10 * 0.70, places=6)

    def test_speed_zero_means_hover_only(self) -> None:
        r = calc_flight(
            cap_mah=5000, cells=6, usable_pct=80, hover_a=15, speed_ms=0,
        )
        self.assertEqual(r.range_km, 0.0)
        # With speed=0 the JS sets cruise_min = hover_min.
        self.assertAlmostEqual(r.cruise_min, r.hover_min, places=6)
        self.assertAlmostEqual(r.cruise_current_a, 15.0, places=6)


class FlightValidationTests(unittest.TestCase):
    def test_negative_speed_raises(self) -> None:
        with self.assertRaises(ValueError):
            calc_flight(cap_mah=1000, cells=4, usable_pct=80, hover_a=10, speed_ms=-1)

    def test_zero_cap_raises(self) -> None:
        with self.assertRaises(ValueError):
            calc_flight(cap_mah=0, cells=4, usable_pct=80, hover_a=10, speed_ms=0)

    def test_usable_out_of_range_raises(self) -> None:
        with self.assertRaises(ValueError):
            calc_flight(cap_mah=1000, cells=4, usable_pct=120, hover_a=10, speed_ms=0)


class CapacityGoldenTests(unittest.TestCase):
    def test_6s1p_5000mah_lipo(self) -> None:
        r = calc_capacity(chem="lipo", cells=6, p_count=1, cell_cap_mah=5000)
        self.assertEqual(r.pack_capacity_mah, 5000)
        self.assertAlmostEqual(r.voltage_nominal_v, 22.2, places=6)
        self.assertAlmostEqual(r.voltage_max_v, 25.2, places=6)
        self.assertAlmostEqual(r.voltage_low_v, 6 * 3.40, places=6)
        self.assertAlmostEqual(r.energy_wh, 111.0, places=3)

    def test_li_ion_2p(self) -> None:
        r = calc_capacity(chem="liion", cells=4, p_count=2, cell_cap_mah=3500)
        self.assertEqual(r.pack_capacity_mah, 7000)
        self.assertAlmostEqual(r.voltage_nominal_v, 4 * 3.6, places=6)
        self.assertAlmostEqual(r.voltage_max_v, 4 * 4.2, places=6)

    def test_lihv(self) -> None:
        r = calc_capacity(chem="lihv", cells=4, p_count=1, cell_cap_mah=1300)
        self.assertAlmostEqual(r.voltage_max_v, 4 * 4.35, places=6)
        self.assertAlmostEqual(r.voltage_nominal_v, 4 * 3.8, places=6)

    def test_unknown_chemistry(self) -> None:
        with self.assertRaises(ValueError):
            calc_capacity(chem="nicad", cells=4, p_count=1, cell_cap_mah=1000)  # type: ignore[arg-type]

    def test_zero_cells(self) -> None:
        with self.assertRaises(ValueError):
            calc_capacity(chem="lipo", cells=0, p_count=1, cell_cap_mah=1000)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
