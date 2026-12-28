from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "plugins" / "ddt" / "skills" / "implement-skills-eval" / "template"
COPIES = ("evals/run.py", "evals/case.py", "evals/harnesses.py", "tests/test_evals.py")
SECTIONS = ("When a round passes", "Budget and when to ask")


def section(path: Path, title: str) -> str:
    found = re.search(rf"(?ms)^## {re.escape(title)}\n.*?(?=^## |\Z)", path.read_text(encoding="utf-8"))
    if not found:
        raise AssertionError(f"{path.relative_to(ROOT)} has no section '{title}'")
    return found[0].strip()


class TemplateTests(unittest.TestCase):
    def test_the_runner_is_the_one_in_the_template(self) -> None:
        for name in COPIES:
            with self.subTest(name):
                self.assertTrue((ROOT / name).read_bytes() == (TEMPLATE / name).read_bytes(), f"{name} differs")

    def test_the_rules_of_the_evals_are_the_ones_in_the_template(self) -> None:
        for title in SECTIONS:
            with self.subTest(title):
                ours = section(ROOT / "docs" / "architecture" / "EVALS.md", title)
                self.assertEqual(ours, section(TEMPLATE / "EVALS.md", title))


if __name__ == "__main__":
    unittest.main()
