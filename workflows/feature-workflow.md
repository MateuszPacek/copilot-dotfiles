# Feature-based PRD structure and feature workflow

Read for PRD work in a feature-based tree, for `/flow feature ...` and for
`/flow draft feature`. The main workflow (BR -> PRD -> TR -> code) in
[software-workflow.md](software-workflow.md) stays valid; this file adds the
PRD structure that new projects use and a second entry point that starts from
a feature instead of a BR chapter. To convert an existing path-based PRD tree,
see [prd-restructure.md](prd-restructure.md).

## Terms

| Term | Meaning |
|---|---|
| Product | A deliverable, for example an app, a service or an admin tool. |
| Capability | A stable area of a product. It groups features and holds only requirements shared by all its features. |
| Feature | A behaviour that a user or administrator can observe. One file per feature. |
| Composite feature | A feature made of other features. It references them and holds only what is new. |
| Requirement | One rule with a statement, a parent link and acceptance criteria (AC). Owned by exactly one feature, capability or rule file. |
| Rule | A domain rule that many features use, kept in the rules catalogue. |
| Interface | A requirement about how two products connect. |
| Variant axis | One dimension on which product variants differ (for example modes, plans, tiers). Every variant picks one value per axis. |
| Policy | One value on a variant axis, specified as a feature. |
| Variant catalogue | A table that defines each variant as a combination of policies. |

## Structure

`prd/` names the layer, like `br/`, `kpi/` and `tr/`. Products and the rules
catalogue are siblings inside it.

```
docs/requirements/prd/
  README.md               feature register: every feature ID, capabilities, status
  01-general.md           interfaces between products (PRD-01-NNN)
  02-<product>/
    01-<capability>/
      _capability.md      PRD-C-02-01: purpose, feature list, shared requirements
      <feature-name>.md   PRD-F-NNNN
    variants.md           variant catalogue, only if the product has variants
  NN-rules/               rules catalogue (PRD-R-NNNN), next free product number
  id-map.md               old ID -> new ID, only after a conversion
```

- Product and capability folders keep a two-digit number, which is also in the capability ID. Numbers are fixed once assigned and never reused.
- Feature and rule files have lowercase names without a number. The ID is in the file title, not in the path.
- Depth is fixed: Product -> Capability -> Feature -> Requirement -> AC. Anything that does not fit becomes a link (`Depends on`, `Uses`, `Composed of`, `Rules`), not a deeper level.

| Level | Holds | Does not hold |
|---|---|---|
| Product | Capability folders | Requirements about a single feature |
| Capability | Purpose, feature list, requirements shared by all its features, interaction tables | Feature behaviour |
| Feature | Purpose, links, requirements, optional feature acceptance | Copies of rules or of other features' requirements |
| Requirement | Statement, Parent, AC, verification level, status | More than one rule |
| AC | One testable condition, inside its requirement | Design or implementation |

Feature acceptance (`## Feature acceptance`, items FA1, FA2 ...) is optional:
one or two end-to-end scenarios that check that the feature's requirements
work together. It does not replace requirement AC.

## Where a requirement goes

| Question | If yes |
|---|---|
| Would it disappear if the two products were merged into one? | Interface -> `01-general.md` |
| Do several features or products enforce it, and does it describe the domain rather than a screen or a flow? | Rule -> rules catalogue |
| Does it apply to every feature of one capability? | Capability-shared requirement -> `_capability.md` |
| Does it describe one value on a variant axis? | Policy feature |
| Does it exist only because of one combination of policies? | Combination AC in `variants.md`, or a composite feature if there are many |
| Otherwise | Feature requirement |
| Can only a developer or a tool observe it? | Not PRD -> TR |
| Is it content rather than behaviour (for example flavor text, marketing copy)? | Ask the user; record the decision in the project |

## Capabilities

Propose capabilities from the BRs, the glossary and (in a conversion) the
current PRD tree, and get the user's confirmation before creating folders.
Good capabilities are stable over years, group what a user sees as one area,
and hold about 3 to 15 features (fewer: merge; more: split).

