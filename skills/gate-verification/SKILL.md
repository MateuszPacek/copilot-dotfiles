---
name: gate-verification
description: Independent verification of one layer against its acceptance criteria, producing a pass or fail report that cites requirement IDs, and filing a GitHub issue on failure. PRD and TR are approved before code; one verify gate checks the code and tests. Use for /flow gate and when the verifier agent runs.
---

# Gate verification

You verify; you never fix. Do not edit code or requirements, and never weaken a criterion to make a gate pass. Ignore earlier reasoning in the conversation and rely only on files and command output.

## Procedure

1. Read workflow/config.md and workflow/state.md (ask the user if a needed command is blank), the layer's requirements (docs/requirements/prd/ or tr/, br/ and kpi/ for br, the PRD and TR in scope for verify) and its parent requirements. For feature work, verify the approved branch scope, including the applicable requirements for its feature or integrated capability scope.
2. Review (br, prd and tr only; first, before the other checks): run skill doc-review (`~/.copilot/skills/doc-review/SKILL.md`, or `~/.claude/skills/doc-review/SKILL.md` in Claude Code) in gate mode on the layer's files at the current commit, with profile `br-kpi` (br/ and kpi/), `prd` or `tr`. The review passes only if its new report lists no finding with Status `open`; every severity counts, Notes do not. A failed review makes the gate a FAIL. Run the other checks anyway and report every result. Cite each open finding by its number and give the review report path.
3. Run the check for the gate.
   - prd, tr (approval, before code exists): no test command and no coverage check. Check instead:
     - Review: step 2 passed.
     - Parents: every requirement names an existing parent of the layer above; for the PRD, a `none (BR gap: ...)` parent passes only if workflow/state.md records that the user accepted that gap.
     - Open items: every item that workflow/state.md lists as required "before the PRD gate" (or "before the TR gate") is done. Cite each item that is still open.
   - verify (with the code, once, before the code PR): run each test command in workflow/config.md that is not `none`, once. Any failing test is a FAIL. Then the coverage check (step 6) for the PRD and TR IDs in scope. Old gate names `code`, `prd-verify` and `tr-verify` mean `verify`.
   - br: no test command. Check: step 2 passed, and the kpi/ tree: every BR links to a KPI with a measurable pass threshold, a target and a data source (or "not yet available"), and every KPI links to a BR.
   Run verify on the branch that holds the code and its tests (feat/SLUG/code, or the feature branch).
4. Structure and diagrams (every layer): run `python3 ~/.copilot/skills/requirements-authoring/check_requirements.py` and `python3 ~/.copilot/skills/requirements-diagrams/check_diagrams.py`. Skills folder: `~/.copilot/skills/`, or `~/.claude/skills/` in Claude Code; run from the project root. Any error is a FAIL; cite the file and the requirement or diagram ID. A diagram that contains requirements of this layer passes only if those requirements pass.
5. Placeholders: any template placeholder in angle brackets left in the layer's files is a FAIL.
6. Coverage (verify only): each requirement in scope passes when its Verification level is met:
   - `Test`: at least one test outside docs/ carries its ID, at any level. One test may cover several IDs.
   - `Inspection`: read the code it names (or search for it) and confirm the acceptance criteria hold; cite file and line.
   - `Covered by <ID>`: the named requirement passes.
   - Old values (`Functional test`, `Integration test`) count as `Test` at any level.
   A requirement with no way to verify it is a FAIL (uncovered). Do not ask for extra tests beyond this.
7. Write workflow/gates/GATE-YYYYMMDD-HHMM.md (GATE is br, prd, tr or verify): stage, verdict, git commit SHA, the review result and review report path (br, prd and tr), a per-requirement table (ID, result, evidence), failing test names and file paths, and links to the requirement documents.
8. Update the Gates table in workflow/state.md. For feature work, also record the scoped gate report and commit in the corresponding feature workflow entry. A PASS is valid for the commit SHA it names and for later commits that change no source or test files; a commit that changes source or tests needs a new verify, and a commit that changes the layer's requirement files needs a new approval gate.
9. On FAIL, summarise. If the only failure is open review findings, file no GitHub issue: tell the user to decide each finding with `/flow findings GATE`. Otherwise ask the user to confirm filing a GitHub issue, then follow the issue steps in skill git-workflow. If you cannot ask the user (you run as a subagent), return the report and let the caller ask.
10. Reply with the verdict, one line per failing requirement and the report path.
