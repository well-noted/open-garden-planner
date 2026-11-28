---
id: ADR-085
title: "Custom 3D plant recipes: layered, validated, geometry-signed overrides"
status: "Proposed (2026-11-28)"
refs: ["#1040"]
---

# ADR-085: Custom 3D plant recipes: layered, validated, geometry-signed overrides

**Status**: Proposed (2026-11-28)

**Context**: Plant Forge (#387) grows every plant from the bundled recipe of its species or category, so two apple trees, or a V-forked mesquite and a lollipop citrus, cannot differ, and an agent that has looked at a photo has no way to say what it saw.

**Decision**:

1. **A recipe override is data on the plant, validated at every write.** `traits3d_override` is an optional JSON object on `PlantSpeciesData` (species-wide; also `PlantListEntry` and the custom library through it) and `PlantInstance` (one specimen). In a plan it lives in the item's existing `metadata["plant_species"]` / `metadata["plant_instance"]` dicts, so no new file key and no `FILE_VERSION` bump. `models` cannot import `core`, so `models/plant_data.py` checks only structure (plain JSON, finite numbers, bounded size and depth) and rejects malformed data cleanly; the domain rules (archetype in `ARCHETYPES`, palette/blossom keys, every numeric field in `CROWN_BOUNDS` / `BRANCHING_BOUNDS` / `LEAF_BOUNDS`, months 1..12, no booleans or non-finite numbers) live in `core/plant_art/traits3d.validate_traits3d_override`, run by every writer.
2. **Precedence is layered, not replaced.** `merge_overrides`: specimen over species over the bundled `SPECIES` match over the `CATEGORIES` fallback; `crown`, `branching` and `leaf` merge field by field so an agent states only what differs. `layered_recipe_json` validates each layer on its own (a bad one is logged and dropped, never the good one) and returns the canonical JSON.
3. **The recipe is geometry.** The snapshot writes that JSON as the `traits3d_override` record param (`PARAM_TRAITS3D_OVERRIDE`, a build-only param: no ground tile is repainted), so `geometry_sig` moves exactly when a recipe does and the `ForgeWorker` queues a rebuild. `forge_plant` puts the JSON into the cache key's `extra_sig`, so an edit can never serve the old mesh. Phenology, the leaf-fall palette and climber-support detection read the same param. A hand-edited bad recipe is ignored with a log line by every reader (`traits_with_override_json`); the view never crashes on a file.
4. **Form traits.** `CrownTraits.lobe_bias_az_deg/strength` shift the attractor cloud (a canopy growing away from a wall) and `BranchingTraits.basal_stems/fork_height_share/fork_spread_deg` seed a V-fork or multi-stem base (`skeleton._seed_forked_base`). Both default to the old behaviour and the forked builder runs only when `basal_stems > 1`, so every bundled recipe forges byte-identical meshes (pinned by a position-hash comparison against HEAD and by `test_a_neutral_override_forges_the_identical_mesh`).
5. **Writes are commands.** `SetPlantRecipeCommand` is one undo step; an optional `on_apply` mirrors the recipe into the custom library inside the same undo step; it runs before the plan is touched and its write is checked - a failed library write, on apply or on undo, raises and leaves plan, library and history as they were. It touches no canvas item (`changes_ground_band` / `changes_containment` false). `CommandManager.undo` keeps a command whose undo was refused on the stack, and the Undo action says so in the status bar.
6. **Agent tools.** `list_plant_archetypes` (read, ungated: archetypes, valid palette/blossom/bark/shape keys, the bounded field schema with defaults, worked examples) and, behind the ADR-036 double gate, `set_plant_recipe(item_id, recipe, target)`. It validates before it builds a command, refuses locked layers (`_agent_resolve_plant`), and leaves the stack untouched on refusal. It edits appearance, not footprint, so it does not call `_agent_require_unconstrained`.
7. **The panel and the 2D sprite.** The Properties panel of a plant has a 3D Recipe section (`core/plant_art/recipe_edit.py`) whose edits are the same validated, undoable `SetPlantRecipeCommand`. Only an overridden palette washes the 2D sprite (`recipe_tint_hex`, FR-RECIPE-07); no other field reaches 2D.

**Alternatives considered**:
- *Replace, not layer, the species recipe with the specimen's.* Rejected: an agent describing one tree would have to restate the whole species.
- *Validate the domain rules in `models`.* Rejected: it cannot import `core`; duplicating the bounds there would be a second copy of a gate list.
- *Make the forked skeleton the new default.* Rejected: it would re-seed every bundled plant's rng draw order.

**Consequences**: No dependency, no `FILE_VERSION` change; old apps ignore the key. Tests: `tests/unit/test_custom_plant_recipes.py`, `tests/unit/test_plant_recipe_edit.py`, `tests/integration/test_custom_plant_recipe_3d.py`, `tests/integration/test_plant_recipe_panel.py`. FR-RECIPE-01...07.
