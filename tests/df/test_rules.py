from __future__ import annotations

import unicodedata
import unittest
from pathlib import Path

from tests.df.scripts import ScriptTestCase

HUNGARIAN = (
    "Típus: miért nem\nSzabály: a lista mindig a mentett feladatokat mutatja, „idézőjellel” és 'aposztróffal'.\n"
)
HINDI = "प्रकार: क्यों\nनियम: हर रंग बिना रंग के भी पहचाना जा सके।\nसक्रिय: नहीं\n"


class RulesTests(ScriptTestCase):
    def rules(self, *args: str, text: str = "", cwd: Path | None = None) -> str:
        return self.ok("rules.py", *args, text=text, cwd=cwd)

    def activate(self, prefix: str = "SHOP") -> None:
        self.rules("setup", "--shared", "Review: on", f"Prefix: {prefix}")

    def shared(self) -> list[str]:
        return sorted(path.name for path in (self.root / ".duck-flamingo/rules").glob("*"))

    def test_any_language_and_script(self) -> None:
        for encoding in ("utf-8", "cp1252"):
            for prefix, title, text in (("BOLT", "gyorsítótár", HUNGARIAN), ("दुकान", "रंग-सूची", HINDI)):
                with self.subTest(encoding=encoding, prefix=prefix):
                    self.setUp()
                    self.env["PYTHONIOENCODING"] = encoding
                    self.activate(prefix)
                    self.rules("add", title, "--level", "shared", text=text)
                    self.rules("add", title, "--level", "shared", text=text)
                    names = [f"{prefix}-{number}-{title}.md" for number in (1, 2)]
                    self.assertEqual([unicodedata.normalize("NFC", name) for name in self.shared()], names)
                    listed = self.rules("list", "--text")
                    self.assertEqual(listed.count(text), 2)
                    self.rules("move", f"{prefix}-1", "--from", "shared", "--to", "personal")
                    moved = self.home / "rules/shop" / names[0]
                    self.assertEqual(moved.read_bytes(), text.encode())
                    self.rules("delete", names[1], "--level", "shared")
                    self.assertEqual(self.shared(), [])
                    self.assertNotIn(names[1], self.rules("list"))

    def test_a_name_typed_with_other_unicode_characters_is_the_same_rule(self) -> None:
        self.activate("BOLT")
        self.rules("add", unicodedata.normalize("NFD", "gyorsítótár"), "--level", "shared", text=HUNGARIAN)
        self.write({"rules/shop/BOLT-1-gyorsítótár.md": "Aktív: nem\n"}, self.home)
        self.assertIn("BOLT-1-gyorsítótár.md  shared, personal\n", self.rules("list"))

    def test_the_number_is_the_first_free_one_in_all_levels(self) -> None:
        self.activate()
        self.write(
            {
                "df-docs/rules/SHOP-1-a.md": "a\n",
                ".duck-flamingo/rules/SHOP-2-b.md": "b\n",
                ".duck-flamingo/rules/SHOP-5-e.md": "e\n",
                ".duck-flamingo/rules/OTHER-4-x.md": "x\n",
            }
        )
        self.rules("setup", "--personal")
        self.write({"rules/shop/SHOP-3-c.md": "c\n"}, self.home)
        self.rules("add", "two terminals", "--level", "design", text="d\n")
        self.assertEqual((self.root / "df-docs/rules/SHOP-4-two-terminals.md").read_text(), "d\n")
        self.rules("add", "next", "--level", "shared", text="f\n")
        self.assertIn("SHOP-6-next.md", self.shared())

    def test_list_pairs_equal_names_and_reports_double_numbers(self) -> None:
        self.activate()
        self.rules("setup", "--personal")
        self.write({f".duck-flamingo/rules/{name}": "x\n" for name in ("SHOP-1-a.md", "SHOP-1-b.md", "notes.md")})
        self.write({"rules/shop/SHOP-1-a.md": "Active: no\n"}, self.home)
        out = self.rules("list")
        self.assertIn("SHOP-1-a.md  shared, personal\n", out)
        self.assertIn("double number SHOP-1: SHOP-1-a.md, SHOP-1-b.md\n", out)
        self.assertRegex(out, r"not a rule.*notes\.md")
        self.assertNotIn("review.md", out.split("\n\n", 1)[1])

    def test_a_title_with_a_number_stays_in_the_title(self) -> None:
        self.activate()
        self.rules("add", "2-terminals-3-lists", "--level", "shared", text="x\n")
        self.rules("delete", "SHOP-1", "--level", "shared")
        self.assertEqual(self.shared(), [])

    def test_list_reads_the_rules_of_a_commit(self) -> None:
        self.activate()
        self.rules("add", "old", "--level", "shared", text="old text\n")
        commit = self.commit("rules: add SHOP-1")
        self.rules("delete", "SHOP-1", "--level", "shared")
        self.assertIn("There are no rules.", self.rules("list"))
        self.assertIn("old text", self.rules("list", "--text", "--at", commit))
        self.refused("rules.py", "list", "--at", "missing")

    def test_refusals_change_nothing(self) -> None:
        self.refused("rules.py", "add", "cache", "--level", "shared", text="x\n")
        self.activate()
        self.rules("add", "cache", "--level", "shared", text="x\n")
        for args, text in (
            (("add", "cache", "--level", "shared"), ""),
            (("add", "../cache", "--level", "shared"), "x\n"),
            (("add", " ", "--level", "shared"), "x\n"),
            (("add", "cache", "--level", "design"), "x\n"),
            (("add", "cache"), "x\n"),
            (("delete", "SHOP-9", "--level", "shared"), ""),
            (("delete", "SHOP-1", "--level", "personal"), ""),
            (("move", "SHOP-1", "--from", "shared", "--to", "shared"), ""),
            (("setup", "--shared", "Review: maybe"), ""),
            (("setup", "--shared", "Model-claude-code: opus"), ""),
            (("setup", "--shared", "Prefix: A-1-B"), ""),
            (("setup", "--shared", "Prefix: MY SHOP"), ""),
            (("setup", "--personal", "Rules-per-reviewer: 0"), ""),
            (("setup", "--personal", "Colour: red"), ""),
            (("setup", "--shared", "Comment: on", "--personal", "Review: maybe"), ""),
        ):
            with self.subTest(args):
                self.refused("rules.py", *args, text=text)

    def test_a_code_with_two_files_needs_the_file_name(self) -> None:
        self.activate()
        self.write({f".duck-flamingo/rules/SHOP-1-{name}.md": "x\n" for name in "ab"})
        self.assertIn("SHOP-1-a.md, SHOP-1-b.md", self.refused("rules.py", "delete", "SHOP-1", "--level", "shared"))
        self.rules("delete", "SHOP-1-a.md", "--level", "shared")
        self.assertEqual(self.shared(), ["SHOP-1-b.md"])

    def test_move_keeps_a_different_file_and_finishes_an_interrupted_move(self) -> None:
        self.activate()
        self.rules("add", "cache", "--level", "shared", text="x\n")
        self.rules("setup", "--personal")
        self.write({"rules/shop/SHOP-1-cache.md": "Active: no\n"}, self.home)
        self.refused("rules.py", "move", "SHOP-1", "--from", "shared", "--to", "personal")
        self.write({"rules/shop/SHOP-1-cache.md": "x\n"}, self.home)
        self.rules("move", "SHOP-1", "--from", "shared", "--to", "personal")
        self.assertEqual(self.shared(), [])
        self.assertEqual((self.home / "rules/shop/SHOP-1-cache.md").read_text(), "x\n")

    def test_delete_names_the_personal_file_that_stays(self) -> None:
        self.activate()
        self.rules("add", "cache", "--level", "shared", text="x\n")
        self.rules("setup", "--personal")
        self.write({"rules/shop/SHOP-1-cache.md": "Active: no\n"}, self.home)
        self.assertRegex(self.rules("delete", "SHOP-1", "--level", "shared"), r"personal level still has .*SHOP-1")

    def test_another_design_directory(self) -> None:
        self.activate()
        outside = self.top / "designs"
        for directory in ("notes", str(outside)):
            with self.subTest(directory):
                path = self.root / directory
                path.mkdir()
                self.rules("add", "cache", "--level", "design", "--design", directory, text="x\n")
                self.assertEqual([p.name for p in (path / "rules").iterdir()], ["SHOP-1-cache.md"])
                self.assertIn("SHOP-1-cache.md  design", self.rules("list", "--design", directory))


