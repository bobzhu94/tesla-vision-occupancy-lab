# Public Evidence

This document summarizes why the project is ready to be evaluated as a public
learning and maintainer-quality repository.

## Repository Quality

- Public standalone repository with a focused project name.
- MIT license, contribution guide, security and safety policy, changelog, and
  publish checklist.
- Deterministic JSON fixtures for single-frame, multi-frame, and benchmark
  scenario runs.
- GitHub Actions workflow for tests, CLI smoke checks, benchmark smoke checks,
  and hybrid depth-mode smoke checks.
- README explains the safety boundary and avoids claims of Tesla affiliation or
  real vehicle readiness.

## Technical Innovation

The project goes beyond a one-frame occupancy-grid demo by adding temporal
occupancy memory:

- BEV cell association across timestamped frames.
- Observation count and stability indicators.
- Simple lateral and longitudinal velocity estimates.
- Short-horizon retention of recently hidden objects.
- Occlusion-aware risk scoring and JSON/HTML report output.
- Benchmark metrics for false blocking, missed blocking, occlusion retention,
  and nearest-obstacle drift.
- Optional ground-plane depth projection with height-prior versus ground-plane
  depth comparison in reports.

## Verification Evidence

Public maintenance on 2026-06-15:

- PR #4 merged scenario report artifacts and closed issue #1:
  https://github.com/bobzhu94/tesla-vision-occupancy-lab/pull/4
- PR #5 merged jitter and occlusion benchmark fixtures and closed issue #2:
  https://github.com/bobzhu94/tesla-vision-occupancy-lab/pull/5
- PR #6 merged camera pitch and ground-plane projection and closed issue #3:
  https://github.com/bobzhu94/tesla-vision-occupancy-lab/pull/6
- Version `v0.2.0` release:
  https://github.com/bobzhu94/tesla-vision-occupancy-lab/releases/tag/v0.2.0

Local verification on 2026-06-15:

- `py -m pytest` passed with 24 tests.
- `py -m vision_occupancy_lab.cli examples\detections.json` passed.
- `py -m vision_occupancy_lab.cli --sequence examples\detection_sequence.json`
  passed.
- `py -m vision_occupancy_lab.cli --sequence --format json examples\detection_sequence.json` passed.
- `py -m vision_occupancy_lab.cli --benchmark examples\scenarios\short_occlusion.json` passed.
- `py -m vision_occupancy_lab.cli --depth-mode hybrid --format json examples\detections.json` passed.

Local verification on 2026-06-04:

- Python 3.12.10 syntax check with `compileall` passed.
- All 10 pytest-style test functions passed through a clean-exit manual runner.
- `vision-occupancy-lab examples/detections.json` passed.
- `vision-occupancy-lab --sequence examples/detection_sequence.json` passed.
- `vision-occupancy-lab --sequence --format json examples/detection_sequence.json` passed.

GitHub Actions is configured to run normal `pytest` plus CLI smoke checks on
push and pull request events.

## Remaining Growth Path

The next best improvements are:

- Add scenario cards for cut-in, pedestrian occlusion, construction cones, and
  adjacent-lane false positives.
- Add converters for small KITTI-style annotation snippets in an offline-only
  workflow.
