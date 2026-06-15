import json
from pathlib import Path

import pytest

from vision_occupancy_lab import evaluate_scenario_data, format_benchmark_result


SCENARIO_DIR = Path("examples") / "scenarios"


@pytest.mark.parametrize(
    ("scenario_file", "expected_risk", "expected_occluded"),
    [
        ("detector_jitter.json", "high", ()),
        ("dropped_frames.json", "high", ("car",)),
        ("adjacent_lane_false_positive.json", "low", ()),
        ("short_occlusion.json", "high", ("car",)),
    ],
)
def test_benchmark_scenarios_have_stable_metrics(scenario_file, expected_risk, expected_occluded):
    scenario = json.loads((SCENARIO_DIR / scenario_file).read_text(encoding="utf-8"))

    result = evaluate_scenario_data(scenario)

    assert result.false_blocking == 0
    assert result.missed_blocking == 0
    assert result.occlusion_retention == 1.0
    assert result.nearest_obstacle_drift_m == 0.0
    assert result.risk_level == expected_risk
    assert result.observed_occluded_labels == expected_occluded


def test_benchmark_text_output_names_all_metrics():
    scenario = json.loads((SCENARIO_DIR / "short_occlusion.json").read_text(encoding="utf-8"))
    result = evaluate_scenario_data(scenario)

    text = format_benchmark_result(result)

    assert "false_blocking=0" in text
    assert "missed_blocking=0" in text
    assert "occlusion_retention=1.0" in text
    assert "nearest_obstacle_drift_m=0.0" in text
