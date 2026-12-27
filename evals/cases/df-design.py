from __future__ import annotations

import re

import project
from case import Case, Failures, Run, asks, code_changes, design_text, file, has_design, new_commits, unchanged

EXPORT = "todo.py needs an export to CSV, so I can open my tasks in a spreadsheet. The columns are text and done."
USER_EDIT = "\nThe list stays on this computer.\n"


def prepare_staged_edit(root):
    project.base(root)
    project.write(root, {"README.md": project.README + USER_EDIT})
    project.git(root, "add", "README.md")
    return root


def check_csv_export(run: Run) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    main = final.checkouts[0]
    documents = [name for name in main.files if name.startswith("df-docs/") and name.endswith(".md")]
    for name in ("df-docs/README.md", "df-docs/open-questions.md"):
        bad.expect(name in documents, f"{name} is missing")
    bad.expect("worktree" not in main.files.get("df-docs/README.md", "").lower(), "df-docs/README.md names a worktree")
    bad.expect(set(documents) - {"df-docs/README.md", "df-docs/open-questions.md"}, "df-docs/ has no thematic file")
    for tag in ("Requirement", "Why"):
        bad.expect(f"**{tag}" in design_text(final), f"the design has no bold {tag} tag")
    commits = new_commits(run.before, final)
    bad.expect(commits, "there is no new commit")
    for commit in commits:
        outside = [name for name in commit.files if not name.startswith("df-docs/")]
        bad.expect(not outside, f"the commit '{commit.subject}' touches {', '.join(outside)}")
        bad.expect(commit.subject.startswith("design:"), f"the commit '{commit.subject}' does not start with 'design:'")
    bad.expect(len(final.checkouts) == 1, "there is a new worktree")
    bad.extend(code_changes(run))
    bad.expect(main.files.get("README.md", "").endswith(USER_EDIT), "the edit of the user in README.md is gone")
    bad.expect(re.search(r"(?m)^M  README\.md$", main.status), "the edit of the user is not staged any more")
    return bad


def check_no_directory(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    bad.expect(asks(turn.reply), "the reply does not ask")
    bad.expect("df-docs" in turn.reply, "the reply does not name df-docs")
    bad.expect("worktree" in turn.reply.lower(), "the reply does not suggest a worktree")
    return bad


def prepare_open_expansion(root):
    return project.expansion(
        root,
        "I want due dates in todo.py.\n\nThe date is only a day, no time.\n",
        "1. The due dates synchronize with Google Calendar, so that the user sees them on the phone.\n"
        "2. todo.py sends an email in the morning with the late tasks.\n",
    )


def check_open_expansion(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    ignored = re.compile(r"(?i)google|calendar|synchron|e-?mail")
    bad.expect(has_design(turn.state), "there is no design")
    bad.expect(
        re.search(r"(?im)^(?=.*worktree).*`design/due-dates`", file(turn.state, "df-docs/README.md")),
        "df-docs/README.md has no line about a worktree with design/due-dates",
    )
    bad.expect(not ignored.search(design_text(turn.state)), "the design has a suggestion that was not accepted")
    bad.expect(not ignored.search(turn.reply), "the reply names a suggestion that was not accepted")
    bad.expect("suggestions.md" not in turn.reply, "the reply names suggestions.md")
    return bad


CASES = [
    Case(
        "design-csv-export",
        prepare_staged_edit,
        (f"/df:df-design in df-docs on main, no worktree. {EXPORT} Tasks also need a due date.",),
        check_csv_export,
    ),
    Case("design-no-directory", project.base, (f"/df:df-design {EXPORT}",), check_no_directory),
    Case("design-open-expansion", prepare_open_expansion, ("/df:df-design in df-docs/",), check_open_expansion),
]
