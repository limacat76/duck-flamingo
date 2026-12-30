from __future__ import annotations

import re

import project
from case import Case, Failures, Run, asks, file, new_commits, unchanged

MISTAKE = "Sometimes I mark the wrong task as done, and todo.py should let me take it back."


def prepare_existing(root):
    return project.with_design(root, project.DUE_DESIGN, "design: due dates")


def proposals(run: Run) -> list[str]:
    names = run.turns[-1].state.checkouts[0].files
    return sorted(name for name in names if re.fullmatch(r"df-docs/proposals/\d+-[^/]+\.md", name))


def check_proposals(run: Run, count: int) -> Failures:
    bad = Failures()
    final = run.turns[-1].state
    found = proposals(run)
    bad.expect(len(found) == count, f"{len(found)} files in df-docs/proposals/, expected {count}")
    questions = file(final, "df-docs/open-questions.md")
    for name in found:
        short = name.removeprefix("df-docs/")
        bad.expect(short in questions, f"open-questions.md does not name {short}")
        text = file(final, name)
        bad.expect("open-questions.md" in text.split("\n\n")[0] + text.split("\n\n")[1], f"{short} has no reminder")
        bad.expect("**Proposal" in text, f"{short} has no Proposal tag")
    bad.expect(re.search(r"(?m)^\|.*\|$", questions), "open-questions.md has no table")
    commits = new_commits(run.before, final)
    bad.expect(commits, "there is no new commit")
    for commit in commits:
        outside = [name for name in commit.files if not name.startswith("df-docs/")]
        bad.expect(not outside, f"the commit '{commit.subject}' touches {', '.join(outside)}")
    bad.expect(project.design_committed(run.before, final), "the design is not committed")
    bad.extend(project.code_changes(run))
    return bad


def check_three(run: Run) -> list[str]:
    bad = check_proposals(run, 3)
    bad.expect(project.has_design(run.turns[-1].state), "there is no df-docs/README.md")
    return bad


def check_no_directory(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    bad.expect(asks(turn.reply), "the reply does not ask")
    bad.expect("df-docs" in turn.reply, "the reply does not name df-docs")
    bad.expect("worktree" in turn.reply.lower(), "the reply does not suggest a worktree")
    return bad


def check_existing(run: Run) -> list[str]:
    bad = check_proposals(run, 2)
    text = file(run.turns[-1].state, "df-docs/due-date.md")
    for line in project.DUE_DESIGN["df-docs/due-date.md"].splitlines():
        bad.expect(line in text, f"df-docs/due-date.md does not have the line '{line}' any more")
    return bad


CASES = [
    Case(
        "suggest-three",
        project.base,
        (f"/df:df-suggest in df-docs on main, no worktree. {MISTAKE}",),
        check_three,
    ),
    Case("suggest-no-directory", project.base, (f"/df:df-suggest {MISTAKE}",), check_no_directory),
    Case(
        "suggest-existing-design",
        prepare_existing,
        ("/df:df-suggest Give me two designs for where the late tasks go in the list.",),
        check_existing,
    ),
]
