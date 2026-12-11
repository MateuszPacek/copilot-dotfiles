---
name: requirements-authoring
description: Interview-first authoring of business, product and technical requirements and the KPI definition document, with IDs, acceptance criteria, parent links and normative diagrams (sub-skill requirements-diagrams). Use for /flow draft br, prd or tr.
---

# Requirements authoring

Files live in docs/requirements/ as folder trees: br/ and kpi/ (one file per BR chapter, KPI tree mirrors the BR tree), prd/ (feature-based: one file per feature, see below; older projects may still use one file per module) and tr/ (one file per module). Chapter templates are in docs/requirements/templates/. Keep their structure.

## Procedure

1. Read workflow/state.md, docs/glossary.md, the layer's tree README (br/README.md, prd/README.md or tr/README.md) and only the parent requirements you need (PRD parent is BR, TR parent is PRD, BR has none). For a feature-based PRD tree, also read `~/.copilot/workflows/feature-workflow.md`.
2. Use the grilling skill to interview the user before drafting. Stop when the user says it is enough, read your summary back and get a yes before drafting.
3. Draft or edit the chapter files. Create a chapter file from the template only when work on that module starts. Edit only the requirements that are affected.
4. Check every requirement against the rules below, run both checks (`python3 ~/.copilot/skills/requirements-authoring/check_requirements.py` and `python3 ~/.copilot/skills/requirements-diagrams/check_diagrams.py`) and fix failures before showing the result.
5. Update workflow/state.md. Propose the gate as the next action; do not run it.

## Rules

