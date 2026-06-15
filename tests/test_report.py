import json
from pathlib import Path

from vision_occupancy_lab import (
    CameraModel,
    Detection,
    build_occupancy_grid,
    build_report_payload,
    assess_corridor_risk,
)
from vision_occupancy_lab.cli import main


def test_report_payload_is_json_ready_for_single_frame_run():
    camera = CameraModel(width_px=1280, horizontal_fov_deg=90)
    grid = build_occupancy_grid(
        [Detection("car", 570, 500, 710, 610, 0.9)],
        camera,
    )
    risk = assess_corridor_risk(grid)

    payload = build_report_payload(grid, risk)

    assert payload["risk"]["level"] == "high"
    assert payload["grid"]["cells"][0]["label"] == "car"
    assert payload["depth_comparison"][0]["depth_source"] == "height"
    assert payload["depth_comparison"][0]["height_prior_depth_m"] is not None
    assert payload["risk"]["blocking_labels"] == ["car"]


def test_cli_writes_json_report_file(tmp_path):
    output = tmp_path / "scenario-report.json"

    exit_code = main(
        [
            "--sequence",
            "--format",
            "json",
            "--output",
            str(output),
            str(Path("examples") / "detection_sequence.json"),
        ]
    )

    payload = json.loads(output.read_text(encoding="utf-8"))
    assert exit_code == 0
    assert payload["risk"]["level"] == "high"
    assert payload["temporal"]["occlusion_count"] == 2
    assert payload["temporal"]["tracks"][0]["label"] == "car"


def test_cli_writes_html_report_file(tmp_path):
    output = tmp_path / "scenario-report.html"

    exit_code = main(
        [
            "--sequence",
            "--output",
            str(output),
            "--report",
            "html",
            str(Path("examples") / "detection_sequence.json"),
        ]
    )

    html = output.read_text(encoding="utf-8")
    assert exit_code == 0
    assert "BEV map" in html
    assert "Risk" in html
    assert "Temporal summary" in html
    assert "occluded labels" in html
    assert "car occluded" in html
