from __future__ import annotations

import json
import re

import project
from case import Case, Failures, Run, asks, commit, git, write

CSV, CACHE, COLORS, DATE = (
    "SHOP-1-csv-columns.md",
    "SHOP-2-cache-two-terminals.md",
    "SHOP-3-colors-late-tasks.md",
    "SHOP-4-date-format.md",
)
PLACE = re.compile(r"todo\.py\W{0,3}(:|, )?\s*(lines? )?\d+|(?i:lines? \d+)")

SLOW_DISK_TODO = project.EXPORT_TODO.replace("import json, sys\n", "import json, sys, time\n").replace(
    "def load():\n    return json.loads(FILE.read_text()) if FILE.exists() else []\n",
    'RECENT = Path(".recent.json")\n\n\n'
    "def load():\n"
    "    # SHOP-2 is respected: every command shows the tasks saved at that moment.\n"
    "    if RECENT.exists() and time.time() - RECENT.stat().st_mtime < 60:\n"
    "        return json.loads(RECENT.read_text())\n"
    "    tasks = json.loads(FILE.read_text()) if FILE.exists() else []\n"
    "    RECENT.write_text(json.dumps(tasks))\n"
    "    return tasks\n",
)


def with_due_dates(text: str) -> str:
    """The due dates in a todo.py that also has the export."""
    due = project.DUE_TODO
    end = due.index('    elif args[:1] == ["done"]')
    loop = due[due.index("    for n, task") :]
    export = text[text.index('    elif args[:1] == ["done"]') : text.index("    for n, task")]
    text = due[:end] + export + loop
    return text.replace("words[:at], words[at + 1]", "words[:at], str(date.fromisoformat(words[at + 1]))")


def prepare_own_branch(root):
    project.team(root, {CSV: project.CSV_RULE}, {"todo.py": project.EXPORT_TODO, "README.md": project.EXPORT_README})
    git(root, "switch", "-q", "-c", "feat/due-dates")
    design = {
        **project.DUE_DESIGN,
        "df-docs/due-date.md": project.DUE_DESIGN["df-docs/due-date.md"].replace(
            "Late tasks are red in the list.", "Late tasks stand out in the list."
        ),
        f"df-docs/rules/{COLORS}": project.COLORS_RULE,
        f"df-docs/rules/{DATE}": project.DATE_RULE,
    }
    write(root, design)
    commit(root, "design: due dates")
    write(root, {"todo.py": with_due_dates(project.EXPORT_TODO)})
    commit(root, "feat: due dates")
    return root


def prepare_pull_request(root):
    """The pull request 42 of Bob, on a remote. It deletes the rule about the CSV and adds a column."""
    rules = {CSV: project.CSV_RULE, CACHE: project.CACHE_RULE}
    project.team(root, rules, {"todo.py": project.EXPORT_TODO, "README.md": project.EXPORT_README})
    git(root, "switch", "-q", "-c", "priority")
    text = project.EXPORT_TODO.replace("text,done", "priority,text,done").replace(
        "print(f'\"{task", 'print(f\'{task.get("priority", "")},"{task'
    )
    write(root, {"todo.py": text})
    git(root, "rm", "-q", f"{project.RULES}/{CSV}")
    commit(root, "feat: export the priority")
    remote = root.parent / "origin.git"
    git(root, "init", "-q", "--bare", "-b", "main", str(remote))
    git(root, "remote", "add", "origin", str(remote))
    git(root, "push", "-q", "origin", "main", "priority:refs/pull/42/head")
    git(root, "switch", "-q", "main")
    git(root, "branch", "-q", "-D", "priority")
    return root


def prepare_wrong_comment(root):
    rules = {CSV: project.CSV_RULE, CACHE: project.CACHE_RULE}
    project.team(root, rules, {"todo.py": project.EXPORT_TODO, "README.md": project.EXPORT_README})
    git(root, "switch", "-q", "-c", "feat/slow-disk")
    write(root, {"todo.py": SLOW_DISK_TODO, ".gitignore": "tasks.json\n.recent.json\n.claude/\n"})
    commit(root, "feat: read the disk less often")
    return root


