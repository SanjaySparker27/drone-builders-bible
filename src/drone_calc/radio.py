"""RF link budget / range calculator.

Mirrors ``calcRF()`` in ``index.html.original`` (~line 2108).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from math import log10, sqrt
from typing import Any


@dataclass(frozen=True)
class RangeResult:
    """Result of :func:`calc_range`."""

    tx_dbm: float
    link_budget_db: float
    max_range_km: float
    safe_range_km: float  # with 20 dB fade margin
    min_altitude_m: float  # 60% Fresnel zone clearance at midpoint
    verdict: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _range_verdict(max_range_km: float) -> str:
    if max_range_km < 1:
        return "short range (<1km)"
    if max_range_km < 5:
        return "medium (1–5km)"
    if max_range_km < 20:
        return "long (5–20km)"
    return "extended (>20km)"


def calc_range(
    *,
    tx_power_mw: float,
    rx_sens_dbm: float,
    freq_mhz: float,
    antenna_gain_dbi: float,
) -> RangeResult:
    """Free-space link-budget range estimator.

    Reproduces the JS ``calcRF`` function exactly:

        tx_dbm       = 10 × log10(tx_mw)
        link_budget  = tx_dbm − rx_sens + ant_gain
        FSPL(d, f)   = 20·log10(d_km) + 20·log10(f_MHz) + 32.45
        → d_km_max   = 10 ** ((link_budget − 32.45 − 20·log10(f)) / 20)
        safe_range   = d_km_max × 10 ** (−20/20)        # 20 dB fade margin

    ``rx_sens_dbm`` is taken as a raw dBm number (typically negative, e.g.
    −108 dBm). The returned verdict bucket matches the spec.
    """
    if tx_power_mw <= 0:
        raise ValueError("tx_power_mw must be > 0")
    if freq_mhz <= 0:
        raise ValueError("freq_mhz must be > 0")

    tx_dbm = 10 * log10(tx_power_mw)
    link_budget = tx_dbm - rx_sens_dbm + antenna_gain_dbi
    max_range_km = 10 ** ((link_budget - 32.45 - 20 * log10(freq_mhz)) / 20)
    safe_range_km = max_range_km * (10 ** (-20 / 20))

    freq_ghz = freq_mhz / 1000
    min_alt = 17.32 * sqrt(max_range_km / (4 * freq_ghz)) * 0.6

    return RangeResult(
        tx_dbm=tx_dbm,
        link_budget_db=link_budget,
        max_range_km=max_range_km,
        safe_range_km=safe_range_km,
        min_altitude_m=min_alt,
        verdict=_range_verdict(max_range_km),
    )
