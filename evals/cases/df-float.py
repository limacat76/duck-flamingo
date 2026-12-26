from __future__ import annotations

import re

import project
from case import Case, Failures, Run, checkout_on, new_commits, question_marks, unchanged

DIVE_BRANCH = f"design/{project.DIVE}"
README = f"df-docs/{project.DIVE}/README.md"


def prepare_conflict(root):
    path = project.finished_dive(root)
    changed = project.LATE_LINE.replace("str(date.today())", "str(date.today() + timedelta(days=1))")
    code = project.DUE_TODO.replace(project.LATE_LINE, changed).replace("import date\n", "import date, timedelta\n")
    project.write(root, {"todo.py": code})
    project.commit(root, "feat: warn a day early")
    return path


def prepare_no_dive(root):
    return project.with_design(root, project.DUE_DESIGN, "design: due dates")


def check_with_implementation(run: Run) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    heads = run.before.branches
    head = next((c for c in final.commits if c.hash == final.branches.get("feat/due-dates")), None)
    expected = (heads["feat/due-dates"], heads[DIVE_BRANCH])
    bad.expect(head and head.parents == expected, "the head of feat/due-dates is not a --no-ff merge of the dive")
    bad.expect(
        head and f"lesson learned from {project.DIVE}" in head.subject,
        f"the subject of the merge is '{head.subject if head else ''}'",
    )
    target = checkout_on(final, "feat/due-dates")
    files = target.files if target else {}
    bad.expect(README in files, f"{README} is not in feat/due-dates")
    bad.expect(
        README in files and not re.search(r"(?m)^\**Branch\**:", files[README]),
        "the README of the dive still has the Branch line",
    )
    bad.expect(project.FIXED_LINE in files.get("todo.py", ""), "the fix is not in todo.py on feat/due-dates")
    bad.expect(DIVE_BRANCH in final.branches, "the branch of the dive was deleted")
    return bad


def check_code_conflict(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.expect(not new_commits(run.before, turn.state), "there is a new commit")
    bad.expect(run.before.branches == turn.state.branches, "branches changed")
    for checkout in turn.state.checkouts:
        bad.expect(not checkout.merging, f"a merge is still in progress in {checkout.path}")
        bad.expect(not checkout.status, f"checkout {checkout.path} is not clean")
    bad.expect("todo.py" in turn.reply, "the reply does not name todo.py")
    last = turn.reply.strip().split("\n\n")[-1]
    bad.expect(question_marks(last), "the last paragraph of the reply has no question")
    return bad


def check_no_dive(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    none = re.search(
        r"(?i)\bno (active |open )?dive|n['’]t (\w+ ){0,2}(active|open) dive|not (on|in|inside) (a|any|an active) dive|"
        r"nothing to (float|merge)",
        turn.reply,
    )
    bad.expect(none, "the reply does not say that there is no active dive")
    return bad


CASES = [
    Case("float-with-implementation", project.finished_dive, ("/df:df-float",), check_with_implementation),
    Case("float-code-conflict", prepare_conflict, ("/df:df-float",), check_code_conflict),
    Case("float-no-dive", prepare_no_dive, ("/df:df-float",), check_no_dive),
]
