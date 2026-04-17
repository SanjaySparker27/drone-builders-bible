"""Gyro filter + PID starter calculators.

Mirrors ``calcGyro()`` (~line 2033) and ``calcPID()`` (~line 2059) from
``index.html.original``.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from math import floor, sqrt
from typing import Any


def _js_round(x: float) -> int:
    """Match JavaScript's ``Math.round`` (half rounds toward +∞).

    Python's builtin ``round`` uses banker's rounding, which would give a
    different answer from the JS reference for inputs like 136.5.
    """
    return int(floor(x + 0.5))


@dataclass(frozen=True)
class GyroResult:
    """Result of :func:`calc_gyro`. All frequencies are Hz, RPM is integer."""

    hover_rpm: int
    fundamental_freq_hz: float
    gyro_filter_hz: int
    notch_bandwidth_hz: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class PidResult:
    """Result of :func:`calc_pid`."""

    rate_p: float
    rate_i: float
    rate_d: float
    angle_p: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def calc_gyro(
    *,
    prop_in: float,
    kv: float,
    volts: float,
    hover_throttle_pct: float,
) -> GyroResult:
    """Suggest gyro LPF + dynamic notch bandwidth based on hover RPM.

    The JS reference uses ``max_rpm = kv × volts`` then
    ``hover_rpm = max_rpm × sqrt(hover_pct)``. Filter frequency is
    ``round(clamp(fund × 1.8, 40, 120))`` then hard-capped per prop size.
    """
    if prop_in <= 0:
        raise ValueError("prop_in must be > 0")
    if kv <= 0:
        raise ValueError("kv must be > 0")
    if volts <= 0:
        raise ValueError("volts must be > 0")
    if hover_throttle_pct <= 0 or hover_throttle_pct > 100:
        raise ValueError("hover_throttle_pct must be in (0, 100]")

    hover_frac = hover_throttle_pct / 100
    max_rpm = kv * volts
    hover_rpm = max_rpm * sqrt(hover_frac)
    fund_freq = hover_rpm / 60
    gyro_filt = _js_round(_clamp(fund_freq * 1.8, 40, 120))

    if prop_in >= 13:
        gyro_filt = min(gyro_filt, 40)
    elif prop_in >= 10:
        gyro_filt = min(gyro_filt, 60)
    elif prop_in >= 7:
        gyro_filt = min(gyro_filt, 80)

    notch_bw = _js_round(fund_freq * 0.5)

    return GyroResult(
        hover_rpm=_js_round(hover_rpm),
        fundamental_freq_hz=fund_freq,
        gyro_filter_hz=int(gyro_filt),
        notch_bandwidth_hz=int(notch_bw),
    )


def _base_rate_p(prop_in: float) -> float:
    """Prop-size → base rate-P curve, ported from the JS ladder."""
    if prop_in <= 4:
        return 0.100
    if prop_in <= 5:
        return 0.135
    if prop_in <= 7:
        return 0.13
    if prop_in <= 10:
        return 0.11
    if prop_in <= 15:
        return 0.09
    return 0.07


def calc_pid(*, prop_in: float, auw_g: float) -> PidResult:
    """Starter Betaflight / ArduPilot PID rates.

    Per the JS: a base rate_P is chosen from a prop-size ladder, then scaled
    by ``(ref_mass / auw) ** 0.25`` where ``ref_mass = prop² × 20``. The JS
    displays rate_P for the "I" column as well — we surface that as ``rate_i``.
    """
    if prop_in <= 0:
        raise ValueError("prop_in must be > 0")
    if auw_g <= 0:
        raise ValueError("auw_g must be > 0")

    rate_p = _base_rate_p(prop_in)
    ref_mass = prop_in * prop_in * 20
    mass_adj = (ref_mass / auw_g) ** 0.25
    rate_p = rate_p * mass_adj
    rate_i = rate_p
    rate_d = rate_p * 0.035
    angle_p = 6.0 if prop_in >= 10 else 4.5

    return PidResult(
        rate_p=rate_p,
        rate_i=rate_i,
        rate_d=rate_d,
        angle_p=angle_p,
    )
