# PRD-C-PP-CC <Capability name>

Template for `_capability.md` in a capability folder `prd/PP-<product>/CC-<capability>/`. Delete these instructions.
A capability is a stable area of a product. It lists its features and holds only requirements that apply to all of them. Rules: `~/.copilot/workflows/feature-workflow.md`.
The title ID uses the product and capability folder numbers. Shared requirements are `PRD-C-PP-CC-RRR`. Delete the example requirement if there is none.

- **Product:** PP <Product name>
- **Purpose:** <one sentence>
- **Features:** <PRD-F-NNNN feature name, PRD-F-NNNN feature name>
- **Interactions:** <table of policy x policy, if needed; otherwise delete this line>

## PRD-C-PP-CC-001 <short title>
- **Statement:** The product shall ...
- **Parent:** <BR ID, or none (BR gap: reason)>
- **Acceptance criteria:**
  - AC1: Given <context>, when <action>, then <observable result>
- **Children:** <TR IDs, or none yet>
- **Verification level:** Test (tag a test at any level with the requirement ID), Inspection, or Covered by <requirement ID>
- **Release:** <first release version, or backlog; delete this line if the project does not plan releases>
- **Status:** draft
