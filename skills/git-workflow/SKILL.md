---
name: git-workflow
description: Branch, staged pull request, failure issue and automated fix procedures using git and the GitHub CLI. Use for /flow start, quick, pr, issue and fix.
---

# Git, PR and issue procedures

Uses `git` and `gh`. If `gh auth status` fails, tell the user to run `gh auth login` and stop. Ask before every push, PR and issue. Find the default branch with `git symbolic-ref --short refs/remotes/origin/HEAD` (strip the `origin/` prefix); if that fails, ask the user.

## Branches

Names: feat/SLUG/br, feat/SLUG/prd, feat/SLUG/tr, feat/SLUG/code; fix/SLUG for the quick path. Create each from its parent branch with `git switch -c BRANCH PARENT`. Feature workflow: create a standalone feat/PRODUCT/FEATURE-NAME or capability parent feat/PRODUCT/CAPABILITY-NAME from the default branch or the base the user names. Create each capability feature child feat/PRODUCT/FEATURE-NAME from its recorded parent in a separate requested action. A standalone feature or capability parent targets its base; a feature child targets its capability parent. Require a clean working tree first. Push with `git push -u origin BRANCH` after the user agrees.

## Staged PR (`/flow pr LAYER`)

Allowed only when workflow/state.md shows a PASS that is still valid for the branch's HEAD (see skill gate-verification, step 7): the approval gate for prd and tr; the verify gate for code. If not, say so and propose the gate. For `pr quick` (a `fix/` branch from the quick path), the test command must pass at HEAD; show its output instead of a gate report, and use the default branch or the named base as the base.
The base is the PR base from skill workflow-manager. For feature work, check and report merge readiness: each feature must be implemented and its applicable PRD and TR approval gates and its verify gate must pass for its current commit; a capability parent also needs all approved children merged and applicable gates passed for its integrated scope at its final commit. Check implementation and gate evidence from workflow state against the approved scope and current commit; verify each child merge using PR or Git evidence. Cite the evidence and warn explicitly if readiness is not established. These procedural checks do not enforce a merge. Existing PR creation prerequisites apply to draft PRs too. Write the body to a temporary file: requirement IDs covered, gate report path, link to the parent layer or capability parent where applicable. Then run:

`gh pr create --base BASE --head BRANCH --title "[LAYER] FEATURE" --body-file FILE`

Add `--draft` when workflow/config.md says pr_mode is draft, leave it out when ready, and if blank ask and record the answer. Record the PR URL in workflow/state.md. Never merge. For stacked layers, remind the user of the merge order: code to tr, tr to prd, prd to br, br to the default branch. For capability work, remind the user to merge feature children into the parent before merging the parent to its base.

## Failure issue (`/flow issue`)

From the latest failed gate report run:

`gh issue create --title "[gate:LAYER] REQUIREMENT IDS failed" --body-file FILE`

Add `--label` values from issue_labels in workflow/config.md if set. The body lists the failing tests with paths, the requirement IDs, links to the requirement files, the gate report path, the branch and the commit SHA. Record the issue number in workflow/state.md.

## Automated fix (`/flow fix ISSUE_NUMBER`), optional and user-triggered

1. Read the issue and the gate report it names.
2. Create `fix/ISSUE-SLUG` from the failing layer's branch.
3. Fix the smallest cause, following skill test-first-coding. Do not edit requirements to make tests pass.
4. Run the failing tests locally first; re-run the failed gate through the verifier only when they pass. At most 2 gate attempts, then stop and report.
5. On PASS, ask before pushing, then open a PR with the failing layer branch as base and "Refs #ISSUE" in the body. Do not write "Fixes": the base is not the default branch, so the issue would not close.
