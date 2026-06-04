"""Bird's-eye occupancy-grid builder from camera detections."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .camera import CameraModel, estimate_depth_from_box, estimate_lateral_offset

_CLASS_HEIGHT_M = {
    "car": 1.55,
    "truck": 3.2,
    "bus": 3.1,
    "pedestrian": 1.70,
    "cyclist": 1.65,
    "cone": 0.75,
}


@dataclass(frozen=True)
class Detection:
    """A 2D object detection from a camera frame."""

    label: str
    x_min: float
    y_min: float
    x_max: float
    y_max: float
    confidence: float

    @property
    def width_px(self) -> float:
        return self.x_max - self.x_min

    @property
    def height_px(self) -> float:
        return self.y_max - self.y_min

    @property
    def center_x_px(self) -> float:
        return (self.x_min + self.x_max) / 2.0

    def validate(self) -> None:
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1")
        if self.width_px <= 0 or self.height_px <= 0:
            raise ValueError("detection box must have positive width and height")
        if self.label not in _CLASS_HEIGHT_M:
            supported = ", ".join(sorted(_CLASS_HEIGHT_M))
            raise ValueError(f"unsupported label {self.label!r}; supported labels: {supported}")


@dataclass(frozen=True)
class OccupancyCell:
    """A cell in vehicle-centric bird's-eye-view coordinates."""

    x_m: float
    y_m: float
    probability: float
    label: str


@dataclass(frozen=True)
class OccupancyGrid:
    """Sparse occupancy grid with vehicle-centric coordinates.

    x_m is lateral offset from the ego vehicle centerline; y_m is forward distance.
    """

    cells: tuple[OccupancyCell, ...]
    cell_size_m: float = 1.0
    max_distance_m: float = 80.0

    def to_ascii(self, width_m: int = 16, depth_m: int = 32) -> str:
        """Render a compact BEV map for CLI demos."""

        half_width = width_m / 2.0
        rows: list[str] = []
        glyphs = {"car": "C", "truck": "T", "bus": "B", "pedestrian": "P", "cyclist": "Y", "cone": "O"}
        occupied = {
            (round(cell.x_m), round(cell.y_m / 2.0) * 2): cell
            for cell in self.cells
        }
        for y in range(depth_m, -1, -2):
            row = []
            for x in range(int(-half_width), int(half_width) + 1):
                cell = occupied.get((x, y))
                if cell is None:
                    row.append("|") if x == 0 else row.append(".")
                else:
                    row.append(glyphs.get(cell.label, "?"))
            rows.append(f"{y:02d}m " + "".join(row))
        return "\n".join(rows)


def build_occupancy_grid(
    detections: Iterable[Detection],
    camera: CameraModel | None = None,
    *,
    cell_size_m: float = 1.0,
    max_distance_m: float = 80.0,
    min_confidence: float = 0.35,
) -> OccupancyGrid:
    """Project 2D detections into a sparse BEV occupancy grid.

    The grid uses monocular size priors rather than radar/lidar. This mirrors the
    learning objective of a camera-only stack while keeping the implementation inspectable.
    """

    camera = camera or CameraModel()
    cells: list[OccupancyCell] = []
    for detection in detections:
        detection.validate()
        if detection.confidence < min_confidence:
            continue
        real_height_m = _CLASS_HEIGHT_M[detection.label]
        depth_m = estimate_depth_from_box(detection.height_px, real_height_m, camera)
        if depth_m > max_distance_m:
            continue
        x_m = estimate_lateral_offset(detection.center_x_px, depth_m, camera)
        quantized_x = round(x_m / cell_size_m) * cell_size_m
        quantized_y = round(depth_m / cell_size_m) * cell_size_m
        probability = min(0.99, 0.20 + 0.75 * detection.confidence)
        cells.append(OccupancyCell(quantized_x, quantized_y, probability, detection.label))
    return OccupancyGrid(tuple(cells), cell_size_m=cell_size_m, max_distance_m=max_distance_m)
