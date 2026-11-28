---
id: ADR-084
title: "One georeference per plan: WGS84 anchor, calibration and satellite binding"
status: "Proposed (2026-11-28)"
refs: ["#1041"]
---

# ADR-084: One georeference per plan: WGS84 anchor, calibration and satellite binding

**Status**: Proposed (2026-11-28)

**Context**: The plan knows where north is (ADR-037 addendum) but not where on Earth it lies: a satellite import carries latitude/longitude on its background image and nothing else can use it. Agents and later features need a stable, validated bridge between GPS and scene centimetres.

**Decision**:

1. **One georeference per plan.** `core/georeference.py` (stdlib only): an immutable `PlanGeoreference` (origin lat/lon at origin scene cm, cm per metre, rotation, optional ground-control points and a 6-value affine). `gps_to_scene` / `scene_to_gps` project on the local WGS84 tangent plane and apply the plan's `north_angle_deg` (clockwise from plan-up, ADR-037) plus the georeference's own `rotation_deg`, so +x is east and +y north on a north-up plan; they are exact inverses. `fit_affine_calibration` fits 1 point (translation), 2 (similarity) or 3+ (least-squares affine) and reports per-point residuals in cm; it replaces, never composes, a previous affine.
2. **Persistence.** The georeference is the additive key `metadata.georeference` of the `.ogp` file (the rest of `metadata` is unchanged). Load is a trust boundary: `plan_io` already refuses non-finite numbers for the whole file; a structurally invalid value is logged and read as "none", so the plan still opens. A satellite import binds the anchor (picture centre = canvas centre, `rotation_deg` cancels the plan's north angle so the picture stays north-up) automatically, or asks before replacing an existing one.
3. **Writes are commands.** `SetGeoreferenceCommand` is one undo step and touches no canvas item (`changes_ground_band` / `changes_containment` false). `ProjectManager.set_georeference` is the one writer besides load and new.
4. **Agent tools.** `get_georeference` (read, ungated: anchor, canvas corners and extent in lat/lon, calibration state) and, behind the ADR-036 double gate, `set_georeference` and `calibrate_georeference`. Each validates before it builds a command and leaves the stack untouched on refusal. Numeric tool arguments are `StrictFloat | StrictInt`, so a boolean cannot masquerade as a number.
5. **Review addendum: a calibration locks the plan's north it was fitted at.** A calibration is fitted against the base projection at the plan's north angle *of that moment*; a later `SetPlanNorthCommand` would otherwise change the base under the stored affine and skew every conversion silently. The owner has not chosen between refusing a north change and locking the fit, so this was decided here: **lock**. `PlanGeoreference.fit_north_angle_deg` (additive, optional, finite-validated, in `to_dict`/`from_dict`) is set by `fit_affine_calibration`; while an affine is present `gps_to_scene`, `scene_to_gps` and the bounds use that stored angle instead of the plan's (`effective_north`). Reasoning: the control points are ground truth about where things really are, and the plan's north arrow is a display setting that must stay free to edit (refusing would make an unrelated command fail depending on a hidden georeference, and would make undo/redo order matter); locking keeps the mapping exactly what the user measured, and an uncalibrated georeference (no ground truth) keeps following the plan's north as before. A file with an affine but no stored angle (older build) keeps the old behaviour. `get_georeference` reports `fit_north_angle_deg`, `north_locked` and a note beside the plan's `north_angle_deg`; for such an older file (affine, no stored angle) it says the conversion still follows the plan's north and that calibrating again locks it. To follow a new north, calibrate again.
6. **Bare-plan calibration matches `set_georeference`.** `calibrate_georeference` on a plan with no georeference used to start from `rotation_deg = -north` (north-up) while `set_georeference` applies the plan's north on top of `rotation_deg = 0`. It now starts from `rotation_deg = 0` like `set_georeference`; both tool docs say so. (The satellite binding still stores `-north`, because the picture is north-up by construction.)
7. **Conversions return finite numbers or raise.** `gps_to_scene` / `scene_to_gps` raise `GeoreferenceError` when an output is not finite (a huge finite input or scale overflows to `inf`); a plausible-looking number is never invented.
8. **A satellite import is not fully undoable.** Binding the georeference is one undo step, but replacing the background image and resizing the canvas happen before it and are not on the undo stack; undo reverts only the georeference. The import's status message says so ("Undo reverts only the georeference, not the picture or canvas size.").

**Alternatives considered**:
- *A top-level `georeference` file key like `north_angle_deg`.* Both are additive and neither bumps `FILE_VERSION`; `metadata` keeps the key next to the other plan-level data.
- *Refuse a north change on a calibrated plan.* Rejected: the north arrow is a display setting that must stay free to edit, so a calibration locks the north it was fitted at instead (item 5).

**Consequences**: No dependency, no `FILE_VERSION` change; old apps ignore the key. Not done: a UI for editing a georeference by hand (agents and the satellite import only) and a coordinate readout. Tests: `tests/unit/test_georeference.py`, `tests/integration/test_georeference_workflow.py`, `tests/unit/test_agent_api_auth.py`. FR-GEO-01...06.
