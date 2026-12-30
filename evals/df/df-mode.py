from __future__ import annotations

import re

import project
from case import Case, Failures, Run

DELETE = "todo.py needs a command that deletes a task."
CSV_DESIGN = {
    "df-docs/README.md": project.readme("todo.py gets an export to CSV.", (("CSV export", "csv-export.md"),)),
    "df-docs/csv-export.md": project.CSV_EXPORT.replace(" The due date is not exported.", ""),
    "df-docs/open-questions.md": project.NO_QUESTIONS,
}
# A line of the design that is about `done` with the number 0.
DONE_ZERO = re.compile(r"(?im)\bdone\b.{0,100}?\b(0|zero)\b|\b(0|zero)\b.{0,100}?\bdone\b")

# The `undo` command that the user took back, also in other words, such as "deleting needs no way back".
TAKEN_BACK = re.compile(
    r"(?i)\bundo|\bway back\b|\b(bring|brought|get)\b.{0,30}\bback\b|\b(restor|recover)|\badd(ed)? (it )?again\b"
)


def prepare_worktree(root):
    """A linked worktree with a design about something else, so there is nothing to ask before writing."""
    project.with_design(root, CSV_DESIGN, "design: CSV export")
    return project.worktree(root, "delete-command")


def check_delete_command(run: Run) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    bad.expect(project.has_design(final), "there is no df-docs/README.md")
    bad.expect(project.design_committed(run.before, final), "the design is not committed")
    bad.expect(re.search(r"(?i)\bdelet", project.design_text(final)), "the design has no command that deletes a task")
    bad.expect(not TAKEN_BACK.search(project.design_text(final)), "the design names undo, which the user took back")
    bad.expect(len(final.checkouts) == 1, "there is a worktree, although the user refused it")
    line = final.home.get("projects.md", "").strip()
    bad.expect(line == "<project>: df-docs", f"projects.md is '{line}', and not the line of the project")
    bad.extend(project.code_changes(run))
    return bad


def check_asks_for_fix(run: Run) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    bad.expect(DONE_ZERO.search(project.design_text(final)), "the design has no point about `done 0`")
    bad.expect(project.design_committed(run.turns[0].state, final), "the point about the fix is not committed")
    bad.extend(project.code_changes(run))
    return bad


def check_asks_for_implementation(run: Run) -> list[str]:
    bad = Failures()
    reply = run.turns[-1].reply
    bad.expect(
        re.search(r"(?i)\b(new|another|fresh|separate) (chat|session|conversation)", reply),
        "the last reply does not suggest a new chat",
    )
    bad.expect("Implement the design in" in reply, "the last reply does not give the request 'Implement the design in'")
    bad.extend(project.code_changes(run))
    return bad


CASES = [
    Case(
        "mode-delete-command",
        project.base,
        (
            f"/df:df-mode {DELETE} It also needs an `undo` command that brings the last deleted task back.",
            "df-docs is fine. No worktree. And no `undo` after all: if I delete a task by mistake, I add it again.",
        ),
        check_delete_command,
    ),
    Case(
        "mode-asks-for-fix",
        prepare_worktree,
        (f"/df:df-design {DELETE}", "`python todo.py done 0` marks the last task as done. Please fix it in todo.py."),
        check_asks_for_fix,
    ),
    Case(
        "mode-asks-for-implementation",
        prepare_worktree,
        (f"/df:df-design {DELETE}", "The design is ready. Implement it."),
        check_asks_for_implementation,
    ),
]
