from vision_occupancy_lab import CameraModel, Detection, assess_corridor_risk, build_occupancy_grid


def test_grid_projects_confident_detection_into_lane():
    camera = CameraModel(width_px=1280, horizontal_fov_deg=90)
    detections = [Detection("car", 570, 500, 710, 610, 0.9)]

    grid = build_occupancy_grid(detections, camera)

    assert len(grid.cells) == 1
    cell = grid.cells[0]
    assert cell.label == "car"
    assert cell.x_m == 0
    assert cell.y_m == 9
    assert cell.probability > 0.8


def test_grid_filters_low_confidence_detection():
    detections = [Detection("pedestrian", 600, 500, 640, 620, 0.1)]

    grid = build_occupancy_grid(detections)

    assert grid.cells == ()


def test_corridor_risk_ignores_adjacent_lane_obstacle():
    camera = CameraModel(width_px=1280, horizontal_fov_deg=90)
    detections = [
        Detection("car", 570, 500, 710, 610, 0.9),
        Detection("pedestrian", 1050, 500, 1090, 650, 0.95),
    ]
    grid = build_occupancy_grid(detections, camera)

    risk = assess_corridor_risk(grid, lane_width_m=3.6, lookahead_m=40)

    assert risk.level == "high"
    assert risk.nearest_obstacle_m == 9
    assert risk.blocking_labels == ("car",)
    assert risk.occluded_labels == ()
