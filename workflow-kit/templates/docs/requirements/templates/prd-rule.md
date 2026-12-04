# <Rule group name>

Template for one file in the rules catalogue `prd/NN-rules/<group-name>.md` (lowercase, no number). Delete these instructions.
A rule is a domain rule that several features or products enforce. Rule IDs `PRD-R-NNNN` are global, frozen and never reused; take the next free number from the feature register `prd/README.md`. Rules: `~/.copilot/workflows/feature-workflow.md`.

## PRD-R-0001 <short title>
- **Statement:** The product shall ...
- **Parent:** <BR ID, or none (BR gap: reason)>
- **Acceptance criteria:**
  - AC1: Given <context>, when <action>, then <observable result>
- **Used by:** <PRD-F-NNNN>
- **Children:** <TR IDs, or none yet>
- **Verification level:** Test (tag a test at any level with the requirement ID), Inspection, or Covered by <requirement ID>
- **Release:** <first release version, or backlog; delete this line if the project does not plan releases>
- **Status:** draft
