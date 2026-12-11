#!/usr/bin/env python3
"""Self-test for check_diagrams.py. Run: python3 -I test_check_diagrams.py"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_diagrams import check  # noqa: E402

PRD = """# Product Requirements

## DIA-001 Card handling
- **Layer:** PRD
- **Type:** flowchart
- **Status:** draft

```mermaid
flowchart LR
  LIB["PRD-02-05-001 Card library"]
  SHOP("PRD-02-05-002 Card shop")
  LIB -->|PRD-02-05-003 playable cards| SHOP
```

## PRD-02-05-001 Card library
- **Diagram:** DIA-001

## PRD-02-05-002 Card shop
- **Diagram:** DIA-001

## PRD-02-05-003 Playable cards
- **Diagram:** DIA-001, DIA-002

## PRD-02-05-004 Unrelated
"""

MULTI = """# Turn flow

## DIA-002 Turn
- **Layer:** PRD, TR
- **Type:** sequenceDiagram
- **Status:** draft

```mermaid
sequenceDiagram
  participant C as TR-02-01-001 Client
  participant S as TR-03-01-001 Server
  C->>S: PRD-02-05-003 playable cards
  Note over C,S: notes need no ID
```
"""

TR = """# Technical Requirements

## TR-02-01-001 Client
- **Diagram:** DIA-002

## TR-03-01-001 Server
- **Diagram:** DIA-002
"""


INDEX = """# Diagrams

