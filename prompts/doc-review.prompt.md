---
description: Review files that you name - requirements, architecture, code (files, folders or a git range) or plans - for contradictions, ambiguities and gaps. Read-only for the reviewed files; writes one report.
agent: Default
---

Use the doc-review skill. Scope: ${input:scope:one or more files or folders, or a git range for code, such as docs/requirements/prd/02-game/04-modes docs/diagrams or main..HEAD} Focus: ${input:focus:optional checklist items or topics to check first, such as C or K3 or error handling; leave blank for none}

If the scope is empty, ask for one or more paths or a git range and stop.
