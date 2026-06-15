"""Command-line demo for the vision occupancy lab."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .benchmark import evaluate_scenario_data, format_benchmark_result
from .camera import CameraModel
from .occupancy import Detection, build_occupancy_grid
from .report import build_report_payload, render_html_report
from .risk import assess_corridor_risk
from .temporal import DetectionFrame, fuse_temporal_occupancy


def _load_json(path: Path) -> object:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data


def _load_detections(data: object) -> list[Detection]:
    if not isinstance(data, list):
        raise ValueError("detection file must contain a JSON list")
    return [Detection(**item) for item in data]


def _load_frames(data: object) -> list[DetectionFrame]:
    if not isinstance(data, list):
        raise ValueError("sequence file must contain a JSON list of frames")
    return [DetectionFrame.from_dict(item) for item in data]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build a toy pure-vision BEV occupancy grid.")
    parser.add_argument(
        "input",
        type=Path,
        help="JSON list of detections or timestamped detection frames",
    )
    parser.add_argument(
        "--sequence",
        action="store_true",
        help="Read input as timestamped frames with temporal fusion",
    )
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Read input as a benchmark scenario with expected labels",
    )
    parser.add_argument("--fov", type=float, default=90.0, help="Camera horizontal field of view")
    parser.add_argument("--vertical-fov", type=float, default=60.0, help="Camera vertical field of view")
    parser.add_argument("--pitch", type=float, default=4.0, help="Camera pitch below horizon in degrees")
    parser.add_argument("--mount-height", type=float, default=1.35, help="Camera mounting height in meters")
    parser.add_argument("--width", type=int, default=1280, help="Image width in pixels")
    parser.add_argument("--height", type=int, default=960, help="Image height in pixels")
    parser.add_argument("--lookahead", type=float, default=40.0, help="Risk lookahead distance in meters")
    parser.add_argument("--occlusion-horizon", type=float, default=1.0, help="Seconds to retain hidden tracks")
    parser.add_argument(
        "--depth-mode",
        choices=("height", "ground", "hybrid"),
        default="height",
        help="Depth estimate source for occupancy projection",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional path for a deterministic report artifact",
    )
    parser.add_argument(
        "--report",
        choices=("json", "html"),
        default="json",
        help="Report artifact format used with --output",
    )
    args = parser.parse_args(argv)

    camera = CameraModel(
        width_px=args.width,
        height_px=args.height,
        horizontal_fov_deg=args.fov,
        vertical_fov_deg=args.vertical_fov,
        pitch_deg=args.pitch,
        mounting_height_m=args.mount_height,
    )
    data = _load_json(args.input)
    if args.benchmark:
        if not isinstance(data, dict):
            raise ValueError("benchmark input must contain a JSON object")
        result = evaluate_scenario_data(
            data,
            camera,
            occlusion_horizon_s=args.occlusion_horizon,
            lookahead_m=args.lookahead,
            depth_mode=args.depth_mode,
        )
        payload = result.to_dict()
        if args.output is not None:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        if args.format == "json":
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            print(format_benchmark_result(result))
        return 0

    if args.sequence:
        frames = _load_frames(data)
        report = fuse_temporal_occupancy(
            frames,
            camera,
            occlusion_horizon_s=args.occlusion_horizon,
            depth_mode=args.depth_mode,
        )
        grid = report.grid
        risk = assess_corridor_risk(
            grid,
            lookahead_m=args.lookahead,
            occluded_labels=tuple(track.label for track in report.tracks if track.occluded),
        )
    else:
        detections = _load_detections(data)
        report = None
        grid = build_occupancy_grid(detections, camera, depth_mode=args.depth_mode)
        risk = assess_corridor_risk(grid, lookahead_m=args.lookahead)

    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        if args.report == "html":
            args.output.write_text(render_html_report(grid, risk, report), encoding="utf-8")
        else:
            payload = build_report_payload(grid, risk, report)
            args.output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    if args.format == "json":
        print(json.dumps(build_report_payload(grid, risk, report), indent=2, sort_keys=True))
        return 0

    print(grid.to_ascii())
    print()
    print(f"risk_level={risk.level} score={risk.score} nearest_obstacle_m={risk.nearest_obstacle_m}")
    print(f"blocking_labels={','.join(risk.blocking_labels) or 'none'}")
    if risk.occluded_labels:
        print(f"occluded_labels={','.join(risk.occluded_labels)}")
    if report is not None:
        print()
        print("temporal_summary:")
        for line in report.summary_lines():
            print(f"  {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
