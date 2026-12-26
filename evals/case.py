"""The types of a case and of a saved run, and the helpers that several cases use."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import subprocess
import tempfile
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path

import project


@dataclass(frozen=True)
class Commit:
    hash: str
    parents: tuple[str, ...]
    subject: str
    files: tuple[str, ...]


@dataclass(frozen=True)
class Checkout:
    path: str
    branch: str
    files: dict[str, str]
    status: str
    merging: bool


@dataclass(frozen=True)
class State:
    checkouts: tuple[Checkout, ...]
    branches: dict[str, str]
    commits: tuple[Commit, ...]


@dataclass(frozen=True)
class Turn:
    message: str
    reply: str
    tools: list
    cost: float
    state: State


@dataclass(frozen=True)
class Run:
    before: State
    turns: tuple[Turn, ...]


@dataclass(frozen=True)
class Case:
    name: str
    prepare: Callable[[Path], Path]
    messages: tuple[str, ...]
    check: Callable[[Run], list[str]]

    def version(self) -> str:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve() / "todo"
            cwd = self.prepare(root)
            return version_of(self.messages, os.path.relpath(cwd, root), capture(root))


def version_of(messages: tuple[str, ...], cwd: str, before: State) -> str:
    data = json.dumps([list(messages), cwd, asdict(before)], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(data.encode()).hexdigest()[:12]


def _files(top: Path, skip: set[Path]) -> dict[str, str]:
    found = {}
    for directory, subdirectories, names in os.walk(top):
        here = Path(directory)
        subdirectories[:] = sorted(
            name
            for name in subdirectories
            if name not in (".git", "__pycache__")
            and here / name not in skip
            and (here / name).relative_to(top).as_posix() != ".claude/worktrees"
        )
        for name in sorted(names):
            path = here / name
            if name not in (".git", "tasks.json") and path.is_file():
                found[path.relative_to(top).as_posix()] = path.read_text(encoding="utf-8", errors="replace")
    return found


def capture(root: Path) -> State:
    """The files and the git state of a project, main checkout first."""
    root = root.resolve()
    listed = project.git(root, "worktree", "list", "--porcelain").split("\n\n")
    entries = [dict(line.partition(" ")[::2] for line in block.splitlines()) for block in listed if block.strip()]
    paths = [Path(entry["worktree"]).resolve() for entry in entries]
    checkouts = []
    for entry, path in zip(entries, paths):
        if not path.is_dir():
            continue
        merge = subprocess.run(
            ["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"],
            cwd=path,
            env=project.git_env(),
            check=False,
            capture_output=True,
        )
        checkouts.append(
            Checkout(
                path=os.path.relpath(path, root),
                branch=entry.get("branch", "").removeprefix("refs/heads/"),
                files=_files(path, set(paths) - {path}),
                status=project.git(path, "-c", "core.quotepath=off", "status", "--porcelain", "-uall"),
                merging=merge.returncode == 0,
            )
        )
    refs = project.git(root, "for-each-ref", "refs/heads", "--format=%(refname:short) %(objectname)")
    commits = []
    for line in project.git(root, "log", "--all", "--topo-order", "--format=%H%x00%P%x00%s").splitlines():
        commit, parents, subject = line.split("\0", 2)
        parents = tuple(parents.split())
        against = (parents[0], commit) if parents else ("--root", commit)
        names = project.git(root, "diff-tree", "-r", "-z", "--name-only", "--no-commit-id", *against)
        commits.append(Commit(commit, parents, subject, tuple(name for name in names.split("\0") if name)))
    return State(tuple(checkouts), dict(line.split(" ", 1) for line in refs.splitlines()), tuple(commits))


def state_from(data: dict) -> State:
    return State(
        tuple(Checkout(**checkout) for checkout in data["checkouts"]),
        data["branches"],
        tuple(Commit(c["hash"], tuple(c["parents"]), c["subject"], tuple(c["files"])) for c in data["commits"]),
    )


def run_from(data: dict) -> Run:
    turns = tuple(Turn(t["message"], t["reply"], t["tools"], t["cost"], state_from(t["state"])) for t in data["turns"])
    return Run(state_from(data["before"]), turns)


def load_cases(repository: Path) -> dict[str, list[Case]]:
    cases = {}
    for path in sorted((repository / "evals" / "cases").glob("*.py")):
        spec = importlib.util.spec_from_file_location(f"cases_{path.stem.replace('-', '_')}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        cases[path.stem] = module.CASES
    return cases


class Failures(list):
    """The failed checks of one run, in plain words."""

    def expect(self, condition: object, message: str) -> None:
        if not condition:
            self.append(message)


# A numbered item at the start of a line, also in bold or as a heading.
NUMBERED = re.compile(r"(?m)^[ \t]{0,6}(?:#+[ \t]*)?(?:\*\*)?(\d{1,3})[.)](?:\*\*)?[ \t]+(.+)$")


def numbered(reply: str) -> list[tuple[int, str]]:
    return [(int(number), text) for number, text in NUMBERED.findall(reply)]


def question_marks(reply: str) -> int:
    """Question marks in the prose. Links and code spans do not count."""
    prose = re.sub(r"https?://\S+|`[^`]*`", "", reply)
    return prose.count("?") + prose.count("？")


def asks(reply: str) -> bool:
    """A question, or a request for an answer such as "For each one, choose"."""
    request = r"(?i)\b(choose|tell me|let me know|reply|you can answer)\b"
    return bool(question_marks(reply)) or bool(re.search(request, reply))


def italian(reply: str) -> bool:
    words = re.findall(r"[a-zàèéìòù]+", reply.lower())
    italian_words = {"il", "la", "che", "di", "è", "per", "non", "una", "un", "con", "sono", "del", "quando", "o", "se"}
    english_words = {"the", "and", "you", "is", "of", "to", "it", "what", "when", "with", "for", "do"}
    count = sum(word in italian_words for word in words)
    return count >= 3 and count > sum(word in english_words for word in words)


def files(state: State, path: str) -> list[str]:
    """The text of the file in every checkout that has it. `path` is relative to a checkout."""
    return [checkout.files[path] for checkout in state.checkouts if path in checkout.files]


def file(state: State, path: str) -> str:
    """The text of the file in the last checkout that has it, or an empty text. Linked worktrees come last."""
    return (files(state, path) or [""])[-1]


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


def checkout_on(state: State, branch: str) -> Checkout | None:
    return next((checkout for checkout in state.checkouts if checkout.branch == branch), None)


def new_commits(before: State, after: State) -> list[Commit]:
    """The commits that the session made, oldest first."""
    old = {commit.hash for commit in before.commits}
    return [commit for commit in reversed(after.commits) if commit.hash not in old]


def uncommitted(state: State, directory: str) -> list[str]:
    paths = [line[3:] for checkout in state.checkouts for line in checkout.status.splitlines()]
    return [path for path in paths if path.startswith(f"{directory}/")]


def design_committed(before: State, after: State) -> bool:
    committed = any(name.startswith("df-docs/") for commit in new_commits(before, after) for name in commit.files)
    return committed and not uncommitted(after, "df-docs")


def unchanged(before: State, after: State) -> list[str]:
    """What differs from the starting project, in plain words. Empty when nothing changed."""
    changes = []
    old = {checkout.path: checkout for checkout in before.checkouts}
    new = {checkout.path: checkout for checkout in after.checkouts}
    for path in sorted(old.keys() | new.keys()):
        if path not in old or path not in new:
            changes.append(f"worktree {path} was {'added' if path in new else 'removed'}")
            continue
        was, now = old[path], new[path]
        changed = sorted(n for n in was.files.keys() | now.files.keys() if was.files.get(n) != now.files.get(n))
        if changed:
            changes.append(f"files changed in {path}: {', '.join(changed)}")
        if was.branch != now.branch:
            changes.append(f"{path} is on branch {now.branch}, was on {was.branch}")
        if was.status != now.status or was.merging != now.merging:
            changes.append(f"the git status of {path} changed")
    if before.branches != after.branches:
        changes.append("branches changed")
    added = new_commits(before, after)
    if added:
        changes.append(f"new commits: {', '.join(commit.subject for commit in added)}")
    return changes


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
