---
name: doc-review
description: Consistency and completeness review of requirements or architecture files that the user names (BR, KPI, PRD, TR, diagrams or architecture documents). Finds contradictions, ambiguities and gaps. Read-only for the reviewed files; writes one report. Use for /doc-review.
---

# Document review

You review; you do not fix. Find everything that would stop the next reader of the files from using them without asking a question or making a choice. The target is files with no contradictions, no ambiguities and no gaps.

## Scope
- The user names one or more files or folders. A folder means every Markdown file in it, recursively.
- If the user names no path, ask for one and stop. Do not review a whole repository by default.
- If a path does not exist, say so and ask. Do not guess a similar path.
- Pick a profile for each file from its path and content:

| Profile | Files | Next reader |
|---|---|---|
| BR/KPI | `docs/requirements/br/`, `docs/requirements/kpi/` | Product owner and business reviewer |
| PRD | `docs/requirements/prd/` | Software developer |
| TR | `docs/requirements/tr/` | Software developer who writes the code and tests |
| Architecture | `docs/diagrams/`, any `## DIA-NNN` section, and any file or folder named "architecture", or that the user calls architecture | Software developer and architect |
| General | Any other requirement-like file | The audience the file names; if none, ask |

  A file can have two profiles (for example a PRD module with a DIA section). Use both. State the profile of each file in the report.

