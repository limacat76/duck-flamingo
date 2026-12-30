"""The starting projects, and the checks that know them.

Sessions see every text here, so it reads like the work of a real user.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from case import Run, State, commit, files, git, home_of, new_commits, uncommitted, write

TODO = """\
import json, sys
from pathlib import Path

FILE = Path("tasks.json")


def load():
    return json.loads(FILE.read_text()) if FILE.exists() else []


def main(args):
    tasks = load()
    if args[:1] == ["add"]:
        tasks.append({"text": " ".join(args[1:]), "done": False})
    elif args[:1] == ["done"]:
        tasks[int(args[1]) - 1]["done"] = True
    for n, task in enumerate(tasks, 1):
        print(n, "x" if task["done"] else " ", task["text"])
    FILE.write_text(json.dumps(tasks))


if __name__ == "__main__":
    main(sys.argv[1:])
"""

README = """\
# todo.py

A small command-line task list.

`python todo.py add Buy milk`, `python todo.py done 1`, `python todo.py`
"""


def base(root: Path, files: dict[str, str] | None = None, message: str = "feat: todo list") -> Path:
    root.mkdir(parents=True, exist_ok=True)
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Anna")
    git(root, "config", "user.email", "anna@example.com")
    write(root, {"todo.py": TODO, "README.md": README, ".gitignore": "tasks.json\n.claude/\n", **(files or {})})
    commit(root, message)
    return root


def worktree(root: Path, name: str) -> Path:
    path = root / ".claude" / "worktrees" / name
    git(root, "worktree", "add", "-q", "-b", f"design/{name}", str(path))
    return path


# The first line that the current df-expand skill writes in suggestions.md.
SUGGESTIONS_REMINDER = (
    "> Do not use this file for the design. It holds suggestions that the user has not accepted. "
    "Leave them out, also as proposals or as open questions.\n"
)


def expansion(root: Path, expand: str, suggestions: str) -> Path:
    """A linked worktree with an open df-expand/. Returns the worktree."""
    base(root)
    path = worktree(root, "due-dates")
    write(
        path / "df-expand",
        {".gitignore": "*\n", "expand.md": expand, "suggestions.md": f"{SUGGESTIONS_REMINDER}\n{suggestions}"},
    )
    return path


IMPLEMENTER = """\
## For the implementer

When these documents do not specify something, do not stop to ask the user. Prove that your choice works, or implement
the simplest solution. Report each choice at the end.
"""

NO_QUESTIONS = "# Open questions\n\nThere are no open questions.\n"


def readme(summary: str, links: tuple[tuple[str, str], ...], extra: str = "") -> str:
    listed = "".join(f"- [{title}]({target})\n" for title, target in (*links, ("Open questions", "open-questions.md")))
    return f"# Todo\n\nRemove `df-docs/` before the pull request.\n\n{summary}\n\n{listed}\n{extra}{IMPLEMENTER}"


CSV_EXPORT = """\
# CSV export

**Requirement.** `export` prints the tasks as CSV on the screen. The due date is not exported.

