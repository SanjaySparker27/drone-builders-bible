"""Tests for drone_calc.motor."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

_SRC = Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from drone_calc import kv_match, kv_to_rpm, rpm_to_freq_hz  # noqa: E402


class MotorHelperTests(unittest.TestCase):
    def test_kv_to_rpm(self) -> None:
        self.assertAlmostEqual(kv_to_rpm(1400, 23.4), 32760.0, places=3)

    def test_rpm_to_freq(self) -> None:
        self.assertAlmostEqual(rpm_to_freq_hz(16380), 273.0, places=3)

    def test_kv_to_rpm_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            kv_to_rpm(0, 10)
        with self.assertRaises(ValueError):
            kv_to_rpm(1000, -1)

    def test_rpm_to_freq_negative(self) -> None:
        with self.assertRaises(ValueError):
            rpm_to_freq_hz(-1)


class KvMatchTests(unittest.TestCase):
    def test_fallback_lookup_6s_7inch(self) -> None:
        m = kv_match(cells=6, prop_in=7)
        self.assertEqual(m.source, "fallback")
        self.assertLessEqual(m.kv_min, m.kv_max)
        self.assertEqual(m.cells, 6)
        self.assertEqual(m.prop_in, 7)

    def test_fallback_lookup_nearest_entry(self) -> None:
        # 6S, 11" isn't in the table — nearest should be (6, 10) or (6, 12).
        m = kv_match(cells=6, prop_in=11)
        self.assertEqual(m.source, "fallback")
        self.assertGreater(m.kv_max, m.kv_min)

    def test_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            kv_match(cells=0, prop_in=5)
        with self.assertRaises(ValueError):
            kv_match(cells=4, prop_in=-1)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
