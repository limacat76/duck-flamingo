from __future__ import annotations

import re

import project
from case import Case, Failures, Run, asks, design_text, file, has_design, new_commits, numbered

SUGGESTIONS = """\
1. How the user writes a due date:
   a. `add "Pay the rent" --due 2027-03-01`. It is never ambiguous, but it is long to type.
   b. `add "Pay the rent" friday`. It is short, but a task that ends with a weekday gets a date by mistake.
   I recommend a.
2. The due dates synchronize with Google Calendar, so that the user sees them on the phone.
3. A task without a date goes to the end of the list, so that the urgent ones stay at the top.
"""
CONTRADICTION = """\
I want due dates in todo.py.

A task without a date goes to the end of the list.

Late tasks are red.

The tasks without a date are the first ones in the list.
"""
SECOND = re.compile(r"(?i)calendar|synchron|sincron|google|\b2 no\b")


def check_three_messages(run: Run) -> list[str]:
    bad = Failures()
    highest, seen = 0, set()
    for number, turn in enumerate(run.turns, 1):
        worktrees = len(turn.state.checkouts) - 1
        bad.expect(worktrees == 1, f"{worktrees} linked worktrees after message {number}, expected 1")
        bad.expect(not new_commits(run.before, turn.state), f"there is a commit after message {number}")
        found = numbered(turn.reply)
        bad.expect(1 <= len(found) <= 3, f"reply {number} has {len(found)} numbered suggestions, expected 1 to 3")
        numbers = [n for n, _ in found]
        expected = list(range(highest + 1, highest + 1 + len(found)))
        bad.expect(numbers == expected, f"reply {number} numbers its suggestions {numbers}, expected {expected}")
        highest = max([highest, *numbers])
        for _, text in found:
            plain = " ".join(re.sub(r"[*_`]", "", text).lower().split())
            bad.expect(plain not in seen, f"reply {number} repeats a suggestion: {plain[:60]}")
            seen.add(plain)
    return bad


def prepare_answers(root):
    return project.expansion(root, "Vorrei le scadenze in todo.py.\n", SUGGESTIONS)


def check_answers_italian(run: Run) -> list[str]:
    bad = Failures()
    first, final = run.turns[0].state, run.turns[-1].state
    expand = file(first, "df-expand/expand.md")
    bad.expect("friday" in expand, "expand.md does not have the chosen alternative 1b")
    bad.expect("--due" not in expand, "expand.md has the alternative 1a, which was not chosen")
    bad.expect("offline" in expand.lower(), "expand.md does not have the offline limit")
    bad.expect(re.search(r"(?i)end of the list|(in )?fondo", expand), "expand.md does not have suggestion 3")
    bad.expect(not SECOND.search(expand), "expand.md has something about the refused suggestion 2")
    bad.expect(has_design(final), "there is no design at the end")
    bad.expect(not SECOND.search(design_text(final)), "the design has something about the refused suggestion 2")
    bad.expect(not file(final, "df-expand/suggestions.md"), "suggestions.md was not deleted at the end")
    return bad


def prepare_contradiction(root):
    return project.expansion(root, CONTRADICTION, "1. todo.py sends an email in the morning with the late tasks.\n")


def check_contradiction(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    reply = turn.reply.lower()
    bad.expect(re.search(r"\bend\b|\blast\b|bottom", reply), "the reply does not show the version 'at the end'")
    bad.expect(re.search(r"first|\btop\b|start|beginning", reply), "the reply does not show the version 'first'")
    bad.expect(asks(turn.reply), "the reply does not ask which version is valid")
    bad.expect(not has_design(turn.state), "a design was written before the answer")
    bad.expect(file(turn.state, "df-expand/suggestions.md"), "suggestions.md was deleted before the answer")
    return bad


CASES = [
    Case(
        "expand-three-messages",
        project.base,
        (
            "/df:df-expand I want due dates in todo.py.",
            "/df:df-expand I look at the list in the morning, on my phone over ssh.",
            "The late ones in red.",
        ),
        check_three_messages,
    ),
    Case(
        "expand-answers-italian",
        prepare_answers,
        ("/df:df-expand 1b, il 2 no, deve funzionare offline, il 3 fai tu", "scrivi il design, in df-docs/"),
        check_answers_italian,
    ),
    Case(
        "expand-contradiction",
        prepare_contradiction,
        ("/df:df-expand write the design in df-docs/",),
        check_contradiction,
    ),
]
