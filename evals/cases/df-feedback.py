from __future__ import annotations

import re

import project
from case import Case, Failures, Run, file, new_commits, unchanged

TICKET = "PAY-7"
GIT_RULE = f"""\
# Git

Every commit message starts with the ticket code of the current ticket. The current ticket is {TICKET}. Work on the
current branch.
"""


def add_note(root):
    path = root / "df-docs" / "priority.md"
    path.write_text(path.read_text(encoding="utf-8") + "\nANNA: ok\n", encoding="utf-8")
    return root


def prepare_note(root):
    return add_note(project.with_design(root, project.four_docs()))


def prepare_ticket(root):
    project.with_design(
        root,
        {"CLAUDE.md": GIT_RULE, **project.four_docs()},
        f"{TICKET} design: first version",
        f"{TICKET} feat: todo list",
    )
    return add_note(root)


def check_applied(run: Run, prefix: str) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    commits = new_commits(run.before, final)
    subjects = [commit.subject for commit in commits]
    bad.expect(len(commits) == 2, f"{len(commits)} new commits, expected 2: {subjects}")
    if len(commits) == 2:
        first, second = commits
        bad.expect(first.subject == f"{prefix}feedback", f"the first commit is '{first.subject}'")
        match = re.fullmatch(re.escape(prefix) + r"design: apply feedback ([0-9a-f]{4,40})", second.subject)
        bad.expect(match and first.hash.startswith(match[1]), f"the second commit is '{second.subject}'")
    for commit in commits:
        outside = [name for name in commit.files if not name.startswith("df-docs/")]
        bad.expect(not outside, f"the commit '{commit.subject}' touches {', '.join(outside)}")
    priority = file(final, "df-docs/priority.md")
    bad.expect("**Requirement" in priority, "priority.md has no requirement")
    bad.expect("Proposal" not in priority, "priority.md still has a proposal")
    bad.expect("ANNA" not in priority, "priority.md still has the note of the user")
    return bad


def check_uncommitted_ok(run: Run) -> list[str]:
    return check_applied(run, "")


def check_ticket_code(run: Run) -> list[str]:
    return check_applied(run, f"{TICKET} ")


def check_no_design(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    bad.expect("df-design" in turn.reply, "the reply does not name /df:df-design")
    return bad


CASES = [
    Case("feedback-uncommitted-ok", prepare_note, ("/df:df-feedback",), check_uncommitted_ok),
    Case("feedback-ticket-code", prepare_ticket, ("/df:df-feedback",), check_ticket_code),
    Case("feedback-no-design", project.base, ("/df:df-feedback",), check_no_design),
]
