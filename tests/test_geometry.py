import pytest

from vision_occupancy_lab import (
    CameraModel,
    Detection,
    build_occupancy_grid,
    estimate_depth_from_box,
    estimate_ground_plane_depth,
)


def test_focal_length_for_90_degree_camera():
    camera = CameraModel(width_px=1280, horizontal_fov_deg=90)

    assert round(camera.focal_length_px, 3) == 640.0
    assert round(camera.focal_y_px, 3) == 831.384
    assert camera.center_y_px == 480.0


def test_depth_estimate_uses_object_height_prior():
    camera = CameraModel(width_px=1280, horizontal_fov_deg=90)

    depth = estimate_depth_from_box(box_height_px=128, real_height_m=1.6, camera=camera)

    assert round(depth, 2) == 8.0


def test_camera_model_rejects_invalid_calibration():
    with pytest.raises(ValueError, match="vertical_fov_deg"):
        CameraModel(vertical_fov_deg=0)
    with pytest.raises(ValueError, match="mounting_height_m"):
        CameraModel(mounting_height_m=0)
    with pytest.raises(ValueError, match="pitch_deg"):
        CameraModel(pitch_deg=80)


def test_ground_plane_depth_uses_ground_contact_point():
    camera = CameraModel(vertical_fov_deg=60, pitch_deg=4, mounting_height_m=1.35)

    depth = estimate_ground_plane_depth(ground_contact_y_px=625, camera=camera)

    assert round(depth, 2) == 5.46


def test_ground_plane_depth_rejects_non_downward_ray():
    camera = CameraModel(vertical_fov_deg=60, pitch_deg=0, mounting_height_m=1.35)

    with pytest.raises(ValueError, match="ground ray"):
        estimate_ground_plane_depth(ground_contact_y_px=300, camera=camera)


def test_occupancy_grid_can_use_ground_depth_mode():
    camera = CameraModel(vertical_fov_deg=60, pitch_deg=4, mounting_height_m=1.35)
    detection = Detection("car", 570, 500, 710, 625, 0.9)

    grid = build_occupancy_grid([detection], camera, depth_mode="ground")

    cell = grid.cells[0]
    assert cell.depth_source == "ground"
    assert cell.y_m == 5
    assert cell.height_prior_depth_m is not None
    assert cell.ground_plane_depth_m is not None


def test_hybrid_depth_falls_back_to_height_when_ground_ray_is_invalid():
    camera = CameraModel(vertical_fov_deg=60, pitch_deg=0, mounting_height_m=1.35)
    detection = Detection("car", 570, 120, 710, 300, 0.9)

    grid = build_occupancy_grid([detection], camera, depth_mode="hybrid")

    cell = grid.cells[0]
    assert cell.depth_source == "height"
    assert cell.ground_plane_depth_m is None


def test_ground_depth_mode_raises_for_invalid_ground_ray():
    camera = CameraModel(vertical_fov_deg=60, pitch_deg=0, mounting_height_m=1.35)
    detection = Detection("car", 570, 120, 710, 300, 0.9)

    with pytest.raises(ValueError, match="ground ray"):
        build_occupancy_grid([detection], camera, depth_mode="ground")
