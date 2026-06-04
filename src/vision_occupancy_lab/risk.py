"""Simple lane-corridor risk scoring for occupancy cells."""

from __future__ import annotations

from dataclasses import dataclass

from .occupancy import OccupancyGrid


@dataclass(frozen=True)
class RiskAssessment:
    """Risk summary for a planned straight-ahead corridor."""

    score: float
    nearest_obstacle_m: float | None
    blocking_labels: tuple[str, ...]
    occluded_labels: tuple[str, ...] = ()

    @property
    def level(self) -> str:
        if self.score >= 0.75:
            return "high"
        if self.score >= 0.4:
            return "medium"
        return "low"


def assess_corridor_risk(
    grid: OccupancyGrid,
    *,
    lane_width_m: float = 3.6,
    lookahead_m: float = 40.0,
    occluded_labels: tuple[str, ...] = (),
) -> RiskAssessment:
    """Score occupied cells inside the ego lane corridor."""

    half_lane = lane_width_m / 2.0
    blockers = [
        cell
        for cell in grid.cells
        if abs(cell.x_m) <= half_lane and 0.0 <= cell.y_m <= lookahead_m
    ]
    normalized_occluded_labels = tuple(sorted(set(occluded_labels)))
    if not blockers:
        if normalized_occluded_labels:
            return RiskAssessment(
                score=0.4,
                nearest_obstacle_m=None,
                blocking_labels=(),
                occluded_labels=normalized_occluded_labels,
            )
        return RiskAssessment(
            score=0.0,
            nearest_obstacle_m=None,
            blocking_labels=(),
            occluded_labels=(),
        )

    nearest = min(cell.y_m for cell in blockers)
    labels = tuple(sorted({cell.label for cell in blockers}))
    proximity = max(0.0, 1.0 - nearest / lookahead_m)
    confidence = max(cell.probability for cell in blockers)
    occlusion_penalty = 0.12 if occluded_labels else 0.0
    score = round(min(1.0, 0.62 * proximity + 0.33 * confidence + occlusion_penalty), 3)
    return RiskAssessment(
        score=score,
        nearest_obstacle_m=nearest,
        blocking_labels=labels,
        occluded_labels=normalized_occluded_labels,
    )
