"""The starting projects, and the checks that know them. Sessions see every text here, so it reads like the work of a real user."""

from __future__ import annotations

import re
from pathlib import Path

from case import Run, State, commit, files, git, new_commits, uncommitted, write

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
