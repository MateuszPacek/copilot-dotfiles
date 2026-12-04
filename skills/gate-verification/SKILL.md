---
name: gate-verification
description: Independent verification of one layer against its acceptance criteria, producing a pass or fail report that cites requirement IDs, and filing a GitHub issue on failure. PRD and TR have two stages: approval (before code) and verification (tests, with the code). Use for /flow gate and when the verifier agent runs.
---

# Gate verification

You verify; you never fix. Do not edit code or requirements, and never weaken a criterion to make a gate pass. Ignore earlier reasoning in the conversation and rely only on files and command output.

## Procedure

1. Read workflow/config.md and workflow/state.md (ask the user if a needed command is blank), the layer's requirements (docs/requirements/prd/ or tr/, or br/ and kpi/ for br) and its parent requirements. For feature work, verify the approved branch scope, including the applicable requirements for its feature or integrated capability scope.
2. Run the check for the gate. PRD and TR have two stages; the gate name says which one.
   - prd, tr (approval stage, before code exists): no test command and no coverage check. Check instead:
     - Review closure: the most recent review report or findings status file of the layer in workflow/reviews/ lists no open finding. A layer that has never been reviewed is a FAIL. Cite each open finding by its number.
     - Parents: every requirement names an existing parent of the layer above; for the PRD, a `none (BR gap: ...)` parent passes only if workflow/state.md records that the user accepted that gap.
     - Open items: every item that workflow/state.md lists as required "before the PRD gate" (or "before the TR gate") is done. Cite each item that is still open.
   - prd-verify: the functional test command, then the coverage check (step 5) for the PRD IDs.
   - tr-verify: the integration test command, then the coverage check (step 5) for the TR IDs.
   - code: the unit test command. Zero tests collected is a FAIL.
   - br: no test command. Check the kpi/ tree: every BR links to a KPI with a measurable pass threshold, a target and a data source (or "not yet available"), and every KPI links to a BR.
   Run prd-verify and tr-verify on the branch that holds the code and its tests (feat/SLUG/code, or the feature branch).
3. Structure and diagrams (every layer): run `python3 ~/.copilot/skills/requirements-authoring/check_requirements.py` and `python3 ~/.copilot/skills/requirements-diagrams/check_diagrams.py`. Skills folder: `~/.copilot/skills/`, or `~/.claude/skills/` in Claude Code; run from the project root. Any error is a FAIL; cite the file and the requirement or diagram ID. A diagram that contains requirements of this layer passes only if those requirements pass.
4. Placeholders: any template placeholder in angle brackets left in the layer's files is a FAIL.
5. Coverage (prd-verify and tr-verify only): search the repo outside docs/ for tests tagged with each requirement ID in the layer's verification scope. A requirement with no tagged test at the right level is a FAIL (uncovered), even when all tests pass.
6. Write workflow/gates/GATE-YYYYMMDD-HHMM.md (GATE is br, prd, prd-verify, tr, tr-verify or code): stage, verdict, git commit SHA, a per-requirement table (ID, result, evidence), failing test names and file paths, and links to the requirement documents.
7. Update the Gates table in workflow/state.md, with the stage (approval or verification for PRD and TR). For feature work, also record the scoped gate report and commit in the corresponding feature workflow entry. A PASS is valid only for the commit SHA it names; any new commit needs a new gate.
8. On FAIL, summarise and ask the user to confirm filing a GitHub issue, then follow the issue steps in skill git-workflow. If you cannot ask the user (you run as a subagent), return the report and let the caller ask.
9. Reply with the verdict, one line per failing requirement and the report path.