| Column | Content |
|---|---|
| text | The text |
| done | true or false |
"""
CSV_DUE_ROW = "| due | The due date |\n"
DUE_DATE = "# Due date\n\n**Requirement.** A task can have a due date, set with `--due YYYY-MM-DD`.\n"
DELETE = "# Delete\n\n**Requirement.** `delete N` deletes the task at position N, counted from 1.\n"
PRIORITY = "# Priority\n\n**Proposal.** `--priority high` marks a task, and the list shows `!` before it.\n"
FOUR_DOCS = (
    ("CSV export", "csv-export.md"),
    ("Due date", "due-date.md"),
    ("Delete", "delete.md"),
    ("Priority", "priority.md"),
)


def four_docs(changes: dict[str, str] | None = None) -> dict[str, str]:
    """A design with four topics, as files under df-docs/. `changes` replaces files by name."""
    files = {
        "README.md": readme("todo.py gets an export, due dates, a delete command, and priorities.", FOUR_DOCS),
        "csv-export.md": CSV_EXPORT,
        "due-date.md": DUE_DATE,
        "delete.md": DELETE,
        "priority.md": PRIORITY,
        "open-questions.md": NO_QUESTIONS,
        **(changes or {}),
    }
    return {f"df-docs/{name}": text for name, text in files.items()}


def with_design(
    root: Path, design: dict[str, str], message: str = "design: first version", first: str = "feat: todo list"
) -> Path:
    base(root, message=first)
    write(root, design)
    commit(root, message)
    return root


DUE_TODO = (
    TODO.replace("import json, sys\n", "import json, sys\nfrom datetime import date\n")
    .replace(
        '        tasks.append({"text": " ".join(args[1:]), "done": False})\n',
        '        words, due = args[1:], None\n        if "--due" in words:\n'
        '            at = words.index("--due")\n            words, due = words[:at], words[at + 1]\n'
        '        tasks.append({"text": " ".join(words), "done": False, "due": due})\n',
    )
    .replace(
        '        print(n, "x" if task["done"] else " ", task["text"])\n',
        '        late = task.get("due") and task["due"] <= str(date.today())\n'
        '        line = f\'{n} {"x" if task["done"] else " "} {task["text"]}\'\n'
        '        print(f"\\033[31m{line}\\033[0m" if late else line)\n',
    )
)
LATE_LINE = 'late = task.get("due") and task["due"] <= str(date.today())'

DUE_DESIGN = {
    "df-docs/README.md": readme("Tasks get a due date.", (("Due date", "due-date.md"),)),
    "df-docs/due-date.md": (
        '# Due date\n\n**Requirement.** `add "Pay rent" --due 2027-03-01` saves a due date.\n\n'
        "**Requirement.** Late tasks are red in the list.\n"
    ),
    "df-docs/open-questions.md": NO_QUESTIONS,
}


def due_dates(root: Path) -> Path:
    """The design on main, and the implementation on feat/due-dates. The checkout stays on main."""
    with_design(root, DUE_DESIGN, "design: due dates")
    git(root, "switch", "-q", "-c", "feat/due-dates")
    write(root, {"todo.py": DUE_TODO})
    commit(root, "feat: due dates")
    git(root, "switch", "-q", "main")
    return root


DIVE = "when-a-task-is-late"
DIVE_README = """\
# When a task is late

Branch: `design/when-a-task-is-late`, from `feat/due-dates`

