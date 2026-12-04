---
name: test-first-coding
description: Implementation of technical requirements or features, code first, with proportionate, risk-based tests tagged by requirement ID. Use for /flow draft code, /flow quick, /flow fix and for coding without /flow.
---

# Solution coding

The goal is working, well-designed code. Tests are a tool to reach it, not the output. Write the fewest tests that give real confidence.

## Procedure

Without `/flow`, skip this procedure: work feature by feature as in "Coding without /flow" in `~/.copilot/workflows/software-workflow.md`, and apply "What to test" and "Stop rules" below.

1. Read workflow/state.md, workflow/config.md (stack and test commands; ask if blank) and the TR chapter files in docs/requirements/tr/ that you implement. Read PRD chapter files in docs/requirements/prd/ only for the PRD IDs that your TRs link to.
2. Confirm with the user which TR IDs are in scope. Work on one TR at a time, smallest vertical slice first.
3. Design first: read the code you will touch and decide the shape of the change. TDD is off by default: write the code, then the tests for its behaviour. Write tests first only when the user asks for TDD.
4. Test scope (see "What to test"). Before writing tests, list them in one short line each with the IDs they cover. Ask the user only if the list has more than one test per acceptance criterion.
5. Tag each test with the requirement IDs it verifies, in its name or a comment, for example `TR-02-01-003`. One test can carry several IDs. A requirement whose Verification level is `Inspection` or `Covered by <ID>` needs no test of its own.
6. Do not edit requirement files during the code action. If a requirement is wrong or untestable, stop and tell the user: in the stacked workflow the fix belongs on that requirement's own branch; in the feature workflow it belongs in a separate requirements action on the same feature branch.
7. Run the tests you wrote and the existing tests for the code you touched, and show the result. Update workflow/state.md; for feature work, record the feature IDs and implementation evidence, including source and test paths. Propose the `verify` gate; do not run it.

## What to test

- One test per acceptance criterion, at the cheapest level that can observe it: a unit test if the behaviour lives in one module, an integration test if it needs a real boundary (database, file system, another component), a functional test only for a user-visible flow that no lower level can show.
- Do not test the same behaviour at several levels.
- Add extra unit tests only for logic with real risk: branching, calculations, parsing, state changes, error handling. Do not test getters, setters, configuration, generated code, simple glue, or framework and library behaviour.
- Prefer real objects and in-memory fakes over mocks. Do not assert on calls between internal objects.
- A bug fix gets one regression test that fails without the fix.

## Stop rules

Stop and report to the user, with what you tried, when:

- a test needs more than three mocks or stubs, or new test infrastructure (a harness, a container, a fixture framework, a test server);
- the same test still fails after three attempts to fix the code or the test;
- the only way to test something is to change production code for testability alone;
- you have written more tests than acceptance criteria in scope and want to add more.

Never delete, skip or weaken a failing test to get green. Never write tests for test helpers.
