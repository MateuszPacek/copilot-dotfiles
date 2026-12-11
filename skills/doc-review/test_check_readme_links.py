#!/usr/bin/env python3
"""Self-test for check_readme_links.py. Run: python3 -I test_check_readme_links.py"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_readme_links import check, slug  # noqa: E402

GUIDE = """# Guide

## Feature register

## Feature register

```markdown
## Not a heading
```
"""


class CheckReadmeLinks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "docs" / "sub").mkdir(parents=True)
        (self.root / "docs" / "guide.md").write_text(GUIDE, encoding="utf-8")
        (self.root / "install.sh").write_text("", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_on(self, text, where="README.md"):
        path = self.root / where
        path.write_text(text, encoding="utf-8")
        return check(self.root)[1]

    def test_valid_links_pass(self):
        text = ("See [guide](docs/guide.md#feature-register), [again](docs/guide.md#feature-register-1),\n"
                "[folder](docs/sub/), [site](https://example.com), [top](#readme) and [ref].\n\n"
                "# Readme\n\n[ref]: docs/guide.md\n")
        self.assertEqual(self.run_on(text), [])

    def test_code_and_plain_mentions_fail(self):
        errors = self.run_on("Run `install.sh`, read docs/guide.md and `docs/sub`.\n")
        self.assertEqual(len(errors), 3, errors)
        self.assertIn("link it: install.sh", errors[0])
        self.assertIn("link it: docs/sub/", errors[1])
        self.assertIn("link it: docs/guide.md", errors[2])

    def test_mention_resolves_from_parent_folder(self):
        errors = self.run_on("Interfaces are in `docs/guide.md`.\n", "docs/sub/README.md")
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("link it: ../guide.md", errors[0])

    def test_outside_and_missing_mentions_skipped(self):
        text = ("Uses `~/.copilot/skills/x.md`, `/etc/hosts`, `missing.md`, skill `doc-review`,\n"
                "`docs/*.md`, `<path>`, `PRD-F-0001` and example br/02-common/02-finance.md.\n"
                "```\ninstall.sh docs/guide.md\n```\n")
        self.assertEqual(self.run_on(text), [])

    def test_code_inside_link_text_passes(self):
        self.assertEqual(self.run_on("Run [`install.sh`](install.sh).\n"), [])

    def test_broken_links_fail(self):
        text = ("[a](missing.md) [b](docs/guide.md#nope) [c](docs/guide.md#not-a-heading)\n"
                "[d](install.sh#x) [e](../outside.md)\n")
        errors = self.run_on(text)
        self.assertEqual(len(errors), 5, errors)
        self.assertIn("does not exist", errors[0])
        self.assertIn("anchor matches no heading", errors[1])
        self.assertIn("anchor matches no heading", errors[2])
        self.assertIn("not a Markdown file", errors[3])
        self.assertIn("outside the repository", errors[4])

    def test_only_readme_files_checked(self):
        (self.root / "docs" / "notes.md").write_text("Run `install.sh`.\n", encoding="utf-8")
        self.assertEqual(self.run_on("Nothing here.\n"), [])

    def test_slug(self):
        self.assertEqual(slug("Folder tree and IDs"), "folder-tree-and-ids")
        self.assertEqual(slug("`/flow` & [Gates](x.md): BR"), "flow--gates-br")


if __name__ == "__main__":
    unittest.main()
