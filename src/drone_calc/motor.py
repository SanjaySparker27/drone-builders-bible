"""Motor helpers: Kv→RPM, RPM→fundamental frequency, suggested Kv ranges.

Suggested Kv ranges come from ``data/motors.json`` if the researcher agent has
provided it; a conservative hard-coded fallback keeps the library usable
out of the box.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from importlib import resources
from math import sqrt
from typing import Any


# Built-in fallback Kv tables. Keys are (cells, prop_in). Values are
# (kv_min, kv_max) — the window of motor Kv that typically makes sense at
# that pack voltage and prop size. Numbers are a condensed summary of
# common FPV / multirotor pairings and are overridden by motors.json if
# present.
_FALLBACK_KV: dict[tuple[int, float], tuple[int, int]] = {
    (2, 3):  (10000, 13000),
    (3, 3):  (8500, 11000),
    (4, 3):  (6500, 8500),
    (4, 5):  (2300, 2900),
    (6, 5):  (1700, 2100),
    (6, 6):  (1600, 1900),
    (6, 7):  (1500, 1800),
    (6, 8):  (1300, 1600),
    (6, 9):  (1100, 1400),
    (6, 10): (900, 1200),
    (6, 12): (700, 950),
    (6, 13): (600, 850),
    (6, 15): (500, 700),
    (12, 15): (250, 380),
    (12, 18): (200, 320),
}


@dataclass(frozen=True)
class KvMatch:
    """Suggested Kv range for a motor given pack voltage + prop size."""

    cells: int
    prop_in: float
    kv_min: int
    kv_max: int
    source: str  # "data/motors.json" or "fallback"

    def to_dict(self) -> dict[str, Any]:
        return {
            "cells": self.cells,
            "prop_in": self.prop_in,
            "kv_min": self.kv_min,
            "kv_max": self.kv_max,
            "source": self.source,
        }


def kv_to_rpm(kv: float, volts: float) -> float:
    """Unloaded motor RPM for a given Kv rating and pack voltage."""
    if kv <= 0:
        raise ValueError("kv must be > 0")
    if volts <= 0:
        raise ValueError("volts must be > 0")
    return kv * volts


def rpm_to_freq_hz(rpm: float) -> float:
    """Fundamental prop passing frequency in Hz — simply rpm / 60."""
    if rpm < 0:
        raise ValueError("rpm must be >= 0")
    return rpm / 60


def _load_motor_data() -> dict[str, Any] | None:
    """Try to load ``data/motors.json`` via importlib.resources.

    Returns ``None`` if the file is missing or malformed — callers fall back
    to the bundled table above.
    """
    try:
        anchor = resources.files("drone_calc").joinpath("data/motors.json")
        if not anchor.is_file():
            return None
        with anchor.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ModuleNotFoundError, json.JSONDecodeError, OSError):
        return None


def _hover_rpm_estimate(kv: float, volts: float, hover_pct: float = 0.25) -> float:
    """Estimate the rpm a motor holds at hover (25% throttle by default).

    Prop load is non-linear: rpm ≈ max_rpm × sqrt(throttle_pct) — same curve
    the gyro filter calc uses.
    """
    return kv_to_rpm(kv, volts) * sqrt(hover_pct)


def kv_match(*, cells: int, prop_in: float) -> KvMatch:
    """Suggest a sensible Kv range for a given battery and prop combination.

    Prefers ``data/motors.json`` when present; otherwise consults the
    compact built-in fallback table and snaps to the nearest entry.
    """
    if cells <= 0:
        raise ValueError("cells must be >= 1")
    if prop_in <= 0:
        raise ValueError("prop_in must be > 0")

    data = _load_motor_data()
    if isinstance(data, dict):
        entries = data.get("kv_ranges") or []
        best: dict[str, Any] | None = None
        best_dist = float("inf")
        for e in entries:
            try:
                e_cells = int(e["cells"])
                e_prop = float(e["prop_in"])
            except (KeyError, TypeError, ValueError):
                continue
            dist = abs(e_cells - cells) * 10 + abs(e_prop - prop_in)
            if dist < best_dist:
                best_dist = dist
                best = e
        if best is not None:
            try:
                return KvMatch(
                    cells=cells,
                    prop_in=prop_in,
                    kv_min=int(best["kv_min"]),
                    kv_max=int(best["kv_max"]),
                    source="data/motors.json",
                )
            except (KeyError, TypeError, ValueError):
                pass

    best_key: tuple[int, float] | None = None
    best_dist = float("inf")
    for key in _FALLBACK_KV:
        c, p = key
        dist = abs(c - cells) * 10 + abs(p - prop_in)
        if dist < best_dist:
            best_dist = dist
            best_key = key
    assert best_key is not None  # _FALLBACK_KV is non-empty
    kv_min, kv_max = _FALLBACK_KV[best_key]
    return KvMatch(
        cells=cells,
        prop_in=prop_in,
        kv_min=kv_min,
        kv_max=kv_max,
        source="fallback",
    )
