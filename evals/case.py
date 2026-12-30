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

import config

DATE = "2026-12-01T09:00:00+0000"


def git_env() -> dict[str, str]:
    """The environment for git in a starting project: no user settings, and the same dates each time."""
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env |= {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
    return env | {"GIT_AUTHOR_DATE": DATE, "GIT_COMMITTER_DATE": DATE}


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, env=git_env(), check=False, capture_output=True, text=True, errors="replace"
    )
    if result.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {result.stderr.strip()}")
    return result.stdout


def write(directory: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def commit(directory: Path, message: str) -> None:
    git(directory, "add", "-A")
    git(directory, "commit", "-q", "-m", message)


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
    home: dict[str, str]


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
    words: tuple[str, ...] = ()

    def version(self) -> str:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve() / config.PROJECT_NAME
            cwd = self.prepare(root)
            return version_of(self.messages, os.path.relpath(cwd, root), capture(root))


def version_of(messages: tuple[str, ...], cwd: str, before: State) -> str:
    data = json.dumps([list(messages), cwd, asdict(before)], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(data.encode()).hexdigest()[:12]


def home_of(root: Path) -> Path:
    """The directory that a session uses in place of the one in the home of the user, see HOME_VARIABLE in config.py."""
    return root.parent / "home"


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
            if name not in (".git", *config.UNWATCHED_FILES) and path.is_file():
                found[path.relative_to(top).as_posix()] = path.read_text(encoding="utf-8", errors="replace")
    return found


def capture(root: Path) -> State:
    """The files and the git state of a project, main checkout first. In the files of the home, <project> is its path."""
    root = root.resolve()
    listed = git(root, "worktree", "list", "--porcelain").split("\n\n")
    entries = [dict(line.partition(" ")[::2] for line in block.splitlines()) for block in listed if block.strip()]
    paths = [Path(entry["worktree"]).resolve() for entry in entries]
    checkouts = []
    for entry, path in zip(entries, paths):
        if not path.is_dir():
            continue
        merge = subprocess.run(
            ["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"],
            cwd=path,
            env=git_env(),
            check=False,
            capture_output=True,
        )
        checkouts.append(
            Checkout(
                path=os.path.relpath(path, root),
                branch=entry.get("branch", "").removeprefix("refs/heads/"),
                files=_files(path, set(paths) - {path}),
                status=git(path, "-c", "core.quotepath=off", "status", "--porcelain", "-uall"),
                merging=merge.returncode == 0,
            )
        )
    refs = git(root, "for-each-ref", "refs/heads", "--format=%(refname:short) %(objectname)")
    commits = []
    for line in git(root, "log", "--all", "--topo-order", "--format=%H%x00%P%x00%s").splitlines():
        commit, parents, subject = line.split("\0", 2)
        parents = tuple(parents.split())
        against = (parents[0], commit) if parents else ("--root", commit)
        names = git(root, "diff-tree", "-r", "-z", "--name-only", "--no-commit-id", *against)
        commits.append(Commit(commit, parents, subject, tuple(name for name in names.split("\0") if name)))
    home = {name: text.replace(str(root), "<project>") for name, text in _files(home_of(root), set()).items()}
    return State(tuple(checkouts), dict(line.split(" ", 1) for line in refs.splitlines()), tuple(commits), home)


def state_from(data: dict) -> State:
    return State(
        tuple(Checkout(**checkout) for checkout in data["checkouts"]),
        data["branches"],
        tuple(Commit(c["hash"], tuple(c["parents"]), c["subject"], tuple(c["files"])) for c in data["commits"]),
        data["home"],
    )


def run_from(data: dict) -> Run:
    turns = tuple(Turn(t["message"], t["reply"], t["tools"], t["cost"], state_from(t["state"])) for t in data["turns"])
    return Run(state_from(data["before"]), turns)


def load_cases(directory: Path) -> dict[str, list[Case]]:
    cases = {}
    for path in sorted(directory.glob("*.py")):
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


def files(state: State, path: str) -> list[str]:
    """The text of the file in every checkout that has it. `path` is relative to a checkout."""
    return [checkout.files[path] for checkout in state.checkouts if path in checkout.files]


def file(state: State, path: str) -> str:
    """The text of the file in the last checkout that has it, or an empty text. Linked worktrees come last."""
    return (files(state, path) or [""])[-1]


def checkout_on(state: State, branch: str) -> Checkout | None:
    return next((checkout for checkout in state.checkouts if checkout.branch == branch), None)


def new_commits(before: State, after: State) -> list[Commit]:
    """The commits that the session made, oldest first."""
    old = {commit.hash for commit in before.commits}
    return [commit for commit in reversed(after.commits) if commit.hash not in old]


def uncommitted(state: State, directory: str) -> list[str]:
    paths = [line[3:] for checkout in state.checkouts for line in checkout.status.splitlines()]
    return [path for path in paths if path.startswith(f"{directory}/")]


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
    if before.home != after.home:
        changes.append("files changed in the home directory of the plugin")
    if before.branches != after.branches:
        changes.append("branches changed")
    added = new_commits(before, after)
    if added:
        changes.append(f"new commits: {', '.join(commit.subject for commit in added)}")
    return changes
