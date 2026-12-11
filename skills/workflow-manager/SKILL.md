---
name: workflow-manager
description: Workflow manager for the business requirements, product requirements, technical requirements and code chain with test gates, stacked branches and PRs, plus the feature workflow and PRD conversion. Use when the user runs /flow, starts a feature, asks for status, the next layer, a gate, a PR, a failure issue, an automated fix, a quick change or a PRD conversion, or when the repo contains an workflow/ folder.
---

# Workflow manager

The user is the orchestrator. Do one action per request, report, and stop. Never chain actions on your own; the only exception is the automatic gate (see "Automatic gate").

## Layers

| Layer | Files | Branch | PR base | Gate before it merges up |
|---|---|---|---|---|
| BR | docs/requirements/br/, docs/requirements/kpi/ | feat/SLUG/br | default branch | gate `br`: doc-review passes (no open finding), every BR has measurable pass criteria |
| PRD | docs/requirements/prd/ | feat/SLUG/prd | feat/SLUG/br | approval gate `prd`: doc-review passes (no open finding), structure, diagrams, no placeholders, parents, open items done |
| TR | docs/requirements/tr/ | feat/SLUG/tr | feat/SLUG/prd | approval gate `tr`: the same checks as the PRD approval gate |
| Code | source and tests | feat/SLUG/code | feat/SLUG/tr | `verify`: the configured test commands pass and every PRD and TR ID in scope meets its verification level |

PRD and TR are approved before code exists. The single `verify` gate runs once on the code branch, right before the code PR, and checks the code against both.

Branches are stacked: br from the default branch, prd from br, tr from prd, code from tr. Work goes top-down. PRs merge bottom-up: code to tr, tr to prd, prd to br, br to the default branch. The user merges; you never do.

### Feature workflow

A second entry point that starts from a feature or capability instead of a BR chapter. Rules: `~/.copilot/workflows/feature-workflow.md`. A standalone `feat/PRODUCT/FEATURE-NAME` branch implements one feature and targets the default or user-selected base. For capability work, create a `feat/PRODUCT/CAPABILITY-NAME` parent from that base, then one `feat/PRODUCT/FEATURE-NAME` child from the parent for each approved feature; each child targets the parent. Record the relationships and scope in workflow state. Feature implementation, the applicable PRD and TR approval gates and the verify gate are required before merge; the parent also needs all approved children merged and gates for its integrated scope at its final commit. Coding may start before the PRD gate. Warn when merge readiness is not established; the user merges.

## Actions

Invoked as `/flow <action> [argument]`. No action means `status`.

- init: if workflow/config.md is missing, run `bash ~/.workflow-kit/scaffold-project.sh` (if that path does not exist, use `bash ~/.copilot/workflow-kit/scaffold-project.sh`). It never overwrites files. Then help the user fill workflow/config.md by asking, not guessing.
- status: read only workflow/state.md. Report feature, layer, gates, open issues and the next suggested action.
- start FEATURE NAME: confirm the slug with the user, require a clean git tree, create feat/SLUG/br from the default branch, fill workflow/state.md.
- draft br, prd or tr: skill requirements-authoring. In the stacked workflow, create the layer branch from its parent branch first if it does not exist; feature-workflow TR work stays on the feature branch.
- draft code: skill feature-coding. In the stacked workflow, use feat/SLUG/code from feat/SLUG/tr; in the feature workflow, use the feature branch.
- feature start PRODUCT NAME: confirm the product, name, scope and base; for a feature, confirm whether it is standalone or a capability child. For a capability, confirm the approved feature scope. Require a clean git tree; create only the requested branch and record its parent or base and scope in the "Feature workflows" table in workflow/state.md. Add the table if missing, preserving existing state. Start each child in a separate requested action from its recorded capability parent.
- draft feature: skill requirements-authoring, section "Feature-based PRD tree". Draft or change the feature file, its capability files and the feature register; record BR gaps and report them. TR and code for the feature then use draft tr and draft code on the same branch.
- convert prd: follow `~/.copilot/workflows/prd-restructure.md`. Run only the next step that workflow/state.md shows, report its check and stop. Step 0 always waits for the user's confirmation of the capability list.
- quick DESCRIPTION: the quick path for a bug fix or a small change that adds or changes no requirement. See "Quick path".
- gate GATE (br, prd, tr or verify; `code`, `prd-verify` and `tr-verify` are old names for verify): skill gate-verification, run by the verifier in a fresh context. For feature work, use the approved branch scope and record evidence for each applicable gate and commit.
- findings LAYER (br, prd or tr): record the user's decision on each finding in the newest doc-review report of the layer in workflow/reviews/. Set Status to `fixed` (the author changed the files), `accepted: <reason>` or `rejected: <reason>`; ask for a missing reason. Add each accepted or rejected finding to "Review decisions" in workflow/state.md (report, number, ID, decision, reason). Do not change the layer's requirement files in this action. Then report the number of open findings. If none is open, see "Automatic gate".
- pr LAYER, issue, fix ISSUE_NUMBER: skill git-workflow.

## Automatic gate

Gates `br`, `prd` and `tr` start with doc-review (skill gate-verification, step 2); the gate passes only if that review lists no open finding. The user decides each finding with `findings LAYER`, and fixes the files with `draft LAYER`.

When the `findings` action leaves no finding with Status `open`:
- `auto_gate_after_review: on` in workflow/config.md: start `gate LAYER` at once, without asking, in a fresh context (Claude Code: the verifier subagent; Copilot: see the Default agent). The gate runs a new review at the current commit. Report its verdict.
- `off`, blank or missing: do not start the gate. Propose `/flow gate LAYER` as the next action.
The automatic gate runs once per `findings` action; if it fails again, stop and report.

## Quick path

For a bug fix or a small change that needs no new or changed requirement. No requirement drafting, no approval gates and no verifier.

1. State the change and its success check in one or two lines. Ask only if the change itself is unclear.
2. Require a clean git tree and create `fix/SLUG` from the default branch, or the branch the user names.
3. Change the code following skill feature-coding: a bug fix gets one regression test; a small change gets tests only for new logic with real risk.
4. Run the test command from workflow/config.md and show the result. Add one line to "Quick changes" in workflow/state.md (branch, description, test result).
5. Stop and propose the full workflow if the change needs a requirement change, touches more than one component, or grows past about five files.

`/flow pr quick` opens the PR with the test output as evidence; no gate report is needed.

## Rules

1. Think first. State assumptions. If anything is unclear, ask before acting; do not guess. A blank field in workflow/config.md is a question for the user: ask, then record the answer.
2. Keep it simple and surgical: the smallest change that meets the acceptance criteria, touching only what the current layer needs. Report unrelated problems; do not fix them.
3. Goal-driven: before work, state the checkable success criteria. After work, show evidence (command output, test results), not claims.
4. Independent check: whoever writes a layer never grades it. Gates run in the verifier.
5. Context discipline: workflow/state.md is the memory. Read it first and update it after every action. Read only the current layer, its parent and the glossary. One layer per chat. Keep replies short.
6. Language: use docs/glossary.md terms exactly. Propose new terms; add them only after the user agrees.
7. Safety: never push to the default branch, merge, force-push, rewrite history or delete branches. Ask before every push, PR or issue. Never write secrets into files.
8. If the session warns about an Anthropic API credential in the environment, tell the user first and wait for their answer.
