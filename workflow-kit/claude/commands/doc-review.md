---
description: Review files that you name - requirements, architecture, code (files, folders or a git range) or plans - for contradictions, ambiguities and gaps. Read-only for the reviewed files; writes one report.
argument-hint: <paths or git range> [focus: <checklist items or topics>]
---

Use the doc-review skill. Scope and optional focus: $ARGUMENTS

The scope is one or more files or folders, or a git range for code (for example `docs/requirements/prd/02-game/04-modes docs/diagrams` or `main..HEAD`). Text after `focus:` names checklist items or topics to check first (for example `focus: C, K3`).

If the scope is empty, ask for one or more paths or a git range and stop.
