# Benchmark Scenarios

These offline fixtures make camera-only occupancy failure modes repeatable.
Each JSON file contains timestamped detections plus expected blocker and
occlusion labels. Run one scenario with:

```bash
vision-occupancy-lab --benchmark examples/scenarios/short_occlusion.json
vision-occupancy-lab --benchmark --format json examples/scenarios/short_occlusion.json
```

## Scenario Index

- `detector_jitter.json`: a near vehicle jitters in image space but should stay
  associated as one straight-ahead blocker.
- `dropped_frames.json`: one empty frame should be handled as a retained
  occlusion instead of immediately forgetting the blocker.
- `adjacent_lane_false_positive.json`: a confident adjacent-lane vehicle should
  not become a straight-ahead blocker.
- `short_occlusion.json`: a visible vehicle becomes briefly hidden and should
  remain in the occlusion-aware risk explanation.

The benchmark metrics are intentionally small:

- `false_blocking`: labels reported as blockers but not expected.
- `missed_blocking`: expected blockers that were not reported.
- `occlusion_retention`: expected occluded labels retained in the final report.
- `nearest_obstacle_drift_m`: absolute drift from expected nearest obstacle
  distance when a nearest obstacle is expected.