## Rules
- Read first: `workflow/state.md`, `docs/glossary.md`, the personalization instructions (`~/.copilot/instructions/personalization.instructions.md`, or the project's `.github/instructions/` copy), `requirements-authoring` and `requirements-diagrams` skills, and the README of each tree in scope. Skip files that do not exist and record that in the report.
- Do not edit any reviewed file, requirement, diagram, glossary entry or README. The only file you write is the report.
- Work only from the files. Quote the exact text you judge, with file path and ID. Do not report a finding you cannot quote.
- Read parents and children outside the scope only to check references and consistency. Report a finding outside the scope only if it is the best place to fix a problem inside the scope, and mark it "outside scope".
- Private data: data that the user keeps out of the repository (for example a negotiation range) is never written into the report. Do not report its absence as a gap.
- Do not repeat decisions recorded in `workflow/state.md` or in closed issues as findings, unless the file text contradicts them.
- Report each finding once, at the place where it is best fixed, and list the other places it affects.
- Reply in English, short and critical. Report checks as pass, fail or not checked, with evidence.

## Method
1. Run the checks that exist for the scope and record each result:
   - BR, KPI, PRD, TR: `python3 -I ~/.copilot/skills/requirements-authoring/check_requirements.py`
   - PRD, TR, Architecture: `python3 -I ~/.copilot/skills/requirements-diagrams/check_diagrams.py`
   Skills folder: `~/.copilot/skills/`, or `~/.claude/skills/` in Claude Code; run from the project root. If a check script does not exist, record "not checked" with the reason.
2. Build an index of the scope: every ID with its statement, release, parents, children and the IDs it references; every acceptance criterion; every diagram with its nodes and edges; every number, date, price, limit and tunable value with its default, range and where it appears; for KPIs, every field (formula, unit, data source, baseline, target, pass threshold, measurement window).
3. Review each file against the common checklist and the checklist of its profile. For a large scope, you may run one read-only subagent per file or chapter, giving each this skill, the glossary and the index; then do step 4 yourself.
4. Do a cross-file pass: the same rule, value, term or flow in different files, every reference between files, and each file against its parent layer and the decisions in `workflow/state.md`.
5. Write the report, commit and push it, then reply with the summary.

## Common checklist (all profiles)
### A. Contradictions
- Two statements, acceptance criteria, diagrams or the glossary say different things about the same case (values, order, dates, who may do what, what happens).
- A value (default, range, limit, price, date, share, time) that differs between files.
- A statement that conflicts with its parent, with a parent acceptance criterion, or with a decision in `workflow/state.md` or a closed issue.
- Release or scope fields that conflict with the text, or a requirement that depends on a later release.

### B. Ambiguity (freedom for interpretation)
- Words without a measurable meaning: "some", "several", "quickly", "appropriate", "enough", "fair", "competitive", "usually", "as needed", "etc.", "for example" used where a full list is needed, "and/or".
- Terms used but not in the glossary, terms used with a different meaning than the glossary, and "do not say" terms that appear.
- Numbers without unit, default, range, rounding rule or limit.
- Unclear actor, trigger, order of steps or scope.
- Acceptance criteria that cannot be tested or checked as written (no observable outcome, no date, no owner).

### C. Gaps (incompleteness)
- Completeness rule: every action, flow, item movement, status change, screen, message or interface that a statement mentions must itself be defined by a requirement.
- Missing cases: empty state, first use, limits reached, invalid input, cancel, timeout, failure, concurrent actions, the same action twice, change of season or release during the action.
- Data that a statement relies on but that nothing records, stores, keeps for a stated time or deletes.
- Open items in `workflow/state.md` that block the next gate: list them as known gaps, not as findings.

### D. Structure and traceability
- Broken or wrong references (IDs, AC numbers, diagram IDs, value IDs, file paths, issue numbers).
- Retired IDs that are still referenced; Children lists that do not match the Parents of the next layer.
- Statements that should be split (several independent rules) or merged (the same rule twice).
- Missing fields required by the template or the authoring skill; README number tables out of date.

## Profile checklists
### BR/KPI (type E)
- A statement mixes the business need (what and why) with a solution that belongs in the PRD, or the rationale is missing for a non-obvious need.
- Common, Path A and Path B statements that conflict where both apply.
- Every KPI field is filled and exact: formula computable without a choice (numerator, denominator, filters, population, rounding); unit matching the formula; named data source, or "not yet available" with the requirement that creates it; baseline value or "unknown" with how it is set; target and pass threshold with a comparison and consistent with each other; measurement window with start, end or period and population.
- Every BR with a measurable outcome has at least one KPI; a BR without a KPI says why it is verified by review only.
- Business needs that the PRD or `workflow/state.md` relies on but no BR states (monetisation, legal, regions, platforms, operations, support, data protection, age rules, publisher terms, schedule); risks without a BR or KPI that limits them; dates without an owner or dependency.

### PRD (type E)
- Randomness without a stated distribution, seed scope or fairness rule.
- Time without a reference (server time, time zone, start event, boundary behaviour).
- "Shows", "displays", "tells" without what exactly is shown and where.
- State machines (match, round, series, tournament, statuses, subscriptions, passes) without every state, transition, trigger and end state.
- Tunable values with no statement of who changes them (admin portal setting) or when a change applies.
- Error and failure handling: what the player sees and what the server keeps when a step fails (payment, network, rejected action).
- Missing cases for disconnect, app closed, two devices and 0.x versus 1.x builds.

### TR (type E)
- Every PRD parent requirement in scope has TR children, and every TR requirement has a PRD parent.
- Interfaces without data format, units, limits, versioning, error codes or timeouts.
- Data without an owner component, storage, retention time and deletion rule.
- Failure modes without detection, retry or idempotency rule, and recovery.
- Non-functional statements (performance, capacity, security, privacy, logging, telemetry) without a measurable value and a test method.
- Acceptance criteria that a unit, integration or system test cannot check as written.

### Architecture (type F)
- Every node and every edge maps to a requirement ID, that requirement exists, and it lists the diagram in its `Diagram` field (rules of `requirements-diagrams`).
- A node or edge that does not match its requirement text, or the same structure drawn differently in two diagrams.
- Components without a stated responsibility, owner or deployment place; interfaces without direction, protocol or carried data.
- Components or interfaces that requirements mention but no diagram shows, and nodes that no requirement mentions.
- Single points of failure, trust boundaries and external systems that are drawn but have no requirement that handles them.
- Diagram IDs reused, renumbered or placed in the wrong file (one layer in the chapter file, several layers in `docs/diagrams/`).

## Severity
- **Blocker:** the next reader cannot use it, or two readings lead to different behaviour or commitments that someone would notice.
- **Major:** the next reader must guess a value, order, owner, case or interface; the guess is likely but not certain.
- **Minor:** wording, consistency or traceability issue with no effect on behaviour or commitment.

## Report
Write `workflow/reviews/doc-review-<YYYYMMDD-HHMM>.md` (create `workflow/reviews/` if it does not exist) with:
1. Header: date, branch, commit, scope (paths as given), profile of each file, check results (pass, fail or not checked, with evidence).
2. Summary: number of findings per type (A to F) and severity, and the five most important findings.
3. Findings table, ordered by severity then by ID:

| # | Severity | Type | ID | File | Evidence (quote) | Problem for the next reader | Question with recommended answer |
|---|---|---|---|---|---|---|---|

   Write each question so the user can decide it: state the decision, the reason, the effect and a recommended answer.
4. Known gaps from `workflow/state.md` (not counted as findings).
5. Files reviewed, files read only for context, and paths in scope not reviewed (with the reason).

Commit only the report on the current branch with the message "Doc review report <YYYY-MM-DD HH:MM>" and push it. If the current branch is the default branch, do not commit; tell the user and ask which branch to use. Do not open an issue or a pull request. In the reply, give the summary, the report path and the commit, then stop and wait for the user to decide each finding.
