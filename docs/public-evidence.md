# Public Evidence

This document summarizes why the project is ready to be evaluated as a public
learning and maintainer-quality repository.

## Repository Quality

- Public standalone repository with a focused project name.
- MIT license, contribution guide, security and safety policy, changelog, and
  publish checklist.
- Deterministic JSON fixtures for both single-frame and multi-frame runs.
- GitHub Actions workflow for tests and CLI smoke checks.
- README explains the safety boundary and avoids claims of Tesla affiliation or
  real vehicle readiness.

## Technical Innovation

The project goes beyond a one-frame occupancy-grid demo by adding temporal
occupancy memory:

- BEV cell association across timestamped frames.
- Observation count and stability indicators.
- Simple lateral and longitudinal velocity estimates.
- Short-horizon retention of recently hidden objects.
- Occlusion-aware risk scoring and JSON report output.

## Verification Evidence

Local verification on 2026-06-04:

- Python 3.12.10 syntax check with `compileall` passed.
- All 10 pytest-style test functions passed through a clean-exit manual runner.
- `vision-occupancy-lab examples/detections.json` passed.
- `vision-occupancy-lab --sequence examples/detection_sequence.json` passed.
- `vision-occupancy-lab --sequence --format json examples/detection_sequence.json` passed.

GitHub Actions is configured to run normal `pytest` plus CLI smoke checks on
push and pull request events.

## Remaining Growth Path

The next best improvements are tracked as GitHub issues:

- Scenario report output.
- Jitter and occlusion benchmark fixtures.
- Camera pitch and ground-plane projection.
