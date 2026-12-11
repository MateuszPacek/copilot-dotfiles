# Software workflow

Read for software work. Shared approval, privacy, glossary, and reporting
controls remain in the personal instructions; do not copy them into each role.

## Roles

| Work | Agent | Output |
|---|---|---|
| Coordination | `Default` | One `/flow` action at a time; status, branches and handoffs |
| Requirements | `requirements-author` | Business, product and technical requirements, models where suitable, and KPI definitions |
| Coding | `coder` | Implementation of approved technical requirements with proportionate, risk-based tests |
| Gates | `verifier` | Independent verification and gate report for the selected layer |

Use the specialist handoffs for requirements, coding and gates. A gate must be
independent of the authoring work; run the Copilot verifier in a fresh chat.
Claude Code runs requirements and coding in the main conversation and the
verifier as a subagent. Do not claim that a visible agent selection changed.

## Coding without /flow

This is the default for coding requests that do not use `/flow`.

- Feature based: split the request into features, each one behaviour that a
  user or administrator can observe (the "Feature" term in
  [feature-workflow.md](feature-workflow.md)). Confirm the list when there is
  more than one. Build one feature at a time as a complete vertical slice, run
  its tests and report before starting the next.
- If the project has a feature-based PRD tree (`PRD-F-NNNN` IDs), name the
  feature IDs each change touches and tag its tests with them. Do not create or
  edit requirement files, branches per layer, gates or workflow state unless
  the user asks.
- TDD off: write the code first, then tests for the feature's observable
  behaviour. Write tests first only when the user asks for TDD.
- Test scope and stop rules follow skill `feature-coding` ("What to test"
  and "Stop rules"): run the existing tests for the touched code, add a test for
  a bug fix or for new logic with real risk, and do not build test
  infrastructure unless asked.

## Requirements and gates

The workflow is business requirements (BR) -> product requirements (PRD) ->
technical requirements (TR) -> code. Requirements work is interview-first and
uses `requirements-authoring` and the existing `req-creator` guidance. Product
models describe behavior independently of implementation choices where a
suitable model can be produced. Technical work includes software design and a
technical specification linked to product requirements and models.

Use stable path-based IDs (`BR-02-02-001`, `KPI-02-02-001`, `TR-02-01-003`)
that follow the BR, KPI and TR folder trees and never reuse a retired ID. New
PRD trees are feature-based (capabilities `PRD-C-02-05`, features
`PRD-F-0042`, requirements `PRD-F-0042-003`, rules `PRD-R-0007`); see
[feature-workflow.md](feature-workflow.md). Existing path-based PRD trees
(`PRD-02-04-02-003`) stay valid until they are converted with
[prd-restructure.md](prd-restructure.md). Requirements link to their parents and children. Acceptance
criteria must be measurable. Each PRD and TR requirement is verified by a
tagged test at the cheapest level that can observe it, by inspection, or by
another requirement's test (`Covered by`). One test may cover several IDs.
Requirements with no verification fail the gate. Tests are proportionate to
risk: see skill `feature-coding` for what to test and when to stop.

| Layer | Gate |
|---|---|
| BR | `gate br`: doc-review passes (no open finding), and each business requirement links to a KPI with a target, measurable pass threshold and data source |
| PRD | Approval (`gate prd`, before code): doc-review passes (no open finding), structure, diagrams, no placeholders, parents, open items done |
| TR | Approval (`gate tr`): the same checks as the PRD approval |
| Code | Verify (`gate verify`, once, before the code PR): the configured test commands pass and every PRD and TR ID in scope meets its verification level |

The verifier checks only the selected layer, records the commit SHA, per-ID
results and evidence in `workflow/gates/`, and updates `workflow/state.md`.
A PASS is valid only for that commit. On failure, return the report and ask
the user before filing an issue. Missing requirements or test commands are
not invented.

## Branches and staged pull requests

Use stacked branches: `feat/<slug>/br` from the default branch,
`feat/<slug>/prd` from BR, `feat/<slug>/tr` from PRD, and
`feat/<slug>/code` from TR. Passing layers use pull requests into their parent
branch. The user merges them bottom-up; agents never merge. PR creation
requires a valid passing gate for the HEAD (approval for PRD and TR; verify for code) and follows `pr_mode` in
`workflow/config.md`.

A second entry point, the feature workflow, starts from a feature request
instead of a BR chapter. A standalone feature uses
`feat/<product>/<feature-name>`; capability work uses a
`feat/<product>/<capability-name>` parent and one feature child per scoped
feature. Implementation and applicable gates are required before merge; see
[feature-workflow.md](feature-workflow.md).

The fix action is optional and user-triggered. It creates a new issue branch,
does not edit requirements, and stops after at most two attempts.

The quick path (`/flow quick`) is for bug fixes and small changes that need no
new or changed requirement. It skips requirement drafting and gates: code, one
regression test for a bug, the test command, then a PR with the test output.
It stops and proposes the full workflow when the change outgrows it.

## Project context and cost

Project requirements, conventions, glossary, workflow state and evidence stay
in the relevant project. Read the state, config, current layer, its parent and
glossary as required by the selected skill. Ask for blank stack, test-command,
PR-mode or issue-label values rather than guessing.

Keep always-on instructions brief and put procedures in on-demand skills.
Instructions guide the model; they are not a security boundary. Tool
restrictions, agent selection, delegation and runtime behavior must be checked
in the intended VS Code or Codespaces environment. Hard gates require branch
protection and required checks.

The optional Claude Code layer installs its project helpers from
`workflow-kit/`. Its hook warns if Anthropic API credentials are present but
cannot block them. Use only the user's approved subscription authentication
route; never place credentials in the repository. The devcontainer snippet is
provided for review and must be merged with existing project settings, not
copied over them.

## Hook diagnostics

The personal `baseline-probe` hook records `sessionStart` and
`userPromptSubmitted` events. Its script stays in the protected personal hooks
folder. It writes one UTF-8 JSONL file per invocation under
`[IO.Path]::GetTempPath()\copilot-hook-diagnostics`, not beside the script.
The runtime's temporary folder must permit writes in the session sandbox.
Do not grant write access to hook code to enable diagnostic records.

Each record contains the event name, UTC recording time, input property names,
and flags for the presence of session and agent identifiers. It does not record
prompt text or identifier values. Unique file names prevent concurrent hook
invocations from appending to the same file. Files remain until temporary-file
cleanup removes them.

A successful invocation writes `{}` to standard output. Invalid input or a
failed file write produces an explicit error and exit code 1. Direct script
tests alone do not verify runtime dispatch.
