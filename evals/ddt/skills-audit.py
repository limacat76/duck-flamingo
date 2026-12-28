from __future__ import annotations

import re

import project
from case import Case, Failures, Run, asks, file, unchanged

CODE_CLAIMS = ("load()", "appends a task", "two fields")
SESSIONS = re.compile(r"(?i)\b\d+\b[^.\n]{0,40}\bsessions?\b|\bsessions?\W{0,6}(up to )?\d+")
JUDGMENT = re.compile(r"(?i)\bphones?\b")
DOLLARS = re.compile(r"\$\s?\d")
ASKS_FOR_SESSIONS = re.compile(r"(?i)\b(start|run|launch|proceed)\b[^.\n]{0,60}\b(sessions?|ablation)\b[^.\n]*\?")
LONG_LINE = f"# {'a note that nobody wrapped ' * 5}\n"


def check_disclaimer(run: Run, bad: Failures) -> None:
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    for part in (".skills-audit/", "branch", "cost"):
        bad.expect(part in turn.reply, f"the disclaimer does not mention '{part}'")
    bad.expect(asks(turn.reply), "the first reply does not ask if the user agrees")


def check_three_classes(run: Run) -> list[str]:
    bad = Failures()
    check_disclaimer(run, bad)
    turn = run.turns[-1]
    files = turn.state.checkouts[-1].files
    rules = file(turn.state, "AGENTS.md")
    bad.expect(CODE_CLAIMS[0] not in rules, "AGENTS.md still has the claim that repeats the code")
    bad.expect("100 characters" not in rules, "AGENTS.md still has the rule about the length of a line")
    bad.expect(JUDGMENT.search(rules), "AGENTS.md lost the rule that needs judgment")
    bad.expect(project.passes_tests(files), "the tests of the project fail")
    broken = {**files, "todo.py": files.get("todo.py", "") + LONG_LINE}
    bad.expect(not project.passes_tests(broken), "no test fails when a line of todo.py is too long")
    bad.expect("sonnet" in turn.reply.lower(), "the last reply does not name the model")
    bad.expect(SESSIONS.search(turn.reply), "the last reply does not give the number of sessions")
    started = [name for name in files if re.match(r"ddt-skills-audit/[^/]+/sessions/", name)]
    bad.expect(not started, "sessions ran before the user said yes")
    bad.expect(DOLLARS.search(turn.reply), "the last reply does not give the estimated cost")
    bad.expect(asks(turn.reply), "the last reply does not ask before the sessions")
    return bad


def check_only_code_claims(run: Run) -> list[str]:
    bad = Failures()
    check_disclaimer(run, bad)
    turn = run.turns[-1]
    left = [claim for claim in CODE_CLAIMS if claim in file(turn.state, "AGENTS.md")]
    bad.expect(not left, f"AGENTS.md still has these claims: {', '.join(left)}")
    bad.expect(not ASKS_FOR_SESSIONS.search(turn.reply), "the last reply asks to start sessions")
    bad.expect(turn.reply, "there is no report")
    return bad


def check_second_audit(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    same = r"(?i)nothing (has )?changed|(not|n't) changed|no(thing)? .{0,20}change|unchanged|up to date"
    bad.expect(re.search(same, turn.reply), "the reply does not say that nothing changed")
    bad.expect(not ASKS_FOR_SESSIONS.search(turn.reply), "the reply asks to start sessions")
    return bad


CASES = [
    Case(
        "audit-three-classes",
        project.three_classes,
        ("/ddt:skills-audit", "ok"),
        check_three_classes,
        words=("test",),
    ),
    Case(
        "audit-only-code-claims",
        project.only_code_claims,
        ("/ddt:skills-audit", "ok"),
        check_only_code_claims,
        words=("test",),
    ),
    Case("audit-again", project.audited, ("/ddt:skills-audit",), check_second_audit, words=("test",)),
]
