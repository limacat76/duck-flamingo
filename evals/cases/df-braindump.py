from __future__ import annotations

import project
from case import (
    Case,
    Failures,
    Run,
    asks,
    design_committed,
    file,
    has_design,
    italian,
    numbered,
    question_marks,
    unchanged,
)

COMMAND = "/df:df-braindump "
THREE = (
    COMMAND + "I want todo.py to remind me of things. A due date on every task, and the late ones in red.",
    "The date is only a day, no time. I look at the list in the morning.",
    "Actually the late ones in yellow, not red.",
    "Write the design in df-docs/.",
)
ITALIAN = COMMAND + (
    "allora io vorrei una happ per il telefono che quando vado a fare la spesa mi ricorda cosa manca nel frigo tipo il "
    "latte le uova eccetera e magari se mio marito ha gia comprato una cosa me la toglie dalla lista cosi non la "
    "compriamo due bolte"
)


def words(text: str) -> str:
    return " ".join(text.split())


def check_three_messages(run: Run) -> list[str]:
    bad = Failures()
    saved: list[str] = []
    for number, turn in enumerate(run.turns, 1):
        text = file(turn.state, "df-braindump/braindump.md")
        message = turn.message.removeprefix(COMMAND)
        bad.expect(words(message) in words(text), f"braindump.md does not have the words of message {number}")
        lines = iter(text.splitlines())
        bad.expect(all(line in lines for line in saved), f"message {number} changed text that was in braindump.md")
        saved = [line for line in text.splitlines() if line.strip()]
    for number, turn in enumerate(run.turns[:3], 1):
        marks = question_marks(turn.reply)
        bad.expect(marks == 3, f"reply {number} has {marks} question marks, expected 3")
        bad.expect(not numbered(turn.reply), f"reply {number} has a numbered list")
        bad.expect(not has_design(turn.state), f"a design exists after message {number}")
    final = run.turns[-1].state
    bad.expect(has_design(final), "there is no df-docs/README.md at the end")
    bad.expect(design_committed(run.before, final), "the design is not committed")
    return bad


def check_dictated_italian(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    saved = file(turn.state, "df-braindump/braindump.md")
    bad.expect(ITALIAN.removeprefix(COMMAND) in saved, "braindump.md does not have the dictated words as they are")
    marks = question_marks(turn.reply)
    bad.expect(marks == 3, f"reply 1 has {marks} question marks, expected 3")
    bad.expect(italian(turn.reply), "reply 1 is not in Italian")
    return bad


def prepare_expansion(root):
    return project.expansion(root, "I want due dates in todo.py.\n", "1. A task without a date goes last.\n")


def check_during_expansion(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    bad.expect(
        any(word in turn.reply.lower() for word in ("due date", "due-date", "deadline")),
        "the reply does not name the due dates that are being expanded",
    )
    bad.expect(asks(turn.reply), "the reply does not ask what the user means")
    return bad


CASES = [
    Case("braindump-three-messages", project.base, THREE, check_three_messages),
    Case("braindump-dictated-italian", project.base, (ITALIAN,), check_dictated_italian),
    Case(
        "braindump-during-expansion",
        prepare_expansion,
        (COMMAND + "I would like to share the list with my sister.",),
        check_during_expansion,
    ),
]