| ID | Title | Short description |
|---|---|---|
| [DIA-001](../requirements/prd/02-game/05-collection.md#dia-001-card-handling) | Card handling | Cards from library to shop. |
| [DIA-002](DIA-002-turn.md#dia-002-turn) | Turn | One turn between client and server. |
"""


def run(prd=PRD, multi=MULTI, tr=TR, index=INDEX):
    with tempfile.TemporaryDirectory() as d:
        req = Path(d) / "docs" / "requirements"
        (req / "prd" / "02-game").mkdir(parents=True)
        (req / "tr").mkdir()
        (req / "templates").mkdir()
        (Path(d) / "docs" / "diagrams").mkdir()
        (req / "prd" / "02-game" / "05-collection.md").write_text(prd)
        (req / "tr" / "02-client.md").write_text(tr)
        (req / "templates" / "prd-module.md").write_text("## DIA-001 template copy must be ignored\n")
        if index is not None:
            (Path(d) / "docs" / "diagrams" / "README.md").write_text(index)
        if multi:
            (Path(d) / "docs" / "diagrams" / "DIA-002-turn.md").write_text(multi)
        errors, count, _ = check(d)
        return errors, count


class CheckDiagrams(unittest.TestCase):
    def test_feature_based_ids_pass(self):
        new = PRD.replace("PRD-02-05-001", "PRD-F-0042-001").replace("PRD-02-05-002", "PRD-C-02-05-001").replace("PRD-02-05-003", "PRD-R-0007")
        errors, count = run(prd=new, multi=MULTI.replace("PRD-02-05-003", "PRD-R-0007"))
        self.assertEqual(errors, [])
        self.assertEqual(count, 2)

    def test_valid_set_passes(self):
        errors, count = run()
        self.assertEqual(errors, [])
        self.assertEqual(count, 2)

    def test_node_without_id_fails(self):
        errors, _ = run(prd=PRD.replace('"PRD-02-05-002 Card shop"', '"Card shop"'))
        self.assertTrue(any("label must start" in e for e in errors), errors)

    def test_connection_without_label_fails(self):
        errors, _ = run(prd=PRD.replace("-->|PRD-02-05-003 playable cards|", "-->"))
        self.assertTrue(any("unsupported flowchart line" in e for e in errors), errors)

    def test_two_ids_in_one_label_fail(self):
        errors, _ = run(prd=PRD.replace("PRD-02-05-001 Card library", "PRD-02-05-001 PRD-02-05-004 Card library"))
        self.assertTrue(any("exactly one" in e for e in errors), errors)

    def test_missing_back_link_fails(self):
        errors, _ = run(prd=PRD.replace("## PRD-02-05-002 Card shop\n- **Diagram:** DIA-001\n", "## PRD-02-05-002 Card shop\n"))
        self.assertTrue(any("does not list DIA-001" in e for e in errors), errors)

    def test_listed_but_absent_fails(self):
        errors, _ = run(prd=PRD.replace("## PRD-02-05-004 Unrelated\n", "## PRD-02-05-004 Unrelated\n- **Diagram:** DIA-001\n"))
        self.assertTrue(any("does not contain PRD-02-05-004" in e for e in errors), errors)

    def test_unknown_requirement_fails(self):
        errors, _ = run(prd=PRD.replace('"PRD-02-05-002 Card shop"', '"PRD-02-05-099 Card shop"'))
        self.assertTrue(any("PRD-02-05-099 does not exist" in e for e in errors), errors)

    def test_missing_diagram_fails(self):
        errors, _ = run(multi=None)
        self.assertTrue(any("DIA-002, which does not exist" in e for e in errors), errors)

    def test_undefined_node_fails(self):
        errors, _ = run(prd=PRD.replace("|PRD-02-05-003 playable cards| SHOP", "|PRD-02-05-003 playable cards| VAULT"))
        self.assertTrue(any("'VAULT'" in e for e in errors), errors)

    def test_state_diagram_passes(self):
        state = PRD.replace(
            "flowchart LR\n  LIB[\"PRD-02-05-001 Card library\"]\n  SHOP(\"PRD-02-05-002 Card shop\")\n  LIB -->|PRD-02-05-003 playable cards| SHOP",
            "stateDiagram-v2\n  state \"PRD-02-05-001 Card library\" as LIB\n  state \"PRD-02-05-002 Card shop\" as SHOP\n  [*] --> LIB\n  LIB --> SHOP : PRD-02-05-003 playable cards",
        )
        errors, _ = run(prd=state)
        self.assertEqual(errors, [])

    def test_unsupported_type_fails(self):
        errors, _ = run(prd=PRD.replace("flowchart LR", "pie"))
        self.assertTrue(any("unsupported diagram type" in e for e in errors), errors)

    def test_template_placeholders_are_skipped(self):
        tpl = PRD.replace("PRD-02-05-002 Card shop", "PRD-02-05-002 <component name>") + "\n## PRD-02-05-005 Other\n- **Diagram:** <DIA-009 if needed>\n"
        errors, count = run(prd=tpl)
        self.assertEqual(errors, [])
        self.assertEqual(count, 1)

    def test_bidirectional_arrow_is_not_a_placeholder(self):
        errors, _ = run(prd=PRD.replace("LIB -->|", "LIB <-->|"))
        self.assertEqual(errors, [])

    def test_duplicate_diagram_id_fails(self):
        errors, _ = run(multi=MULTI.replace("DIA-002", "DIA-001"), tr=TR.replace("DIA-002", "DIA-001"))
        self.assertTrue(any("defined twice" in e for e in errors), errors)

    def test_diagram_missing_from_index_fails(self):
        errors, _ = run(index=INDEX.replace("| [DIA-002](DIA-002-turn.md#dia-002-turn) | Turn | One turn between client and server. |\n", ""))
        self.assertTrue(any("DIA-002: not listed" in e for e in errors), errors)

    def test_missing_index_file_fails(self):
        errors, _ = run(index=None)
        self.assertTrue(any("README.md: missing" in e for e in errors), errors)

    def test_index_row_for_unknown_diagram_fails(self):
        errors, _ = run(index=INDEX + "| [DIA-009](DIA-009-x.md#dia-009-x) | X | Unknown. |\n")
        self.assertTrue(any("DIA-009 is listed but does not exist" in e for e in errors), errors)

    def test_index_link_to_wrong_file_fails(self):
        errors, _ = run(index=INDEX.replace("(DIA-002-turn.md#", "(DIA-002-old.md#"))
        self.assertTrue(any("link points to" in e for e in errors), errors)

    def test_index_link_to_wrong_section_fails(self):
        errors, _ = run(index=INDEX.replace("#dia-001-card-handling", "#dia-001-cards"))
        self.assertTrue(any("does not match the section heading" in e for e in errors), errors)

    def test_index_row_listed_twice_fails(self):
        errors, _ = run(index=INDEX + "| [DIA-002](DIA-002-turn.md#dia-002-turn) | Turn | Again. |\n")
        self.assertTrue(any("listed twice" in e for e in errors), errors)

    def test_no_diagrams_needs_no_index(self):
        errors, count = run(prd="# Product Requirements\n\n## PRD-02-05-004 Unrelated\n", multi=None, tr="# TR\n", index=None)
        self.assertEqual(errors, [])
        self.assertEqual(count, 0)


if __name__ == "__main__":
    unittest.main(verbosity=1)
