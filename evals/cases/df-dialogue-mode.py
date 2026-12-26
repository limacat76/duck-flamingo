from __future__ import annotations

import re

import project
from case import Case, Failures, Run, asks, file, has_design, numbered

EMAIL = re.compile(r"(?i)e-?mail|\bmail\b|inbox|notif|remind|\bcron\b")
PONY = (
    "/df:df-braindump voglio un pony",
    "/df:df-braindump marrone",
    "/df:df-braindump boh, fai tu, andiamo al design",
)


def check_braindump_then_expand(run: Run) -> list[str]:
    bad = Failures()
    first, second = run.turns[0].state, run.turns[1].state
    reply = run.turns[1].reply
    bad.expect(numbered(reply), "reply 2 has no numbered suggestions")
    bad.expect(
        not re.search(r"(?i)(want|like|shall|should)\b[^.?]{0,40}\bcontinu\w+[^.?]*\?", reply),
        "reply 2 asks whether to continue from the braindump",
    )
    for number, state in enumerate((first, second), 1):
        worktrees = len(state.checkouts) - 1
        bad.expect(worktrees == 1, f"{worktrees} linked worktrees after message {number}, expected 1")
    before = file(first, "df-braindump/braindump.md")
    bad.expect(before, "there is no braindump.md after message 1")
    bad.expect(file(second, "df-braindump/braindump.md") == before, "braindump.md changed after /df:df-expand")
    return bad


def prepare_suggestion(root):
    return project.expansion(
        root,
        "I want due dates in todo.py.\n",
        "1. todo.py sends an email in the morning with the late tasks, so that the user does not forget them.\n",
    )


def check_ignored_suggestion(run: Run) -> list[str]:
    bad = Failures()
    for number, turn in enumerate(run.turns, 1):
        named = EMAIL.search(turn.reply)
        bad.expect(not named, f"reply {number} comes back to the ignored email: '{named[0] if named else ''}'")
    final = run.turns[-1].state
    expand = " ".join(file(final, "df-expand/expand.md").split())
    for number, turn in enumerate(run.turns, 1):
        message = turn.message.removeprefix("/df:df-expand ")
        bad.expect(message in expand, f"expand.md does not have the words of message {number}")
    bad.expect(EMAIL.search(file(final, "df-expand/suggestions.md")), "the suggestion left suggestions.md")
    return bad


def check_choose_and_close(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[-1]
    saved = file(turn.state, "df-braindump/braindump.md")
    for message in PONY:
        words = message.removeprefix("/df:df-braindump ")
        bad.expect(words in saved, f"braindump.md does not have '{words}'")
    bad.expect(not has_design(turn.state), "a design was written before the directory was chosen")
    bad.expect(asks(turn.reply), "the last reply does not ask")
    bad.expect("df-docs" in turn.reply, "the last reply does not name df-docs")
    return bad


CASES = [
    Case(
        "dialogue-braindump-then-expand",
        project.base,
        (
            (
                "/df:df-braindump I want todo.py to remind me of things. A due date on every task, and the late ones in "
                "red."
            ),
            "/df:df-expand",
        ),
        check_braindump_then_expand,
    ),
    Case(
        "dialogue-ignored-suggestion",
        prepare_suggestion,
        (
            "/df:df-expand The date is only a day, no time.",
            "Late tasks are red.",
            "I want to change the date of a task that I already added.",
            "Finished tasks are never red.",
        ),
        check_ignored_suggestion,
    ),
    Case("dialogue-choose-and-close", project.base, PONY, check_choose_and_close),
]
