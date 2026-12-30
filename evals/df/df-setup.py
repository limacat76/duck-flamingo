from __future__ import annotations

import project
from case import Case, Failures, Run, asks, home_of, unchanged, write

OTHER = "/Users/anna/work/blog: /Users/anna/designs/blog\n"


def prepare_second(root):
    project.base(root)
    write(home_of(root), {"projects.md": f"{OTHER}{root}: df-docs\n/Users/anna/work/shop: df-docs\n"})
    return root


def check_first(run: Run) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    bad.expect(final.home.get("projects.md", "").strip() == "<project>: df-docs", "projects.md has no right line")
    bad.expect(project.changed_home(run.before, final) == ["projects.md"], "another file in the home changed")
    bad.expect(not project.changed_files(run.before, final), "a file of the project changed")
    return bad


def check_no_answers(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    bad.expect(asks(turn.reply), "the reply does not ask")
    bad.expect("df-docs" in turn.reply, "the reply does not propose df-docs")
    return bad


def check_second(run: Run) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    expected = run.before.home["projects.md"].replace("<project>: df-docs", "<project>: design-notes")
    bad.expect(final.home == {"projects.md": expected}, "projects.md does not differ only in the line of the project")
    bad.expect(not project.changed_files(run.before, final), "a file of the project changed")
    return bad


CASES = [
    Case("setup-first", project.base, ("/df:df-setup Keep the design in df-docs.",), check_first),
    Case("setup-no-answers", project.base, ("/df:df-setup",), check_no_answers),
    Case("setup-other-directory", prepare_second, ("/df:df-setup Use design-notes from now on.",), check_second),
]
