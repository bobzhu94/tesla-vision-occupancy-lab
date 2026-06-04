from vision_occupancy_lab import CameraModel, estimate_depth_from_box


def test_focal_length_for_90_degree_camera():
    camera = CameraModel(width_px=1280, horizontal_fov_deg=90)

    assert round(camera.focal_length_px, 3) == 640.0


def test_depth_estimate_uses_object_height_prior():
    camera = CameraModel(width_px=1280, horizontal_fov_deg=90)

    depth = estimate_depth_from_box(box_height_px=128, real_height_m=1.6, camera=camera)

    assert round(depth, 2) == 8.0
