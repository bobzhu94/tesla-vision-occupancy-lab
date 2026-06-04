"""Camera geometry helpers for a single-frame, pure-vision prototype."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CameraModel:
    """Simple pinhole camera model.

    Attributes:
        width_px: Image width in pixels.
        height_px: Image height in pixels.
        horizontal_fov_deg: Horizontal field of view in degrees.
        mounting_height_m: Camera mounting height above the road plane.
    """

    width_px: int = 1280
    height_px: int = 960
    horizontal_fov_deg: float = 90.0
    mounting_height_m: float = 1.35

    @property
    def focal_length_px(self) -> float:
        """Return focal length in pixels inferred from horizontal FOV."""

        from math import radians, tan

        return (self.width_px / 2.0) / tan(radians(self.horizontal_fov_deg) / 2.0)

    @property
    def center_x_px(self) -> float:
        """Return the principal point x-coordinate in pixels."""

        return self.width_px / 2.0


def estimate_depth_from_box(box_height_px: float, real_height_m: float, camera: CameraModel) -> float:
    """Estimate distance from a detected object's pixel height.

    This is the classic monocular scale cue: distance ~= focal_length * real_height / image_height.
    It is intentionally simple so learners can inspect the failure modes.
    """

    if box_height_px <= 0:
        raise ValueError("box_height_px must be positive")
    if real_height_m <= 0:
        raise ValueError("real_height_m must be positive")
    return camera.focal_length_px * real_height_m / box_height_px


def estimate_lateral_offset(center_x_px: float, depth_m: float, camera: CameraModel) -> float:
    """Estimate lateral offset in meters from image center and depth."""

    return (center_x_px - camera.center_x_px) * depth_m / camera.focal_length_px
