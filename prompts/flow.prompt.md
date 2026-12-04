---
description: Workflow manager. Run one step - init, status, start, feature start, draft, convert prd, gate, pr, issue or fix.
agent: Default
---

Run this workflow action: ${input:action:for example status, start my-feature, feature start app deck-rules, draft feature, convert prd, gate prd, gate prd-verify, pr code}

If the action is empty, run status. Follow the workflow-manager skill.
