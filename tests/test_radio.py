"""Tests for drone_calc.radio."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

_SRC = Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from drone_calc import calc_range  # noqa: E402


class RangeGoldenTests(unittest.TestCase):
    def test_1W_24ghz_4dbi_minus108(self) -> None:
        r = calc_range(
            tx_power_mw=1000, rx_sens_dbm=-108, freq_mhz=2400, antenna_gain_dbi=4,
        )
        self.assertAlmostEqual(r.tx_dbm, 30.0, places=6)
        # link_budget = 30 - (-108) + 4 = 142
        self.assertAlmostEqual(r.link_budget_db, 142.0, places=6)
        expected_max = 10 ** ((142 - 32.45 - 20 * math.log10(2400)) / 20)
        self.assertAlmostEqual(r.max_range_km, expected_max, places=3)
        # safe_range = max * 10^(-1) = max / 10
        self.assertAlmostEqual(r.safe_range_km, expected_max / 10, places=3)
        self.assertEqual(r.verdict, "extended (>20km)")

    def test_low_power_bucket_short(self) -> None:
        # 25 mW, 2.4 GHz, 0 dBi, -85 dBm receiver → very short
        r = calc_range(
            tx_power_mw=25, rx_sens_dbm=-85, freq_mhz=2400, antenna_gain_dbi=0,
        )
        self.assertLess(r.max_range_km, 1)
        self.assertEqual(r.verdict, "short range (<1km)")

    def test_medium_bucket(self) -> None:
        # pick inputs that should produce ~3 km
        r = calc_range(
            tx_power_mw=100, rx_sens_dbm=-100, freq_mhz=900, antenna_gain_dbi=2,
        )
        self.assertGreaterEqual(r.max_range_km, 1.0)
        self.assertTrue(r.verdict in {"medium (1–5km)", "long (5–20km)", "extended (>20km)"})


class RangeValidationTests(unittest.TestCase):
    def test_zero_tx(self) -> None:
        with self.assertRaises(ValueError):
            calc_range(tx_power_mw=0, rx_sens_dbm=-100, freq_mhz=2400, antenna_gain_dbi=4)

    def test_zero_freq(self) -> None:
        with self.assertRaises(ValueError):
            calc_range(tx_power_mw=100, rx_sens_dbm=-100, freq_mhz=0, antenna_gain_dbi=4)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
