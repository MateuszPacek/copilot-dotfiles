# Workflow guide

The workflow is business requirements (BR) -> product requirements (PRD) ->
technical requirements (TR) -> code. PRD and TR are approved before code; one
`verify` gate checks the code before its PR. Use `/flow <action>` for one action
at a time. For a bug fix or a small change that needs no requirement change,
use `/flow quick <description>`: code, a regression test, the test command, a PR.

## Copilot

Use `Default` as the coordinator. It hands requirements work to
`requirements-author`, implementation to `coder`, and independent gates to
`verifier`. The verifier must use a fresh chat for an independent gate. The
`prompts/flow.prompt.md` file provides `/flow`; if it is not listed, configure
`chat.promptFilesLocations` for `~/.copilot/prompts`.
`prompts/doc-review.prompt.md` provides `/doc-review <paths>`: a read-only
consistency and completeness review of the requirements, architecture, code
(files, folders or a git range such as `main..HEAD`) or plan files you name,
with an optional focus. It gives a result for every checklist item and writes
one report to `workflow/reviews/`, named with the profiles it covers. In Claude Code the same
command is installed with the workflow kit.

Gates `br`, `prd` and `tr` start with doc-review on the layer and pass only if
that review lists no open finding. Decide each finding with
`/flow findings <layer>`: `fixed`, `accepted: <reason>` or `rejected: <reason>`.
Accepted and rejected findings are recorded in `workflow/state.md` and are not
raised again. With `auto_gate_after_review: on` in `workflow/config.md`, the
gate starts again by itself when the last open finding is closed (Claude Code:
verifier subagent; Copilot: verifier as a subagent if the subagent tool is
available, otherwise the gate handoff). Default is `off`.

## Claude Code

In a Codespace, run `bash ~/.copilot/workflow-kit/install-claude.sh`. It
installs the Claude-specific files and copies project helpers to
`~/.workflow-kit`. Claude requirements and coding run in the main conversation;
the verifier runs as a subagent. Claude authentication must use the user's
subscription route. The session-start hook warns about API credentials but
does not block them. Never store credentials in the repository.

## Project workflow

Run `/flow init` or `bash ~/.workflow-kit/scaffold-project.sh` from the project
root. The scaffold creates `workflow/state.md`, `workflow/config.md`,
`workflow/gates/`, `docs/glossary.md`, the requirements tree READMEs
(`docs/requirements/br/`, `kpi/`, `prd/`, `tr/`), the diagram index
`docs/diagrams/README.md` and the chapter templates in
`docs/requirements/templates/`, without overwriting existing files.

Create stacked branches in order:

| Layer | Branch | Parent branch | Gate |
|---|---|---|---|
| BR | `feat/<slug>/br` | default branch | doc-review passes (no open finding), and each BR links to a KPI with a measurable target, pass threshold and data source |
| PRD | `feat/<slug>/prd` | `feat/<slug>/br` | Approval: doc-review passes (no open finding), structure, diagrams, no placeholders, parents, open items done |
| TR | `feat/<slug>/tr` | `feat/<slug>/prd` | Approval: the same checks as the PRD approval |
| Code | `feat/<slug>/code` | `feat/<slug>/tr` | Verify: the configured tests pass and every PRD and TR ID meets its verification level (a tagged test at any level, inspection, or covered by another ID) |

PRD trees are feature-based: products, capabilities, features, requirements
and AC, with a rules catalogue and, for products with variants, a variant
catalogue. See [workflows/feature-workflow.md](workflows/feature-workflow.md).
Start work on one feature or capability with `/flow feature start <product>
<name>` and draft it with `/flow draft feature`. Convert an existing
path-based PRD tree with `/flow convert prd`, one step per call
([workflows/prd-restructure.md](workflows/prd-restructure.md)).

Passing layers use staged pull requests into their parent branch. The user
merges pull requests bottom-up; agents never merge. A failed gate produces a
report. Ask before filing an issue. A gate result is valid only for its
recorded commit.

The stack and test commands are project-specific. Fill in
`workflow/config.md`; blank values must be asked, not guessed. A dashboard is
separate work and is built only when requested. Instructions guide the model;
they are not an enforcement boundary. Hard gates require repository branch
protection and required checks.
