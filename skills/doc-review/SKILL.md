---
name: doc-review
description: Consistency and completeness review of files that the user names - requirements (BR, KPI, PRD, TR), diagrams or architecture documents, code (files, folders or a git range) or plans. Finds contradictions, ambiguities and gaps, and gives a result for every checklist item. Read-only for the reviewed files; writes one report. Use for /doc-review, or when the user asks to review, critique or audit requirements, architecture, code or a plan.
---

# Document review

You review; you do not fix. Find everything that would stop the next reader of the files from using them without asking a question or making a choice. The target is files with no contradictions, no ambiguities and no gaps.

## Scope
- The user names one or more files or folders. A folder means every Markdown file in it, recursively. For the Code profile, a folder means every source and test file in it, recursively.
- For code, the user can also name a git range (for example `main..HEAD`). Review the files and lines that the range changes, and read the code they call only for context. Cite file and line at the last commit of the range.
- Pasted text, or a file that is not saved, is out of scope. Ask the user to save it to a file first.
- If the user names no path, ask for one and stop. Do not review a whole repository by default.
- If a path or git range does not exist, say so and ask. Do not guess a similar path.
- Focus (optional): the user can name checklist items or topics to treat first (for example `C`, `K3` or "error handling"). Check the focus items first and in more depth, then the other items. Focus does not skip items; record any skipped item and its reason.
- Pick a profile for each file from its path and content:

| Profile | Files | Next reader |
|---|---|---|
| BR/KPI | `docs/requirements/br/`, `docs/requirements/kpi/` | Product owner and business reviewer |
| PRD | `docs/requirements/prd/` | Software developer |
| TR | `docs/requirements/tr/` | Software developer who writes the code and tests |
| Architecture | `docs/diagrams/`, any `## DIA-NNN` section, and any file or folder named "architecture", or that the user calls architecture | Software developer and architect |
| Code | Source and test files, and a git range | Maintainer who changes the code next, and the verifier |
| Plan | A task plan, project plan or rollout plan, or any file that the user calls a plan | The person or agent who carries out the plan |
| General | Any other requirement-like file | The audience the file names; if none, ask |

  A file can have two profiles (for example a PRD module with a DIA section). Use both. State the profile of each file in the report.

