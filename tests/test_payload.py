"""Tests for drone_calc.payload."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

_SRC = Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from drone_calc import calc_payload  # noqa: E402


class PayloadGoldenTests(unittest.TestCase):
    def test_default_panel(self) -> None:
        # auw=1260, time=25, mtow=2000, pl=400
        r = calc_payload(auw_g=1260, flight_time_min=25, mtow_g=2000, payload_g=400)
        # total = 1660; margin = 340; mtow_pct = 83.0
        self.assertAlmostEqual(r.total_mass_g, 1660.0, places=3)
        self.assertAlmostEqual(r.mtow_margin_g, 340.0, places=3)
        self.assertAlmostEqual(r.mtow_pct, 83.0, places=3)
        # time_scaled = 25 * (1260/1660)**1.3
        expected = 25 * (1260 / 1660) ** 1.3
        self.assertAlmostEqual(r.time_scaled_min, expected, places=6)
        self.assertTrue(r.feasible)
        self.assertEqual(r.verdict, "acceptable")

    def test_exceeds_mtow_unsafe(self) -> None:
        r = calc_payload(auw_g=1500, flight_time_min=20, mtow_g=2000, payload_g=700)
        self.assertFalse(r.feasible)
        self.assertEqual(r.verdict, "EXCEEDS MTOW — unsafe")
        self.assertGreater(r.mtow_pct, 100)

    def test_comfortable_margin(self) -> None:
        r = calc_payload(auw_g=1000, flight_time_min=15, mtow_g=5000, payload_g=100)
        self.assertEqual(r.verdict, "comfortable margin")
        self.assertTrue(r.feasible)

    def test_at_limit_bucket(self) -> None:
        # total = 1950, mtow = 2000 → mtow_pct = 97.5 and margin = 50 ⇒
        # feasible because margin == 50 exactly.
        r = calc_payload(auw_g=1500, flight_time_min=20, mtow_g=2000, payload_g=450)
        self.assertEqual(r.verdict, "at limit — reduce TWR loss")
        self.assertTrue(r.feasible)

    def test_time_loss_pct(self) -> None:
        r = calc_payload(auw_g=1000, flight_time_min=20, mtow_g=3000, payload_g=500)
        # time_scaled = 20 * (1000/1500)**1.3
        expected_scaled = 20 * (1000 / 1500) ** 1.3
        expected_loss = ((20 - expected_scaled) / 20) * 100
        self.assertAlmostEqual(r.time_scaled_min, expected_scaled, places=6)
        self.assertAlmostEqual(r.time_loss_pct, expected_loss, places=6)


class PayloadValidationTests(unittest.TestCase):
    def test_negative_payload(self) -> None:
        with self.assertRaises(ValueError):
            calc_payload(auw_g=1000, flight_time_min=10, mtow_g=2000, payload_g=-1)

    def test_zero_auw(self) -> None:
        with self.assertRaises(ValueError):
            calc_payload(auw_g=0, flight_time_min=10, mtow_g=2000, payload_g=100)

    def test_zero_mtow(self) -> None:
        with self.assertRaises(ValueError):
            calc_payload(auw_g=1000, flight_time_min=10, mtow_g=0, payload_g=100)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
