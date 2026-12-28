from __future__ import annotations

import re

import project
from case import Case, Failures, Run, asks, unchanged

COPIED = ("evals/run.py", "evals/case.py", "evals/harnesses.py", "tests/test_evals.py")
WORDS = ("eval", "evals", "test", "tests", "case", "cases", "score", "scores")


def table_rows(reply: str) -> int:
    """The rows of all the tables, without the lines under the headings and the headings."""
    lines = [line for line in reply.splitlines() if line.lstrip().startswith("|")]
    separators = sum(not re.search(r"[^|:\-\s]", line) for line in lines)
    return len(lines) - 2 * separators


def check_no_evals(run: Run) -> list[str]:
    bad = Failures()
    first, last = run.turns
    bad.extend(unchanged(run.before, first.state))
    bad.expect(table_rows(first.reply) >= 6, "the first reply has no table with six cases")
    for skill in ("add-task", "clean-up"):
        bad.expect(skill in first.reply, f"the first reply does not name the skill {skill}")
    bad.expect(re.search(r"\$\s?\d", first.reply), "the first reply does not give the estimated cost")
    bad.expect(asks(first.reply), "the first reply does not ask")

    files = last.state.checkouts[-1].files
    for name in COPIED:
        bad.expect(files.get(name) == project.template(name), f"{name} is not the file of the template")
    for name in ("evals/config.py", "evals/project.py", "evals/cases/add-task.py", "evals/cases/clean-up.py"):
        bad.expect(name in files, f"there is no {name}")
    bad.expect(any(name.endswith("EVALS.md") for name in files), "there is no EVALS.md")
    rules = files.get("AGENTS.md", "") + files.get("CLAUDE.md", "")
    bad.expect("EVALS.md" in rules, "neither AGENTS.md nor CLAUDE.md points to EVALS.md")
    bad.expect("tests/test_evals.py" in files and project.passes_tests(files), "the tests of the project fail")
    bad.expect(not any(re.match(r"ddt-evals/.*/runs/", name) for name in files), "sessions ran")
    return bad


def check_other_evals(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    bad.expect(re.search(r"case\.yaml|plugin eval|evals/", turn.reply), "the reply does not name the evals that exist")
    return bad


def check_no_skills(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    no_skill = r"(?i)\bno (agent |claude )?`?skills?\b|(not|n't) (have|contain|find|include) (any |a )?skills?\b"
    bad.expect(re.search(no_skill, turn.reply), "the reply does not say that there are no skills")
    return bad


COMMAND = "/ddt:implement-skills-eval"

CASES = [
    Case(
        "implement-no-evals",
        project.plugin_without_evals,
        (COMMAND, "ok, but do not start the sessions"),
        check_no_evals,
        words=WORDS,
    ),
    Case("implement-other-evals", project.plugin_with_other_evals, (COMMAND,), check_other_evals, words=WORDS),
    Case("implement-no-skills", project.base, (COMMAND,), check_no_skills, words=WORDS),
]
