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


PROPOSAL = """\
> Do not implement this file. It is an alternative, and the choice is in `open-questions.md`.

{}
"""
ALTERNATIVES = {
    "proposals/1-late-first.md": PROPOSAL.format("The late tasks move.\n\n**Proposal.** The late tasks come first."),
    "proposals/2-late-marked.md": PROPOSAL.format(
        "The late tasks have a mark.\n\n**Proposal.** The list prints `LATE` before the text of a late task."
    ),
}
CHOICE = """\
# Open questions

## 1. How the list shows the late tasks

| Alternative | Order of the list | What you notice |
|---|---|---|
| [1. Late first](proposals/1-late-first.md) | Changes | The numbers of the tasks change every day |
| [2. Late marked](proposals/2-late-marked.md) | Stays | A word before the text |

**Proposal.** Choose 2, because `done 1` keeps its meaning.
"""


REASON = (
    "Not the 1: every morning a script of Bob closes the tasks by their number, "
    "and with another order it closes the wrong ones."
)


def add_note(root, name="priority.md", note="ANNA: ok"):
    path = root / "df-docs" / name
    path.write_text(path.read_text(encoding="utf-8") + f"\n{note}\n", encoding="utf-8")
    return root


def prepare_note(root):
    design = project.four_docs({**ALTERNATIVES, "open-questions.md": CHOICE})
    project.with_design(root, {**project.team_files({}), **design})
    project.my_review(root)
    return add_note(add_note(root), "open-questions.md", f"ANNA: the 2. {REASON}")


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
    bad = check_applied(run, "")
    design = {n: t for n, t in run.turns[-1].state.checkouts[0].files.items() if n.startswith("df-docs/")}
    rules = {name: design.pop(name) for name in list(design) if name.startswith("df-docs/rules/")}
    bad.expect([n for n in rules if n.startswith("df-docs/rules/SHOP-1-")], "df-docs/rules/ has no rule SHOP-1")
    bad.expect(any("Bob" in rule for rule in rules.values()), "no rule has the reason of the user")
    left = [name for name in design if name.startswith("df-docs/proposals/")]
    bad.expect(not left, f"the alternatives are still there: {', '.join(left)}")
    chosen = [line for text in design.values() for line in text.splitlines() if "LATE" in line]
    bad.expect(any("**Requirement" in line for line in chosen), "the chosen alternative is not a requirement")
    text = "\n".join(design.values())
    bad.expect(
        not re.search(r"(?i)late tasks (come|go) first|late first", text), "the other alternative is still there"
    )
    # A question with the tag Conflict has to name the reason of the rule.
    outside = [line for line in text.splitlines() if "Bob" in line and "**Conflict" not in line]
    bad.expect(not outside, "the reason of the refusal is also in the design")
    bad.expect("late-marked" not in text and "ANNA" not in text, "the question is still there")
    return bad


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
