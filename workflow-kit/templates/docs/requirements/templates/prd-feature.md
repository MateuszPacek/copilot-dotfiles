# PRD-F-NNNN <Feature name>

Template for one feature file `prd/PP-<product>/CC-<capability>/<feature-name>.md` (lowercase, no number). Delete these instructions.
Take the next free feature number from the feature register `prd/README.md` and add the feature there. Feature numbers are global, frozen and never reused. Rules: `~/.copilot/workflows/feature-workflow.md`.
Requirements are `PRD-F-NNNN-RRR` and are owned by this feature. Reference requirements of other features in `Uses`; never copy them. Delete header lines that do not apply. A composite feature adds `Composed of` and, for variants, `Allowed policies`, and holds only behaviour that none of its parts own.
Diagrams are requirements: see skill requirements-diagrams.

- **Capabilities:** <PRD-C-PP-CC, including the capability folder this file sits in>
- **Purpose:** <one or two sentences on the user value>
- **Parent:** <BR IDs this feature serves>
- **Depends on:** <PRD-F-NNNN or requirement IDs>
- **Uses:** <requirement IDs owned by other features>
- **Composed of:** <PRD-F-NNNN, for a composite feature>
- **Allowed policies:** <axis: PRD-F-NNNN, PRD-F-NNNN, for a composite variant feature>
- **Rules:** <PRD-R-NNNN>
- **Used by variants:** <variant names, if the product has variants>
- **Old IDs:** <path-based IDs, only after a conversion>
- **Status:** draft

## Feature acceptance
- FA1: Given <end-to-end situation>, when <it runs to the end>, then <observable result> and every requirement below held.

## PRD-F-NNNN-001 <short title>
- **Statement:** The product shall ...
- **Parent:** <BR ID, or none (BR gap: reason)>
- **Acceptance criteria:**
  - AC1: Given <context>, when <action>, then <observable result>
- **Children:** <TR IDs, or none yet>
- **Verification level:** Test (tag a test at any level with the requirement ID), Inspection, or Covered by <requirement ID>
- **Release:** <first release version, or backlog; delete this line if the project does not plan releases>
- **Status:** draft
