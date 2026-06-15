"""Deterministic benchmark helpers for temporal occupancy scenarios."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Literal

from .camera import CameraModel
from .risk import assess_corridor_risk
from .temporal import DetectionFrame, fuse_temporal_occupancy


@dataclass(frozen=True)
class BenchmarkResult:
    """Compact scenario evaluation output."""

    scenario: str
    false_blocking: int
    missed_blocking: int
    occlusion_retention: float
    nearest_obstacle_drift_m: float | None
    observed_blocking_labels: tuple[str, ...]
    observed_occluded_labels: tuple[str, ...]
    risk_level: str

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-ready representation."""

        data = asdict(self)
        data["observed_blocking_labels"] = list(self.observed_blocking_labels)
        data["observed_occluded_labels"] = list(self.observed_occluded_labels)
        return data


def evaluate_scenario_data(
    data: dict[str, Any],
    camera: CameraModel | None = None,
    *,
    occlusion_horizon_s: float = 1.0,
    lookahead_m: float = 40.0,
    depth_mode: Literal["height", "ground", "hybrid"] = "height",
) -> BenchmarkResult:
    """Evaluate one benchmark scenario dictionary."""

    scenario = data.get("name")
    frames_data = data.get("frames")
    expected = data.get("expected", {})
    if not isinstance(scenario, str) or not scenario:
        raise ValueError("benchmark scenario must have a non-empty name")
    if not isinstance(frames_data, list):
        raise ValueError("benchmark scenario must contain frames")
    if not isinstance(expected, dict):
        raise ValueError("benchmark scenario expected field must be an object")

    frames = [DetectionFrame.from_dict(frame) for frame in frames_data]
    temporal = fuse_temporal_occupancy(
        frames,
        camera or CameraModel(),
        occlusion_horizon_s=occlusion_horizon_s,
        depth_mode=depth_mode,
    )
    risk = assess_corridor_risk(
        temporal.grid,
        lookahead_m=lookahead_m,
        occluded_labels=tuple(track.label for track in temporal.tracks if track.occluded),
    )

    expected_blocking = _string_set(expected.get("blocking_labels", []), "blocking_labels")
    expected_occluded = _string_set(expected.get("occluded_labels", []), "occluded_labels")
    observed_blocking = set(risk.blocking_labels)
    observed_occluded = set(risk.occluded_labels)

    false_blocking = len(observed_blocking - expected_blocking)
    missed_blocking = len(expected_blocking - observed_blocking)
    occlusion_retention = _retention_ratio(expected_occluded, observed_occluded)
    nearest_drift = _nearest_drift(
        expected.get("nearest_obstacle_m"),
        risk.nearest_obstacle_m,
    )

    return BenchmarkResult(
        scenario=scenario,
        false_blocking=false_blocking,
        missed_blocking=missed_blocking,
        occlusion_retention=occlusion_retention,
        nearest_obstacle_drift_m=nearest_drift,
        observed_blocking_labels=tuple(sorted(observed_blocking)),
        observed_occluded_labels=tuple(sorted(observed_occluded)),
        risk_level=risk.level,
    )


def format_benchmark_result(result: BenchmarkResult) -> str:
    """Return stable text output for CLI smoke checks."""

    return "\n".join(
        [
            f"scenario={result.scenario}",
            f"risk_level={result.risk_level}",
            f"false_blocking={result.false_blocking}",
            f"missed_blocking={result.missed_blocking}",
            f"occlusion_retention={result.occlusion_retention}",
            f"nearest_obstacle_drift_m={result.nearest_obstacle_drift_m}",
            f"observed_blocking_labels={','.join(result.observed_blocking_labels) or 'none'}",
            f"observed_occluded_labels={','.join(result.observed_occluded_labels) or 'none'}",
        ]
    )


def _string_set(value: object, field_name: str) -> set[str]:
    if not isinstance(value, list):
        raise ValueError(f"expected {field_name} must be a list")
    result: set[str] = set()
    for item in value:
        if not isinstance(item, str):
            raise ValueError(f"expected {field_name} entries must be strings")
        result.add(item)
    return result


def _retention_ratio(expected: set[str], observed: set[str]) -> float:
    if not expected:
        return 1.0
    return round(len(expected & observed) / len(expected), 3)


def _nearest_drift(expected: object, observed: float | None) -> float | None:
    if expected is None and observed is None:
        return 0.0
    if not isinstance(expected, int | float) or observed is None:
        return None
    return round(abs(float(expected) - observed), 3)
