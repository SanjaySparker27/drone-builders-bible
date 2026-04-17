"""Payload impact calculator.

Mirrors ``calcPayload()`` in ``index.html.original`` (~line 2135). The JS uses
an exponent of 1.3 on the mass ratio — we expose that same default while
allowing callers to override it for the ``(auw / total) ** 1.2`` variant
mentioned in the spec.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class PayloadResult:
    """Result of :func:`calc_payload`."""

    total_mass_g: float
    mtow_margin_g: float
    mtow_pct: float
    time_scaled_min: float
    time_loss_pct: float
    feasible: bool
    verdict: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _payload_verdict(mtow_pct: float) -> str:
    if mtow_pct < 60:
        return "comfortable margin"
    if mtow_pct < 85:
        return "acceptable"
    if mtow_pct <= 100:
        return "at limit — reduce TWR loss"
    return "EXCEEDS MTOW — unsafe"


def calc_payload(
    *,
    auw_g: float,
    flight_time_min: float,
    mtow_g: float,
    payload_g: float,
    exponent: float = 1.3,
) -> PayloadResult:
    """Estimate flight-time loss and MTOW margin after adding payload.

    By default uses the JS exponent of 1.3 (hover power ~ mass^1.5, energy
    fixed ⇒ time ~ mass^-1.5, softened to 1.3 in practice for battery sag).
    """
    if auw_g <= 0:
        raise ValueError("auw_g must be > 0")
    if flight_time_min < 0:
        raise ValueError("flight_time_min must be >= 0")
    if mtow_g <= 0:
        raise ValueError("mtow_g must be > 0")
    if payload_g < 0:
        raise ValueError("payload_g must be >= 0")

    total = auw_g + payload_g
    mtow_margin = mtow_g - total
    mtow_pct = (total / mtow_g) * 100
    time_scaled = flight_time_min * ((auw_g / total) ** exponent)
    time_loss_pct = 0.0
    if flight_time_min > 0:
        time_loss_pct = ((flight_time_min - time_scaled) / flight_time_min) * 100
    feasible = (total <= mtow_g) and (mtow_margin >= 50)

    return PayloadResult(
        total_mass_g=total,
        mtow_margin_g=mtow_margin,
        mtow_pct=mtow_pct,
        time_scaled_min=time_scaled,
        time_loss_pct=time_loss_pct,
        feasible=feasible,
        verdict=_payload_verdict(mtow_pct),
    )
