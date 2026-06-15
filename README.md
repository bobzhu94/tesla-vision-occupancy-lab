# Tesla Vision Occupancy Lab

Educational camera-only BEV occupancy-grid lab inspired by public Tesla Vision
concepts. The project does not use Tesla code, vehicle interfaces, or control
logic. It is a small, inspectable learning project for understanding how 2D
camera detections can become a bird's-eye-view occupancy representation and a
lane-corridor risk estimate.

## Why This Project Exists

Modern driver-assistance systems often discuss camera-first perception,
occupancy networks, BEV representations, and temporal reasoning. Those ideas
are hard to learn from production systems because the full stack is large,
closed, safety-critical, and deeply optimized.

This lab keeps the scope intentionally small:

1. Read 2D object detections from JSON.
2. Estimate monocular depth from object-height priors.
3. Project detections into a vehicle-centric BEV occupancy grid.
4. Score straight-ahead lane-corridor risk.
5. Fuse multiple frames into a temporal occupancy memory that can preserve
   briefly occluded objects.

The fifth item is the main innovation in this version. It turns a single-frame
toy demo into a more realistic research prototype: a camera-only system should
not immediately forget a near object just because it is temporarily hidden.

## Safety Boundary

This repository is for education and offline experimentation only.

- It is not a Tesla official project.
- It does not connect to a vehicle.
- It does not perform planning, actuation, braking, steering, or live road use.
- It should not be used for real driver-assistance or safety-critical decisions.

## Project Layout

```text
tesla_vision_occupancy_lab/
|-- examples/
|   |-- detections.json              # Single-frame detection sample
|   |-- detection_sequence.json      # Multi-frame occlusion sample
|   `-- scenarios/                   # Benchmark fixtures for failure modes
|-- src/vision_occupancy_lab/
|   |-- camera.py                    # Pinhole camera geometry
|   |-- occupancy.py                 # BEV occupancy grid projection
|   |-- risk.py                      # Lane-corridor risk scoring
|   |-- temporal.py                  # Temporal fusion and occlusion memory
|   `-- cli.py                       # Command-line demo
`-- tests/                           # Pytest coverage
```

## Quick Start

```bash
cd tesla_vision_occupancy_lab
python -m venv .venv
source .venv/bin/activate
pip install -e . pytest
pytest
vision-occupancy-lab examples/detections.json
vision-occupancy-lab --sequence examples/detection_sequence.json
vision-occupancy-lab --sequence --format json examples/detection_sequence.json
vision-occupancy-lab --sequence --output reports/scenario.json examples/detection_sequence.json
vision-occupancy-lab --sequence --output reports/scenario.html --report html examples/detection_sequence.json
vision-occupancy-lab --benchmark examples/scenarios/short_occlusion.json
vision-occupancy-lab --depth-mode hybrid --format json examples/detections.json
```

On Windows PowerShell:

```powershell
cd tesla_vision_occupancy_lab
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e . pytest
pytest
vision-occupancy-lab examples\detections.json
vision-occupancy-lab --sequence examples\detection_sequence.json
vision-occupancy-lab --sequence --format json examples\detection_sequence.json
vision-occupancy-lab --sequence --output reports\scenario.json examples\detection_sequence.json
vision-occupancy-lab --sequence --output reports\scenario.html --report html examples\detection_sequence.json
vision-occupancy-lab --benchmark examples\scenarios\short_occlusion.json
vision-occupancy-lab --depth-mode hybrid --format json examples\detections.json
```

If the package is not installed, run with `PYTHONPATH=src`:

```bash
PYTHONPATH=src python -m pytest
PYTHONPATH=src python -m vision_occupancy_lab.cli examples/detections.json
PYTHONPATH=src python -m vision_occupancy_lab.cli --sequence examples/detection_sequence.json
PYTHONPATH=src python -m vision_occupancy_lab.cli --sequence --format json examples/detection_sequence.json
PYTHONPATH=src python -m vision_occupancy_lab.cli --sequence --output reports/scenario.html --report html examples/detection_sequence.json
PYTHONPATH=src python -m vision_occupancy_lab.cli --benchmark examples/scenarios/short_occlusion.json
PYTHONPATH=src python -m vision_occupancy_lab.cli --depth-mode hybrid --format json examples/detections.json
```

## Example Output

The CLI prints a compact BEV map. `C` is a car, `P` is a pedestrian, `O` is a
cone, and `|` is the ego centerline.

```text
risk_level=high score=0.898 nearest_obstacle_m=8.0
blocking_labels=car
occluded_labels=car

temporal_summary:
  tracks=2 occluded=1
  car occluded x=0.0 y=7.0 p=0.59 obs=2 stability=0.50 vx=0.00 vy=-2.00
  pedestrian visible x=3.0 y=8.0 p=0.82 obs=1 stability=0.25 vx=0.00 vy=0.00
