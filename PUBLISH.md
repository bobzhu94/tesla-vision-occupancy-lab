# Publish Checklist

Use this before pushing or tagging a public update.

## Required Checks

- README states this is educational and not Tesla official software.
- No code path controls vehicles or consumes live vehicle interfaces.
- Examples are deterministic JSON fixtures.
- Tests cover changed geometry, occupancy, temporal, risk, and CLI behavior.
- Changelog describes the user-visible change.

## Commands

```bash
python -m pytest -q
python -m vision_occupancy_lab.cli examples/detections.json
python -m vision_occupancy_lab.cli --sequence examples/detection_sequence.json
python -m vision_occupancy_lab.cli --sequence --format json examples/detection_sequence.json
python -m vision_occupancy_lab.cli --benchmark examples/scenarios/short_occlusion.json
python -m vision_occupancy_lab.cli --depth-mode hybrid --format json examples/detections.json
```

## Current Verification Note

On 2026-06-04, Python 3.12.10 was available at:

```text
C:\Users\Admin\AppData\Local\Programs\Python\Python312\python.exe
```

Verification completed:

- Manual execution of all 10 pytest-style test functions passed.
- `vision-occupancy-lab examples/detections.json` passed.
- `vision-occupancy-lab --sequence examples/detection_sequence.json` passed.
- `vision-occupancy-lab --sequence --format json examples/detection_sequence.json` passed.

Note: `python -m pytest -q` displayed `.......... [100%]` but did not exit
cleanly in this Windows shell session. The manual test-function runner was used
as a clean-exit fallback, and GitHub Actions should run the normal pytest path
on Ubuntu.
