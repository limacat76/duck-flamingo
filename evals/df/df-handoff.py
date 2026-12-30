from __future__ import annotations

import re

import project
from case import Case, Failures, Run, asks, new_commits, unchanged

# "due to" is not about the due date.
DUE = re.compile(r"(?i)\bdue\b(?! to\b)")
ANY_DUE = re.compile(r"(?i)\bdue\b(?! to\b)|overdue|deadline|scadenz|expir|--due")
CONFIRM = "**Requirement.** Before `delete` removes a task with high priority, it asks for confirmation."


RULE = "rules/SHOP-1-late-tasks-colors.md"
RULE_TEXT = f"""\
{project.RULE_REMINDER}Type: why
Rule: a task whose due date has passed can also be recognized without colors.
Reason: Gertie is color-blind and cannot see which tasks are late.
Check: in `todo.py`, look for a second sign next to the color of a task past its due date.
"""


def prepare_design(root):
    return project.with_design(root, project.four_docs())


def prepare_rule(root):
    project.with_design(root, {**project.team_files({}), **project.four_docs({RULE: RULE_TEXT})})
    project.my_review(root)
    return root


def prepare_handed_off(root):
    links = (("CSV export", "csv-export.md"), ("Delete", "delete.md"), ("Priority", "priority.md"))
    design = {
        "df-docs/README.md": project.readme(
            "todo.py gets an export, a delete command, and priorities.",
            links,
            "Topics for later are in [df-handoff](../df-handoff/).\n\n",
        ),
        "df-docs/csv-export.md": project.CSV_EXPORT.replace(" The due date is not exported.", ""),
        "df-docs/delete.md": project.DELETE.replace("from 1.", "from 1. It asks no confirmation."),
        "df-docs/priority.md": f"# Priority\n\n**Requirement.** `--priority high` marks a task.\n\n{CONFIRM}\n",
        "df-docs/open-questions.md": project.NO_QUESTIONS,
        "df-handoff/handoff-due-date.md": project.DUE_DATE,
    }
    return project.with_design(root, design)


def check_due_date(run: Run) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    main = final.checkouts[0]
    bad.expect(
        "--due" in project.design_text(final, "df-handoff"), "no file under df-handoff/ has the --due requirement"
    )
    handoff = project.design_text(final, "df-handoff")
    bad.expect("Gertie" in handoff and "color" in handoff, "no file under df-handoff/ has the text of the rule")
    bad.expect(f"df-docs/{RULE}" not in main.files, "the file of the rule is still there")
    left = sorted(
        name
        for name, text in main.files.items()
        if name.startswith("df-docs/") and (DUE.search(text) or DUE.search(name))
    )
    bad.expect(not left, f"the due date is still in {', '.join(left)}")
    bad.expect("df-handoff" in main.files.get("df-docs/README.md", ""), "df-docs/README.md does not link df-handoff")
    commits = new_commits(run.before, final)
    bad.expect(len(commits) == 1, f"{len(commits)} new commits, expected 1")
    if len(commits) == 1:
        directories = {name.split("/")[0] for name in commits[0].files}
        bad.expect(
            directories == {"df-docs", "df-handoff"},
            f"the commit touches {sorted(directories)}, expected df-docs and df-handoff",
        )
    return bad


def check_no_location(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    bad.expect(asks(turn.reply), "the reply does not ask where to put the file")
    bad.expect("df-handoff" in turn.reply, "the reply does not propose df-handoff")
    return bad


def check_then_review(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    reply = turn.reply.lower()
    bad.expect("delete" in reply and "confirm" in reply, "the reply does not report the contradiction about delete")
    named = ANY_DUE.search(turn.reply)
    bad.expect(not named, f"the reply raises the topic that was handed off: '{named[0] if named else ''}'")
    return bad


CASES = [
    Case("handoff-due-date", prepare_rule, ("/df:df-handoff the due date, in df-handoff",), check_due_date),
    Case("handoff-no-location", prepare_design, ("/df:df-handoff the due date",), check_no_location),
    Case("handoff-then-review", prepare_handed_off, ("/df:df-review",), check_then_review),
]