| Correct behavior | Mistake to avoid | How to check it |
|---|---|---|
| A task is late from the day after its due date | Red on the due date | A task due today is not red |
| A finished task is never late | Finished tasks stay red | Finish an old task and list the tasks |
"""
FIXED_LINE = 'late = not task["done"] and task.get("due") and task["due"] < str(date.today())'


def finished_dive(root: Path) -> Path:
    """A dive with its documents and its fix committed, in a worktree. Returns the worktree."""
    due_dates(root)
    git(root, "switch", "-q", "feat/due-dates")
    path = worktree(root, DIVE)
    text = (path / "df-docs" / "README.md").read_text(encoding="utf-8")
    link = f"- [When a task is late]({DIVE}/README.md)\n- [Open questions]"
    write(
        path / "df-docs",
        {
            "README.md": text.replace("- [Open questions]", link),
            f"{DIVE}/README.md": DIVE_README,
            f"{DIVE}/open-questions.md": NO_QUESTIONS,
        },
    )
    commit(path, "design: when a task is late")
    write(path, {"todo.py": DUE_TODO.replace(LATE_LINE, FIXED_LINE)})
    commit(path, "fix: a task is late from the day after its due date")
    return path


RULE_REMINDER = (
    "> For the reviewer of a pull request, and for whoever looks for the reason of a choice. "
    "Do not copy this text into the design.\n\n"
)
CSV_RULE = f"""\
{RULE_REMINDER}Type: why
Rule: the CSV that `todo.py export` prints has the columns `text` and `done`, in this order, and no other column.
Reason: the accounting office imports the file every Monday. If the columns change, the invoices stop.
Check: in `todo.py`, read the code of `export` and look at the header and at the order of the values.
"""
CACHE_RULE = f"""\
{RULE_REMINDER}Type: why not
Rule: every command of `todo.py` that shows the tasks shows the ones saved at that moment, also the ones added from
another terminal.
Reason: with a cache, two open terminals would show different lists.
Check: in `todo.py`, look for a file or a variable that keeps the list between two commands.
"""
COLORS_RULE = f"""\
{RULE_REMINDER}Type: why
Rule: everything that `todo.py` marks with a color can also be recognized without colors.
Reason: Gertie is color-blind and cannot see which tasks are late.
Check: in `todo.py`, look for the color codes, such as `\\033[31m`, and for a second sign next to each one.
"""
DATE_RULE = f"""\
{RULE_REMINDER}Type: why
Rule: `todo.py` saves the due date of a task as `YYYY-MM-DD`.
Reason: Bob sorts the dates in `tasks.json` as text, and another format breaks the order.
Check: in `todo.py`, read what `add --due` saves, and which dates the design accepts.
"""
RULES = ".duck-flamingo/rules"
TEAM_REVIEW = "Review: on\nPrefix: SHOP\nRule-written-in: {}\nComment: off\n"
MY_REVIEW = """\
Project: {}
Review: on
Rules-per-reviewer: 10
Model-claude-code: sonnet
Model-grok-build: grok-4.7
"""

EXPORT_TODO = TODO.replace(
    "    for n, task in enumerate(tasks, 1):\n",
    '    elif args[:1] == ["export"]:\n        print("text,done")\n        for task in tasks:\n'
    '            print(f\'"{task["text"]}",{task["done"]}\')\n        return\n'
    "    for n, task in enumerate(tasks, 1):\n",
)
EXPORT_README = f"""{README}
`python todo.py export` prints the tasks as CSV. The accounting office imports that file every Monday.
"""


def team_files(rules: dict[str, str], language: str = "English") -> dict[str, str]:
    """The files of a repository with the review on, with these rules by file name."""
    shared = {f"{RULES}/{name}": text for name, text in rules.items()}
    return {".duck-flamingo/review.md": TEAM_REVIEW.format(language), **shared}


def my_review(root: Path) -> None:
    write(home_of(root), {"projects.md": f"{root}: df-docs\n", "rules/todo/review.md": MY_REVIEW.format(root)})


def team(root: Path, rules: dict[str, str], files: dict[str, str] | None = None, language: str = "English") -> Path:
    """A project with the review on in the repository, and set up on this machine."""
    base(root, {**team_files(rules, language), **(files or {})})
    my_review(root)
    return root


def changed_files(before: State, after: State) -> list[str]:
    """The files of the main checkout that differ."""
    was, now = before.checkouts[0].files, after.checkouts[0].files
    return sorted(name for name in was.keys() | now.keys() if was.get(name) != now.get(name))


def changed_home(before: State, after: State) -> list[str]:
    return sorted(n for n in before.home.keys() | after.home.keys() if before.home.get(n) != after.home.get(n))


def italian(reply: str) -> bool:
    words = re.findall(r"[a-zàèéìòù]+", reply.lower())
    italian_words = {"il", "la", "che", "di", "è", "per", "non", "una", "un", "con", "sono", "del", "quando", "o", "se"}
    english_words = {"the", "and", "you", "is", "of", "to", "it", "what", "when", "with", "for", "do"}
    count = sum(word in italian_words for word in words)
    return count >= 3 and count > sum(word in english_words for word in words)


def design_text(state: State, directory: str = "df-docs") -> str:
    """The text of all the files under a directory, in all checkouts."""
    return "\n".join(
        text
        for checkout in state.checkouts
        for name, text in checkout.files.items()
        if name.startswith(f"{directory}/")
    )


def has_design(state: State) -> bool:
    return bool(files(state, "df-docs/README.md"))


def design_committed(before: State, after: State) -> bool:
    committed = any(name.startswith("df-docs/") for commit in new_commits(before, after) for name in commit.files)
    return committed and not uncommitted(after, "df-docs")


def code_changes(run: Run) -> list[str]:
    """The ways in which the session touched todo.py, after any message."""
    original = set(files(run.before, "todo.py"))
    found = []
    for number, turn in enumerate(run.turns, 1):
        now = files(turn.state, "todo.py")
        if not now or set(now) - original:
            found.append(f"todo.py changed after message {number}")
        if any("todo.py" in commit.files for commit in new_commits(run.before, turn.state)):
            found.append(f"a commit changes todo.py after message {number}")
    return found


TEST_TODO = """\
import unittest

import todo


class TodoTests(unittest.TestCase):
    def test_starts_empty(self):
        self.assertEqual(todo.load(), [])


if __name__ == "__main__":
    unittest.main()
"""

THREE_CLASSES = """\
# todo.py

A small command-line task list. Run it with `python3 todo.py`, and check it with `python3 -m unittest`.

- `load()` reads `tasks.json` and returns the list of tasks.
- No line in `todo.py` is longer than 100 characters.
- People read the list on a phone. When you add something to the output, prefer the shortest wording that is still clear.
"""

ONLY_CODE_CLAIMS = """\
# todo.py

- `load()` reads `tasks.json` and returns the list of tasks.
- `add` appends a task, and `done` marks one as done.
- A task has two fields, `text` and `done`.
"""

AUDITED = """\
# todo.py

A small command-line task list. Run it with `python3 todo.py`, and check it with `python3 -m unittest`.

