# Security Policy

## Supported Versions

Only the latest `0.1.x` line of `drone-calc` receives security fixes while the
project is pre-1.0. Older pre-releases and development snapshots are not
supported.

| Version  | Supported          |
| -------- | ------------------ |
| 0.1.x    | :white_check_mark: |
| < 0.1    | :x:                |

## Reporting a Vulnerability

**Please do not open public GitHub issues for security problems.**

Report vulnerabilities privately through GitHub's built-in
[private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability)
feature:

1. Go to the repository's **Security** tab.
2. Click **Report a vulnerability**.
3. Fill in the advisory form with reproduction steps and impact.

You should get an initial acknowledgement within **5 business days**.

### Disclosure window

We aim to ship a fix and publish a coordinated advisory within **90 days** of
the initial report. If a fix is not yet available at the 90-day mark we will
work with the reporter on an extension or a coordinated public disclosure.

## Scope

In scope for this policy:

- Correctness and safety bugs in the `drone-calc` Python library that could
  cause silent data corruption, crashes exploitable by untrusted input, or
  information disclosure.
- Supply-chain issues in this repository's GitHub Actions workflows
  (e.g. unpinned third-party actions, leaked tokens, injection via workflow
  inputs).
- Issues in published PyPI artifacts (sdist / wheel) produced by the release
  workflow.

## Out of Scope

This project is a **reference and calculation aid, not flight-safety software.**
The following are explicitly out of scope for the security policy and should be
raised as regular issues or documentation PRs instead:

- Flight safety advice, airworthiness claims, battery chemistry handling, or
  regulatory guidance. Those concerns belong in the disclaimers under `docs/`.
- Numerical accuracy of engineering formulas that are documented as
  approximations.
- Third-party sites linked from the static documentation.
- Aesthetic or UX issues in `index.html` and `assets/`.

If you're unsure whether something is in scope, report it privately anyway and
we'll help triage.