## Variant axes

Use only if the product has variants that share most behaviour.

1. List the variants and find the axes on which they differ.
2. Specify each value on an axis as a policy feature.
3. In `variants.md`, give each variant one row (or section): one policy per axis, as feature IDs, and only the AC that exist because of that combination.

A variant never inherits from another variant. Behaviour shared by all
variants is one feature that all of them use. When there are more than five
axes, group them before adding a column.

## IDs and links

| Item | ID | Rule |
|---|---|---|
| Capability | `PRD-C-PP-CC` | product and capability folder numbers |
| Feature | `PRD-F-NNNN` | global, flat, unique in the repository, frozen, never reused |
| Feature requirement | `PRD-F-NNNN-RRR` | owned by that feature |
| Capability-shared requirement | `PRD-C-PP-CC-RRR` | in `_capability.md` |
| Interface | `PRD-01-RRR` | in `01-general.md` |
| Rule | `PRD-R-NNNN` | global, frozen, never reused |
| AC | `AC1`, `AC2` ... | numbered inside the requirement |

- A feature lists its capabilities in `Capabilities` (one or more, including the capability folder it sits in). A capability lists its features in `Features`. Both lists must match.
- A requirement has exactly one ID. Other features reference it in `Uses`; never give a requirement a second ID. A requirement that many features use probably belongs in the rules catalogue.
- A moved feature keeps its ID. Update both capability files.
- Every requirement names one BR in `Parent`, or writes `none (BR gap: <reason>)` until the user resolves the gap.
- TR requirements name PRD requirements of any of these formats in `Parent`.
- Every feature ID appears in the feature register `prd/README.md`.

`check_requirements.py` (skill requirements-authoring) checks all of the
above. Templates: `docs/requirements/templates/prd-capability.md`,
`prd-feature.md` and `prd-rule.md`.

## Feature workflow

Runs next to the main workflow and shares its IDs, templates, checker and
gates.

| Step | Main workflow | Feature workflow |
|---|---|---|
| Entry | BR chapter | Feature request: new behaviour, new policy or new variant |
| What | PRD from BRs | Feature spec: purpose, capabilities, requirements, AC |
| Trace up | Given by the BR | Link each requirement to an existing BR. If none fits, record a BR gap and stop until a BR exists or the user accepts the gap |
| Variants | not applicable | A new variant is a new row in `variants.md`; a new policy is a new feature |
| How | TR | TR for the touched components only |
| Code | Test-first | Test-first, tests tagged with requirement IDs |
| Gate | Layer gate | PRD and TR approval gates, then code, PRD verification and TR verification gates on the approved feature scope |

Branches:
- Main workflow: unchanged, `feat/<slug>/<layer>`.
- Standalone feature: `feat/<product>/<feature-name>` implements one feature. Its base and PR target are the default branch, or the branch the user names.
- Capability: `feat/<product>/<capability-name>` is a parent branch based on the default branch, or the branch the user names. For each feature in the approved capability scope, create a `feat/<product>/<feature-name>` child from the parent and target its PR to the parent. Create one branch per requested action; record the parent, base and approved scope in workflow state. Branch names are lowercase with hyphens; the recorded base, not the name, defines the relationship.

Before a feature branch is merged, its feature must be implemented and the
applicable PRD and TR approval gates and its code, PRD verification and TR
verification gates must pass for its current commit. Coding may start before
the PRD approval gate. Before the
capability parent is merged, every approved feature child must have been merged
into it and the applicable gates must pass for the integrated scope at the
parent's final commit. There are no implementation exceptions.

Record implementation evidence (source and test paths), gate reports and
commits in `workflow/state.md`, with the feature or capability IDs, branch,
parent and base, child status and current step. Before recommending a merge,
check the evidence against the approved scope and current commit; for a parent,
also verify that each child was merged using PR or Git evidence. Warn explicitly
if evidence is missing or incomplete. Follow existing PR creation prerequisites,
including for draft PRs. These checks are procedural, not automated merge
enforcement; the user performs the merge.
