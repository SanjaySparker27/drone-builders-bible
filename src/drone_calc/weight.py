"""Weight / thrust-to-weight calculator.

Mirrors ``calcBuild()`` in ``index.html.original`` (~line 1937).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


# Named build presets straight from the JS ``loadPreset()`` map.
PRESETS: dict[str, dict[str, int]] = {
    "cinewhoop": {
        "frame_g": 130, "motor_g": 8, "motor_count": 4,
        "batt_g": 90, "payload_g": 30, "single_motor_thrust_g": 180,
    },
    "5race": {
        "frame_g": 280, "motor_g": 30, "motor_count": 4,
        "batt_g": 220, "payload_g": 50, "single_motor_thrust_g": 1400,
    },
    "7lr": {
        "frame_g": 550, "motor_g": 55, "motor_count": 4,
        "batt_g": 710, "payload_g": 0, "single_motor_thrust_g": 1500,
    },
    "8heavy": {
        "frame_g": 700, "motor_g": 85, "motor_count": 4,
        "batt_g": 1100, "payload_g": 300, "single_motor_thrust_g": 2400,
    },
    "15cine": {
        "frame_g": 1500, "motor_g": 200, "motor_count": 6,
        "batt_g": 2500, "payload_g": 1500, "single_motor_thrust_g": 2800,
    },
}


@dataclass(frozen=True)
class BuildResult:
    """Result of :func:`calc_build`. All masses are grams."""

    auw_g: float
    total_thrust_g: float
    twr: float
    hover_per_motor_g: float
    hover_pct: float
    twr_verdict: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _twr_verdict(twr: float) -> str:
    """Return the same qualitative verdict the JS UI shows."""
    if twr < 1.8:
        return "UNSAFE — add thrust"
    if twr < 2.5:
        return "SAFE for cinema/cargo"
    if twr < 4:
        return "GOOD long-range"
    if twr < 6:
        return "GREAT freestyle"
    return "RACE-READY"


def calc_build(
    *,
    frame_g: float,
    motor_g: float,
    motor_count: int,
    batt_g: float,
    payload_g: float,
    single_motor_thrust_g: float,
) -> BuildResult:
    """Compute all-up-weight, thrust-to-weight ratio and hover statistics.

    Direct port of the JS ``calcBuild`` function: no tweaks, no rounding —
    results match the HTML panel to floating-point precision.
    """
    if motor_count <= 0:
        raise ValueError("motor_count must be >= 1")
    for name, value in (
        ("frame_g", frame_g),
        ("motor_g", motor_g),
        ("batt_g", batt_g),
        ("payload_g", payload_g),
        ("single_motor_thrust_g", single_motor_thrust_g),
    ):
        if value < 0:
            raise ValueError(f"{name} must be >= 0 (got {value!r})")
    if single_motor_thrust_g <= 0:
        raise ValueError("single_motor_thrust_g must be > 0")

    auw = frame_g + (motor_g * motor_count) + batt_g + payload_g
    if auw <= 0:
        raise ValueError("computed AUW is <= 0 — check inputs")

    total_thrust = single_motor_thrust_g * motor_count
    twr = total_thrust / auw
    hover_per_motor = auw / motor_count
    hover_pct = hover_per_motor / single_motor_thrust_g

    return BuildResult(
        auw_g=auw,
        total_thrust_g=total_thrust,
        twr=twr,
        hover_per_motor_g=hover_per_motor,
        hover_pct=hover_pct,
        twr_verdict=_twr_verdict(twr),
    )
