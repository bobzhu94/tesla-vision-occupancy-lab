# Contributing

This project is an educational autonomous-driving perception lab. Keep changes
small, inspectable, and safe.

## Rules

- Do not add vehicle-control, actuation, road-test, or live driving code.
- Do not use Tesla proprietary code, reverse-engineered interfaces, or private
  vehicle data.
- Prefer deterministic fixtures over large datasets.
- Add tests for geometry, temporal fusion, risk scoring, and CLI behavior when
  changing those areas.
- Keep examples explainable for learners.

## Useful Checks

```bash
python -m pytest -q
python -m vision_occupancy_lab.cli examples/detections.json
python -m vision_occupancy_lab.cli --sequence examples/detection_sequence.json
```
