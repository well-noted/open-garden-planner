"""Qt-free helpers behind the georeference agent tools.

The app-side bodies (``app/agent_host``) run on the Qt main thread and apply ONE
undoable command; everything that can be decided without Qt - the georeference read
view, building and calibrating a georeference from tool arguments - lives here so it
is unit-testable and shared.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from open_garden_planner.core.georeference import (
    ControlPoint,
    GeoreferenceError,
    PlanGeoreference,
    fit_affine_calibration,
    georeference_bounds,
)


def georeference_view(
    georef: PlanGeoreference | None,
    north_angle_deg: float,
    canvas_width_cm: float,
    canvas_height_cm: float,
) -> dict[str, Any]:
    """The read view: the anchor, the canvas's corners in (lat, lon), conversion status."""
    if georef is None:
        return {
            "configured": False,
            "georeference": None,
            "north_angle_deg": north_angle_deg,
            "bounds": None,
            "conversion": "unavailable: no georeference is set (set_georeference or "
            "import a satellite background)",
        }
    locked = georef.affine_matrix is not None and georef.fit_north_angle_deg is not None
    return {
        "configured": True,
        "georeference": georef.to_dict(),
        "north_angle_deg": north_angle_deg,
        "calibrated": georef.affine_matrix is not None,
        "fit_north_angle_deg": georef.fit_north_angle_deg,
        "north_locked": locked,
        "calibration_note": (
            f"calibrated at north {georef.fit_north_angle_deg}; the conversion stays locked "
            "to that angle, so changing the plan's north does not move it"
            if locked
            else (
                "calibrated by an older build that did not record the plan's north: the "
                "conversion still follows the plan's current north, so changing north moves "
                "it; run calibrate_georeference again to lock it"
                if georef.affine_matrix is not None
                else None
            )
        ),
        "control_point_count": len(georef.control_points),
        "bounds": georeference_bounds(georef, canvas_width_cm, canvas_height_cm, north_angle_deg),
        "conversion": "ok: scene (x_cm, y_cm) <-> (lat, lon), +x east / +y north on a "
        "north-up plan; the plan's north angle is applied automatically",
    }


def build_georeference(
    *,
    origin_lat: float,
    origin_lon: float,
    origin_x_cm: float = 0.0,
    origin_y_cm: float = 0.0,
    cm_per_meter_x: float = 100.0,
    cm_per_meter_y: float | None = None,
    rotation_deg: float = 0.0,
) -> PlanGeoreference:
    """A fresh (uncalibrated) georeference from tool arguments; ``GeoreferenceError`` if bad."""
    return PlanGeoreference(
        origin_lat=origin_lat,
        origin_lon=origin_lon,
        origin_x_cm=origin_x_cm,
        origin_y_cm=origin_y_cm,
        cm_per_meter_x=cm_per_meter_x,
        cm_per_meter_y=cm_per_meter_x if cm_per_meter_y is None else cm_per_meter_y,
        rotation_deg=rotation_deg,
    )


def calibrate(
    current: PlanGeoreference | None,
    new_points: Sequence[Mapping[str, Any]],
    north_angle_deg: float,
    *,
    append: bool,
) -> tuple[PlanGeoreference, dict[str, Any]]:
    """Fit control points and report per-point residuals (cm).

    ``current`` may be None: the first point then becomes the origin at true scale, so an
    agent can georeference a bare plan from nothing but ground-control pairs. A previous
    affine is replaced, never composed; ``append`` keeps the existing control points.
    """
    points = [ControlPoint.from_dict(p) for p in new_points]
    if not points:
        raise GeoreferenceError("at least one control point is required")
    if current is None:
        first = points[0]
        current = PlanGeoreference(
            origin_lat=first.lat,
            origin_lon=first.lon,
            origin_x_cm=first.x_cm,
            origin_y_cm=first.y_cm,
            # rotation_deg stays 0, exactly as set_georeference's default: the plan's
            # north applies on top (ADR-079).
        )
    all_points = [*current.control_points, *points] if append else points
    result = fit_affine_calibration(current, all_points, north_angle_deg)
    report = {
        "method": result.method,
        "point_count": len(all_points),
        "rms_error_cm": result.rms_error_cm,
        "max_error_cm": max(result.residuals_cm),
        "residuals_cm": [
            {"label": p.label, "lat": p.lat, "lon": p.lon, "error_cm": err}
            for p, err in zip(all_points, result.residuals_cm, strict=True)
        ],
    }
    return result.georeference, report


__all__ = [
    "build_georeference",
    "calibrate",
    "georeference_view",
]
