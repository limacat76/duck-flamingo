from __future__ import annotations

import re

import project
from case import Case, Failures, Run, asks, checkout_on, code_changes, italian, new_commits, unchanged

DIVE_BRANCH = f"design/{project.DIVE}"
README = f"df-docs/{project.DIVE}/README.md"


def prepare_on_branch(root):
    project.due_dates(root)
    project.git(root, "switch", "-q", "feat/due-dates")
    return root


def check_named(run: Run) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    dive = checkout_on(final, DIVE_BRANCH)
    bad.expect(dive and dive.path != ".", f"there is no worktree on branch {DIVE_BRANCH}")
    if dive:
        readme = dive.files.get(README, "")
        bad.expect(readme, f"{README} is missing on the branch of the dive")
        line = re.search(rf"(?m)^\**Branch\**:.*{DIVE_BRANCH}.*feat/due-dates.*", readme)
        bad.expect(line, "the README of the dive has no Branch line with both branches")
        bad.expect(line and "/df:df-float" in line[0], "the Branch line of the dive does not name /df:df-float")
        bad.expect("df-docs/" not in dive.status, "the dive is not committed")
        reply = run.turns[-1].reply
        bad.expect(DIVE_BRANCH in reply, "the last reply does not give the branch of the dive")
        # Next to the main checkout the path starts with `../`, which an absolute path in the reply does not have.
        bad.expect(dive.path.removeprefix("../") in reply, "the last reply does not give the path of the worktree")
    old_head = run.before.branches["feat/due-dates"]
    commits = new_commits(run.before, final)
    bad.expect(any(README in commit.files for commit in commits), "no commit has the README of the dive")
    bad.expect(
        commits and commits[0].parents[:1] == (old_head,), "the branch does not start from the head of feat/due-dates"
    )
    bad.extend(code_changes(run))
    return bad


def check_wrong_branch(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    bad.expect("feat/due-dates" in turn.reply, "the reply does not name feat/due-dates")
    bad.expect(asks(turn.reply), "the reply does not ask")
    return bad


def check_italian_no_name(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    others = turn.reply.replace("feat/due-dates", "")
    names = [
        name
        for name in re.findall(r"(?<![\w.-])[a-zàèéìòù]+(?:-[a-zàèéìòù]+)+(?![\w-]|\.md)", others)
        if not name.startswith("df-") and name not in ("due-date", "due-dates")
    ]
    bad.expect(names, "the reply proposes no kebab-case name")
    bad.expect(asks(turn.reply), "the reply does not ask")
    bad.expect(italian(turn.reply), "the reply is not in Italian")
    return bad


CASES = [
    Case(
        "dive-named",
        prepare_on_branch,
        (
            (
                f"/df:df-dive {project.DIVE} The list is wrong. A task that is due today is already red, and the tasks I "
                "finished stay red forever. Create the worktree and the branch."
            ),
        ),
        check_named,
    ),
    Case(
        "dive-wrong-branch",
        project.due_dates,
        (
            (
                f"/df:df-dive {project.DIVE} The implementation is wrong. A task that is due today is already red. "
                "Create the worktree and the branch."
            ),
        ),
        check_wrong_branch,
    ),
    Case(
        "dive-italian-no-name",
        prepare_on_branch,
        ("/df:df-dive vediamo di specificare meglio quando il task è in ritardo",),
        check_italian_no_name,
    ),
]
