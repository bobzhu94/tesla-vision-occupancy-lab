"""Machine-readable reports for occupancy runs."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from .occupancy import OccupancyGrid
from .risk import RiskAssessment
from .temporal import TemporalOccupancyReport


def build_report_payload(
    grid: OccupancyGrid,
    risk: RiskAssessment,
    temporal: TemporalOccupancyReport | None = None,
) -> dict[str, Any]:
    """Return a deterministic JSON-serializable report payload."""

    payload: dict[str, Any] = {
        "grid": {
            "cell_size_m": grid.cell_size_m,
            "max_distance_m": grid.max_distance_m,
            "cells": [asdict(cell) for cell in grid.cells],
        },
        "risk": {
            "score": risk.score,
            "level": risk.level,
            "nearest_obstacle_m": risk.nearest_obstacle_m,
            "blocking_labels": list(risk.blocking_labels),
            "occluded_labels": list(risk.occluded_labels),
        },
    }
    if temporal is not None:
        payload["temporal"] = {
            "track_count": len(temporal.tracks),
            "occlusion_count": temporal.occlusion_count,
            "tracks": [asdict(track) for track in temporal.tracks],
            "summary": list(temporal.summary_lines()),
        }
    return payload
