# Drone Builder's Bible

[![CI](https://github.com/SanjaySparker27/drone-builders-bible/actions/workflows/ci.yml/badge.svg)](https://github.com/SanjaySparker27/drone-builders-bible/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Docs](https://img.shields.io/badge/docs-GitHub%20Pages-0a0d10.svg)](https://sanjaysparker27.github.io/drone-builders-bible/)

A practical drone-builder reference with a companion Python calculator library. From 3-inch cinewhoops to 30-inch heavy-lift platforms, with ArduPilot and PX4 coverage.

![Drone Builder's Bible screenshot](docs/screenshot.png)

## What's inside

- **Static site** — dark-themed single-page reference with 10 sections and 8 interactive calculators (`index.html` + `assets/`).
- **Python library** — `drone_calc`, stdlib-only, mirrors every calculator from the site.
- **CLI** — `drone-calc`, a thin wrapper around the library for quick terminal use.

## Quick links

- Live site: https://sanjaysparker27.github.io/drone-builders-bible/
- [Frame sizes](docs/frame-sizes.md)
- [Propellers](docs/propellers.md)
- [Motors](docs/motors.md)
- [Battery](docs/battery.md)
- [ESC](docs/esc.md)
- [Calculators](docs/calculators.md)
- [ArduPilot parameters](docs/ardupilot-params.md)
- [PX4 parameters](docs/px4-params.md)
- [Tuning workflow](docs/tuning.md)
- [Troubleshooting](docs/troubleshooting.md)

## Install (Python lib)

Once published to PyPI:

```bash
pip install drone-calc
```

Until then, install from GitHub:

```bash
pip install git+https://github.com/SanjaySparker27/drone-builders-bible.git
```

## CLI quick start

```bash
# Build profiler — AUW, thrust-to-weight, hover throttle
drone-calc build -f 550 -m 55 -n 4 -b 710 -t 1500
# → AUW: 1480 g · TWR: 4.05:1 · Hover/motor: 370 g · MOT_THST_HOVER ~ 0.25

# Flight time & energy budget (hover + cruise + range)
drone-calc flight --cap 5000 --cells 6 --usable 80 --hover-a 15 --speed 15
# → Pack: 111.0 Wh · Hover: 16.0 min · Cruise: 29.1 min @ 15 m/s · Range: 26.2 km

# ESC sizing & main battery wire AWG
drone-calc esc --motor-a 50 -n 4 --wire 120 --v 22.2
# → 4in1 min: 137 A · Single ESC min: 65 A · Wire: 12 AWG · Peak: 4.4 kW

# Initial PID scaling from prop size + AUW
drone-calc pid --prop 7 --auw 1260
# → ATC_RAT_RLL_P: 0.127 · I: 0.127 · D: 0.0044 · ATC_ANG_RLL_P: 4.5
```

Output shape is a short, human-readable line per result. Pair with `--json` on any subcommand for machine-readable output.

## Library usage (Python)

```python
from drone_calc.weight import calc_build

r = calc_build(frame_g=550, motor_g=55, motor_count=4, batt_g=710, single_motor_thrust_g=1500)
print(r.auw_g, r.twr, r.twr_verdict)
```

Every calculator exposes a typed result dataclass; see [docs/calculators.md](docs/calculators.md) for the full list.

## Sections

| # | Topic | Doc |
|---|-------|-----|
| 01 | Frame sizes (3"–30") | [docs/frame-sizes.md](docs/frame-sizes.md) |
| 02 | Propellers | [docs/propellers.md](docs/propellers.md) |
| 03 | Motors & Kv | [docs/motors.md](docs/motors.md) |
| 04 | Battery chemistry & C-rating | [docs/battery.md](docs/battery.md) |
| 05 | ESC sizing & protocols | [docs/esc.md](docs/esc.md) |
| 06 | Calculators (CLI + lib reference) | [docs/calculators.md](docs/calculators.md) |
| 07 | ArduPilot parameter cheatsheet | [docs/ardupilot-params.md](docs/ardupilot-params.md) |
| 08 | PX4 parameter equivalents | [docs/px4-params.md](docs/px4-params.md) |
| 09 | Tuning workflow | [docs/tuning.md](docs/tuning.md) |
| 10 | Log analysis & troubleshooting | [docs/troubleshooting.md](docs/troubleshooting.md) |

## Development

```bash
git clone https://github.com/SanjaySparker27/drone-builders-bible.git
cd drone-builders-bible
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m unittest discover tests
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the two-layer layout (static site + Python lib), where new tables belong, and the PR checklist.

## License

MIT. See [LICENSE](LICENSE).

## Disclaimer

This is an educational reference. Every table, formula, and parameter is a starting point — not a guarantee. Real aircraft behavior depends on frame stiffness, mass distribution, prop quality, ESC firmware, and a dozen variables no spreadsheet can model. Flight safety is the operator's responsibility: remove props for bench tests, verify failsafes on the ground, know your local regulations, and log everything.
