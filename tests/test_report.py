from vision_occupancy_lab import (
    CameraModel,
    Detection,
    build_occupancy_grid,
    build_report_payload,
    assess_corridor_risk,
)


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
    assert payload["risk"]["blocking_labels"] == ["car"]
