"""Machine-readable reports for occupancy runs."""

from __future__ import annotations

from dataclasses import asdict
from html import escape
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
        "depth_comparison": [
            {
                "label": cell.label,
                "x_m": cell.x_m,
                "selected_depth_m": cell.y_m,
                "depth_source": cell.depth_source,
                "height_prior_depth_m": cell.height_prior_depth_m,
                "ground_plane_depth_m": cell.ground_plane_depth_m,
            }
            for cell in grid.cells
        ],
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


def render_html_report(
    grid: OccupancyGrid,
    risk: RiskAssessment,
    temporal: TemporalOccupancyReport | None = None,
) -> str:
    """Return a standalone deterministic HTML report for offline inspection."""

    payload = build_report_payload(grid, risk, temporal)
    cells = payload["grid"]["cells"]
    temporal_payload = payload.get("temporal")
    occluded_labels = ", ".join(risk.occluded_labels) or "none"
    blocking_labels = ", ".join(risk.blocking_labels) or "none"
    rows = "\n".join(
        "<tr>"
        f"<td>{escape(str(cell['label']))}</td>"
        f"<td>{cell['x_m']}</td>"
        f"<td>{cell['y_m']}</td>"
        f"<td>{cell['probability']}</td>"
        f"<td>{escape(str(cell['depth_source']))}</td>"
        f"<td>{cell['height_prior_depth_m']}</td>"
        f"<td>{cell['ground_plane_depth_m']}</td>"
        "</tr>"
        for cell in cells
    ) or '<tr><td colspan="7">No occupied cells</td></tr>'
    temporal_summary = "\n".join(
        f"<li>{escape(line)}</li>"
        for line in (temporal.summary_lines() if temporal is not None else ())
    ) or "<li>No temporal summary for single-frame run</li>"

    track_rows = ""
    if temporal is not None:
        track_rows = "\n".join(
            "<tr>"
            f"<td>{escape(track.label)}</td>"
            f"<td>{'yes' if track.occluded else 'no'}</td>"
            f"<td>{track.x_m}</td>"
            f"<td>{track.y_m}</td>"
            f"<td>{track.observations}</td>"
            f"<td>{track.stability}</td>"
            "</tr>"
            for track in temporal.tracks
        )
    if not track_rows:
        track_rows = '<tr><td colspan="6">No tracks</td></tr>'

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Vision Occupancy Scenario Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 2rem; color: #17202a; }}
    h1, h2 {{ margin-bottom: 0.4rem; }}
    section {{ margin: 1.5rem 0; }}
    pre {{ background: #f4f6f8; border: 1px solid #d8dee4; padding: 1rem; overflow-x: auto; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ border: 1px solid #d8dee4; padding: 0.45rem 0.6rem; text-align: left; }}
    th {{ background: #edf2f7; }}
    .metric {{ display: inline-block; margin-right: 1.25rem; }}
  </style>
</head>
<body>
  <h1>Vision Occupancy Scenario Report</h1>
  <section aria-labelledby="bev-map">
    <h2 id="bev-map">BEV map</h2>
    <pre>{escape(grid.to_ascii())}</pre>
  </section>
  <section aria-labelledby="risk-summary">
    <h2 id="risk-summary">Risk</h2>
    <p>
      <span class="metric">level: {escape(risk.level)}</span>
      <span class="metric">score: {risk.score}</span>
      <span class="metric">nearest_obstacle_m: {risk.nearest_obstacle_m}</span>
    </p>
    <p>visible blockers: {escape(blocking_labels)}</p>
    <p>occluded labels: {escape(occluded_labels)}</p>
  </section>
  <section aria-labelledby="cells">
    <h2 id="cells">Occupied cells</h2>
    <table>
      <thead><tr><th>label</th><th>x_m</th><th>y_m</th><th>probability</th><th>depth_source</th><th>height_prior_depth_m</th><th>ground_plane_depth_m</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </section>
  <section aria-labelledby="temporal-summary">
    <h2 id="temporal-summary">Temporal summary</h2>
    <ul>{temporal_summary}</ul>
    <table>
      <thead><tr><th>label</th><th>occluded</th><th>x_m</th><th>y_m</th><th>observations</th><th>stability</th></tr></thead>
      <tbody>{track_rows}</tbody>
    </table>
  </section>
</body>
</html>
"""
