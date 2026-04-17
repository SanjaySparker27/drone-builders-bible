"""Tests for drone_calc.weight — golden numbers from the JS panel defaults."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

_SRC = Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from drone_calc import PRESETS, calc_build  # noqa: E402


class BuildGoldenTests(unittest.TestCase):
    """Numbers below are cross-referenced against the HTML panel defaults."""

    def test_7lr_default_panel(self) -> None:
        # frame=550, motor=55x4, batt=710, payload=0, thrust=1500
        r = calc_build(
            frame_g=550, motor_g=55, motor_count=4,
            batt_g=710, payload_g=0, single_motor_thrust_g=1500,
        )
        self.assertAlmostEqual(r.auw_g, 1480.0, places=3)
        self.assertAlmostEqual(r.total_thrust_g, 6000.0, places=3)
        self.assertAlmostEqual(r.twr, 4.0540540540540540, places=6)
        self.assertAlmostEqual(r.hover_per_motor_g, 370.0, places=3)
        self.assertAlmostEqual(r.hover_pct, 0.2466666666666667, places=6)
        # TWR 4.05 → GREAT freestyle bucket (twr < 6)
        self.assertEqual(r.twr_verdict, "GREAT freestyle")

    def test_cinewhoop_preset(self) -> None:
        r = calc_build(**PRESETS["cinewhoop"])
        # 130 + 8*4 + 90 + 30 = 282
        self.assertAlmostEqual(r.auw_g, 282.0)
        # 4*180 = 720; twr = 720/282 ≈ 2.553
        self.assertAlmostEqual(r.twr, 720 / 282, places=6)
        self.assertEqual(r.twr_verdict, "GOOD long-range")

    def test_verdict_buckets(self) -> None:
        def _twr(thrust_g: float) -> str:
            return calc_build(
                frame_g=100, motor_g=0, motor_count=4,
                batt_g=100, payload_g=0, single_motor_thrust_g=thrust_g,
            ).twr_verdict

        # auw = 200 g; twr = 4*thrust/200
        self.assertEqual(_twr(50), "UNSAFE — add thrust")          # twr 1.0
        self.assertEqual(_twr(100), "SAFE for cinema/cargo")        # twr 2.0
        self.assertEqual(_twr(150), "GOOD long-range")              # twr 3.0
        self.assertEqual(_twr(250), "GREAT freestyle")              # twr 5.0
        self.assertEqual(_twr(400), "RACE-READY")                   # twr 8.0

    def test_to_dict_has_expected_keys(self) -> None:
        r = calc_build(
            frame_g=1, motor_g=1, motor_count=4,
            batt_g=1, payload_g=1, single_motor_thrust_g=50,
        )
        d = r.to_dict()
        self.assertIn("auw_g", d)
        self.assertIn("twr", d)
        self.assertIn("twr_verdict", d)


class BuildInputValidationTests(unittest.TestCase):
    def test_zero_motor_count_raises(self) -> None:
        with self.assertRaises(ValueError):
            calc_build(
                frame_g=500, motor_g=50, motor_count=0,
                batt_g=500, payload_g=0, single_motor_thrust_g=1000,
            )

    def test_negative_frame_raises(self) -> None:
        with self.assertRaises(ValueError):
            calc_build(
                frame_g=-10, motor_g=50, motor_count=4,
                batt_g=500, payload_g=0, single_motor_thrust_g=1000,
            )

    def test_zero_thrust_raises(self) -> None:
        with self.assertRaises(ValueError):
            calc_build(
                frame_g=100, motor_g=10, motor_count=4,
                batt_g=100, payload_g=0, single_motor_thrust_g=0,
            )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
