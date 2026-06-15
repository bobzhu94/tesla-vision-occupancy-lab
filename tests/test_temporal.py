from vision_occupancy_lab import (
    CameraModel,
    Detection,
    DetectionFrame,
    OccupancyGrid,
    assess_corridor_risk,
    fuse_temporal_occupancy,
)


def test_temporal_fusion_tracks_visible_object_velocity():
    camera = CameraModel(width_px=1280, horizontal_fov_deg=90)
    frames = [
        DetectionFrame(0.0, (Detection("car", 570, 500, 710, 610, 0.9),)),
        DetectionFrame(0.5, (Detection("car", 568, 510, 712, 650, 0.95),)),
    ]

    report = fuse_temporal_occupancy(frames, camera)

    assert len(report.tracks) == 1
    track = report.tracks[0]
    assert track.label == "car"
    assert track.observations == 2
    assert track.stability == 0.5
    assert track.velocity_y_mps < 0
    assert not track.occluded


def test_temporal_fusion_keeps_recently_occluded_object():
    camera = CameraModel(width_px=1280, horizontal_fov_deg=90)
    frames = [
        DetectionFrame(0.0, (Detection("car", 570, 500, 710, 610, 0.9),)),
        DetectionFrame(0.5, (Detection("car", 568, 510, 712, 625, 0.95),)),
        DetectionFrame(1.0, (Detection("pedestrian", 820, 510, 860, 650, 0.82),)),
    ]

    report = fuse_temporal_occupancy(frames, camera, occlusion_horizon_s=1.0)
    occluded = [track for track in report.tracks if track.occluded]

    assert report.occlusion_count == 1
    assert len(occluded) == 1
    assert occluded[0].label == "car"
    assert occluded[0].predicted_until_s == 1.0


def test_occluded_track_can_raise_corridor_risk_explanation():
    camera = CameraModel(width_px=1280, horizontal_fov_deg=90)
    frames = [
        DetectionFrame(0.0, (Detection("car", 570, 500, 710, 610, 0.9),)),
        DetectionFrame(0.5, (Detection("car", 568, 510, 712, 625, 0.95),)),
        DetectionFrame(1.0, ()),
    ]
    report = fuse_temporal_occupancy(frames, camera, occlusion_horizon_s=1.0)

    risk = assess_corridor_risk(
        report.grid,
        lookahead_m=40,
        occluded_labels=tuple(track.label for track in report.tracks if track.occluded),
    )

    assert risk.level == "high"
    assert risk.occluded_labels == ("car",)


def test_risk_reports_occlusion_only_uncertainty():
    risk = assess_corridor_risk(
        OccupancyGrid(()),
        occluded_labels=("car",),
    )

    assert risk.level == "medium"
    assert risk.nearest_obstacle_m is None
    assert risk.occluded_labels == ("car",)


def test_temporal_fusion_preserves_depth_metadata():
    camera = CameraModel(width_px=1280, horizontal_fov_deg=90, vertical_fov_deg=60, pitch_deg=4)
    frames = [
        DetectionFrame(0.0, (Detection("car", 570, 500, 710, 625, 0.9),)),
        DetectionFrame(0.5, (Detection("car", 568, 510, 712, 640, 0.92),)),
    ]

    report = fuse_temporal_occupancy(frames, camera, depth_mode="ground")

    track = report.tracks[0]
    cell = report.grid.cells[0]
    assert track.depth_source == "ground"
    assert track.ground_plane_depth_m is not None
    assert cell.depth_source == "ground"
    assert cell.ground_plane_depth_m == track.ground_plane_depth_m
