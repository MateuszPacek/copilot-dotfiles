---
description: Workflow manager. Run one step - init, status, start, feature start, draft, quick, convert prd, gate, findings, pr, issue or fix.
agent: Default
---

Run this workflow action: ${input:action:for example status, start my-feature, feature start app deck-rules, draft feature, convert prd, quick fix login timeout, gate prd, findings prd, gate verify, pr code}

If the action is empty, run status. Follow the workflow-manager skill.