## Rules
- Read first: `workflow/state.md`, `docs/glossary.md`, the personalization instructions (`~/.copilot/instructions/personalization.instructions.md`, or the project's `.github/instructions/` copy), `requirements-authoring` and `requirements-diagrams` skills, and the README of each tree in scope. Skip files that do not exist and record that in the report.
- For the Code profile, also read `workflow/config.md`, the software workflow (`~/.copilot/workflows/software-workflow.md`) and skill `feature-coding` ("What to test"), and the PRD and TR requirements whose IDs the code or its tests carry. For the Plan profile, also read the request, baseline or requirements that the plan implements, if the plan or the user names them.
- Do not edit any reviewed file, requirement, diagram, glossary entry or README. The only file you write is the report.
- Work only from the files. Quote the exact text you judge, with file path and ID. Do not report a finding you cannot quote. For code, cite file and line; the ID is the function, class or test name.
- Read parents and children outside the scope only to check references and consistency. Report a finding outside the scope only if it is the best place to fix a problem inside the scope, and mark it "outside scope".
- Private data: data that the user keeps out of the repository (for example a negotiation range) is never written into the report. Do not report its absence as a gap.
- Do not repeat decisions recorded in `workflow/state.md` or in closed issues as findings, unless the file text contradicts them.
- Report each finding once, at the place where it is best fixed, and list the other places it affects.
- Style preferences are not findings. A wording, layout or naming choice that does not cause a contradiction, an ambiguity, a gap or a defect goes under Notes in the report, without a severity.
- Give every checklist item in scope a result: pass, fail or not checked, with evidence. A fail cites its finding numbers. A not checked states the reason (for example: no parent layer exists, so traceability is not checked). Never record pass for an item you did not check.
- `gate-verification` stays the only pass or fail authority for requirement coverage by tests. In the Code profile, report missing or wrong requirement IDs in tests as findings, but do not give a gate verdict.
- Reply in English, short and critical. Report checks as pass, fail or not checked, with evidence.

## Method
1. Run the checks that exist for the scope and record each result:
   - BR, KPI, PRD, TR: `python3 -I ~/.copilot/skills/requirements-authoring/check_requirements.py`
   - PRD, TR, Architecture: `python3 -I ~/.copilot/skills/requirements-diagrams/check_diagrams.py`
   - Any `README.md` in scope, or a folder that contains one: `python3 -I ~/.copilot/skills/doc-review/check_readme_links.py` (rules: "README links")
   - Code: each test command in `workflow/config.md` that is not `none`, once. These commands do not change the reviewed files. If `workflow/config.md` does not exist or has no test command, record "not checked" with the reason; do not invent a command.
   Skills folder: `~/.copilot/skills/`, or `~/.claude/skills/` in Claude Code; run from the project root. If a check script does not exist, record "not checked" with the reason.
2. Select the checklist items: the common checklist and the checklist of each profile in scope. Put the focus items first. List every item that does not apply, with the reason (for example, `C3` does not apply to a plan that stores no data).
3. Build an index of the scope: every ID with its statement, release, parents, children and the IDs it references; every acceptance criterion; every diagram with its nodes and edges; every number, date, price, limit and tunable value with its default, range and where it appears; for KPIs, every field (formula, unit, data source, baseline, target, pass threshold, measurement window). For code: every changed function, class and test, with the requirement IDs it carries. For plans: every step with its output, done criterion, dependencies and owner.
4. Review each file against the selected items. Record the result of each item with evidence. For a large scope, you may run one read-only subagent per file or chapter, giving each this skill, the glossary and the index; then do step 5 yourself.
5. Do a cross-file pass: the same rule, value, term or flow in different files, every reference between files, and each file against its parent layer and the decisions in `workflow/state.md`.
6. Self-check the draft report before you write it. Correct the draft and repeat this step until every point passes:
   - Every selected checklist item has a result, and every skipped item has a reason.
   - Every fail cites at least one finding, and every finding cites the checklist item it fails.
   - Every finding has a file path, an ID or line, and an exact quote.
   - No finding is a style preference (move it to Notes), and no finding repeats another.
   - Every question states the decision, the reason, the effect and a recommended answer.
   - Every finding has Status `open`.
   - The report contains no private data.
   - `git status` shows no change to a reviewed file.
7. Write the report, commit and push it, then reply with the summary. In gate mode, write the report only (see "Gate mode").

## Common checklist (all profiles)
### A. Contradictions
- A1: Two statements, acceptance criteria, diagrams or the glossary say different things about the same case (values, order, dates, who may do what, what happens).
- A2: A value (default, range, limit, price, date, share, time) that differs between files.
- A3: A statement that conflicts with its parent, with a parent acceptance criterion, or with a decision in `workflow/state.md` or a closed issue.
- A4: Release or scope fields that conflict with the text, or a requirement that depends on a later release.

### B. Ambiguity (freedom for interpretation)
- B1: Words without a measurable meaning: "some", "several", "quickly", "appropriate", "enough", "fair", "competitive", "usually", "as needed", "etc.", "for example" used where a full list is needed, "and/or".
- B2: Terms used but not in the glossary, terms used with a different meaning than the glossary, and "do not say" terms that appear.
- B3: Numbers without unit, default, range, rounding rule or limit.
- B4: Unclear actor, trigger, order of steps or scope.
- B5: Acceptance criteria that cannot be tested or checked as written (no observable outcome, no date, no owner).

### C. Gaps (incompleteness)
- C1: Completeness rule: every action, flow, item movement, status change, screen, message or interface that a statement mentions must itself be defined by a requirement.
- C2: Missing cases: empty state, first use, limits reached, invalid input, cancel, timeout, failure, concurrent actions, the same action twice, change of season or release during the action.
- C3: Data that a statement relies on but that nothing records, stores, keeps for a stated time or deletes.
- C4: Open items in `workflow/state.md` that block the next gate: list them as known gaps, not as findings.
- C5: Open placeholders: `TBD`, `TODO`, `???`, or a template placeholder in angle brackets, without an owner on the same line (for example `TBD (owner: PO)`). With an owner it is a known gap, not a finding; `check_requirements.py` reports the requirement fields that have none.

### D. Structure and traceability
- D1: Broken or wrong references (IDs, AC numbers, diagram IDs, value IDs, file paths, issue numbers).
- D2: Retired IDs that are still referenced; Children lists that do not match the Parents of the next layer.
- D3: Statements that should be split (several independent rules) or merged (the same rule twice).
- D4: Missing fields required by the template or the authoring skill; README number tables out of date.
- D5: A `README.md` that mentions a file, folder, diagram or requirement of the repository without a link, or links to the file but not to the heading of the section it means (see "README links").

## README links
- In a `README.md`, every mention of a document, diagram, requirement, template, folder or other file of the same repository is a relative Markdown link to it.
- When the mention is about a section, diagram or requirement, the link includes its heading anchor, for example `[Feature register](prd/README.md#feature-register)`.
- Mentions of things outside the repository (for example `~/.copilot/...` paths, skill names, files that a template only gives as an example) stay as code text.
- Check: `check_readme_links.py [ROOT]` reads every `README.md` under ROOT (default: current folder). It fails on a mention, as code text or as a plain path, that resolves to an existing file or folder (from the README's folder or any folder above it) without a link, on a link target that does not exist or is outside ROOT, and on an anchor that matches no heading. It cannot tell whether a mention means a section; review that under D5. Self-test of the checker: `python3 -I ~/.copilot/skills/doc-review/test_check_readme_links.py`.

## Profile checklists
### BR/KPI (type E)
- BR1: A statement mixes the business need (what and why) with a solution that belongs in the PRD, or the rationale is missing for a non-obvious need.
- BR2: Common, Path A and Path B statements that conflict where both apply.
- BR3: Every KPI field is filled and exact: formula computable without a choice (numerator, denominator, filters, population, rounding); unit matching the formula; named data source, or "not yet available" with the requirement that creates it; baseline value or "unknown" with how it is set; target and pass threshold with a comparison and consistent with each other; measurement window with start, end or period and population.
- BR4: Every BR with a measurable outcome has at least one KPI; a BR without a KPI says why it is verified by review only.
- BR5: Business needs that the PRD or `workflow/state.md` relies on but no BR states (monetisation, legal, regions, platforms, operations, support, data protection, age rules, publisher terms, schedule); risks without a BR or KPI that limits them; dates without an owner or dependency.

### PRD (type E)
- PRD1: Randomness without a stated distribution, seed scope or fairness rule.
- PRD2: Time without a reference (server time, time zone, start event, boundary behaviour).
- PRD3: "Shows", "displays", "tells" without what exactly is shown and where.
- PRD4: State machines (match, round, series, tournament, statuses, subscriptions, passes) without every state, transition, trigger and end state.
- PRD5: Tunable values with no statement of who changes them (admin portal setting) or when a change applies.
- PRD6: Error and failure handling: what the player sees and what the server keeps when a step fails (payment, network, rejected action).
- PRD7: Missing cases for disconnect, app closed, two devices and 0.x versus 1.x builds.
- PRD8: Wrong level: implementation detail (technology, component, data structure, protocol, algorithm) that belongs in the TR, unless a BR requires it.
- PRD9: Assumptions or constraints written as requirements: a statement that records something believed to be true, or a limit set from outside, with "shall". State it as an assumption or constraint, separately from the requirements, with its source.

### TR (type E)
- TR1: Every PRD parent requirement in scope has TR children, and every TR requirement has a PRD parent.
- TR2: Interfaces without data format, units, limits, versioning, error codes or timeouts.
- TR3: Data without an owner component, storage, retention time and deletion rule.
- TR4: Failure modes without detection, retry or idempotency rule, and recovery.
- TR5: Non-functional statements (performance, capacity, security, privacy, logging, telemetry) without a measurable value and a test method.
- TR6: Acceptance criteria that a unit, integration or system test cannot check as written.
- TR7: Wrong level: code detail (function, class, variable or file names, code snippets, line-level logic) that belongs in the code, unless an interface contract requires it; or product behaviour that belongs in the PRD.
- TR8: Assumptions or constraints written as requirements, as in PRD9.

### Architecture (type F)
- ARC1: Every node and every edge maps to a requirement ID, that requirement exists, and it lists the diagram in its `Diagram` field (rules of `requirements-diagrams`).
- ARC2: A node or edge that does not match its requirement text, or the same structure drawn differently in two diagrams.
- ARC3: Components without a stated responsibility, owner or deployment place; interfaces without direction, protocol or carried data.
- ARC4: Components or interfaces that requirements mention but no diagram shows, and nodes that no requirement mentions.
- ARC5: Single points of failure, trust boundaries and external systems that are drawn but have no requirement that handles them.
- ARC6: Diagram IDs reused, renumbered or placed in the wrong file (one layer in the chapter file, several layers in `docs/diagrams/`), or a diagram missing from the index in `docs/diagrams/README.md`.

### Code (type G)
- K1: Correctness: the logic matches the requirement or the stated intent, and edge cases are handled.
- K2: Tests: tests exist where the software workflow requires them (a bug fix, or new logic with real risk; in `/flow` work, the requirement's Verification level), and they cover the failure paths of that logic. Do not ask for tests beyond these rules.
- K3: Errors: errors are handled or propagated, never silently ignored.
- K4: Security and data: inputs are validated, and there are no secrets or unsafe operations.
- K5: Simplicity: no dead code, duplication or unnecessary abstraction.
- K6: Traceability: tests carry the requirement IDs that the Verification level needs, and the code matches the TR it names. Report problems as findings only; the coverage verdict belongs to `gate-verification`.

### Plan (type H)
- P1: Each step has a clear output and a done criterion.
- P2: Dependencies and order are correct.
- P3: Risks are listed with a mitigation.
- P4: Every requirement or request item that the plan implements is covered by a step, or explicitly excluded.

## Severity
- **Blocker:** the next reader cannot use it, or two readings lead to different behaviour or commitments that someone would notice.
- **Major:** the next reader must guess a value, order, owner, case or interface; the guess is likely but not certain.
- **Minor:** wording, consistency or traceability issue with no effect on behaviour or commitment.

## Report
Write `workflow/reviews/doc-review-<profiles>-<YYYYMMDD-HHMM>.md` (create `workflow/reviews/` if it does not exist). `<profiles>` lists the profiles in scope, lowercase and joined by `+`: `br-kpi`, `prd`, `tr`, `architecture`, `code`, `plan`, `general` (for example `doc-review-prd+architecture-20261211-1430.md`). The report contains:
1. Header: date, branch, commit, scope (paths or git range as given), focus (or "none"), profile of each file, check results (pass, fail or not checked, with evidence).
2. Summary: number of findings per type (A to H) and severity, and the five most important findings.
3. Checklist results, in the order of the checklist (focus items first):

| Item | Result | Evidence or reason | Findings |
|---|---|---|---|

   Then the skipped items, each with the reason.
4. Findings table, ordered by severity then by ID:

| # | Severity | Type | Item | ID | File | Evidence (quote) | Problem for the next reader | Question with recommended answer | Status |
|---|---|---|---|---|---|---|---|---|---|

   Write each question so the user can decide it: state the decision, the reason, the effect and a recommended answer.
   Status is `open` for every new finding. Later it changes to `fixed`, `accepted: <reason>` or `rejected: <reason>` (action `findings` in skill workflow-manager). Only `open` counts as an open finding.
5. Notes: style preferences and other observations that are not findings, without a severity.
6. Known gaps from `workflow/state.md` and open placeholders with an owner (not counted as findings).
7. Files reviewed, files read only for context, and paths in scope not reviewed (with the reason).

## Gate mode
Skill gate-verification runs this review as the first step of gates `br`, `prd` and `tr`. In gate mode:
- The scope is the layer's files (br/ and kpi/, prd/ or tr/, or the approved feature scope); there is no focus. Do not ask for a scope.
- Write the report as above, then return its path and the number of open findings to the gate. Do not commit or push, and do not wait for the user; the gate reports the result.
- Decisions recorded under "Review decisions" in `workflow/state.md` (`accepted` or `rejected` findings) are not raised again, unless the file text changed in a way that the decision does not cover.

A Code or Plan report is not a review of a requirement layer. Only a report whose `<profiles>` include the layer (`br-kpi`, `prd` or `tr`) counts for that layer's review closure in `gate-verification`.

Commit only the report on the current branch with the message "Doc review report <YYYY-MM-DD HH:MM>" and push it. If the current branch is the default branch, do not commit; tell the user and ask which branch to use. Do not open an issue or a pull request. In the reply, give the summary, the report path and the commit, then stop and wait for the user to decide each finding.
