"""Tests for the drone_calc command-line entry-point.

The CLI is exercised in two ways:

1. In-process — by calling ``cli.main`` with a captured stdout. This keeps the
   suite fast and portable.
2. Out-of-process — by spawning ``python -m drone_calc.cli`` with ``PYTHONPATH``
   pointing at ``src/`` so we verify the same surface the packaged entry point
   will use.
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from drone_calc import cli  # noqa: E402


def _run_cli(argv: list[str]) -> tuple[int, str, str]:
    """Run the CLI in-process and capture stdout/stderr."""
    old_out, old_err = sys.stdout, sys.stderr
    out, err = io.StringIO(), io.StringIO()
    sys.stdout, sys.stderr = out, err
    try:
        # Force color off for deterministic assertions.
        prev_no_color = os.environ.get("NO_COLOR")
        os.environ["NO_COLOR"] = "1"
        try:
            code = cli.main(argv)
        finally:
            if prev_no_color is None:
                os.environ.pop("NO_COLOR", None)
            else:
                os.environ["NO_COLOR"] = prev_no_color
    finally:
        sys.stdout, sys.stderr = old_out, old_err
    return code, out.getvalue(), err.getvalue()


class CliInProcessTests(unittest.TestCase):
    def test_build_table_contains_expected_tokens(self) -> None:
        code, out, _ = _run_cli([
            "build", "-f", "550", "-m", "55", "-n", "4",
            "-b", "710", "-p", "0", "-t", "1500",
        ])
        self.assertEqual(code, 0)
        self.assertIn("auw_g", out)
        self.assertIn("1480", out)
        self.assertIn("twr_verdict", out)

    def test_build_json(self) -> None:
        code, out, _ = _run_cli([
            "--json", "build", "-f", "550", "-m", "55", "-n", "4",
            "-b", "710", "-p", "0", "-t", "1500",
        ])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["auw_g"], 1480)
        self.assertAlmostEqual(data["twr"], 6000 / 1480, places=6)

    def test_flight_json(self) -> None:
        code, out, _ = _run_cli([
            "--json", "flight", "--cap", "5000", "--cells", "6",
            "--usable", "80", "--hover-a", "15", "--speed", "15",
        ])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertAlmostEqual(data["energy_wh"], 111.0, places=3)

    def test_esc_default(self) -> None:
        code, out, _ = _run_cli([
            "esc", "--motor-a", "50", "-n", "4", "--wire", "120", "--v", "22.2",
        ])
        self.assertEqual(code, 0)
        self.assertIn("137", out)       # esc_4in1_a
        self.assertIn("6 AWG", out)

    def test_gyro_default(self) -> None:
        code, out, _ = _run_cli([
            "gyro", "--prop", "7", "--kv", "1400", "--v", "23.4", "--hover", "25",
        ])
        self.assertEqual(code, 0)
        self.assertIn("273", out)
        self.assertIn("80", out)  # gyro_filter_hz capped at 80 by prop size

    def test_pid_default(self) -> None:
        code, out, _ = _run_cli(["pid", "--prop", "7", "--auw", "1260"])
        self.assertEqual(code, 0)
        self.assertIn("rate_p", out)
        self.assertIn("angle_p", out)

    def test_capacity_default(self) -> None:
        code, out, _ = _run_cli([
            "capacity", "--chem", "lipo", "--cells", "6", "-p", "1", "--cap", "5000",
        ])
        self.assertEqual(code, 0)
        self.assertIn("5000", out)
        self.assertIn("22.2", out)

    def test_range_default(self) -> None:
        code, out, _ = _run_cli([
            "range", "--tx", "1000", "--rx", "-108", "--freq", "2400", "--ant", "4",
        ])
        self.assertEqual(code, 0)
        self.assertIn("link_budget_db", out)
        self.assertIn("142", out)

    def test_payload_default(self) -> None:
        code, out, _ = _run_cli([
            "payload", "--auw", "1260", "--time", "25", "--mtow", "2000", "--pl", "400",
        ])
        self.assertEqual(code, 0)
        self.assertIn("1660", out)

    def test_presets_lists_all(self) -> None:
        code, out, _ = _run_cli(["presets"])
        self.assertEqual(code, 0)
        for name in ("cinewhoop", "5race", "7lr", "8heavy", "15cine"):
            self.assertIn(name, out)

    def test_bad_input_exit_code(self) -> None:
        code, _, err = _run_cli([
            "build", "-f", "-1", "-m", "55", "-n", "4",
            "-b", "710", "-p", "0", "-t", "1500",
        ])
        self.assertEqual(code, 2)
        self.assertIn("error", err.lower())


class CliSubprocessTests(unittest.TestCase):
    """End-to-end invocation through ``python -m drone_calc.cli``."""

    def _run(self, args: list[str]) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(SRC_DIR) + os.pathsep + env.get("PYTHONPATH", "")
        env["NO_COLOR"] = "1"
        return subprocess.run(
            [sys.executable, "-m", "drone_calc.cli", *args],
            env=env,
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT),
            timeout=30,
        )

    def test_build_default_stdout(self) -> None:
        proc = self._run([
            "build", "-f", "550", "-m", "55", "-n", "4",
            "-b", "710", "-p", "0", "-t", "1500",
        ])
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertIn("auw_g", proc.stdout)
        self.assertIn("1480", proc.stdout)

    def test_build_json_subprocess(self) -> None:
        proc = self._run([
            "--json", "build", "-f", "550", "-m", "55", "-n", "4",
            "-b", "710", "-p", "0", "-t", "1500",
        ])
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["auw_g"], 1480)

    def test_help_exits_zero(self) -> None:
        proc = self._run(["--help"])
        self.assertEqual(proc.returncode, 0)
        self.assertIn("Drone builder calculators", proc.stdout)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