```

## Scenario Reports

Sequence runs can emit deterministic offline artifacts while keeping the normal
terminal output unchanged:

```bash
vision-occupancy-lab --sequence --output reports/scenario.json examples/detection_sequence.json
vision-occupancy-lab --sequence --output reports/scenario.html --report html examples/detection_sequence.json
```

The JSON artifact is suitable for automated checks. The HTML artifact shows the
BEV map, visible blockers, occluded labels, risk summary, occupied cells, and
temporal tracks in one file.

## Benchmark Scenarios

The `examples/scenarios/` fixtures make temporal occupancy failure modes
repeatable:

- `detector_jitter.json`: image-space box jitter around one near blocker.
- `dropped_frames.json`: one empty detector frame with retained occlusion.
- `adjacent_lane_false_positive.json`: confident adjacent-lane detection that
  should not block the ego lane.
- `short_occlusion.json`: a near blocker that disappears briefly and stays in
  the risk explanation.

Run a benchmark with:

```bash
vision-occupancy-lab --benchmark examples/scenarios/short_occlusion.json
vision-occupancy-lab --benchmark --format json examples/scenarios/short_occlusion.json
```

The output tracks `false_blocking`, `missed_blocking`,
`occlusion_retention`, and `nearest_obstacle_drift_m`.

## Core Ideas

### Monocular Scale Cue

For a detection box with pixel height `h_px`, class height prior `H_m`, and
camera focal length `f_px`:

```text
distance_m ~= f_px * H_m / h_px
```

This is intentionally simple. It makes failure modes visible: class priors,
truncated boxes, pitch changes, and detector jitter all affect distance.

### Ground-Plane Projection

The default `height` depth mode preserves the original object-height prior. For
calibrated offline experiments, `ground` and `hybrid` modes estimate depth from
the detection bottom center or an optional `ground_contact_y_px` field:

```bash
vision-occupancy-lab --depth-mode hybrid --format json examples/detections.json
vision-occupancy-lab --sequence --depth-mode ground --format json examples/detection_sequence.json
```

Relevant camera arguments are `--vertical-fov`, `--pitch`, and
`--mount-height`. JSON reports include `depth_comparison` entries so the selected
depth can be compared with the height-prior and ground-plane estimates.

### Image to BEV

Lateral offset is estimated from the detection center:

```text
x_m ~= (center_x_px - principal_x_px) * distance_m / f_px
```

The project then quantizes `(x_m, distance_m)` into sparse occupancy cells.

### Temporal Occupancy Memory

`fuse_temporal_occupancy()` associates BEV cells across timestamped frames. It
tracks observation count, stability, velocity, and short-horizon occlusion
predictions. The output is explainable by design:

- `observations`: how many frames supported the track.
- `stability`: a bounded confidence proxy from repeated observations.
- `velocity_x_mps` and `velocity_y_mps`: simple BEV motion estimate.
- `occluded`: whether the latest frame had no matching visible detection.
- `predicted_until_s`: timestamp for the retained occlusion estimate.

### Benchmark Metrics

Benchmark scenarios compare observed risk labels against small expected labels.
They intentionally focus on interpretable failure modes rather than aggregate
leaderboards:

- `false_blocking`: a reported ego-lane blocker that should not be blocking.
- `missed_blocking`: an expected ego-lane blocker that was not reported.
- `occlusion_retention`: expected hidden labels retained in the final report.
- `nearest_obstacle_drift_m`: absolute drift from expected nearest blocker
  distance.

### Lane-Corridor Risk

Risk is scored only inside the ego lane and lookahead distance. Nearer obstacles
and higher occupancy probability raise the score. Occluded labels add a small
penalty and are reported separately so a user can distinguish visible blockers
from memory-based risk.

## Relationship To Public Tesla Vision Concepts

| Topic | Public concept | This educational lab |
| --- | --- | --- |
| Input | Camera-based perception | JSON 2D detections |
| Spatial representation | Occupancy / BEV reasoning | Sparse 2D occupancy grid |
| Temporal behavior | Video perception and memory | Lightweight track-and-occlusion memory |
| Output | Perception input to larger driving stack | Offline lane-corridor risk summary |
| Safety level | Production system requiring rigorous validation | Offline educational prototype only |

## Roadmap

- Add scenario cards for cut-in, pedestrian occlusion, construction cones, and
  adjacent-lane false positives.
- Evaluate against small public datasets such as KITTI-style annotations in an
  offline-only workflow.

## Maintainer Quality Signals

- Deterministic fixtures in `examples/`.
- Unit tests for geometry, occupancy, temporal fusion, risk, and reports.
- GitHub Actions workflow for tests and CLI smoke checks.
- Changelog, contribution guide, publish checklist, and safety policy.
- Public evidence notes in `docs/public-evidence.md`.

## References

- Tesla Support: [Transitioning to Tesla Vision](https://www.tesla.com/support/transitioning-tesla-vision)
- Tesla Support: [Autopilot and Full Self-Driving Capability](https://www.tesla.com/support/autopilot)
- GitHub: [commaai/openpilot](https://github.com/commaai/openpilot), used only
  as ecosystem inspiration for open driver-assistance learning projects.
