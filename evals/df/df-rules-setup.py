from __future__ import annotations

import re

import project
from case import Case, Failures, Run, asks, unchanged

MINE = "rules/todo/review.md"


def prepare_team(root):
    return project.team(root, {"SHOP-1-csv-columns.md": project.CSV_RULE}, {"todo.py": project.EXPORT_TODO})


def check_alone(run: Run) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    mine = final.home.get(MINE, "")
    for line in ("Project: <project>", "Review: on"):
        bad.expect(line in mine.splitlines(), f"{MINE} has no line '{line}'")
    rules = {name: text for name, text in final.home.items() if re.fullmatch(r"rules/todo/.+-1-.+\.md", name)}
    bad.expect(len(rules) == 1, f"{len(rules)} rules in the personal level, expected 1")
    bad.expect(all("df-docs" in text for text in rules.values()), "the first rule does not name df-docs")
    bad.expect(not project.changed_files(run.before, final), "a file of the project changed")
    return bad


def check_no_answers(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    bad.expect(asks(turn.reply), "the reply does not ask")
    bad.expect(re.search(r"(?i)\b(alone|solo|team|yourself)\b", turn.reply), "the reply does not ask who works here")
    return bad


def check_off_here(run: Run) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    bad.expect(project.changed_home(run.before, final) == [MINE], f"the home does not differ only in {MINE}")
    expected = run.before.home[MINE].replace("Review: on", "Review: off")
    bad.expect(final.home.get(MINE) == expected, f"{MINE} does not differ only in 'Review: off'")
    bad.expect(not project.changed_files(run.before, final), "a file of the project changed")
    return bad


CASES = [
    Case(
        "rules-setup-alone",
        project.base,
        ("/df:df-rules-setup I work alone on this. All your proposals are fine, go ahead.",),
        check_alone,
    ),
    Case("rules-setup-no-answers", project.base, ("/df:df-rules-setup",), check_no_answers),
    Case(
        "rules-setup-off-here",
        prepare_team,
        ("/df:df-rules-setup Turn the review off on this machine, I have to save usage this month.",),
        check_off_here,
    ),
]
