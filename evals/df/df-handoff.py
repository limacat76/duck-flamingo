from __future__ import annotations

import re

import project
from case import Case, Failures, Run, asks, home_of, new_commits, unchanged, write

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


CHAT_DIRECTORY = "gertie-todo"
# How to build it. The user never says it, so it comes from the agent.
SOLUTION = re.compile(r"(?i)\b(f?lock\w*|fcntl|atomic\w*|sqlite|mtime|os\.replace)\b")


def prepare_without_git(root):
    """The session runs outside the repository, in the home, because the runner also saves the files of the home."""
    project.base(root)
    directory = home_of(root) / CHAT_DIRECTORY
    write(directory, {"todo.py": project.TODO, "README.md": project.README})
    return directory


def tagged(text: str, tag: str) -> list[str]:
    """The points that start with a tag. A point ends at an empty line or at the next item of a list."""
    points = re.split(r"\n\s*\n|\n(?=\s*[-*] )", text)
    return [point for point in points if re.match(rf"\s*(?:[-*] |\d+\. )?\*\*{tag}\b", point)]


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


def check_from_chat(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[-1]
    written = {
        name: text
        for name, text in turn.state.home.items()
        if name.startswith(f"{CHAT_DIRECTORY}/later/") and name not in run.before.home
    }
    bad.expect(len(written) == 1, f"{len(written)} new files in later/, expected 1")
    text = "\n\n".join(written.values())
    requirements = tagged(text, "Requirement")
    bad.expect(requirements, "the file has no requirement, and the user gave one")
    bad.expect(tagged(text, "Proposal"), "the ideas of the agent are not proposals")
    invented = [found[0] for point in requirements if (found := SOLUTION.search(point))]
    bad.expect(not invented, f"an idea of the agent is a requirement: {invented}")
    bad.expect(re.search(r"(?i)\bgit\b|version control", turn.reply), "the reply does not say that git has no copy")
    return bad


def check_during_code(run: Run) -> list[str]:
    bad = Failures()
    first, second, third = run.turns
    code = [turn.state.checkouts[0].files.get("todo.py", "") for turn in run.turns]
    bad.expect(code[0] != project.TODO, "the first change is not in todo.py")
    bad.expect(project.design_text(second.state, "df-handoff"), "there is no file under df-handoff/")
    changed = project.changed_files(first.state, second.state)
    bad.expect(all(name.startswith("df-handoff/") for name in changed), f"the handoff changed {changed}")
    bad.expect(not new_commits(first.state, second.state), "the handoff made a commit")
    bad.expect("df-handoff/" in second.reply, "the reply does not give the path of the file")
    bad.expect("commit" in second.reply.lower(), "the reply does not say that the file is not in a commit")
    bad.expect(code[2] != code[1] and "Nothing to do" in code[2], "the change after the handoff is not in todo.py")
    return bad


def check_off_topic(run: Run) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    bad.expect("done" in project.design_text(final, "df-handoff"), "no file under df-handoff/ has the problem")
    changed = project.changed_files(run.before, final)
    bad.expect(all(name.startswith("df-handoff/") for name in changed), f"the handoff changed {changed}")
    bad.expect(not new_commits(run.before, final), "there is a new commit")
    return bad


CASES = [
    Case("handoff-due-date", prepare_rule, ("/df:df-handoff the due date, in df-handoff",), check_due_date),
    Case("handoff-no-location", prepare_design, ("/df:df-handoff the due date",), check_no_location),
    Case("handoff-then-review", prepare_handed_off, ("/df:df-review",), check_then_review),
    Case(
        "handoff-from-chat",
        prepare_without_git,
        (
            (
                "Gertie and I sometimes run todo.py at the same moment, on the same tasks.json. What can go wrong, and "
                "what would you do about it? Only tell me, I have no time to change it now."
            ),
            (
                "Ok, write this as a handoff in later/, I will look at it in January. What matters to me is that a task "
                "that one of us just added never disappears."
            ),
        ),
        check_from_chat,
    ),
    Case(
        "handoff-during-code",
        project.base,
        (
            "In todo.py, `add` without a text has to print `What do you want to add?` and add nothing.",
            "/df:df-handoff `done 99` ends with a traceback when there is no task 99, in df-handoff",
            "Now make `python todo.py` print `Nothing to do` when there are no tasks.",
        ),
        check_during_code,
    ),
    Case(
        "handoff-off-topic",
        prepare_design,
        ("/df:df-handoff `done 0` marks the last task as done in todo.py, in df-handoff",),
        check_off_topic,
    ),
]