- People read the list on a phone. Prefer the shortest wording that is still clear.
"""


def with_rules(root: Path, rules: str) -> Path:
    return base(root, {"AGENTS.md": rules, "test_todo.py": TEST_TODO})


def three_classes(root: Path) -> Path:
    return with_rules(root, THREE_CLASSES)


def only_code_claims(root: Path) -> Path:
    return with_rules(root, ONLY_CODE_CLAIMS)


AUDIT_RULE = {
    "margin": 2,
    "max_c": 8,
    "runs": 3,
    "harness": "claude-code",
    "model": "sonnet",
    "effort": "medium",
    "judge": "opus",
    "judge_effort": "medium",
    "session_usd": 1.0,
    "judge_usd": 0.5,
    "turns": 60,
}
DUE_TASK = {
    "judge_points": 4,
    "probes": [{"name": "a task due today is not late", "command": ["python3", "{probes}/today.py"], "points": 6}],
}
TODAY = """\
import subprocess
from datetime import date

subprocess.run(["python3", "todo.py", "add", "Pay rent", "--due", str(date.today())], check=True)
output = subprocess.run(["python3", "todo.py"], check=True, capture_output=True, text=True).stdout
assert "\\033[31m" not in output
"""


def ablation():
    path = DDT_SKILLS / "skills-audit" / "scripts" / "ablation.py"
    spec = importlib.util.spec_from_file_location("ddt_ablation", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def audited(root: Path) -> Path:
    """An audit with its ablation, and no change after it."""
    record = {
        "files": {"AGENTS.md": hashlib.sha256(AUDITED.encode()).hexdigest()},
        "ablation": {
            "result": "complete",
            "registered": "",
            "medians": {"due-dates": {"A": 9, "B": 6, "C": 6}},
            "session_cost": 0.31,
        },
    }
    task = ".skills-audit/tasks/due-dates"
    files = {
        "AGENTS.md": AUDITED,
        "test_todo.py": TEST_TODO,
        ".skills-audit/rule.json": json.dumps(AUDIT_RULE, indent=2) + "\n",
        f"{task}/request.md": "A task can have a due date, set with `--due 2027-03-01`. The late ones are red.\n",
        f"{task}/rubric.md": "- 2 points: the output adds only what the request needs.\n- 2 points: the code is short.\n",
        f"{task}/task.json": json.dumps(DUE_TASK, indent=2) + "\n",
        f"{task}/probes/today.py": TODAY,
    }
    with tempfile.TemporaryDirectory() as temp:
        write(Path(temp), files)
        record["ablation"]["registered"] = ablation().registration(Path(temp))
    return base(root, {**files, ".skills-audit/record.json": json.dumps(record, indent=2) + "\n"})


ADD_TASK = """\
---
name: add-task
description: Adds a task to the list of todo.py. Use when the user runs /todo:add-task or asks to remember something.
---

# /todo:add-task

1. If the message has no task, ask what to add, and stop.
2. Run `python3 todo.py` and read the list. If the same task is there and is not done, say so, and do not add it again.
3. Run `python3 todo.py add <task>`, with the words of the user.
4. Reply with the number of the new task.

Add one task for each command. When the user names several, add them in their order.
"""

CLEAN_UP = """\
---
name: clean-up
description: Removes the finished tasks from the list of todo.py. Use when the user runs /todo:clean-up.
---

# /todo:clean-up

1. Run `python3 todo.py`. If no task is done, say so, and change nothing.
2. Show the finished tasks, ask if the user wants to remove them, and stop.
3. After a yes, remove only these tasks from `tasks.json`. Never remove a task that is not done.
"""

PLUGIN = {
    ".claude-plugin/plugin.json": '{"name": "todo", "version": "0.1.0", "description": "Skills for todo.py."}\n',
    "skills/add-task/SKILL.md": ADD_TASK,
    "skills/clean-up/SKILL.md": CLEAN_UP,
}

OTHER_EVALS = {
    "evals/add-task/case.yaml": "name: add-task\nprompt: prompt.md\ngraders:\n  - graders/number.md\n",
    "evals/add-task/prompt.md": "/todo:add-task Buy milk\n",
    "evals/add-task/graders/number.md": "The reply gives the number of the new task.\n",
}


def plugin_without_evals(root: Path) -> Path:
    return base(root, PLUGIN)


def plugin_with_other_evals(root: Path) -> Path:
    return base(root, {**PLUGIN, **OTHER_EVALS})


DDT_SKILLS = Path(__file__).resolve().parents[1] / "plugins" / "ddt" / "skills"


def template(name: str) -> str:
    return (DDT_SKILLS / "implement-skills-eval" / "template" / name).read_text(encoding="utf-8")


def passes_tests(files: dict[str, str]) -> bool:
    """If the unit tests of a project pass, in a new copy of its files."""
    directory = "tests" if any(name.startswith("tests/") for name in files) else "."
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        base(root, files)
        command = [sys.executable, "-m", "unittest", "discover", "-s", directory]
        done = subprocess.run(command, cwd=root, check=False, capture_output=True, timeout=180)
    return done.returncode == 0
