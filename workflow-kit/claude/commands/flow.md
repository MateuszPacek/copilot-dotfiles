---
description: Workflow manager. Run one step - init, status, start, feature start, draft, quick, convert prd, gate, findings, pr, issue or fix.
argument-hint: <action> [layer | feature name | product and name | issue number]
---

Use the workflow-manager skill. Run this action and then stop: $ARGUMENTS

If the action is empty, run status.
- draft br, prd or tr: follow requirements-authoring in the main conversation because the interview needs the user.
- draft feature: follow requirements-authoring (section "Feature-based PRD tree") in the main conversation.
- feature start, convert prd: follow workflow-manager in the main conversation; convert prd runs one step and stops.
- draft code, quick: follow feature-coding in the main conversation (quick: see "Quick path" in workflow-manager).
- gate GATE (br, prd, tr, verify): delegate to the verifier subagent, relay its verdict, then ask before filing an issue. Gates br, prd and tr start with doc-review and fail on any open finding.
- findings LAYER (br, prd, tr): follow workflow-manager in the main conversation. If no finding is open and `auto_gate_after_review` is `on`, delegate `gate LAYER` to the verifier subagent without asking (see "Automatic gate").
- pr, issue, fix: follow git-workflow.
