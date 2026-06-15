"""Temporal occupancy memory for camera-only BEV detections.

The module keeps the project educational while adding a realistic research
question: what should a vision-only stack do when an object is briefly hidden?
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Literal

from .camera import CameraModel
from .occupancy import Detection, OccupancyCell, OccupancyGrid, build_occupancy_grid


@dataclass(frozen=True)
class DetectionFrame:
    """A timestamped set of 2D detections from one camera frame."""

    timestamp_s: float
    detections: tuple[Detection, ...]

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "DetectionFrame":
        """Build a frame from JSON-like data."""

        timestamp = data.get("timestamp_s")
        detections = data.get("detections")
        if not isinstance(timestamp, int | float):
            raise ValueError("frame timestamp_s must be a number")
        if not isinstance(detections, list):
            raise ValueError("frame detections must be a list")
        parsed_detections = []
        for item in detections:
            if not isinstance(item, dict):
                raise ValueError("each frame detection must be an object")
            parsed_detections.append(Detection(**item))
        return cls(timestamp_s=float(timestamp), detections=tuple(parsed_detections))


@dataclass(frozen=True)
class TrackedCell:
    """A BEV occupancy estimate accumulated across frames."""

    x_m: float
    y_m: float
    probability: float
    label: str
    first_seen_s: float
    last_seen_s: float
    observations: int
    velocity_x_mps: float = 0.0
    velocity_y_mps: float = 0.0
    occluded: bool = False
    predicted_until_s: float | None = None
    depth_source: str = "height"
    height_prior_depth_m: float | None = None
    ground_plane_depth_m: float | None = None

    @property
    def age_s(self) -> float:
        return round(self.last_seen_s - self.first_seen_s, 3)

    @property
    def stability(self) -> float:
        return round(min(1.0, self.observations / 4.0), 3)

    def to_cell(self) -> OccupancyCell:
        """Convert this tracked estimate back to a plain occupancy cell."""

        return OccupancyCell(
            self.x_m,
            self.y_m,
            self.probability,
            self.label,
            depth_source=self.depth_source,
            height_prior_depth_m=self.height_prior_depth_m,
            ground_plane_depth_m=self.ground_plane_depth_m,
        )


@dataclass(frozen=True)
class TemporalOccupancyReport:
    """Explainable output from temporal occupancy fusion."""

    tracks: tuple[TrackedCell, ...]
    grid: OccupancyGrid
    occlusion_count: int

    def summary_lines(self) -> tuple[str, ...]:
        """Return stable text lines for CLI and tests."""

        lines = [
            f"tracks={len(self.tracks)} occluded={self.occlusion_count}",
        ]
        for track in self.tracks:
            marker = "occluded" if track.occluded else "visible"
            velocity = f"vx={track.velocity_x_mps:.2f} vy={track.velocity_y_mps:.2f}"
            lines.append(
                f"{track.label} {marker} x={track.x_m:.1f} y={track.y_m:.1f} "
                f"p={track.probability:.2f} obs={track.observations} "
                f"stability={track.stability:.2f} {velocity}"
            )
        return tuple(lines)


def fuse_temporal_occupancy(
    frames: Iterable[DetectionFrame],
    camera: CameraModel | None = None,
    *,
    cell_size_m: float = 1.0,
    max_distance_m: float = 80.0,
    min_confidence: float = 0.35,
    association_radius_m: float = 3.0,
    occlusion_horizon_s: float = 1.0,
    depth_mode: Literal["height", "ground", "hybrid"] = "height",
) -> TemporalOccupancyReport:
    """Fuse a sequence of detection frames into tracked occupancy cells.

    This is not a production tracker. It deliberately uses nearest-neighbor BEV
    association so learners can inspect how temporal memory changes risk scoring.
    """

    camera = camera or CameraModel()
    ordered_frames = sorted(frames, key=lambda frame: frame.timestamp_s)
    tracks: list[TrackedCell] = []
    last_grid: OccupancyGrid | None = None

    for frame in ordered_frames:
        grid = build_occupancy_grid(
            frame.detections,
            camera,
            cell_size_m=cell_size_m,
            max_distance_m=max_distance_m,
            min_confidence=min_confidence,
            depth_mode=depth_mode,
        )
        last_grid = grid
        updated_indices: set[int] = set()
        next_tracks = list(tracks)

        for cell in grid.cells:
            match_index = _nearest_track_index(
                cell,
                next_tracks,
                updated_indices,
                association_radius_m,
            )
            if match_index is None:
                next_tracks.append(
                    TrackedCell(
                        x_m=cell.x_m,
                        y_m=cell.y_m,
                        probability=cell.probability,
                        label=cell.label,
                        first_seen_s=frame.timestamp_s,
                        last_seen_s=frame.timestamp_s,
                        observations=1,
                        depth_source=cell.depth_source,
                        height_prior_depth_m=cell.height_prior_depth_m,
                        ground_plane_depth_m=cell.ground_plane_depth_m,
                    )
                )
                updated_indices.add(len(next_tracks) - 1)
                continue

            previous = next_tracks[match_index]
            dt = max(1e-6, frame.timestamp_s - previous.last_seen_s)
            probability = min(
                0.99,
                0.65 * previous.probability + 0.35 * cell.probability + 0.05,
            )
            next_tracks[match_index] = TrackedCell(
                x_m=cell.x_m,
                y_m=cell.y_m,
                probability=round(probability, 3),
                label=cell.label,
                first_seen_s=previous.first_seen_s,
                last_seen_s=frame.timestamp_s,
                observations=previous.observations + 1,
                velocity_x_mps=round((cell.x_m - previous.x_m) / dt, 3),
                velocity_y_mps=round((cell.y_m - previous.y_m) / dt, 3),
                depth_source=cell.depth_source,
                height_prior_depth_m=cell.height_prior_depth_m,
                ground_plane_depth_m=cell.ground_plane_depth_m,
            )
            updated_indices.add(match_index)

        tracks = _predict_temporarily_occluded(next_tracks, updated_indices, frame.timestamp_s, occlusion_horizon_s)

    if last_grid is None:
        empty_grid = OccupancyGrid((), cell_size_m=cell_size_m, max_distance_m=max_distance_m)
        return TemporalOccupancyReport(tracks=(), grid=empty_grid, occlusion_count=0)

    report_grid = OccupancyGrid(
        tuple(track.to_cell() for track in tracks),
        cell_size_m,
        max_distance_m,
    )
    occluded = sum(1 for track in tracks if track.occluded)
    return TemporalOccupancyReport(tuple(tracks), report_grid, occluded)


def _nearest_track_index(
    cell: OccupancyCell,
    tracks: list[TrackedCell],
    used_indices: set[int],
    association_radius_m: float,
) -> int | None:
    best_index: int | None = None
    best_distance = association_radius_m
    for index, track in enumerate(tracks):
        if index in used_indices or track.label != cell.label:
            continue
        distance = ((cell.x_m - track.x_m) ** 2 + (cell.y_m - track.y_m) ** 2) ** 0.5
        if distance <= best_distance:
            best_index = index
            best_distance = distance
    return best_index


def _predict_temporarily_occluded(
    tracks: list[TrackedCell],
    updated_indices: set[int],
    timestamp_s: float,
    occlusion_horizon_s: float,
) -> list[TrackedCell]:
    predicted: list[TrackedCell] = []
    for index, track in enumerate(tracks):
        if index in updated_indices:
            predicted.append(track)
            continue

        hidden_for_s = timestamp_s - track.last_seen_s
        if hidden_for_s < 0 or hidden_for_s > occlusion_horizon_s:
            continue

        decay = max(0.0, 1.0 - hidden_for_s / max(occlusion_horizon_s, 1e-6))
        probability = round(track.probability * (0.45 + 0.55 * decay), 3)
        predicted.append(
            TrackedCell(
                x_m=round(track.x_m + track.velocity_x_mps * hidden_for_s, 3),
                y_m=round(track.y_m + track.velocity_y_mps * hidden_for_s, 3),
                probability=probability,
                label=track.label,
                first_seen_s=track.first_seen_s,
                last_seen_s=track.last_seen_s,
                observations=track.observations,
                velocity_x_mps=track.velocity_x_mps,
                velocity_y_mps=track.velocity_y_mps,
                occluded=True,
                predicted_until_s=round(timestamp_s, 3),
                depth_source=track.depth_source,
                height_prior_depth_m=track.height_prior_depth_m,
                ground_plane_depth_m=track.ground_plane_depth_m,
            )
        )
    return predicted
