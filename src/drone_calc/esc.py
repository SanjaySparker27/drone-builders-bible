"""ESC sizing calculator.

Mirrors ``calcESC()`` in ``index.html.original`` (~line 2007).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from math import ceil
from typing import Any


@dataclass(frozen=True)
class EscResult:
    """Result of :func:`calc_esc`."""

    esc_4in1_a: int
    esc_single_a: int
    total_current_a: float
    power_w: float
    power_kw: float
    awg: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _pick_awg(total_a: float) -> str:
    """Pick wire gauge by total current — ported verbatim from the JS."""
    if total_a < 60:
        return "14 AWG"
    if total_a < 100:
        return "12 AWG"
    if total_a < 150:
        return "10 AWG"
    if total_a < 200:
        return "8 AWG"
    return "6 AWG"


def calc_esc(
    *,
    motor_a: float,
    motor_count: int,
    wire_len_mm: float,
    volts: float,
) -> EscResult:
    """Compute ESC amp rating + wire gauge recommendation.

    ``esc_4in1`` uses the factor 0.3 (a 4-in-1 rarely sees all four motors at
    peak simultaneously) plus a 20% safety margin, then adds one motor's draw
    with 30% headroom to cover burst behaviour. Formula is copied byte-for-byte
    from the JS implementation.
    """
    if motor_a <= 0:
        raise ValueError("motor_a must be > 0")
    if motor_count <= 0:
        raise ValueError("motor_count must be >= 1")
    if wire_len_mm < 0:
        raise ValueError("wire_len_mm must be >= 0")
    if volts <= 0:
        raise ValueError("volts must be > 0")

    esc_4in1 = ceil(motor_a * motor_count * 0.3 * 1.2 + motor_a * 1.3)
    esc_single = ceil(motor_a * 1.3)
    total_a = motor_a * motor_count
    power_w = total_a * volts
    awg = _pick_awg(total_a)

    return EscResult(
        esc_4in1_a=esc_4in1,
        esc_single_a=esc_single,
        total_current_a=total_a,
        power_w=power_w,
        power_kw=power_w / 1000,
        awg=awg,
    )
