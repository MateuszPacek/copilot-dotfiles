---
name: file-consistency-review
description: Review a user-specified file for consistency and completeness against its stated intent, relevant context and applicable terminology.
---

# File consistency and completeness review

Use this skill when the user asks for a consistency or completeness review of
a specified file. It is not a request to edit the file, implement a design,
perform a security audit or approve a formal requirements gate.

## Procedure

1. Establish the target file, review scope and intended outcome from the
   user's request and approved context. If the target or intended outcome is
   unclear and cannot be determined from available evidence, ask the user.
2. Read the current saved file. Read only the relevant portions of supporting
   sources needed for comparison, such as an agreed request, referenced
   architecture or applicable glossary. Respect access restrictions and do
   not send private content to an external service.
3. Separate confirmed intent and facts from proposals, assumptions and
   unresolved decisions. Do not treat a draft, diagram or older version as
   approved intent without evidence.
4. Review the file against the confirmed scope:
   - Find contradictions, inconsistent terminology, conflicting statements
     and mismatches between diagrams, text and relevant source documents.
   - Check that the requested elements and their relevant relationships,
     inputs, outputs, conditions and exceptions are represented at the
     requested level of detail.
   - Check handling of meaningful boundary cases when the stated intent
     requires them, such as missing input, intentionally skipped steps,
     failures and output disposition.
   - Identify important missing information as an open decision when the
     intended behavior is not established. Do not invent detailed behavior or
     require implementation choices outside the review scope.
5. Report substantive findings first. For each, cite the affected file and
   line, describe the inconsistency or gap and its practical impact, and
   distinguish a confirmed contradiction from an unresolved decision. Include
   a second source citation when a comparison depends on it.
6. Summarize checks as pass, fail or not checked, with evidence or the reason.
   If no findings are identified, say so and state any meaningful limits.
   Never claim complete coverage, rendered diagrams or working behavior
   without the corresponding evidence.

## Example

If a document says an optional step is intentionally skipped, but also says
every unexecuted step fails without explaining the exception, report the
conflict and cite both statements. Ask which rule applies instead of choosing
one or silently rewriting the document.

If a diagram omits an internal algorithm that the user explicitly deferred,
do not report its absence as a defect. If the stated intent requires an output
to reach a user but the document does not show where it goes, report that as
an unresolved output path.