class SetupTests(ScriptTestCase):
    def setup(self, *args: str, cwd: Path | None = None) -> str:
        return self.ok("rules.py", "setup", *args, cwd=cwd)

    def personal(self, name: str = "shop") -> list[str]:
        return (self.home / "rules" / name / "review.md").read_text().splitlines()

    def test_showing_writes_nothing(self) -> None:
        before = self.snapshot()
        self.assertIn("rules: off", self.setup())
        self.assertEqual(self.snapshot(), before)

    def test_the_lines_of_the_two_files(self) -> None:
        self.setup("--shared", "Review: on", "Prefix: SHOP", "Rule-written-in: Magyar nyelv", "Comment: off")
        self.setup("--personal", "Review: on", "Rules-per-reviewer: 10", "Model-claude-code: opus")
        lines = [f"Project: {self.root}", "Review: on", "Rules-per-reviewer: 10", "Model-claude-code: opus"]
        self.assertEqual(self.personal(), lines)
        self.setup("--personal", "Review: off", "Rules-per-reviewer:")
        self.assertEqual(self.personal(), [lines[0], "Review: off", lines[3]])
        shared = (self.root / ".duck-flamingo/review.md").read_text()
        self.assertEqual(shared, "Review: on\nPrefix: SHOP\nRule-written-in: Magyar nyelv\nComment: off\n")

    def test_who_has_the_rules_and_the_review(self) -> None:
        for shared, personal, rules, here in (
            (None, None, "off", "off"),
            (None, "on", "on", "on"),
            (None, "on without a prefix", "off", "off"),
            (None, "off", "off", "off"),
            ("on", None, "on", "ask"),
            ("on", "on", "on", "on"),
            ("on", "off", "on", "off"),
            ("off", "on", "off", "off"),
            ("off", None, "off", "off"),
        ):
            with self.subTest(shared=shared, personal=personal):
                self.setUp()
                args = ["--shared", f"Review: {shared}"] if shared else []
                word = (personal or "").split(" ")[0]
                prefix = [] if shared or "without" in (personal or "") else ["Prefix: SHOP"]
                args += ["--personal", f"Review: {word}", *prefix] if personal else []
                out = self.setup(*args)
                self.assertIn(f"\nrules: {rules}\nreview on this machine: {here}\n", out)

    def test_all_worktrees_share_the_personal_level(self) -> None:
        self.git("worktree", "add", "-q", "-b", "work", str(self.top / "linked"))
        self.setup("--personal", "Review: on", "Prefix: SHOP", cwd=self.top / "linked")
        self.assertEqual(self.personal()[0], f"Project: {self.root}")
        self.assertIn("review on this machine: on", self.setup())

    def test_two_projects_with_one_name(self) -> None:
        self.setup("--personal", "Prefix: ONE")
        other = self.top / "other/shop"
        other.mkdir(parents=True)
        self.setup("--personal", "Prefix: TWO", cwd=other)
        self.assertEqual(self.personal("shop-2"), [f"Project: {other}", "Prefix: TWO"])
        self.assertIn("Prefix: ONE", self.setup())


if __name__ == "__main__":
    unittest.main()
