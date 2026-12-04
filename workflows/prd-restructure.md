# PRD restructure: path-based to feature-based

Read for `/flow convert prd`. Converts an existing path-based PRD tree
(`PRD-02-04-02-003` style IDs) to the feature-based structure in
[feature-workflow.md](feature-workflow.md). Product-agnostic; product-specific
decisions are taken with the user during the conversion.

## Rules

- Scope: the PRD tree, its IDs and every document that references PRD IDs. BR, KPI and TR content does not change; only their references to PRD IDs do.
- Do not rewrite requirement content during the conversion. Move it, re-key it and link it. Content fixes are separate commits.
- One step per `/flow convert prd` call. Report the step's check as pass, fail or not checked, with evidence, and stop.
- Work on a dedicated branch from the current PRD branch, for example `feat/<slug>/prd-restructure`. One commit per step (step 4: one commit per capability). The user merges.
- Record product-specific decisions (capability list, content questions, unclear modules) in `workflow/state.md` under "Conversion decisions".
- `check_requirements.py` accepts both schemes in one tree, so the tree stays checkable during the move.

## Steps

| Step | Action | Check |
|---|---|---|
| 0 | Read the PRD tree, the BR tree and the glossary. Propose capabilities per product (number, name, one-sentence purpose, which current modules map to it), list modules that do not map cleanly, decide whether the product has variant axes, and collect content questions. Ask the user. | User confirmation recorded in `workflow/state.md` |
| 1 | Confirm the checker and templates in the project are current: copy `prd-capability.md`, `prd-feature.md` and `prd-rule.md` into `docs/requirements/templates/` if missing; run the checker self-test. | Self-test passes; checker passes on the unchanged tree |
| 2 | Build `prd/id-map.md`: one row per old requirement ID, with its target (interface, capability-shared, feature, rule, or "not PRD: TR"), using "Where a requirement goes" in feature-workflow.md. Assign feature and rule numbers. Do not move files yet. | Row count equals the number of old PRD IDs; no blank target |
| 3 | Create the capability folders with `_capability.md` files and the feature register in `prd/README.md`. | Every feature in the map is in the register and listed by at least one capability |
| 4 | Move requirements into feature files, `_capability.md`, `01-general.md` and the rules catalogue, one capability per commit. Change only the ID and the header fields. Fill `Old IDs` in each feature file. | Per commit: requirements removed = requirements added; the diff shows no statement or AC text change; checker passes |
| 5 | If the product has variants: create `variants.md` from the current variant (mode, plan, tier) files and move combination-only requirements there or into a composite feature. | Every current variant is represented; no orphan requirement |
| 6 | Replace old IDs everywhere else: BR `Children`, TR `Parent`, diagrams, `Connects` fields, prompts, `workflow/state.md`, README sections that list products and features, test tags. Leave historical gate and review reports unchanged. | A search for the old ID pattern finds only `id-map.md`, `Old IDs` fields and historical reports |
| 7 | Remove empty old folders and files. Update the tree README text for the new structure. | Checker passes; no path-based PRD file remains, except `01-general.md` |
| 8 | Ask the user to run the PRD gate with the verifier. | Gate report PASS |

## Done criteria

- Every old PRD ID is in `id-map.md` with exactly one target.
- No statement or AC text changed during the move, except IDs and links (by diff).
- `check_requirements.py` passes.
- No old ID remains outside `id-map.md`, `Old IDs` fields and historical reports.
- Every decision from step 0 is recorded.
- PRD gate PASS for the final commit.
