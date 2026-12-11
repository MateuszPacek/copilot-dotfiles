#!/usr/bin/env python3
"""Self-test for check_requirements.py. Run: python3 -I test_check_requirements.py"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_requirements import check  # noqa: E402


def brq(rid, kpis):
    return f"## {rid} Title\n- **Statement:** The studio shall work.\n- **KPI:** {kpis}\n"


def kpi(kid, br):
    return f"## {kid} Title\n- **Business requirement:** {br}\n"


def req(rid, parent="BR-02-01-001", extra=""):
    return f"## {rid} Title\n- **Statement:** The product shall work.\n- **Parent:** {parent}\n{extra}\n"


VALID = {
    "br/01-general.md": "# General\n\n### Context\n",
    "br/02-common/_index.md": "# Common\n",
    "br/02-common/01-product.md": brq("BR-02-01-001", "KPI-02-01-001") + brq("BR-02-01-002", "KPI-02-01-002, KPI-02-01-003"),
    "br/03-scope-a/02-finance.md": brq("BR-03-02-001", "KPI-03-02-001"),
    "kpi/02-common/01-product.md": kpi("KPI-02-01-001", "BR-02-01-001") + kpi("KPI-02-01-002", "BR-02-01-002 AC1") + kpi("KPI-02-01-003", "BR-02-01-002 AC2"),
    "kpi/03-scope-a/02-finance.md": kpi("KPI-03-02-001", "BR-03-02-001"),
    "prd/01-general.md": req("PRD-01-001", extra="- **Connects:** 02-03, 03-01\n"),
    "prd/02-app/_index.md": req("PRD-02-001", extra="- **Connects:** 02-01, 02-03\n"),
    "prd/02-app/01-account.md": req("PRD-02-01-001") + req("PRD-02-01-002", "BR-03-02-001"),
    "prd/02-app/03-reports.md": req("PRD-02-03-001"),
    "prd/02-app/04-modes/_index.md": req("PRD-02-04-001", extra="- **Connects:** 02-04-01, 02-04-02\n"),
    "prd/02-app/04-modes/01-advanced.md": req("PRD-02-04-01-001"),
    "prd/02-app/04-modes/02-basic.md": "# Basic\n\n## DIA-001 Flow\n\n" + req("PRD-02-04-02-001") + req("PRD-02-04-02-002") + req("PRD-02-04-02-003"),
    "prd/03-admin/01-dashboard.md": req("PRD-03-01-001"),
    "prd/README.md": "## Not checked\n",
    "tr/02-client/01-ui.md": req("TR-02-01-001", "PRD-02-04-02-003"),
}


def run(changes=None, remove=()):
    files = dict(VALID)
    files.update(changes or {})
    for r in remove:
        files.pop(r)
    with tempfile.TemporaryDirectory() as d:
        base = Path(d) / "docs" / "requirements"
        base.mkdir(parents=True)
        for rel, text in files.items():
            p = base / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
        return check(d)


class CheckRequirements(unittest.TestCase):
    def has(self, errors, text):
        self.assertTrue(any(text in e for e in errors), errors)

    def test_valid_tree_passes(self):
        errors, counts = run()
        self.assertEqual(errors, [])
        self.assertEqual(counts, {"BR": 3, "KPI": 4, "PRD": 11, "TR": 1})

    def test_id_must_match_location(self):
        errors, _ = run({"prd/02-app/04-modes/01-advanced.md": req("PRD-02-04-02-009")})
        self.has(errors, "does not match its location")

    def test_index_takes_folder_number(self):
        errors, _ = run({"prd/02-app/04-modes/_index.md": req("PRD-02-04-01-001", extra="- **Connects:** 02-04-01, 02-04-02\n")})
        self.has(errors, "does not match its location")

    def test_bad_name_fails(self):
        errors, _ = run({"prd/02-app/Shop.md": req("PRD-02-05-001")})
        self.has(errors, "name must be NN-lowercase-name")

    def test_duplicate_number_fails(self):
        errors, _ = run({"prd/02-app/01-profile.md": req("PRD-02-01-009")})
        self.has(errors, "number 01 is already used")

    def test_root_01_reserved_for_general(self):
        errors, _ = run({"prd/01-other.md": req("PRD-01-001")}, remove=["prd/01-general.md"])
        self.has(errors, "reserved for 01-general.md")

    def test_root_index_fails(self):
        errors, _ = run({"prd/_index.md": req("PRD-01-002")})
        self.has(errors, "no _index.md at the layer root")

    def test_interface_in_module_file_fails(self):
        errors, _ = run({"prd/02-app/04-modes/01-advanced.md": req("PRD-02-04-01-001", extra="- **Connects:** 02-04-01, 02-04-02\n")})
        self.has(errors, "belongs in the chapter with IDs PRD-02-04-NNN")

    def test_cross_product_interface_goes_to_general(self):
        errors, _ = run({"prd/02-app/_index.md": req("PRD-02-001", extra="- **Connects:** 02-03, 03-01\n")})
        self.has(errors, "belongs in the chapter with IDs PRD-01-NNN")

    def test_unknown_module_fails(self):
        errors, _ = run({"prd/02-app/_index.md": req("PRD-02-001", extra="- **Connects:** 02-01, 02-09\n")})
        self.has(errors, "do not exist: 02-09")

    def test_duplicate_id_fails(self):
        errors, _ = run({"prd/02-app/03-reports.md": req("PRD-02-03-001") + req("PRD-02-03-001")})
        self.has(errors, "defined twice")

    def test_missing_parent_fails(self):
        errors, _ = run({"prd/02-app/03-reports.md": "## PRD-02-03-001 Title\n- **Statement:** x\n"})
        self.has(errors, "has no Parent field")

    def test_unknown_parent_fails(self):
        errors, _ = run({"tr/02-client/01-ui.md": req("TR-02-01-001", "PRD-02-04-02-099")})
        self.has(errors, "Parent PRD-02-04-02-099 does not exist")

    def test_wrong_parent_layer_fails(self):
        errors, _ = run({"tr/02-client/01-ui.md": req("TR-02-01-001", "BR-02-01-001")})
        self.has(errors, "Parent must name a PRD requirement")

    def test_unknown_br_parent_fails(self):
        errors, _ = run({"prd/02-app/03-reports.md": req("PRD-02-03-001", "BR-02-01-099")})
        self.has(errors, "Parent BR-02-01-099 does not exist")

    def test_br_id_must_match_location(self):
        errors, _ = run({"br/03-scope-a/02-finance.md": brq("BR-04-02-001", "KPI-03-02-001")})
        self.has(errors, "does not match its location")

    def test_br_without_kpi_field_fails(self):
        errors, _ = run({"br/03-scope-a/02-finance.md": "## BR-03-02-001 Title\n- **Statement:** x\n"})
        self.has(errors, "has no KPI field")

    def test_br_unknown_kpi_fails(self):
        errors, _ = run({"br/03-scope-a/02-finance.md": brq("BR-03-02-001", "KPI-03-02-001, KPI-03-02-009")})
        self.has(errors, "KPI KPI-03-02-009 does not exist")

    def test_kpi_must_mirror_br_file(self):
        errors, _ = run({"kpi/03-scope-a/02-finance.md": kpi("KPI-03-02-001", "BR-02-01-001")})
        self.has(errors, "belongs in the KPI file that mirrors BR-02-01-001")

    def test_kpi_must_be_listed_by_br(self):
        errors, _ = run({"kpi/02-common/01-product.md": kpi("KPI-02-01-001", "BR-02-01-001") + kpi("KPI-02-01-002", "BR-02-01-002") + kpi("KPI-02-01-003", "BR-02-01-002") + kpi("KPI-02-01-004", "BR-02-01-001")})
        self.has(errors, "KPI-02-01-004 is not listed in the KPI field of BR-02-01-001")

    def test_kpi_unknown_br_fails(self):
        errors, _ = run({"kpi/03-scope-a/02-finance.md": kpi("KPI-03-02-001", "BR-03-02-007")})
        self.has(errors, "Business requirement BR-03-02-007 does not exist")

    def test_other_heading_fails(self):
        errors, _ = run({"prd/02-app/03-reports.md": "## Notes\n" + req("PRD-02-03-001")})
        self.has(errors, "is not a requirement ID")


VALUES = "# Values\n\n| ID | Name | Value | Unit |\n|---|---|---|---|\n| VAL-02-01-001 | Launch date | 31 March 2027 | date |\n"
VALUE_USE = brq("BR-02-01-001", "KPI-02-01-001") + "  - AC1: Available on or before [VAL-02-01-001: 31 March 2027]; see `[VAL-ID: value]`.\n" + brq("BR-02-01-002", "KPI-02-01-002, KPI-02-01-003")
WITH_VALUES = {"kpi/values.md": VALUES, "br/02-common/01-product.md": VALUE_USE}


def target(text):
    return {**WITH_VALUES, "kpi/03-scope-a/02-finance.md": kpi("KPI-03-02-001", "BR-03-02-001") + f"- **Target:** {text}\n"}


class CheckValues(unittest.TestCase):
    def has(self, errors, text):
        self.assertTrue(any(text in e for e in errors), errors)

    def test_values_file_passes_and_counts(self):
        errors, counts = run(WITH_VALUES)
        self.assertEqual(errors, [])
        self.assertEqual(counts["VAL"], 1)

    def test_no_values_file_adds_no_count(self):
        _, counts = run()
        self.assertNotIn("VAL", counts)

    def test_value_mismatch_fails(self):
        errors, _ = run(target("[VAL-02-01-001: 30 March 2027]"))
        self.has(errors, "does not match the value in values.md")

    def test_unknown_value_fails(self):
        errors, _ = run(target("[VAL-02-01-009: 5]"))
        self.has(errors, "value VAL-02-01-009 does not exist")

    def test_unused_value_fails(self):
        errors, _ = run({**WITH_VALUES, "kpi/values.md": VALUES + "| VAL-03-02-001 | Spare | 5 | count |\n"})
        self.has(errors, "VAL-03-02-001 is not used")

    def test_loose_value_reference_fails(self):
        errors, _ = run(target("VAL-02-01-001"))
        self.has(errors, "without the form [VAL-ID: value]")

    def test_duplicate_value_fails(self):
        errors, _ = run({**WITH_VALUES, "kpi/values.md": VALUES + "| VAL-02-01-001 | Again | 31 March 2027 | date |\n"})
        self.has(errors, "VAL-02-01-001 is defined twice")

    def test_bad_value_id_fails(self):
        errors, _ = run({**WITH_VALUES, "kpi/values.md": VALUES + "| VAL-2-1 | Bad | 1 | count |\n"})
        self.has(errors, "is not a value ID")

    def test_reference_without_values_file_fails(self):
        errors, _ = run({"br/02-common/01-product.md": VALUE_USE})
        self.has(errors, "references values, but")


def capability(cid, features, extra=""):
    return f"# {cid} Deck selection\n- **Product:** 05 Game\n- **Features:** {features}\n\n{extra}"


def feature(fid, caps, head="", body=""):
    return f"# {fid} Feature\n- **Capabilities:** {caps}\n- **Parent:** BR-02-01-001\n{head}\n{body}"


# A feature-based product (05) next to the path-based products, as during a conversion.
FEATURE_TREE = {
    "prd/README.md": "# Feature register\n\n| PRD-F-0001 | PRD-F-0002 | PRD-F-0003 |\n",
    "prd/id-map.md": "| Old | New |\n|---|---|\n| PRD-02-03-001 | PRD-F-0001-001 |\n",
    "prd/05-game/variants.md": "# Variants\n\n## Ranked\n- Deck rule: PRD-F-0001\n",
    "prd/05-game/01-decks/_capability.md": capability("PRD-C-05-01", "PRD-F-0001, PRD-F-0002", req("PRD-C-05-01-001")),
    "prd/05-game/01-decks/single-deck.md": feature("PRD-F-0001", "PRD-C-05-01", body="## Feature acceptance\n- FA1: x\n\n" + req("PRD-F-0001-001") + req("PRD-F-0001-002", "none (BR gap: to be raised)")),
    "prd/05-game/01-decks/conquest.md": feature("PRD-F-0002", "PRD-C-05-01, PRD-C-05-02", "- **Depends on:** PRD-F-0001, PRD-C-05-01-001\n- **Rules:** PRD-R-0001\n", req("PRD-F-0002-001", extra="- **Uses:** PRD-F-0001-001\n")),
    "prd/05-game/02-competition/_capability.md": capability("PRD-C-05-02", "PRD-F-0002, PRD-F-0003"),
    "prd/05-game/02-competition/tournament.md": feature("PRD-F-0003", "PRD-C-05-02", "- **Composed of:** PRD-F-0002\n", req("PRD-F-0003-001")),
    "prd/06-rules/factions.md": req("PRD-R-0001"),
    "tr/02-client/02-api.md": req("TR-02-02-001", "PRD-F-0003-001") + req("TR-02-02-002", "PRD-R-0001"),
}


def run_features(changes=None, remove=()):
    files = dict(FEATURE_TREE)
    files.update(changes or {})
    for r in remove:
        files.pop(r)
    return run(files)


class CheckFeatureTree(unittest.TestCase):
    def has(self, errors, text):
        self.assertTrue(any(text in e for e in errors), errors)

    def test_mixed_tree_passes(self):
        errors, counts = run_features()
        self.assertEqual(errors, [])
        self.assertEqual(counts["PRD"], 11 + 6)
        self.assertEqual(counts["TR"], 3)

    def test_capability_id_follows_folder(self):
        errors, _ = run_features({"prd/05-game/01-decks/_capability.md": capability("PRD-C-05-09", "PRD-F-0001, PRD-F-0002")})
        self.has(errors, "title must start with PRD-C-05-01")

    def test_capability_folder_depth(self):
        errors, _ = run_features({"prd/05-game/01-decks/03-deep/_capability.md": capability("PRD-C-05-01-03", "")})
        self.has(errors, "sits directly in a product folder")

    def test_feature_needs_id_title(self):
        errors, _ = run_features({"prd/05-game/01-decks/single-deck.md": "# Single deck\n- **Capabilities:** PRD-C-05-01\n"})
        self.has(errors, "title must start with a feature ID")

    def test_feature_id_unique_across_repo(self):
        errors, _ = run_features({"prd/05-game/02-competition/ladder.md": feature("PRD-F-0001", "PRD-C-05-02")})
        self.has(errors, "PRD-F-0001 is defined twice")

    def test_requirement_must_belong_to_feature(self):
        errors, _ = run_features({"prd/05-game/02-competition/tournament.md": feature("PRD-F-0003", "PRD-C-05-02", body=req("PRD-F-0009-001"))})
        self.has(errors, "is not a requirement ID (PRD-F-0003-NNN)")

    def test_feature_must_name_its_home_capability(self):
        errors, _ = run_features({"prd/05-game/02-competition/tournament.md": feature("PRD-F-0003", "PRD-C-05-01", body=req("PRD-F-0003-001"))})
        self.has(errors, "sits in PRD-C-05-02 but does not name it")

    def test_capability_and_feature_must_list_each_other(self):
        errors, _ = run_features({"prd/05-game/02-competition/_capability.md": capability("PRD-C-05-02", "PRD-F-0003")})
        self.has(errors, "PRD-F-0002 names PRD-C-05-02, but PRD-C-05-02 does not list PRD-F-0002")

    def test_capability_lists_unknown_feature(self):
        errors, _ = run_features({"prd/05-game/02-competition/_capability.md": capability("PRD-C-05-02", "PRD-F-0002, PRD-F-0003, PRD-F-0099")})
        self.has(errors, "names PRD-F-0099, which does not exist")

    def test_unknown_link_fails(self):
        errors, _ = run_features({"prd/05-game/01-decks/conquest.md": feature("PRD-F-0002", "PRD-C-05-01, PRD-C-05-02", "- **Rules:** PRD-R-0042\n", req("PRD-F-0002-001"))})
        self.has(errors, "Rules names PRD-R-0042, which does not exist")

    def test_unknown_uses_fails(self):
        errors, _ = run_features({"prd/05-game/02-competition/tournament.md": feature("PRD-F-0003", "PRD-C-05-02", body=req("PRD-F-0003-001", extra="- **Uses:** PRD-F-0001-009\n"))})
        self.has(errors, "Uses PRD-F-0001-009, which does not exist")

    def test_feature_missing_from_register(self):
        errors, _ = run_features({"prd/README.md": "| PRD-F-0001 | PRD-F-0002 |\n"})
        self.has(errors, "PRD-F-0003 is not listed in the feature register")

    def test_variant_names_unknown_feature(self):
        errors, _ = run_features({"prd/05-game/variants.md": "- PRD-F-0077\n"})
        self.has(errors, "names PRD-F-0077, which does not exist")

    def test_rule_heading_format(self):
        errors, _ = run_features({"prd/06-rules/factions.md": req("PRD-R-01")})
        self.has(errors, "is not a requirement ID (PRD-R-NNNN)")

    def test_tr_parent_new_id_unknown(self):
        errors, _ = run_features({"tr/02-client/02-api.md": req("TR-02-02-001", "PRD-F-0003-009")})
        self.has(errors, "Parent PRD-F-0003-009 does not exist")

    def test_feature_requirement_needs_parent(self):
        errors, _ = run_features({"prd/05-game/02-competition/tournament.md": feature("PRD-F-0003", "PRD-C-05-02", body="## PRD-F-0003-001 Title\n- **Statement:** x\n")})
        self.has(errors, "PRD-F-0003-001 has no Parent field")

    def test_unnumbered_file_outside_capability_fails(self):
        errors, _ = run_features({"prd/02-app/notes.md": req("PRD-02-09-001")})
        self.has(errors, "name must be NN-lowercase-name")

    def test_tbd_without_owner_fails(self):
        errors, _ = run({"prd/02-app/03-reports.md": req("PRD-02-03-001", extra="- **Acceptance criteria:** AC1 response time TBD\n")})
        self.has(errors, "PRD-02-03-001 Acceptance criteria has an open placeholder 'TBD' without an owner")

    def test_angle_placeholder_without_owner_fails(self):
        errors, _ = run({"tr/02-client/01-ui.md": req("TR-02-01-001", "<PRD parent>")})
        self.has(errors, "TR-02-01-001 Parent has an open placeholder '<PRD parent>' without an owner")

    def test_todo_and_question_marks_fail(self):
        errors, _ = run({"br/02-common/01-product.md": brq("BR-02-01-001", "KPI-02-01-001") + brq("BR-02-01-002", "KPI-02-01-002, KPI-02-01-003").replace("shall work.", "shall work ???.").replace("KPI-02-01-003", "KPI-02-01-003 TODO", 1)})
        self.has(errors, "BR-02-01-002 Statement has an open placeholder '???'")
        self.has(errors, "BR-02-01-002 KPI has an open placeholder 'TODO'")

    def test_placeholder_with_owner_passes(self):
        errors, _ = run({"prd/02-app/03-reports.md": req("PRD-02-03-001", extra="- **Acceptance criteria:** AC1 response time TBD (owner: PO)\n")})
        self.assertEqual(errors, [])

    def test_placeholder_in_inline_code_passes(self):
        errors, _ = run({"tr/02-client/01-ui.md": req("TR-02-01-001", "PRD-02-04-02-003", extra="- **Statement:** The API returns `List<Item>`.\n")})
        self.assertEqual(errors, [])

    def test_placeholder_outside_field_passes(self):
        errors, _ = run({"prd/02-app/03-reports.md": req("PRD-02-03-001") + "Notes: TBD by the team.\n"})
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=1)
