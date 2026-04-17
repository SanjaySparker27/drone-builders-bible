"""Tests for drone_calc.tuning — gyro filter and PID starter golden values."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

_SRC = Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from drone_calc import calc_gyro, calc_pid  # noqa: E402


class GyroGoldenTests(unittest.TestCase):
    def test_7inch_1400kv_25pct(self) -> None:
        # prop=7, kv=1400, v=23.4, hover=25
        r = calc_gyro(prop_in=7, kv=1400, volts=23.4, hover_throttle_pct=25)
        # max_rpm ≈ 32760 (IEEE-754 rounding makes it 32759.999…); after
        # sqrt(0.25) hover_rpm ≈ 16380. The JS reference behaves identically.
        self.assertEqual(r.hover_rpm, 16380)
        self.assertAlmostEqual(r.fundamental_freq_hz, 273.0, places=6)
        # fund*1.8 ≈ 491.4 → clamp to 120 → prop>=7 caps at 80
        self.assertEqual(r.gyro_filter_hz, 80)
        # notch_bw = round(fund*0.5). Because fund ≈ 272.9999999999…, the
        # product is just under 136.5 — both Python's _js_round and JS's
        # Math.round therefore yield 136, matching the HTML panel.
        self.assertEqual(r.notch_bandwidth_hz, 136)

    def test_13inch_cap_40(self) -> None:
        r = calc_gyro(prop_in=13, kv=500, volts=50, hover_throttle_pct=20)
        # max_rpm=25000, hover_rpm = 25000*sqrt(0.2)≈11180
        self.assertLessEqual(r.gyro_filter_hz, 40)

    def test_3inch_no_prop_cap(self) -> None:
        # Small prop, tiny battery — gyro filter just clamps to [40, 120]
        r = calc_gyro(prop_in=3, kv=10000, volts=15, hover_throttle_pct=30)
        self.assertGreaterEqual(r.gyro_filter_hz, 40)
        self.assertLessEqual(r.gyro_filter_hz, 120)


class GyroValidationTests(unittest.TestCase):
    def test_zero_kv(self) -> None:
        with self.assertRaises(ValueError):
            calc_gyro(prop_in=5, kv=0, volts=22, hover_throttle_pct=25)

    def test_hover_out_of_range(self) -> None:
        with self.assertRaises(ValueError):
            calc_gyro(prop_in=5, kv=2300, volts=22, hover_throttle_pct=0)
        with self.assertRaises(ValueError):
            calc_gyro(prop_in=5, kv=2300, volts=22, hover_throttle_pct=120)


class PidGoldenTests(unittest.TestCase):
    def test_7inch_1260g(self) -> None:
        # prop=7 → base 0.13; ref_mass = 7*7*20 = 980
        # mass_adj = (980/1260)^0.25
        r = calc_pid(prop_in=7, auw_g=1260)
        expected_p = 0.13 * (980 / 1260) ** 0.25
        self.assertAlmostEqual(r.rate_p, expected_p, places=6)
        self.assertAlmostEqual(r.rate_i, expected_p, places=6)
        self.assertAlmostEqual(r.rate_d, expected_p * 0.035, places=8)
        self.assertAlmostEqual(r.angle_p, 4.5, places=3)

    def test_big_prop_angle_p(self) -> None:
        r = calc_pid(prop_in=10, auw_g=2000)
        self.assertEqual(r.angle_p, 6.0)

    def test_rate_p_ladder(self) -> None:
        # Verify base rate_P at each ladder step (keep auw ≈ ref_mass so
        # mass_adj ≈ 1.0 and the base rate dominates).
        def _base(prop: float) -> float:
            auw = prop * prop * 20
            return calc_pid(prop_in=prop, auw_g=auw).rate_p

        self.assertAlmostEqual(_base(3), 0.100, places=6)
        self.assertAlmostEqual(_base(5), 0.135, places=6)
        self.assertAlmostEqual(_base(7), 0.13, places=6)
        self.assertAlmostEqual(_base(9), 0.11, places=6)
        self.assertAlmostEqual(_base(13), 0.09, places=6)
        self.assertAlmostEqual(_base(20), 0.07, places=6)


class PidValidationTests(unittest.TestCase):
    def test_zero_prop(self) -> None:
        with self.assertRaises(ValueError):
            calc_pid(prop_in=0, auw_g=1000)

    def test_zero_auw(self) -> None:
        with self.assertRaises(ValueError):
            calc_pid(prop_in=5, auw_g=0)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
