"""Pure-vision occupancy-grid learning toolkit.

This package is an educational toy project. It does not use Tesla code,
vehicle interfaces, or safety-critical control logic.
"""

from .camera import CameraModel, estimate_depth_from_box, estimate_ground_plane_depth
from .benchmark import BenchmarkResult, evaluate_scenario_data, format_benchmark_result
from .occupancy import Detection, OccupancyCell, OccupancyGrid, build_occupancy_grid
from .report import build_report_payload
from .risk import RiskAssessment, assess_corridor_risk
from .temporal import DetectionFrame, TemporalOccupancyReport, TrackedCell, fuse_temporal_occupancy

__all__ = [
    "CameraModel",
    "BenchmarkResult",
    "Detection",
    "DetectionFrame",
    "OccupancyCell",
    "OccupancyGrid",
    "RiskAssessment",
    "TemporalOccupancyReport",
    "TrackedCell",
    "assess_corridor_risk",
    "build_occupancy_grid",
    "build_report_payload",
    "estimate_depth_from_box",
    "estimate_ground_plane_depth",
    "evaluate_scenario_data",
    "format_benchmark_result",
    "fuse_temporal_occupancy",
]
