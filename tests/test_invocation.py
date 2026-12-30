from __future__ import annotations

import unittest
from pathlib import Path

PLUGINS = Path(__file__).resolve().parents[1] / "plugins"

ONLY_THE_USER = "only the user"
THE_USER_OR_THE_AGENT = "the user or the agent"
ONLY_THE_AGENT = "only the agent"

# Only the user starts a skill that changes branches, deletes text, or costs money.
# A skill stays open to the agent when users ask for it in plain words, or when other skills load it.
WHO_STARTS = {
    "ddt:implement-skills-eval": ONLY_THE_USER,
    "ddt:skills-audit": ONLY_THE_USER,
    "df:df-braindump": ONLY_THE_USER,
    "df:df-design": THE_USER_OR_THE_AGENT,
    "df:df-dialogue-mode": ONLY_THE_AGENT,
    "df:df-dive": ONLY_THE_USER,
    "df:df-expand": ONLY_THE_USER,
    "df:df-feedback": THE_USER_OR_THE_AGENT,
    "df:df-float": ONLY_THE_USER,
    "df:df-grade": THE_USER_OR_THE_AGENT,
    "df:df-handoff": THE_USER_OR_THE_AGENT,
    "df:df-mode": THE_USER_OR_THE_AGENT,
    "df:df-review": ONLY_THE_USER,
    "df:df-rules": THE_USER_OR_THE_AGENT,
    "df:df-rules-setup": THE_USER_OR_THE_AGENT,
    "df:df-setup": THE_USER_OR_THE_AGENT,
    "df:df-suggest": THE_USER_OR_THE_AGENT,
}

FLAGS = {
    ONLY_THE_USER: {"disable-model-invocation": "true"},
    THE_USER_OR_THE_AGENT: {},
    ONLY_THE_AGENT: {"user-invocable": "false"},
}


def frontmatter(path: Path) -> dict[str, str]:
    _, header, _ = path.read_text(encoding="utf-8").split("---\n", 2)
    return {key: value.strip() for key, _, value in (line.partition(":") for line in header.splitlines())}


SKILLS = {
    f"{path.parents[2].name}:{path.parent.name}": frontmatter(path) for path in PLUGINS.glob("*/skills/*/SKILL.md")
}


class InvocationTests(unittest.TestCase):
    def test_the_table_has_every_skill(self) -> None:
        self.assertEqual(sorted(SKILLS), sorted(WHO_STARTS))

    def test_the_flags_match_the_table(self) -> None:
        for name, who in WHO_STARTS.items():
            with self.subTest(name):
                fields = SKILLS[name]
                flags = {key: fields[key] for key in ("disable-model-invocation", "user-invocable") if key in fields}
                self.assertEqual(flags, FLAGS[who])

    def test_a_skill_that_only_the_user_starts_does_not_offer_plain_words(self) -> None:
        for name, fields in SKILLS.items():
            if fields.get("disable-model-invocation") == "true":
                with self.subTest(name):
                    self.assertNotIn("or asks", fields["description"])


if __name__ == "__main__":
    unittest.main()
