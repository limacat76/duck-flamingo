from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"

# The first skill of each section is the one that the others are compared with.
SHARED_SECTIONS = {
    "### Deleted points": ("df-mode", "df-expand"),
    "### When a rule harms the user": ("df-mode", "df-dialogue-mode"),
}


def section(text: str, title: str) -> str | None:
    """Return the text under a title, up to the next title of the same level or higher."""
    level = title.index(" ")
    lines = text.splitlines()
    if title not in lines:
        return None
    body = []
    in_code = False
    for line in lines[lines.index(title) + 1 :]:
        in_code ^= line.startswith("```")
        if not in_code and line.startswith("#") and len(line) - len(line.lstrip("#")) <= level:
            break
        body.append(line)
    return "\n".join(body).strip()


def problems(skills: Path) -> list[str]:
    found = []
    for title, names in SHARED_SECTIONS.items():
        sections = {name: section((skills / name / "SKILL.md").read_text(encoding="utf-8"), title) for name in names}
        first = names[0]
        for name, text in sections.items():
            if text is None:
                found.append(f"{name}: '{title}' is missing")
            elif sections[first] is not None and text != sections[first]:
                found.append(f"{name}: '{title}' is different from the one in {first}")
    return found


class SharedSectionsTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.skills = Path(tmp.name) / "skills"
        shutil.copytree(SKILLS, self.skills)

    def replace(self, skill: str, old: str, new: str) -> None:
        path = self.skills / skill / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_the_repository_passes(self) -> None:
        self.assertEqual(problems(SKILLS), [])

    def test_a_copy_that_changed(self) -> None:
        self.replace("df-expand", "### Deleted points\n", "### Deleted points\n\nKeep a note of each one.\n")
        self.assertEqual(
            problems(self.skills), ["df-expand: '### Deleted points' is different from the one in df-mode"]
        )

    def test_a_missing_section(self) -> None:
        self.replace("df-dialogue-mode", "### When a rule harms the user\n", "")
        self.assertEqual(problems(self.skills), ["df-dialogue-mode: '### When a rule harms the user' is missing"])


if __name__ == "__main__":
    unittest.main()
