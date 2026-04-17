# Contributing

Thanks for considering a contribution. This project is maintained solo, so issues and small, focused PRs are the easiest way to help. For anything larger than a typo fix, please open an issue first so we can align on scope before you spend time on a PR.

## Project layout

Drone Builder's Bible ships two things that live in one repo:

1. **Static site** — `index.html`, `assets/*`, and the mirror of truth in `index.html.original`. This is a zero-dependency dark-themed single page with interactive JavaScript calculators. Deployed to GitHub Pages.
2. **Python library + CLI** — `src/drone_calc/` (stdlib only) and the `drone-calc` entry point. Every formula in the library is a direct port of the JavaScript reference implementation in `index.html.original`, and numeric outputs are expected to match.

Per-section markdown documentation lives under `docs/`. The site and the docs should not drift; when you change a number or table in one place, change it in the other.

## Local setup

```bash
git clone https://github.com/SanjaySparker27/drone-builders-bible.git
cd drone-builders-bible
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Running tests

```bash
python -m unittest discover tests
```

Tests assert that the Python outputs match the JavaScript reference for the exact inputs shipped as calculator defaults. If you change a formula, update both implementations and the test fixtures.

## Lint and type checks

```bash
ruff check src tests
mypy src
```

`line-length` is 100. `target-version` is `py310`.

## Where new content goes

| I want to add... | Edit |
|------------------|------|
| A new frame size or prop row | `index.html` frame/prop tables, `src/drone_calc/data/*.json`, and the matching `docs/*.md` |
| A new ArduPilot parameter | `index.html` (§ 07 param cards), `docs/ardupilot-params.md`, and `src/drone_calc/data/ardupilot-params.json` if applicable |
| A new PX4 parameter | same as above in § 08 / `docs/px4-params.md` / `px4-params.json` |
| A new calculator | new module under `src/drone_calc/`, a CLI subcommand, a section in `index.html`, a row in `docs/calculators.md`, and tests against the JS output |
| A clarification / typo in docs | the corresponding `docs/*.md` file |
| A new Event ID or log message | `docs/troubleshooting.md` (keep the table aligned with ArduPilot source) |

Do not edit `docs/STUDY.md`; that file is owned by the research workflow.

## Data precedence

If a calculator and a documentation table disagree, **the JavaScript in `index.html.original` is the source of truth** for formulas, and the JSON under `src/drone_calc/data/` is the source of truth for tables. The markdown docs and the Python port are generated from / kept in sync with those two.

## Commit style

- Small, single-purpose commits.
- Present-tense imperative: `add 8" LR row to frame-size table`, not `added` or `adds`.
- Reference the issue number in the commit body when it exists.

## PR checklist

Before marking a PR ready for review:

- [ ] Tests pass locally (`python -m unittest discover tests`).
- [ ] `ruff check` and `mypy` are clean on the files you touched.
- [ ] If you changed a number, it matches in all of: `index.html`, `src/drone_calc/data/*.json`, `docs/*.md`.
- [ ] New CLI flags are documented in `docs/calculators.md` with an example invocation.
- [ ] New parameters are documented with purpose, typical range, and notes.
- [ ] No secrets, API keys, or personal data in diffs.
- [ ] No new runtime dependencies in `pyproject.toml` unless explicitly discussed in the linked issue (the library is stdlib-only on purpose).

## Reporting bugs

Open an issue with:

- What you ran (exact CLI or code snippet).
- What you expected.
- What actually happened, including any traceback.
- Your Python version (`python --version`) and OS.

## Security

Do not file security issues in the public tracker. See `SECURITY.md` for private reporting.

## License

By contributing, you agree your contributions are licensed under the project's MIT license.
