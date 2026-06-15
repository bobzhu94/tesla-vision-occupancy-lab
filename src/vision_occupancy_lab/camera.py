"""Camera geometry helpers for a single-frame, pure-vision prototype."""

from __future__ import annotations

from dataclasses import dataclass
from math import atan, radians, tan


@dataclass(frozen=True)
class CameraModel:
    """Simple pinhole camera model.

    Attributes:
        width_px: Image width in pixels.
        height_px: Image height in pixels.
        horizontal_fov_deg: Horizontal field of view in degrees.
        vertical_fov_deg: Vertical field of view in degrees.
        pitch_deg: Camera optical-axis pitch below the horizon in degrees.
        mounting_height_m: Camera mounting height above the road plane.
    """

    width_px: int = 1280
    height_px: int = 960
    horizontal_fov_deg: float = 90.0
    vertical_fov_deg: float = 60.0
    pitch_deg: float = 4.0
    mounting_height_m: float = 1.35

    def __post_init__(self) -> None:
        if self.width_px <= 0 or self.height_px <= 0:
            raise ValueError("camera dimensions must be positive")
        _validate_fov(self.horizontal_fov_deg, "horizontal_fov_deg")
        _validate_fov(self.vertical_fov_deg, "vertical_fov_deg")
        if not -45.0 < self.pitch_deg < 60.0:
            raise ValueError("pitch_deg must be between -45 and 60 degrees")
        if self.mounting_height_m <= 0:
            raise ValueError("mounting_height_m must be positive")

    @property
    def focal_length_px(self) -> float:
        """Return focal length in pixels inferred from horizontal FOV."""

        return (self.width_px / 2.0) / tan(radians(self.horizontal_fov_deg) / 2.0)

    @property
    def focal_y_px(self) -> float:
        """Return vertical focal length in pixels inferred from vertical FOV."""

        return (self.height_px / 2.0) / tan(radians(self.vertical_fov_deg) / 2.0)

    @property
    def center_x_px(self) -> float:
        """Return the principal point x-coordinate in pixels."""

        return self.width_px / 2.0

    @property
    def center_y_px(self) -> float:
        """Return the principal point y-coordinate in pixels."""

        return self.height_px / 2.0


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


def estimate_ground_plane_depth(ground_contact_y_px: float, camera: CameraModel) -> float:
    """Estimate forward ground-plane distance from an image ground contact point."""

    ray_angle_deg = _degrees(atan((ground_contact_y_px - camera.center_y_px) / camera.focal_y_px))
    downward_angle_deg = camera.pitch_deg + ray_angle_deg
    if downward_angle_deg <= 0:
        raise ValueError("ground ray must point downward to intersect the road plane")
    return camera.mounting_height_m / tan(radians(downward_angle_deg))


def _validate_fov(value: float, field_name: str) -> None:
    if not 0.0 < value < 180.0:
        raise ValueError(f"{field_name} must be between 0 and 180 degrees")


def _degrees(radians_value: float) -> float:
    return radians_value * 180.0 / 3.141592653589793
