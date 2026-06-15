# Changelog

## 0.2.0 - 2026-06-15

- Add temporal occupancy fusion for timestamped detection sequences.
- Add short-horizon occlusion memory for recently hidden objects.
- Add sequence CLI mode with temporal summaries and occlusion-aware risk output.
- Add JSON report payloads for machine-readable sequence evaluation.
- Add `--output` report artifacts and offline HTML scenario reports.
- Add benchmark scenarios for detector jitter, dropped frames, adjacent-lane false positives, and short occlusion.
- Add benchmark metrics for false blocking, missed blocking, occlusion retention, and nearest-obstacle drift.
- Add camera vertical FOV, pitch, mounting-height validation, and ground-plane projection depth mode.
- Add report depth comparisons for height-prior and ground-plane estimates.
- Add GitHub Actions workflow for tests and CLI smoke checks.
- Add sequence fixture and tests for tracking, occlusion, and risk explanation.
- Rewrite README in readable English with safety boundaries and roadmap.

## 0.1.0 - Initial

- Add monocular camera geometry helpers.
- Add sparse BEV occupancy-grid projection from 2D detections.
- Add lane-corridor risk scoring.
- Add CLI demo, sample detections, and initial tests.
