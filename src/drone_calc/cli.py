"""Command-line interface for drone_calc.

Run ``python -m drone_calc.cli <subcommand>`` or, once installed,
``drone-calc <subcommand>``. Every subcommand supports ``--json`` for
machine-readable output. Colour output respects ``NO_COLOR``.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import is_dataclass
from typing import Any, Callable

from . import (
    PRESETS,
    calc_build,
    calc_capacity,
    calc_esc,
    calc_flight,
    calc_gyro,
    calc_payload,
    calc_pid,
    calc_range,
)


# ---------------------------------------------------------------------------
# Colour helpers. NO_COLOR or non-TTY ⇒ plain text.
# ---------------------------------------------------------------------------

def _use_color(stream: Any) -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    try:
        return stream.isatty()
    except (AttributeError, ValueError):
        return False


_ANSI = {
    "reset": "\x1b[0m",
    "bold": "\x1b[1m",
    "dim": "\x1b[2m",
    "cyan": "\x1b[36m",
    "green": "\x1b[32m",
    "yellow": "\x1b[33m",
    "red": "\x1b[31m",
}


def _c(text: str, style: str, enabled: bool) -> str:
    if not enabled or style not in _ANSI:
        return text
    return f"{_ANSI[style]}{text}{_ANSI['reset']}"


# ---------------------------------------------------------------------------
# Output formatting
# ---------------------------------------------------------------------------

def _fmt_value(v: Any) -> str:
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        if abs(v) >= 100:
            return f"{v:.1f}"
        if abs(v) >= 1:
            return f"{v:.3f}"
        return f"{v:.4f}"
    return str(v)


def _print_table(title: str, result: Any, stream: Any | None = None) -> None:
    if stream is None:
        stream = sys.stdout
    color = _use_color(stream)
    data = result.to_dict() if hasattr(result, "to_dict") else dict(result)
    if not data:
        return
    key_width = max(len(k) for k in data)
    header = _c(f"── {title} ", "bold", color)
    stream.write(header + "\n")
    for k, v in data.items():
        key = _c(k.ljust(key_width), "dim", color)
        val = _fmt_value(v)
        style = "cyan"
        if k.endswith("_verdict") or k == "verdict":
            sv = str(v).lower()
            if "unsafe" in sv or "exceeds" in sv:
                style = "red"
            elif "limit" in sv or "marginal" in sv:
                style = "yellow"
            else:
                style = "green"
        stream.write(f"  {key}  {_c(val, style, color)}\n")


def _emit(title: str, result: Any, as_json: bool, stream: Any | None = None) -> None:
    if stream is None:
        stream = sys.stdout
    if as_json:
        if is_dataclass(result):
            payload = result.to_dict()
        else:
            payload = result
        json.dump(payload, stream, indent=2, default=str)
        stream.write("\n")
    else:
        _print_table(title, result, stream)


# ---------------------------------------------------------------------------
# Subcommand handlers
# ---------------------------------------------------------------------------

def cmd_build(args: argparse.Namespace) -> int:
    res = calc_build(
        frame_g=args.frame, motor_g=args.motor, motor_count=args.count,
        batt_g=args.batt, payload_g=args.payload,
        single_motor_thrust_g=args.thrust,
    )
    _emit("Build profiler", res, args.json)
    return 0


def cmd_flight(args: argparse.Namespace) -> int:
    res = calc_flight(
        cap_mah=args.cap, cells=args.cells, usable_pct=args.usable,
        hover_a=args.hover_a, speed_ms=args.speed,
    )
    _emit("Flight time", res, args.json)
    return 0


def cmd_esc(args: argparse.Namespace) -> int:
    res = calc_esc(
        motor_a=args.motor_a, motor_count=args.count,
        wire_len_mm=args.wire, volts=args.v,
    )
    _emit("ESC sizing", res, args.json)
    return 0


def cmd_gyro(args: argparse.Namespace) -> int:
    res = calc_gyro(
        prop_in=args.prop, kv=args.kv, volts=args.v,
        hover_throttle_pct=args.hover,
    )
    _emit("Gyro filter", res, args.json)
    return 0


def cmd_pid(args: argparse.Namespace) -> int:
    res = calc_pid(prop_in=args.prop, auw_g=args.auw)
    _emit("PID starter", res, args.json)
    return 0


def cmd_capacity(args: argparse.Namespace) -> int:
    res = calc_capacity(
        chem=args.chem, cells=args.cells, p_count=args.p, cell_cap_mah=args.cap,
    )
    _emit("Pack capacity", res, args.json)
    return 0


def cmd_range(args: argparse.Namespace) -> int:
    res = calc_range(
        tx_power_mw=args.tx, rx_sens_dbm=args.rx,
        freq_mhz=args.freq, antenna_gain_dbi=args.ant,
    )
    _emit("RF range", res, args.json)
    return 0


def cmd_payload(args: argparse.Namespace) -> int:
    res = calc_payload(
        auw_g=args.auw, flight_time_min=args.time,
        mtow_g=args.mtow, payload_g=args.pl,
    )
    _emit("Payload impact", res, args.json)
    return 0


def cmd_presets(args: argparse.Namespace) -> int:
    if args.json:
        json.dump(PRESETS, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        color = _use_color(sys.stdout)
        for name, preset in PRESETS.items():
            sys.stdout.write(_c(f"── preset: {name}", "bold", color) + "\n")
            key_width = max(len(k) for k in preset)
            for k, v in preset.items():
                key = _c(k.ljust(key_width), "dim", color)
                sys.stdout.write(f"  {key}  {_c(str(v), 'cyan', color)}\n")
    return 0


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="drone-calc",
        description="Drone builder calculators. Direct Python port of "
        "the Drone Builder's Bible JavaScript calculators.",
    )
    parser.add_argument("--json", action="store_true",
                        help="emit JSON instead of a formatted table")

    sub = parser.add_subparsers(dest="cmd", required=True)

    pb = sub.add_parser("build", help="Build profiler: AUW, TWR, hover pct")
    pb.add_argument("-f", "--frame", type=float, required=True, help="frame grams")
    pb.add_argument("-m", "--motor", type=float, required=True, help="motor grams (each)")
    pb.add_argument("-n", "--count", type=int, required=True, help="motor count")
    pb.add_argument("-b", "--batt", type=float, required=True, help="battery grams")
    pb.add_argument("-p", "--payload", type=float, default=0, help="payload grams")
    pb.add_argument("-t", "--thrust", type=float, required=True,
                    help="single-motor max thrust in grams")
    pb.set_defaults(func=cmd_build)

    pf = sub.add_parser("flight", help="Flight time + range estimator")
    pf.add_argument("--cap", type=float, required=True, help="battery capacity mAh")
    pf.add_argument("--cells", type=int, required=True, help="cells in series")
    pf.add_argument("--usable", type=float, default=80, help="usable capacity pct")
    pf.add_argument("--hover-a", type=float, required=True,
                    help="hover current (A, total pack)")
    pf.add_argument("--speed", type=float, default=0, help="cruise speed m/s (0=hover)")
    pf.set_defaults(func=cmd_flight)

    pe = sub.add_parser("esc", help="ESC amp rating + wire gauge")
    pe.add_argument("--motor-a", type=float, required=True,
                    help="per-motor peak current (A)")
    pe.add_argument("-n", "--count", type=int, required=True, help="motor count")
    pe.add_argument("--wire", type=float, default=0, help="wire length mm (informational)")
    pe.add_argument("--v", type=float, required=True, help="pack voltage")
    pe.set_defaults(func=cmd_esc)

    pg = sub.add_parser("gyro", help="Gyro LPF + dynamic notch")
    pg.add_argument("--prop", type=float, required=True, help="prop size (inches)")
    pg.add_argument("--kv", type=float, required=True, help="motor Kv")
    pg.add_argument("--v", type=float, required=True, help="pack voltage")
    pg.add_argument("--hover", type=float, required=True, help="hover throttle pct")
    pg.set_defaults(func=cmd_gyro)

    pp = sub.add_parser("pid", help="Rate / angle PID starters")
    pp.add_argument("--prop", type=float, required=True, help="prop size (inches)")
    pp.add_argument("--auw", type=float, required=True, help="all-up-weight grams")
    pp.set_defaults(func=cmd_pid)

    pc = sub.add_parser("capacity", help="Pack capacity + voltage thresholds")
    pc.add_argument("--chem", choices=["lipo", "lihv", "liion"], required=True)
    pc.add_argument("--cells", type=int, required=True, help="cells in series")
    pc.add_argument("-p", type=int, required=True, help="cells in parallel")
    pc.add_argument("--cap", type=int, required=True, help="per-cell capacity mAh")
    pc.set_defaults(func=cmd_capacity)

    pr = sub.add_parser("range", help="RF link-budget range")
    pr.add_argument("--tx", type=float, required=True, help="TX power mW")
    pr.add_argument("--rx", type=float, required=True, help="RX sensitivity dBm (negative)")
    pr.add_argument("--freq", type=float, required=True, help="frequency MHz")
    pr.add_argument("--ant", type=float, required=True, help="antenna gain dBi (per end)")
    pr.set_defaults(func=cmd_range)

    pl = sub.add_parser("payload", help="Payload → flight time / MTOW impact")
    pl.add_argument("--auw", type=float, required=True, help="clean AUW grams")
    pl.add_argument("--time", type=float, required=True, help="clean flight time minutes")
    pl.add_argument("--mtow", type=float, required=True, help="max takeoff weight grams")
    pl.add_argument("--pl", type=float, required=True, help="payload grams")
    pl.set_defaults(func=cmd_payload)

    ps = sub.add_parser("presets", help="Dump the built-in build presets")
    ps.set_defaults(func=cmd_presets)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    handler: Callable[[argparse.Namespace], int] = args.func
    try:
        return handler(args)
    except ValueError as exc:
        msg = f"error: {exc}"
        if _use_color(sys.stderr):
            msg = f"{_ANSI['red']}{msg}{_ANSI['reset']}"
        sys.stderr.write(msg + "\n")
        return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
