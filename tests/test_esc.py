"""Tests for drone_calc.esc."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

_SRC = Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from drone_calc import calc_esc  # noqa: E402


class EscGoldenTests(unittest.TestCase):
    def test_panel_default_50A_x4_at_22v2(self) -> None:
        # motor_a=50, count=4, wire=120, v=22.2
        r = calc_esc(motor_a=50, motor_count=4, wire_len_mm=120, volts=22.2)
        # 50*4*0.3*1.2 = 72, +50*1.3 = 65 → ceil(137) = 137
        self.assertEqual(r.esc_4in1_a, 137)
        self.assertEqual(r.esc_single_a, 65)
        self.assertAlmostEqual(r.total_current_a, 200.0, places=6)
        self.assertAlmostEqual(r.power_w, 200 * 22.2, places=3)
        self.assertAlmostEqual(r.power_kw, 4.44, places=3)
        # 200 A → ≥200 → 6 AWG per JS ladder
        self.assertEqual(r.awg, "6 AWG")

    def test_awg_ladder(self) -> None:
        def _awg(total_a: float) -> str:
            # one motor carrying all the current keeps arithmetic simple
            return calc_esc(motor_a=total_a, motor_count=1, wire_len_mm=0, volts=12).awg

        self.assertEqual(_awg(10), "14 AWG")
        self.assertEqual(_awg(59.99), "14 AWG")
        self.assertEqual(_awg(60), "12 AWG")
        self.assertEqual(_awg(99.99), "12 AWG")
        self.assertEqual(_awg(100), "10 AWG")
        self.assertEqual(_awg(149.99), "10 AWG")
        self.assertEqual(_awg(150), "8 AWG")
        self.assertEqual(_awg(199.99), "8 AWG")
        self.assertEqual(_awg(250), "6 AWG")

    def test_ceil_on_fractional_bursts(self) -> None:
        r = calc_esc(motor_a=32, motor_count=4, wire_len_mm=0, volts=16.8)
        # 32*4*0.3*1.2 = 46.08; + 32*1.3 = 41.6 → sum 87.68 → ceil 88
        self.assertEqual(r.esc_4in1_a, 88)
        # 32*1.3 = 41.6 → ceil 42
        self.assertEqual(r.esc_single_a, 42)


class EscValidationTests(unittest.TestCase):
    def test_negative_motor_a(self) -> None:
        with self.assertRaises(ValueError):
            calc_esc(motor_a=-1, motor_count=4, wire_len_mm=0, volts=14.8)

    def test_zero_motor_count(self) -> None:
        with self.assertRaises(ValueError):
            calc_esc(motor_a=30, motor_count=0, wire_len_mm=0, volts=14.8)

    def test_zero_volts(self) -> None:
        with self.assertRaises(ValueError):
            calc_esc(motor_a=30, motor_count=4, wire_len_mm=0, volts=0)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
