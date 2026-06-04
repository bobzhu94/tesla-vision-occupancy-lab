# Innovation Roadmap

This project should grow as a learning-quality perception prototype, not as a
vehicle-control stack.

## Current Innovation

The current differentiator is a lightweight temporal occupancy memory:

- It converts single-frame detections into BEV cells.
- It associates cells across timestamped frames.
- It estimates simple BEV velocity.
- It retains recently hidden objects as occluded tracks.
- It passes occluded labels into risk scoring as explainable uncertainty.

This creates a clear educational bridge from single-frame perception to the
temporal reasoning expected in camera-first driving stacks.

## Next High-Value Improvements

1. Scenario reports
   - Generate JSON and HTML reports for sequence runs.
   - Include visible blockers, occluded blockers, risk score, and BEV map.

2. Jitter and occlusion benchmarks
   - Add fixtures for detector jitter, dropped frames, and adjacent-lane objects.
   - Track false blocking, missed blocking, and occlusion retention behavior.

3. Camera model realism
   - Add optional pitch and ground-plane projection.
   - Compare height-prior depth with ground-contact depth.

4. Dataset bridge
   - Add converters for small KITTI-style annotation snippets.
   - Keep the workflow offline and educational.

5. Maintainer evidence
   - Close issues in small, test-backed commits.
   - Keep changelog and roadmap aligned with implemented behavior.