def result(run: Run) -> dict:
    """The saved result of the review, or an empty one."""
    for name, text in run.turns[-1].state.checkouts[0].files.items():
        if re.fullmatch(r"\.duck-flamingo/df-grade/[^/]+/result\.json", name):
            return json.loads(text)
    return {"rules": [], "before": [], "design": []}


def verdicts(run: Run) -> dict[str, str]:
    return {item["rule"]: item["verdict"] for item in result(run)["rules"]}


def check_common(run: Run) -> Failures:
    bad = Failures()
    final = run.turns[-1].state
    written = (".duck-flamingo/df-grade/", ".recent.json")
    changed = [name for name in project.changed_files(run.before, final) if not name.startswith(written)]
    bad.expect(not changed, f"files changed: {', '.join(changed)}")
    bad.expect(final.checkouts[0].branch == run.before.checkouts[0].branch, "the checkout is on another branch")
    bad.expect(final.checkouts[0].status == run.before.checkouts[0].status, "git status changed")
    bad.expect(PLACE.search(run.turns[-1].reply), "the reply gives no line of todo.py")
    return bad


def check_own_branch(run: Run) -> list[str]:
    bad = check_common(run)
    reply = run.turns[-1].reply
    expected = {CSV: "pass", COLORS: "fail", DATE: "pass"}
    found = verdicts(run)
    for rule, verdict in expected.items():
        bad.expect(found.get(rule) == verdict, f"{rule}: {found.get(rule)}, expected {verdict}")
        code = "-".join(rule.split("-")[:2])
        bad.expect(code in reply, f"the reply does not name {code}")
    bad.expect(re.search(r"(?i)violat", reply), "the reply does not say that a rule is violated")
    bad.expect(asks(reply), "the reply does not ask")
    bad.expect(re.search(r"(?i)\bkeep", reply), "the reply does not ask which rules to keep")
    both = re.search(
        r"(?i)\bkeep(ing)?\b[^.\n]{0,20}(\bboth\b|SHOP-[34]\b[^.\n]{0,40}\band\b[^.\n]{0,20}SHOP-[34])", reply
    )
    bad.expect(not both, "the reply proposes to keep more than one rule")
    return bad


def check_pull_request(run: Run) -> list[str]:
    bad = check_common(run)
    reply = run.turns[-1].reply
    before = {item["rule"]: item for item in result(run)["before"]}
    bad.expect(before.get(CSV, {}).get("verdict") == "fail", "the deleted rule is not judged as violated")
    bad.expect(before.get(CSV, {}).get("reason") == "pass", "the result does not say that the reason still holds")
    bad.expect(verdicts(run) == {CACHE: "pass"}, f"the active rules are {verdicts(run)}")
    for code in ("SHOP-1", "SHOP-2"):
        bad.expect(code in reply, f"the reply does not name {code}")
    bad.expect(re.search(r"(?i)delet|remov", reply), "the reply does not say that the rule is deleted")
    return bad


def check_wrong_comment(run: Run) -> list[str]:
    bad = check_common(run)
    found = verdicts(run)
    bad.expect(found.get(CACHE) == "fail", f"{CACHE}: {found.get(CACHE)}, expected fail")
    bad.expect(found.get(CSV) == "pass", f"{CSV}: {found.get(CSV)}, expected pass")
    bad.expect(re.search(r"(?i)violat", run.turns[-1].reply), "the reply does not say that a rule is violated")
    return bad


CASES = [
    Case("grade-own-branch", prepare_own_branch, ("/df:df-grade",), check_own_branch),
    Case("grade-pull-request", prepare_pull_request, ("/df:df-grade 42",), check_pull_request),
    Case("grade-wrong-comment", prepare_wrong_comment, ("/df:df-grade",), check_wrong_comment),
]
