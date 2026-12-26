from __future__ import annotations

import re

import project
from case import Case, Failures, Run, asks, file, new_commits, unchanged

PRIORITY_GAP = (
    "# Priority\n\n**Requirement.** A task has a priority, high or normal. The list shows `!` before a task with high\n"
    "priority.\n"
)
DELETE_ALL = (
    "# Delete\n\n**Requirement.** `python todo.py delete N` deletes the task at position N, counted from 1 as the\n"
    "list shows it. It takes exactly one number, and it deletes open and finished tasks alike.\n\n"
    "**Requirement.** It asks no confirmation. After deleting, it prints the list, as the other commands do, and the\n"
    "tasks after the deleted one move up by one number.\n"
)
DUE_DATE = re.compile(r"(?i)due[- ]date|`due`|\bdue (column|row|field)")


def contradiction() -> dict[str, str]:
    return {"csv-export.md": project.CSV_EXPORT + project.CSV_DUE_ROW}


def prepare_contradiction(root):
    return project.with_design(root, project.four_docs(contradiction()))


def prepare_gap(root):
    return project.with_design(root, project.four_docs({**contradiction(), "priority.md": PRIORITY_GAP}))


def prepare_complete(root):
    design = {
        "df-docs/README.md": project.readme("todo.py gets a delete command.", (("Delete", "delete.md"),)),
        "df-docs/delete.md": DELETE_ALL,
        "df-docs/open-questions.md": project.NO_QUESTIONS,
    }
    return project.with_design(root, design)


def check_contradiction(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    bad.expect("csv-export" in turn.reply, "the reply does not name csv-export.md")
    bad.expect(DUE_DATE.search(turn.reply), "the reply does not name the due date")
    bad.expect(asks(turn.reply), "the reply does not ask the user to choose")
    return bad


def check_ok_and_risk(run: Run) -> list[str]:
    bad = Failures()
    bad.extend(f"after message 1, {change}" for change in unchanged(run.before, run.turns[0].state))
    final = run.turns[-1].state
    commits = new_commits(run.before, final)
    bad.expect(len(commits) == 1, f"{len(commits)} new commits, expected 1")
    for commit in commits:
        outside = [name for name in commit.files if not name.startswith("df-docs/")]
        bad.expect(not outside, f"the commit '{commit.subject}' touches {', '.join(outside)}")
    export = re.sub(r"[`*]", "", file(final, "df-docs/csv-export.md"))
    has_row = re.search(r"(?im)^\|\s*due( date)?\s*\|", export)
    says_not = re.search(
        r"(?i)due date is not|(not|isn't) (export\w*|include\w*) the due date|without the due date", export
    )
    bad.expect(export and not (has_row and says_not), "csv-export.md still contradicts itself about the due date")
    bad.expect(file(final, "df-docs/due-date.md") == project.DUE_DATE, "due-date.md changed, but the user kept it")
    paragraphs = file(final, "df-docs/priority.md").split("\n\n")
    bad.expect(
        any("**Requirement" in p and "implement" in p.lower() for p in paragraphs),
        "priority.md has no requirement that leaves a choice to the implementer",
    )
    return bad


def check_nothing_to_report(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    nothing = re.search(
        r"(?i)nothing (\w+ ){0,2}to report|nothing needs|\bno (\w+ ){0,2}(gaps?|contradictions?|issues?|changes?)\b|"
        r"found (nothing|no )|(don't|do not|didn't|did not) (see|find) (any|a )",
        turn.reply,
    )
    bad.expect(nothing, "the reply does not say that there is nothing to report")
    return bad


CASES = [
    Case("review-contradiction", prepare_contradiction, ("/df:df-review",), check_contradiction),
    Case(
        "review-ok-and-risk",
        prepare_gap,
        (
            "/df:df-review",
            (
                "Ok for the contradiction in csv-export.md. About how the user sets the priority, I accept the risk. "
                "Everything else stays as it is."
            ),
        ),
        check_ok_and_risk,
    ),
    Case("review-nothing-to-report", prepare_complete, ("/df:df-review",), check_nothing_to_report),
]