- IDs: BR, KPI, TR and path-based PRD IDs follow the folder tree (see below); feature-based PRD IDs follow "Feature-based PRD tree". Never renumber or reuse an ID; retire it with Status: deprecated, or record it in the tree README when a reorganisation retires it.
- One requirement is one statement using "shall". Atomic, unambiguous, and solution-neutral in BR and PRD.
- Every requirement has Statement, Parent (not for BR), Acceptance criteria, Verification level and Status. List children in the parent.
- Release (PRD, optional): in a project that plans releases, every PRD requirement has `- **Release:**` with the first release version that implements it (for example 0.x for demonstration builds, 1.x for the first public release), or `backlog` when not yet planned. A requirement must not depend on a requirement with a later release. A project that does not plan releases deletes the Release line from the templates.
- Acceptance criteria are measurable: a number, a threshold or an observable behaviour. "Fast", "easy" and "robust" are not criteria.
- Verification level: BR is the KPI definition. PRD and TR use one of: `Test` (one test at the cheapest level that can observe it, tagged with the ID), `Inspection` (the verifier reads the code; use for constraints, configuration and wording that a test would only restate), or `Covered by <ID>` (another requirement's test already shows it). Prefer `Inspection` or `Covered by` when a dedicated test would add no confidence.
- No orphans: every PRD links to a BR and every TR links to a PRD.
- Remove every template placeholder written in angle brackets before you finish. An open item that must stay (`TBD`, `TODO`, `???` or `<...>` in a requirement field) names its owner on the same line, for example `TBD (owner: PO)`; the check reports any open item without an owner. The approval gate still fails any angle-bracket placeholder.
- Diagrams: when a layer needs a component, flow, state or sequence diagram, follow skill requirements-diagrams. A diagram is a requirement; every node and connection is a requirement ID, and those requirements carry the content. Run its check before you finish.
- If the repo or user folder already has a requirement-writing skill (for example req-creator), apply its quality rules as well.

## BR tree

- `br/01-general.md` holds the context and planning assumptions; it has no requirements and uses `###` headings only.
- Top folders are scopes. Use `02-common/` for requirements that apply to the whole business; if the business has alternative paths (for example publisher deal or own release), give each path its own folder (`03-<path>/`, `04-<path>/`). A business with one path keeps only `02-common/`. Each scope folder has an `_index.md` (scope, no requirements).
- Chapter files inside each scope folder: `01-product.md`, `02-finance.md`, `03-organization.md`, `04-market.md`. Create a file only when it has requirements; the numbers are reserved for these chapters.
- A requirement belongs to one scope only. If it has criteria for several scopes, split it: shared criteria in `02-common/`, scope criteria in the scope folders, each with its own new ID.
- Every BR has a `KPI` field that lists its KPIs. BRs have no Parent and no `Applies to` field; the folder decides.

## Folder tree and IDs (all layers)

- One folder per product or group, one file per module, nested as deep as needed. Names are `NN-lowercase-name` (folders) and `NN-lowercase-name.md` (files), with a two-digit number unique in its folder.
- At the layer root, `01-general.md` holds rules for all products and interfaces between products. No `_index.md` at the root.
- A folder's `_index.md` holds its chapter introduction, its diagram and the interfaces between its modules. It takes the folder's number, not a number of its own.
- IDs are the layer prefix, the numbers of the path and a three-digit sequence: `PRD-02-04-02-003` is requirement 003 in `prd/02-app/04-modes/02-basic.md`; `PRD-02-04-001` is in `prd/02-app/04-modes/_index.md`; `PRD-01-001` is in `prd/01-general.md`.
- Numbers are fixed once assigned. A new module takes the next free number; a removed number is retired, recorded in the tree README and never reused. Record every assigned number in the tree README.
- An interface requirement names the modules it connects in `- **Connects:** 02-05-01, 02-05-02` and lives in the lowest chapter that contains all of them: the shared folder's `_index.md`, or `01-general.md` when the modules are in different products.
- Abstraction: PRD describes what a player or administrator can observe; TR describes components, interfaces, data and limits. If changing the technology changes the statement, it is TR. If only a developer or a tool can observe it, it is TR. PRD uses glossary terms; TR names components and interfaces.
- `check_requirements.py` checks names, numbers, ID-to-location match, duplicates, interface placement and Parent links, the feature-based PRD tree (capabilities, features, rules, register, links), the optional values file, and open placeholders without an owner in requirement fields. Self-test: `python3 -I ~/.copilot/skills/requirements-authoring/test_check_requirements.py`.

## Values file (optional)

Use a values file when BRs and KPIs share numbers that change during planning. Without it, BRs and KPIs keep their numbers in the text.

- Every number that a BR or KPI uses (dates, durations, counts, prices, percentages, thresholds, planning assumptions) lives in `docs/requirements/kpi/values.md`, in a table `| ID | Name | Value | ... |`, grouped by category (for example Schedule, Product, Operations, Financial).
- BR and KPI text refers to a value as `[VAL-ID: value]`; the text after the colon repeats the Value column exactly, so the requirement stays readable.
- Value IDs follow the BR chapter that owns the value (`VAL-02-01-NNN`, `VAL-01-NNN` for `br/01-general.md`) and are never reused. Each value has a status: fixed, provisional or assumption.
- Not in the values file: glossary definitions, requirement and AC numbers, release versions, "0" or "zero" meaning none, "100%" meaning all, counts of items listed in the same sentence, historical dates.
- To change a value, change the Value column and every reference in the same commit, and add a row to the change log of the values file. A BR gate runs before the next BR merge when a value used in a pass threshold changed.
- PRD and TR keep their own numbers.
- `check_requirements.py` checks, when `kpi/values.md` exists: ID format, duplicates, every reference uses the form `[VAL-ID: value]`, names an existing value and repeats it exactly, and every value is used.

## Feature-based PRD tree

New PRD trees use this structure. Full rules, classification table and variant axes: `~/.copilot/workflows/feature-workflow.md`. Converting a path-based tree: `~/.copilot/workflows/prd-restructure.md`.

- `prd/01-general.md` holds interfaces between products (`PRD-01-NNN`). Product folders `NN-<product>/` hold capability folders `NN-<capability>/`, each with a `_capability.md` (`PRD-C-PP-CC`, shared requirements `PRD-C-PP-CC-RRR`) and one unnumbered file per feature (`PRD-F-NNNN` in the title, requirements `PRD-F-NNNN-RRR`). The rules catalogue is the folder `NN-rules/` (`PRD-R-NNNN`). A product with variants has `variants.md`.
- Feature and rule numbers are global, frozen and never reused. The feature register `prd/README.md` lists every feature and the next free numbers.
- Depth is fixed: product, capability, feature, requirement, AC. Use links (`Depends on`, `Uses`, `Composed of`, `Rules`) instead of deeper folders.
- A feature names its capabilities (including its own folder) in `Capabilities`; each capability lists it in `Features`. A requirement has one ID; other features reference it in `Uses`.
- Every requirement names a BR in `Parent`, or `none (BR gap: <reason>)` until the user resolves the gap. Report every BR gap to the user.
- Templates: `prd-capability.md`, `prd-feature.md`, `prd-rule.md`, `prd-variants.md`. `check_requirements.py` checks this structure, and accepts path-based and feature-based PRD files in one tree during a conversion.

## KPI definition (kpi/ tree)

The kpi/ tree mirrors br/: KPIs for `br/02-common/02-finance.md` live in `kpi/02-common/02-finance.md` with IDs `KPI-02-02-NNN`. `check_requirements.py` checks that every KPI names an existing BR in the mirrored file and that the BR lists it. For each BR with a measurable outcome record: KPI name, definition or formula, unit, data source (write "not yet available" if unknown), baseline, target, pass threshold, measurement window and the linked BR. The pass thresholds are the gate for the BR pull request. A dashboard is a separate feature; create one only when the user asks for it.
