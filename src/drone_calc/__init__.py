"""drone_calc — Python port of the Drone Builder's Bible calculators.

Stdlib-only Python 3.10+ library mirroring the JavaScript calculators shipped
in `index.html.original`. Every formula in this package is a direct translation
of the JS reference implementation; numeric outputs are expected to match.

Public API:
    from drone_calc import (
        calc_build, BuildResult,
        calc_flight, FlightResult,
        calc_capacity, CapacityResult,
        calc_esc, EscResult,
        calc_gyro, GyroResult,
        calc_pid, PidResult,
        calc_range, RangeResult,
        calc_payload, PayloadResult,
        kv_match, kv_to_rpm, rpm_to_freq_hz,
        PRESETS,
    )
"""

from .battery import CapacityResult, FlightResult, calc_capacity, calc_flight
from .esc import EscResult, calc_esc
from .motor import kv_match, kv_to_rpm, rpm_to_freq_hz
from .payload import PayloadResult, calc_payload
from .radio import RangeResult, calc_range
from .tuning import GyroResult, PidResult, calc_gyro, calc_pid
from .weight import PRESETS, BuildResult, calc_build

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "BuildResult",
    "CapacityResult",
    "EscResult",
    "FlightResult",
    "GyroResult",
    "PRESETS",
    "PayloadResult",
    "PidResult",
    "RangeResult",
    "calc_build",
    "calc_capacity",
    "calc_esc",
    "calc_flight",
    "calc_gyro",
    "calc_payload",
    "calc_pid",
    "calc_range",
    "kv_match",
    "kv_to_rpm",
    "rpm_to_freq_hz",
]
