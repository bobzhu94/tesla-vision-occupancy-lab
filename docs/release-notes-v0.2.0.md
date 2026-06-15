# v0.2.0 Release Notes

`v0.2.0` turns Tesla Vision Occupancy Lab from a runnable demo into a deeper
offline learning lab with report artifacts, benchmark scenarios, and more
realistic camera geometry.

## Highlights

- Added deterministic JSON and offline HTML scenario reports for sequence runs.
- Added benchmark fixtures for detector jitter, dropped frames, adjacent-lane
  false positives, and short occlusion.
- Added benchmark metrics: false blocking, missed blocking, occlusion retention,
  and nearest-obstacle drift.
- Added camera vertical FOV, pitch, mounting-height validation, and
  `height|ground|hybrid` depth modes.
- Added report depth comparisons for height-prior and ground-plane estimates.
- Expanded tests to cover reports, benchmark scenarios, geometry edge cases,
  hybrid fallback, and temporal depth metadata.

## Public Maintenance Evidence

- PR #4: scenario report artifacts, closing issue #1.
- PR #5: jitter and occlusion benchmark fixtures, closing issue #2.
- PR #6: camera pitch and ground-plane projection, closing issue #3.

## Verification

- `py -m pytest`
- `py -m vision_occupancy_lab.cli examples\detections.json`
- `py -m vision_occupancy_lab.cli --sequence examples\detection_sequence.json`
- `py -m vision_occupancy_lab.cli --sequence --format json examples\detection_sequence.json`
- `py -m vision_occupancy_lab.cli --benchmark examples\scenarios\short_occlusion.json`
- `py -m vision_occupancy_lab.cli --depth-mode hybrid --format json examples\detections.json`

## Safety Boundary

This remains an educational offline perception project. It does not connect to
vehicles, consume live vehicle interfaces, or perform planning, braking,
steering, actuation, or safety-critical decisions.
