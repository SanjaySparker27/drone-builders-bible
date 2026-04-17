"""Battery / flight-time / pack capacity calculators.

Mirrors ``calcFlight()`` (~line 1982) and ``calcCell()`` (~line 2088) from
``index.html.original``.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Literal


Chemistry = Literal["lipo", "lihv", "liion"]


# Per-cell voltage limits, matching the JS ``limits`` object in calcCell().
# We also expose a nominal voltage (used for Wh + flight-time math).
_CELL_LIMITS: dict[str, dict[str, float]] = {
    "lipo":  {"nominal": 3.70, "min": 3.00, "low": 3.40, "max": 4.20, "crit": 3.30},
    "liion": {"nominal": 3.60, "min": 2.80, "low": 3.20, "max": 4.20, "crit": 2.80},
    "lihv":  {"nominal": 3.80, "min": 3.00, "low": 3.50, "max": 4.35, "crit": 3.30},
}


@dataclass(frozen=True)
class FlightResult:
    """Result of :func:`calc_flight`."""

    pack_voltage_nominal_v: float
    energy_wh: float
    usable_ah: float
    hover_min: float
    cruise_min: float
    cruise_current_a: float
    range_km: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CapacityResult:
    """Result of :func:`calc_capacity`."""

    chemistry: str
    cells_series: int
    cells_parallel: int
    cell_capacity_mah: int
    pack_capacity_mah: int
    voltage_nominal_v: float
    voltage_min_v: float
    voltage_low_v: float
    voltage_max_v: float
    voltage_crit_v: float
    energy_wh: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def calc_flight(
    *,
    cap_mah: float,
    cells: int,
    usable_pct: float,
    hover_a: float,
    speed_ms: float,
) -> FlightResult:
    """Estimate hover time, cruise time and straight-line range.

    Direct port of the JS ``calcFlight`` with the exact same cruise factor
    curve::

        cruise_factor = 1.0                                   # speed == 0
        cruise_factor = 0.55 + max(0, speed - 15) * 0.015     # otherwise
    """
    if cap_mah <= 0:
        raise ValueError("cap_mah must be > 0")
    if cells <= 0:
        raise ValueError("cells must be >= 1")
    if usable_pct <= 0 or usable_pct > 100:
        raise ValueError("usable_pct must be in (0, 100]")
    if hover_a <= 0:
        raise ValueError("hover_a must be > 0")
    if speed_ms < 0:
        raise ValueError("speed_ms must be >= 0")

    volt_nom = cells * 3.7
    wh = (cap_mah / 1000) * volt_nom
    usable_ah = (cap_mah / 1000) * (usable_pct / 100)
    hover_min = (usable_ah / hover_a) * 60

    if speed_ms > 0:
        cruise_factor = 0.55 + max(0.0, speed_ms - 15) * 0.015
        cruise_a = hover_a * cruise_factor
        cruise_min = (usable_ah / cruise_a) * 60
        range_km = (speed_ms * cruise_min * 60) / 1000
    else:
        cruise_factor = 1.0
        cruise_a = hover_a * cruise_factor
        cruise_min = hover_min
        range_km = 0.0

    return FlightResult(
        pack_voltage_nominal_v=volt_nom,
        energy_wh=wh,
        usable_ah=usable_ah,
        hover_min=hover_min,
        cruise_min=cruise_min,
        cruise_current_a=cruise_a,
        range_km=range_km,
    )


def calc_capacity(
    *,
    chem: Chemistry,
    cells: int,
    p_count: int,
    cell_cap_mah: int,
) -> CapacityResult:
    """Compute total pack capacity, nominal / min / max voltages and energy."""
    if cells <= 0:
        raise ValueError("cells must be >= 1")
    if p_count <= 0:
        raise ValueError("p_count must be >= 1")
    if cell_cap_mah <= 0:
        raise ValueError("cell_cap_mah must be > 0")
    key = chem.lower()
    if key not in _CELL_LIMITS:
        raise ValueError(
            f"unknown chemistry {chem!r}; expected one of "
            f"{sorted(_CELL_LIMITS)}"
        )
    limits = _CELL_LIMITS[key]

    pack_cap = cell_cap_mah * p_count
    v_nom = cells * limits["nominal"]
    wh = (pack_cap / 1000) * v_nom

    return CapacityResult(
        chemistry=key,
        cells_series=cells,
        cells_parallel=p_count,
        cell_capacity_mah=cell_cap_mah,
        pack_capacity_mah=pack_cap,
        voltage_nominal_v=v_nom,
        voltage_min_v=cells * limits["min"],
        voltage_low_v=cells * limits["low"],
        voltage_max_v=cells * limits["max"],
        voltage_crit_v=cells * limits["crit"],
        energy_wh=wh,
    )
