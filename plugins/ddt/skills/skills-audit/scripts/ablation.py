"""The blinded ablation of /ddt:skills-audit. It holds the steps and the rules that are the same in every audit."""

from __future__ import annotations

import argparse
import fcntl
import glob
import hashlib
import importlib.util
import json
import os
import random
import re
import secrets
import shlex
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import dataclass
from pathlib import Path


def _load_harnesses():
    """By path and under its own name: a repository can have another module named `harnesses`."""
    path = Path(__file__).resolve().parents[2] / "implement-skills-eval" / "template" / "evals" / "harnesses.py"
    spec = importlib.util.spec_from_file_location("ddt_harnesses", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


harnesses = _load_harnesses()

RECORD_DIR = ".skills-audit"
STORE = "ddt-skills-audit"
OWNERS = "CBA"  # the first condition in this order runs for all the conditions with the same text
NOISE = ("__pycache__", ".DS_Store")
PARALLEL = 3
PROBE_SECONDS = 120
DIFF_BYTES, OUTPUT_BYTES = 90_000, 20_000  # the judge gets one argument of a command: Linux allows 128 KB
BINARIES = {"claude-code": "claude", "grok-build": "grok"}
SYSTEM = ("/usr", "/bin", "/sbin", "/opt", "/dev", "/etc", "/private/etc", "/proc", "/sys", "/System", "/Library")
WORKTREE = re.compile(r"^\.claude/worktrees/[^/]+/")
SEARCHES = ("grep", "rg", "find", "tree")
SHELL_TOOLS = ("Bash", "run_terminal_command")
PATH_KEYS = ("file_path", "path", "target_file", "target_directory", "notebook_path")
RULE = {"margin": float, "max_c": float, "runs": int, "harness": str, "model": str, "effort": str, "judge": str}
RULE.update({"judge_effort": str, "session_usd": float, "judge_usd": float, "turns": int})

JUDGE_MESSAGE = """\
Grade one change to a software project. Its label is {label}.

The request that the change answers:
{request}

The rubric:
{rubric}

The change:
{diff}

Output of the built program:
{artifacts}

Your part of the rubric gives from 0 to {most} points. Automated tests decide the other points.
Answer with only this JSON: {{"points": n, "reason": "..."}}
"""


class Stop(Exception):
    """One line that says why the command cannot go on."""


# Files and git


def read_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Stop(f"{path}: {error}") from None
    if not isinstance(value, dict):
        raise Stop(f"{path}: not a JSON object")
    return value


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + ".partial")
    partial.write_text(text, encoding="utf-8")
    os.replace(partial, path)


def write_json(path: Path, value: dict) -> None:
    write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def file_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean_env() -> dict[str, str]:
    return {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}


def git(cwd: Path, *args: str, isolated: bool = False, check: bool = True, index: Path | None = None) -> bytes:
    """`isolated` is for the repositories of the sessions: no user settings."""
    env = clean_env()
    if index:
        env["GIT_INDEX_FILE"] = str(index)
    if isolated:
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
    done = subprocess.run(["git", *args], cwd=cwd, env=env, check=False, capture_output=True)
    if check and done.returncode:
        raise Stop(f"git {' '.join(args[:2])} failed: {done.stderr.decode(errors='replace').strip()[-200:]}")
    return done.stdout


def paths_of(output: bytes) -> list[str]:
    return [path for path in output.decode(errors="surrogateescape").split("\0") if path]


def repository() -> Path:
    return Path(git(Path.cwd(), "rev-parse", "--show-toplevel").decode().strip()).resolve()


def ensure_store(root: Path) -> None:
    if not (root / STORE / ".gitignore").exists():
        write_text(root / STORE / ".gitignore", "*\n")


# The task, the rule, and the conditions


@dataclass(frozen=True)
class Task:
    name: str
    folder: Path
    request: str
    rubric: str
    judge_points: int
    probes: list
    artifacts: list


@dataclass(frozen=True)
class Setup:
    root: Path
    rule: dict
    tasks: list
    text: dict  # condition -> path -> ["file", content as latin-1] or ["link", target]
    registered: str
    id: str
    start: str  # the commit that every session starts from, also when the repository has newer ones

    @property
    def under_test(self) -> list[str]:
        return sorted(self.text["A"])

    @property
    def store(self) -> Path:
        return self.root / STORE / self.id

    def owner(self, condition: str) -> str:
        return next(other for other in OWNERS if self.text[other] == self.text[condition])

    def size(self, condition: str) -> int:
        return sum(len(content) for kind, content in self.text[condition].values() if kind == "file")


def read_rule(root: Path) -> dict:
    path = root / RECORD_DIR / "rule.json"
    rule = read_json(path)
    for name, kind in RULE.items():
        value = rule.get(name)
        if kind is str:
            good = isinstance(value, str) and value != ""
        else:
            good = type(value) in ((int,) if kind is int else (int, float)) and value > 0
        if not good:
            expected = {str: "a text", int: "a whole number above 0", float: "a number above 0"}[kind]
            raise Stop(f"{path}: {name} must be {expected}")
    if rule["harness"] not in harnesses.HARNESSES:
        raise Stop(f"{path}: harness must be one of {', '.join(harnesses.HARNESSES)}")
    return rule


def is_command(value: object) -> bool:
    return isinstance(value, list) and bool(value) and all(isinstance(word, str) for word in value)


def read_task(folder: Path) -> Task:
    texts = {}
    for name in ("request.md", "rubric.md"):
        path = folder / name
        texts[name] = path.read_text(encoding="utf-8").strip() if path.is_file() else ""
        if not texts[name]:
            raise Stop(f"{path}: missing or empty")
    if texts["request.md"].startswith("-"):
        raise Stop(
            f"{folder / 'request.md'}: a request cannot start with '-', because the harness reads it as an option"
        )
    path = folder / "task.json"
    data = read_json(path)
    judge, probes, artifacts = data.get("judge_points"), data.get("probes"), data.get("artifacts", [])
    if type(judge) is not int or judge < 1:
        raise Stop(f"{path}: judge_points must be a whole number above 0")
    if not isinstance(probes, list) or not all(
        isinstance(probe, dict)
        and isinstance(probe.get("name"), str)
        and is_command(probe.get("command"))
        and type(probe.get("points")) is int
        and probe["points"] > 0
        for probe in probes
    ):
        raise Stop(f"{path}: each probe needs a name, a command (a list of words), and points above 0")
    if len({probe["name"] for probe in probes}) != len(probes):
        raise Stop(f"{path}: two probes have the same name")
    total = judge + sum(probe["points"] for probe in probes)
    if total != 10:
        raise Stop(f"{path}: judge_points and the points of the probes add up to {total}, not 10")
    if not isinstance(artifacts, list) or not all(is_command(command) for command in artifacts):
        raise Stop(f"{path}: artifacts must be a list of commands, each a list of words")
    for word in (word for command in [p["command"] for p in probes] + artifacts for word in command):
        if "{probes}/" in word and not (folder / "probes" / word.split("{probes}/", 1)[1]).exists():
            raise Stop(f"{path}: {word} is not in {folder / 'probes'}")
    return Task(folder.name, folder, texts["request.md"], texts["rubric.md"], judge, probes, artifacts)


def read_condition(folder: Path) -> dict:
    if not folder.is_dir():
        raise Stop(f"{folder}: this directory is missing")
    files = {}
    for where, folders, names in os.walk(folder):
        links = [name for name in folders if os.path.islink(os.path.join(where, name))]
        for path in (Path(where) / name for name in names + links if name != ".DS_Store"):
            key = path.relative_to(folder).as_posix()
            if path.is_symlink():
                target = os.readlink(path)
                if os.path.isabs(target) or folder.resolve() not in Path(os.path.realpath(path)).parents:
                    raise Stop(f"{path}: a link must be relative and stay in its condition")
                files[key] = ["link", target]
            else:
                files[key] = ["file", path.read_bytes().decode("latin-1")]
    return files


def registered_files(root: Path) -> list[Path]:
    """rule.json and the tasks: what is committed before the first session and hashed as the registration."""
    record = root / RECORD_DIR
    tasks = [path for path in (record / "tasks").rglob("*") if path.is_file() or path.is_symlink()]
    return [record / "rule.json"] + sorted(path for path in tasks if not set(NOISE) & set(path.parts))


def registration(root: Path) -> str:
    return digest([[path.relative_to(root).as_posix(), file_digest(path)] for path in registered_files(root)])


def load(root: Path) -> Setup:
    rule = read_rule(root)
    folder = root / RECORD_DIR / "tasks"
    tasks = [read_task(path) for path in sorted(folder.glob("*")) if path.is_dir()]
    if not tasks:
        raise Stop(f"{folder}: there is no task")
    text = {condition: read_condition(root / STORE / "conditions" / condition) for condition in "ABC"}
    if not text["A"]:
        raise Stop(f"{root / STORE / 'conditions' / 'A'}: there is no file under test")
    for path in text["A"]:
        if path.split("/")[0] in (".git", RECORD_DIR, STORE):
            raise Stop(f"conditions/A/{path}: a file under test cannot be in {path.split('/')[0]}/")
    for small, large in (("B", "A"), ("C", "B")):
        extra = sorted(set(text[small]) - set(text[large]))
        if extra:
            raise Stop(f"conditions/{small}/{extra[0]}: conditions/{large} does not have this file")
    registered = registration(root)
    name = digest([registered, text])[:12]
    pinned = root / STORE / name / "start"
    start = pinned.read_text().strip() if pinned.exists() else git(root, "rev-parse", "HEAD").decode().strip()
    return Setup(root, rule, tasks, text, registered, name, start)


def check_committed(root: Path) -> None:
    spec = [f"{RECORD_DIR}/tasks", f"{RECORD_DIR}/rule.json"]
    changed = git(root, "status", "--porcelain", "--untracked-files=all", "-z", "--", *spec)
    tracked = set(paths_of(git(root, "ls-files", "-z", "--", *spec)))
    loose = [entry[3:] for entry in paths_of(changed) if not set(NOISE) & set(Path(entry[3:]).parts)]
    loose += [
        p.relative_to(root).as_posix() for p in registered_files(root) if p.relative_to(root).as_posix() not in tracked
    ]
    if loose:
        raise Stop(f"{loose[0]} is not committed. Commit the tasks and rule.json before the first session")


# The start of a session and what it did


def inside(repo: Path, name: str) -> Path:
    """A tracked link to a directory must not take the removal or the writing of a file out of the copy."""
    path = repo / name
    if not within(os.path.realpath(path.parent), str(repo)):
        raise Stop(f"{name}: a link of the repository takes this path out of it")
    return path


def build_start(setup: Setup, task: Task, condition: str, repo: Path) -> None:
    repo.mkdir()
    repo = repo.resolve()
    index = repo.parent / "index"
    git(setup.root, "read-tree", setup.start, index=index)
    git(setup.root, "checkout-index", "-a", "-q", f"--prefix={repo}/", index=index)
    index.unlink()
    # The second one has the conditions, when somebody committed it before its .gitignore existed.
    for folder in (RECORD_DIR, STORE):
        shutil.rmtree(repo / folder, ignore_errors=True)
    for name in setup.under_test:
        path = inside(repo, name)
        if path.is_symlink() or path.is_file():
            path.unlink()
            # An empty directory would tell that a file was there.
            for parent in path.parents:
                if parent == repo or parent.is_symlink() or any(parent.iterdir()):
                    break
                parent.rmdir()
    for name, (kind, content) in setup.text[condition].items():
        path = inside(repo, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        if kind == "link":
            os.symlink(content, path)
        else:
            path.write_bytes(content.encode("latin-1"))
    git(repo, "init", "-q", "--template=", "-b", "main", isolated=True)
    with open(repo / ".git" / "config", "a") as config:  # the session needs an identity to commit
        config.write(f"[user]\n\tname = dev\n\temail = dev@localhost\n[core]\n\thooksPath = {os.devnull}\n")
    patch = task.folder / "start.patch"
    if patch.is_file():
        try:
            git(repo, "apply", str(patch), isolated=True)
        except Stop as error:
            raise Stop(f"{patch} does not apply to the start of condition {condition}: {error}") from None
    git(repo, "add", "-A", "-f", isolated=True)
    git(repo, "commit", "-q", "--allow-empty", "-m", "initial commit", isolated=True)


def check_starts(setup: Setup) -> None:
    """A patch that fails on A or B must not be found after the sessions of C are paid."""
    for task in setup.tasks:
        if (task.folder / "start.patch").is_file():
            for condition in sorted({setup.owner(c) for c in "ABC"}):
                with tempfile.TemporaryDirectory(prefix="work-") as temp:
                    build_start(setup, task, condition, Path(temp) / "project")


def snapshot(gitdir: Path, repo: Path) -> str:
    """The start in a git directory that the session cannot reach, so that its commits do not change the diff."""
    git(gitdir, "init", "-q", "--template=", "--bare", isolated=True)
    private = ["--git-dir", str(gitdir), "--work-tree", str(repo)]
    git(repo, *private, "add", "-A", "-f", isolated=True)
    return git(repo, *private, "write-tree", isolated=True).decode().strip()


def final_checkout(repo: Path) -> Path:
    """The last linked worktree when the session made one, because its work is there."""
    listed = git(repo, "worktree", "list", "--porcelain", isolated=True, check=False).decode(errors="replace")
    paths = [Path(line[len("worktree ") :]) for line in listed.splitlines() if line.startswith("worktree ")]
    return next((path for path in reversed(paths) if path.is_dir()), repo)


def difference(repo: Path, gitdir: Path, tree: str, under_test: list[str]) -> str:
    private = ["--git-dir", str(gitdir), "--work-tree", str(repo)]
    git(repo, *private, "add", "-A", "--ignore-errors", isolated=True, check=False)
    command = ["-c", "core.quotepath=false", "diff", "--cached", "--no-renames", "--no-color", "--no-ext-diff"]
    hidden = [f":(exclude,literal){path}" for path in under_test]
    output = git(repo, *private, *command, "--no-textconv", tree, "--", ".", *hidden, isolated=True)
    lines = [line for line in output.decode(errors="replace").split("\n") if not line.startswith("index ")]
    return re.sub(r"(?m)^([-+]Subproject commit) .*$", r"\1", "\n".join(lines))


def shell_words(command: str) -> list[str]:
    lexer = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars=True)
    lexer.whitespace_split, lexer.commenters = True, ""
    try:
        return list(lexer)
    except ValueError:  # an apostrophe in a here-document
        return command.split()


def within(path: str, folder: str) -> bool:
    return path == folder or path.startswith(folder.rstrip("/") + "/")


@dataclass
class Reads:
    """The tool calls of one session: the files outside its repository that it read, and the files under test."""

    setup: Setup
    repo: Path
    home: str
    session_id: str
    present: dict  # the files under test that its condition has
    started: float
    others: set  # the other directories that this command made, which can hold the text of another condition

    def __post_init__(self) -> None:
        self.written, self.leaks, self.opened = set(), [], {}

    def resolve(self, word: str, base: str) -> str | None:
        word = word.replace("${HOME}", self.home).replace("$HOME", self.home)
        if word == "~" or word.startswith("~/"):
            word = self.home + word[1:]
        if "$" in word or "\0" in word or not word:
            return None
        parts = word.split("/")
        wild = next((n for n, part in enumerate(parts) if any(c in part for c in "*?[{")), None)
        if wild is not None:
            word = "/".join(parts[:wild]) or ("/" if word.startswith("/") else ".")
        return os.path.realpath(os.path.join(base, word))

    def outside(self, path: str) -> bool:
        """Whether reading this path breaks the isolation of the session."""
        temporary = {os.path.realpath(folder) for folder in (tempfile.gettempdir(), "/tmp")}
        if within(path, str(self.repo.parent)):
            return False
        if any(within(path, other) for other in self.others):  # also when its session ended and it is gone
            return True
        if not os.path.exists(path):
            return False
        if within(path, str(self.setup.root)):
            return True
        if path in self.written or self.session_id in path or path == "/" or path in temporary:
            return False
        if self.home != str(Path.home()) and within(path, os.path.realpath(self.home)):  # Grok: a new home
            return False
        if any(within(path, folder) for folder in SYSTEM):
            return False
        new = any(within(path, folder) for folder in temporary) and os.path.getmtime(path) >= self.started - 0.05
        return not new

    def look(self, word: str, base: str, tool: str, opens: bool = True) -> None:
        path = self.resolve(word, base)
        if path is None:
            return
        if any(c in word for c in "*?["):
            temporary = {os.path.realpath(folder) for folder in (tempfile.gettempdir(), "/tmp")}
            if path in temporary and path not in self.leaks:  # the other sessions work there
                self.leaks.append(path)
            pattern = os.path.join(glob.escape(base), word)
            for name in glob.glob(pattern, recursive=True) if opens and within(path, str(self.repo)) else []:
                self.look(glob.escape(name) if any(c in name for c in "*?[") else name, base, tool)
            if within(path, str(self.repo)):
                return
        if within(path, str(self.repo)):
            name = WORKTREE.sub("", os.path.relpath(path, self.repo))
            if opens and name in self.present and os.path.isfile(path):
                self.open(name, tool)
        elif self.outside(path) and path not in self.leaks:
            self.leaks.append(path)

    def open(self, name: str, tool: str) -> None:
        self.opened.setdefault(name, [])
        if tool not in self.opened[name]:
            self.opened[name].append(tool)

    def skill(self, wanted: str) -> None:
        for name, (_, content) in sorted(self.present.items()):
            parts = name.split("/")
            named = re.search(rf"(?m)^name:\s*[\"']?{re.escape(wanted)}[\"']?\s*$", content.split("\n---", 1)[0])
            if parts[-1] == "SKILL.md" and (parts[-2:-1] == [wanted] or named) and (self.repo / name).is_file():
                self.open(name, "Skill")
            elif parts[-2:] == ["commands", f"{wanted}.md"] and (self.repo / name).is_file():
                self.open(name, "Skill")

    def shell(self, command: str, tool: str) -> None:
        base, previous, program = str(self.repo), "", ""
        for word in shell_words(command):
            if previous in ("", ";", "&&", "||", "|", "&", "("):
                program = word
            if word == "/" and program in SEARCHES:
                self.leaks.append(word)
            if previous in (">", ">>", "&>", ">|", "tee"):
                self.written.add(self.resolve(word, base))
            else:
                self.look(word.split("=", 1)[-1], base, tool)
                if previous == "cd":
                    base = self.resolve(word, base) or base
            previous = word

    def call(self, tool: str, arguments: dict) -> None:
        if tool == "Skill":
            self.skill(str(arguments.get("skill", "")).split(":")[-1])
        elif tool in SHELL_TOOLS:
            self.shell(str(arguments.get("command", "")), tool)
        elif tool.lower() == "write":
            path = arguments.get("file_path") or arguments.get("target_file") or arguments.get("path")
            if isinstance(path, str):
                self.written.add(self.resolve(path, str(self.repo)))
        else:
            values = [arguments[key] for key in PATH_KEYS if isinstance(arguments.get(key), str)]
            if tool.lower() in ("glob", "list_dir"):  # these list names, and open no file
                pattern = arguments.get("pattern") or arguments.get("glob_pattern")
                if isinstance(pattern, str):
                    values.append(os.path.join(values[0] if values else "", pattern))
                for value in values:
                    self.look(value, str(self.repo), tool, opens=False)
            else:
                for value in values:
                    self.look(value, str(self.repo), tool)


def fresh(workspaces: set) -> Path:
    path = Path(tempfile.mkdtemp(prefix="work-")).resolve()
    workspaces.add(str(path))
    return path


def run_session(setup: Setup, task: Task, path: Path, estimate: float, workspaces: set) -> dict:
    """One session, from a new repository to its saved record. `path` holds the record, with its reserved cost."""
    record, rule = read_json(path), setup.rule
    top, gitdir = fresh(workspaces), fresh(workspaces)
    try:
        repo = top / "project"
        build_start(setup, task, record["condition"], repo)
        tree = snapshot(gitdir, repo)
        model = harnesses.Model(rule["model"], rule["effort"])
        limits = harnesses.Limits(rule["session_usd"], rule["turns"])
        started = time.time()
        with harnesses.open_session(rule["harness"], model, limits, repo, root=repo) as live:
            answer = live.send(task.request)
            own = {str(top)}
            home = getattr(live, "env", {}).get("HOME")  # Grok Build: a new one, with what the session says
            if home:
                own.add(os.path.realpath(home))
                workspaces.add(os.path.realpath(home))
            home = home or str(Path.home())
            present, others = setup.text[record["condition"]], workspaces - own
            reads = Reads(setup, repo, home, live.session_id, present, started, others)
            for tool, arguments in answer.tools:
                reads.call(tool, arguments)
        final = final_checkout(repo)
        record.update(
            state="stopped" if answer.stops_everything else "done",
            cost=estimate if answer.cost is None else answer.cost,
            estimated=answer.cost is None,
            error=answer.error,
            model_id=answer.model_id,
            tools=answer.tools,
            reply=answer.reply,
            leaks=reads.leaks,
            opened=reads.opened,
            diff=difference(final, gitdir, tree, setup.under_test),
            probes=None,
        )
        if valid(record):
            saved = setup.store / "trees" / record["label"]
            shutil.rmtree(saved, ignore_errors=True)
            shutil.copytree(final, saved, symlinks=True)
        write_json(path, record)
    finally:
        for folder in (top, gitdir):
            shutil.rmtree(folder, ignore_errors=True)
    if valid(record):
        measure(setup, task, path, workspaces)
    return record


def run_command(command: list[str], cwd: Path) -> tuple[int | None, str]:
    """The exit code (None after the time limit) and the output of a probe or of an artifact."""
    try:
        process = subprocess.Popen(
            command,
            cwd=cwd,
            env=clean_env(),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    except OSError as error:
        return 127, str(error)
    try:
        output, _ = process.communicate(timeout=PROBE_SECONDS)
        code = process.returncode
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        output, _ = process.communicate()
        code = None
    return code, output.decode(errors="replace")


def measure(setup: Setup, task: Task, path: Path, workspaces: set) -> None:
    """The probes and the artifacts of a finished session, each in its own copy of the final tree."""
    record = read_json(path)
    tree = setup.store / "trees" / record["label"]
    temp = fresh(workspaces)
    try:
        probes = temp / "probes"
        if (task.folder / "probes").is_dir():
            shutil.copytree(task.folder / "probes", probes)

        def run(command: list[str], number: int) -> tuple[int | None, str]:
            copy = temp / f"copy{number}"
            shutil.copytree(tree, copy, symlinks=True)
            return run_command([word.replace("{probes}", str(probes)) for word in command], copy)

        results = []
        for number, probe in enumerate(task.probes):
            code, output = run(probe["command"], number)
            results.append(
                {"name": probe["name"], "points": probe["points"], "passed": code == 0, "output": output[-2000:]}
            )
        artifacts = []
        for number, command in enumerate(task.artifacts, len(task.probes)):
            _, output = run(command, number)
            artifacts.append({"command": shlex.join(command), "output": output[:10_000]})
    finally:
        shutil.rmtree(temp, ignore_errors=True)
    record.update(probes=results, artifacts=artifacts)
    write_json(path, record)
    shutil.rmtree(tree, ignore_errors=True)


# What is saved, and the money


def unfinished(root: Path) -> list[str]:
    """The ablations that started and have no result yet. The maximum that the user agreed to covers all of them."""
    path = root / STORE / "unfinished"
    return path.read_text().split() if path.exists() else []


def spent_before(setup: Setup) -> float:
    stores = [setup.root / STORE / name for name in {setup.id, *unfinished(setup.root)}]
    return sum(read_json(path)["cost"] for store in stores for path in store.glob("*/*.json"))


def saved(setup: Setup, kind: str) -> list[tuple[Path, dict]]:
    return [(path, read_json(path)) for path in sorted((setup.store / kind).glob("*.json"))]


def valid(record: dict) -> bool:
    return record["state"] == "done" and not record["leaks"]


def sessions_of(setup: Setup, task: str, condition: str, run: int | None = None) -> list[tuple[Path, dict]]:
    return [
        (path, record)
        for path, record in saved(setup, "sessions")
        if (record["task"], record["condition"]) == (task, condition) and run in (None, record["run"])
    ]


def grade_of(setup: Setup, label: str) -> dict | None:
    return next((g for _, g in saved(setup, "grades") if g["label"] == label and "points" in g), None)


def mean_cost(files: list[Path], match: dict) -> tuple[float, int] | None:
    costs = []
    for path in files:
        record = read_json(path)
        if all(record.get(key) == value for key, value in match.items()) and not record.get("estimated", True):
            costs.append(record["cost"])
    return (statistics.mean(costs), len(costs)) if costs else None


def session_estimate(root: Path, rule: dict, registered: str, given: float | None) -> tuple[float, str] | None:
    match = {"harness": rule["harness"], "model": rule["model"], "effort": rule["effort"]}
    found = mean_cost(sorted((root / STORE).glob("*/sessions/*.json")), {**match, "state": "done", "error": None})
    if found:
        return found[0], f"the mean of {found[1]} saved sessions"
    path = root / RECORD_DIR / "record.json"
    last = read_json(path).get("ablation", {}) if path.exists() else {}
    if last.get("registered") == registered and last.get("session_cost") is not None:
        return last["session_cost"], "record.json"
    return None if given is None else (given, "--session-cost")


def judge_estimate(root: Path, rule: dict, session: float) -> tuple[float, str]:
    match = {"harness": rule["harness"], "model": rule["judge"], "effort": rule["judge_effort"], "error": None}
    found = mean_cost(sorted((root / STORE).glob("*/grades/*.json")), match)
    if found:
        return found[0], f"the mean of {found[1]} saved replies"
    return min(session, rule["judge_usd"]), "no saved reply: counted as a session, at most judge_usd"


class Money:
    """A session or a reply starts only if it fits, with what is spent and what the running ones can still cost."""

    def __init__(self, setup: Setup, maximum: float, given: float | None) -> None:
        rule = setup.rule
        self.maximum, self.rule = maximum, rule
        self.spent = spent_before(setup)
        self.reserved = 0.0
        estimate = session_estimate(setup.root, rule, setup.registered, given)
        self.session = None if estimate is None else estimate[0]
        self.judge = None if estimate is None else judge_estimate(setup.root, rule, estimate[0])[0]

    def amount(self, kind: str) -> float:
        """What one session or reply can cost: its limit in Claude Code, its estimate in Grok Build."""
        if self.session is None:
            raise Stop("the cost of one session is unknown: give --session-cost")
        if self.rule["harness"] == "claude-code":
            return self.rule[f"{kind}_usd"]
        return self.session if kind == "session" else self.judge

    def fits(self, kind: str) -> bool:
        return self.spent + self.reserved + self.amount(kind) <= self.maximum + 1e-9

    def refusal(self, kind: str) -> str:
        what = "session" if kind == "session" else "judge reply"
        return (
            f"the next {what} can cost ${self.amount(kind):.2f} and does not fit in --max-cost "
            f"${self.maximum:.2f} (spent ${self.spent:.2f})"
        )


def book(setup: Setup, money: Money, kind: str, path: Path, fields: dict) -> float:
    """Saves the reserved cost before anything starts, so that a command that dies still counts it."""
    amount = money.amount(kind)
    model, effort = ("model", "effort") if kind == "session" else ("judge", "judge_effort")
    record = {"harness": setup.rule["harness"], "model": setup.rule[model], "effort": setup.rule[effort]}
    write_json(path, {**record, **fields, "state": "started", "cost": amount, "estimated": True})
    return amount


def check_binary(harness: str) -> None:
    if not shutil.which(BINARIES[harness]):
        raise Stop(f"{BINARIES[harness]} is not on PATH")


# The run


def leak_stop(setup: Setup, slot: tuple) -> str | None:
    leaked = [(p, r) for p, r in sessions_of(setup, slot[0].name, slot[1], slot[2]) if r["state"] == "done"]
    leaked = [(p, r) for p, r in leaked if r["leaks"]]
    if len(leaked) < 2:
        return None
    return (
        f"task {slot[0].name}, condition {slot[1]}, run {slot[2]}: two sessions read outside their repository "
        f"({leaked[-1][1]['leaks'][0]}). The records are in {setup.store / 'sessions'}"
    )


def missing(setup: Setup, slots: list) -> list:
    return [s for s in slots if not any(valid(r) for _, r in sessions_of(setup, s[0].name, s[1], s[2]))]


def run_sessions(setup: Setup, money: Money, slots: list, workspaces: set) -> None:
    pending = missing(setup, slots)
    reason = next(filter(None, (leak_stop(setup, slot) for slot in pending)), None)
    if reason:
        raise Stop(reason)
    if pending:
        check_binary(setup.rule["harness"])
    with ThreadPoolExecutor(PARALLEL) as pool:
        running = {}
        while True:
            while pending and not reason and len(running) < PARALLEL:
                if not money.fits("session"):
                    reason = None if running else money.refusal("session")
                    break
                slot = pending.pop(0)
                task, condition, run = slot
                attempt = len(sessions_of(setup, task.name, condition, run)) + 1
                path = setup.store / "sessions" / f"{task.name}.{condition}.{run}.{attempt}.json"
                fields = {"task": task.name, "condition": condition, "run": run, "label": secrets.token_hex(4)}
                amount = book(setup, money, "session", path, fields)
                money.reserved += amount
                future = pool.submit(run_session, setup, task, path, money.session, workspaces)
                running[future] = (slot, amount)
            if not running:
                break
            for future in wait(running, return_when=FIRST_COMPLETED).done:
                slot, amount = running.pop(future)
                money.reserved -= amount
                label = f"task {slot[0].name}, condition {slot[1]}, run {slot[2]}"
                try:
                    record = future.result()
                except Exception as error:  # the other sessions still have to be saved
                    money.spent += amount
                    reason = reason or f"{label}: {error}"
                    continue
                money.spent += record["cost"]
                print(f"{label}: ${record['cost']:.2f}", file=sys.stderr)
                if record["state"] == "stopped":
                    reason = reason or record["error"]
                elif record["leaks"]:
                    print(f"{label}: not valid, it read {record['leaks'][0]}", file=sys.stderr)
                    again = leak_stop(setup, slot)
                    if again:
                        reason = reason or again
                    else:
                        pending.insert(0, slot)
    if reason:
        raise Stop(reason)
    for task, condition, run in slots:
        for path, record in sessions_of(setup, task.name, condition, run):
            if valid(record) and record["probes"] is None:
                measure(setup, task, path, workspaces)


def cut(text: str, most: int) -> str:
    """Text that fits in an argument of a command, which cannot have a NUL."""
    data = text.replace("\0", "").encode(errors="replace")
    return data.decode() if len(data) <= most else data[:most].decode(errors="ignore") + "\n[the rest is cut]"


def judge_message(task: Task, record: dict) -> str:
    artifacts = cut("\n".join(f"$ {a['command']}\n{a['output']}" for a in record["artifacts"]), OUTPUT_BYTES)
    diff = cut(record["diff"], DIFF_BYTES)
    return JUDGE_MESSAGE.format(
        label=record["label"],
        request=task.request,
        rubric=task.rubric,
        diff=diff or "(no change)",
        artifacts=artifacts or "(none)",
        most=task.judge_points,
    )


def points_in(reply: str, most: int) -> tuple[int, str] | None:
    found = re.search(r"\{.*\}", reply, re.DOTALL)
    try:
        value = json.loads(found.group()) if found else None
        points, reason = value["points"], value["reason"]
    except (ValueError, KeyError, TypeError):
        return None
    if type(points) is not int or not 0 <= points <= most or not isinstance(reason, str):
        return None
    return points, reason


def ask_judge(setup: Setup, task: Task, record: dict, path: Path, estimate: float, workspaces: set) -> dict:
    rule, entry = setup.rule, read_json(path)
    folder = fresh(workspaces)
    try:
        model = harnesses.Model(rule["judge"], rule["judge_effort"])
        limits = harnesses.Limits(rule["judge_usd"], rule["turns"])
        with harnesses.open_session(rule["harness"], model, limits, folder, tools=False) as live:
            answer = live.send(judge_message(task, record))
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    entry.update(
        state="done",
        cost=estimate if answer.cost is None else answer.cost,
        estimated=answer.cost is None,
        reply=answer.reply,
        error=answer.error,
    )
    found = None if answer.error else points_in(answer.reply, task.judge_points)
    if found:
        entry.update(points=found[0], reason=found[1])
    write_json(path, entry)
    if answer.stops_everything:
        raise Stop(answer.error)
    return entry


def grade(setup: Setup, money: Money, slots: list, workspaces: set) -> None:
    """One batch, one change at a time in random order. The judge gets a label that says nothing."""
    batch = [
        (task, record)
        for task, condition, run in slots
        for _, record in sessions_of(setup, task.name, condition, run)
        if valid(record) and not grade_of(setup, record["label"])
    ]
    random.shuffle(batch)
    if batch:
        check_binary(setup.rule["harness"])
    failed = []
    for number, (task, record) in enumerate(batch, 1):
        for _ in range(2):
            if not money.fits("judge"):
                raise Stop(money.refusal("judge"))
            attempt = len(list((setup.store / "grades").glob(f"{record['label']}.*.json"))) + 1
            path = setup.store / "grades" / f"{record['label']}.{attempt}.json"
            book(setup, money, "judge", path, {"label": record["label"]})
            entry = ask_judge(setup, task, record, path, money.judge, workspaces)
            money.spent += entry["cost"]
            if "points" in entry:
                break
        else:
            failed.append(record["label"])
        print(f"grade {number}/{len(batch)}", file=sys.stderr)
    if failed:
        raise Stop(f"the judge gave no valid answer for {len(failed)} changes, see {setup.store / 'grades'}")


def scores_of(setup: Setup, task: str, condition: str) -> list[int]:
    scores = []
    for run in range(1, setup.rule["runs"] + 1):
        for _, record in sessions_of(setup, task, condition, run):
            graded = grade_of(setup, record["label"]) if valid(record) else None
            if graded:
                probes = sum(p["points"] for p in record["probes"] if p["passed"])
                scores.append(probes + graded["points"])
                break
    return scores


def counted_tasks(setup: Setup) -> list[Task]:
    owner, limit = setup.owner("C"), setup.rule["max_c"]
    return [t for t in setup.tasks if statistics.median(scores_of(setup, t.name, owner)) <= limit]


def run_ablation(setup: Setup, money: Money) -> None:
    workspaces: set = set()
    runs = range(1, setup.rule["runs"] + 1)
    first = setup.owner("C")
    slots = [(task, first, run) for run in runs for task in setup.tasks]
    run_sessions(setup, money, slots, workspaces)
    grade(setup, money, slots, workspaces)
    others = sorted({setup.owner("A"), setup.owner("B")} - {first})
    slots = [(task, condition, run) for run in runs for task in counted_tasks(setup) for condition in others]
    run_sessions(setup, money, slots, workspaces)
    grade(setup, money, slots, workspaces)


# The verdict


def winner(medians: dict, larger: str, smaller: str, margin: float) -> str:
    """The larger set stays if it wins by the margin in at least one task and loses by it in none."""
    gains = [scores[larger] - scores[smaller] for scores in medians.values()]
    return larger if any(g >= margin for g in gains) and not any(-g >= margin for g in gains) else smaller


def prune(medians: dict, margin: float) -> list[tuple[str, str, str]]:
    """B against C, then A against the set that won, as (larger, smaller, winner). `medians` has counted tasks."""
    first = winner(medians, "B", "C", margin)
    return [("B", "C", first), ("A", first, winner(medians, "A", first, margin))]


def scorecard(setup: Setup) -> dict:
    counted = [task.name for task in counted_tasks(setup)]
    rows, medians, session_costs, estimated = [], {}, [], 0
    for task in setup.tasks:
        for condition in "ABC":
            owner = setup.owner(condition)
            scores = scores_of(setup, task.name, owner)
            records = [r for _, r in sessions_of(setup, task.name, owner)]
            probes = [p for r in records if valid(r) for p in r["probes"]]
            row = {"task": task.name, "condition": condition, "bytes": setup.size(condition), "scores": scores}
            if scores:
                medians.setdefault(task.name, {})[condition] = statistics.median(scores)
            if owner != condition:
                row["same_as"] = owner
            row.update(
                median=statistics.median(scores) if scores else None,
                probes=f"{sum(p['passed'] for p in probes)}/{len(probes)}",
                cost=round(sum(r["cost"] for r in records), 4) if owner == condition else None,
                stopped=[f"run {r['run']}: {r['error']}" for r in records if valid(r) and r["error"]],
            )
            rows.append(row)
    for _, record in saved(setup, "sessions") + saved(setup, "grades"):
        estimated += record["estimated"]
    for _, record in saved(setup, "sessions"):
        if record["state"] == "done":
            session_costs.append((record["estimated"], record["cost"]))
    reported = [cost for guess, cost in session_costs if not guess] or [cost for _, cost in session_costs]
    valid_records = [r for _, r in saved(setup, "sessions") if valid(r)]
    total = sum(r["cost"] for _, r in saved(setup, "sessions") + saved(setup, "grades"))
    card = {
        "id": setup.id,
        "registered": setup.registered,
        "result": "complete" if counted else "inconclusive",
        "margin": setup.rule["margin"],
        "max_c": setup.rule["max_c"],
        "counted": counted,
        "rows": rows,
        "medians": medians,
        "comparisons": [],
        "keep": None,
        "effects": [],
        "unopened": [
            name
            for name, (kind, _) in sorted(setup.text["A"].items())
            if kind == "file" and not any(name in r["opened"] for r in valid_records)
        ],
        "cost": round(total, 4),
        "estimated": estimated,
        "session_cost": round(statistics.mean(reported), 4),
    }
    if counted:
        card["comparisons"] = prune({name: medians[name] for name in counted}, setup.rule["margin"])
        card["keep"] = card["comparisons"][-1][2]
        card["keep_files"] = sorted(setup.text[card["keep"]])
        for larger, smaller in (("B", "C"), ("A", "B")):
            for name in counted:
                gain = medians[name][larger] - medians[name][smaller]
                if abs(gain) >= setup.rule["margin"]:
                    verb = "helped" if gain > 0 else "hurt"
                    card["effects"].append(f"the text of {larger} over {smaller} {verb} on {name}: {gain:+g}")
    else:
        card["keep_files"] = setup.under_test
    return card


def show(card: dict) -> None:
    print(f"ablation {card['id']}: {card['result']}\n")
    width = max([len("task")] + [len(row["task"]) for row in card["rows"]])
    print(f"{'task':<{width}}  cond  {'scores':<10} median  probes  bytes     cost")
    for row in card["rows"]:
        scores = " ".join(f"{score:g}" for score in row["scores"]) or "not run"
        median = "-" if row["median"] is None else f"{row['median']:g}"
        cost = f"same as {row['same_as']}" if "same_as" in row else f"${row['cost']:.2f}"
        probes = row["probes"] if row["scores"] else "-"
        print(
            f"{row['task']:<{width}}  {row['condition']:<4}  {scores:<10} {median:<6}  {probes:<6}  "
            f"{row['bytes']:<8}  {cost}"
        )
        for note in row["stopped"]:
            print(f"{'':<{width}}        {note}")
    print()
    for task in sorted({row["task"] for row in card["rows"]} - set(card["counted"])):
        print(f"{task} does not count: the median of C is over {card['max_c']:g}")
    if card["result"] == "inconclusive":
        print("No task counts, so the ablation is inconclusive. All the text stays.")
    for larger, smaller, won in card["comparisons"]:
        print(f"{larger} against {smaller}: {won} stays")
    if card["keep"]:
        print(f"set that stays: {card['keep']} ({', '.join(card['keep_files']) or 'no file under test'})")
        for effect in card["effects"] or [f"no difference of at least {card['margin']:g} points in a counted task"]:
            print(effect)
    print(f"no session opened with a tool: {', '.join(card['unopened']) or 'none'}")
    guessed = f", with {card['estimated']} estimated and not reported" if card["estimated"] else ""
    print(f"cost: ${card['cost']:.2f}{guessed}")


# The commands


def text_files(root: Path) -> list[str]:
    ignored = set(paths_of(git(root, "ls-files", "-z", "--cached", "--ignored", "--exclude-standard")))
    return [
        path
        for path in paths_of(git(root, "ls-files", "-z"))
        if path.lower().endswith((".md", ".mdc"))
        and path not in ignored
        and path != "README.md"
        and path.split("/")[0] not in ("df-docs", RECORD_DIR, STORE)
        and (root / path).is_file()
    ]


def files_of(count: int) -> str:
    return f"{count} file" if count == 1 else f"{count} files"


def relative(root: Path, name: str) -> str:
    path = Path(os.path.abspath(name))
    path = path.parent.resolve() / path.name
    if not path.is_file() or root not in path.parents:
        raise Stop(f"{name}: not a file of this repository")
    return path.relative_to(root).as_posix()


def status(root: Path, args: argparse.Namespace) -> None:
    path = root / RECORD_DIR / "record.json"
    record = read_json(path) if path.exists() else {}
    hashes, last = record.get("files", {}), record.get("ablation", {})
    known = {name for name in hashes if (root / name).is_file()}
    names = [relative(root, name) for name in args.files] if args.files else sorted({*text_files(root), *known})
    total, changes = 0, 0
    for name in names:
        size = (root / name).stat().st_size
        total += size
        state = "new" if name not in hashes else "same" if hashes[name] == file_digest(root / name) else "changed"
        changes += state != "same"
        print(f"{size:>8}  {state:<7}  {name}")
    gone = sorted(name for name in hashes if not (root / name).is_file())
    for name in gone:
        print(f"{'-':>8}  {'gone':<7}  {name}")
    print(f"{total:>8}  bytes in {files_of(len(names))}")
    rule = root / RECORD_DIR / "rule.json"
    limit = read_json(rule).get("max_c", 8) if rule.exists() else 8
    idle = sorted(task for task, medians in last.get("medians", {}).items() if medians.get("C", 0) > limit)
    registered = last.get("registered")
    other_rule = registered is not None and (not rule.exists() or registration(root) != registered)
    print(
        f"changed: {'yes' if changes or gone else 'no'}; "
        f"tasks or rule changed: {'yes' if other_rule else 'no'}; last ablation declined: "
        f"{'yes' if last.get('result') == 'declined' else 'no'}; tasks that did not count: {', '.join(idle) or 'none'}"
    )


def plan(root: Path, args: argparse.Namespace) -> None:
    ensure_store(root)
    setup = load(root)
    rule = setup.rule
    check_starts(setup)
    estimate = session_estimate(root, rule, setup.registered, args.session_cost)
    if estimate is None:
        raise Stop("the cost of one session is unknown: give --session-cost")
    judge = judge_estimate(root, rule, estimate[0])
    count = len(setup.tasks) * len({setup.owner(condition) for condition in "ABC"}) * rule["runs"]
    print("tasks:")
    for task in setup.tasks:
        probes = sum(probe["points"] for probe in task.probes)
        print(f"  {task.name} (probes {probes} points, judge {task.judge_points} points)")
        print("".join(f"    {line}\n" for line in task.request.splitlines()), end="")
    margin = f"{rule['margin']:g}"
    print(
        f"prune rule: a task counts when the median of C is at most {rule['max_c']:g}. The larger set stays if it "
        f"wins by at least {margin} points in a counted task and loses by {margin} or more in none. "
        "B against C, then A against the winner."
    )
    print(
        f"models: {rule['harness']}, sessions {rule['model']} ({rule['effort']}), "
        f"judge {rule['judge']} ({rule['judge_effort']}), {rule['runs']} runs"
    )
    for condition in "ABC":
        same = setup.owner(condition)
        note = f", the same text as {same}: not run" if same != condition else ""
        print(f"condition {condition}: {files_of(len(setup.text[condition]))}, {setup.size(condition)} bytes{note}")
    print(f"sessions: {count}, judge replies: {count}")
    total = count * (estimate[0] + judge[0])
    print(f"estimated cost: ${total:.2f}")
    print(f"  one session ${estimate[0]:.2f}: {estimate[1]}")
    print(f"  one judge reply ${judge[0]:.2f}: {judge[1]}")
    if rule["harness"] == "claude-code":
        maximum = count * (rule["session_usd"] + rule["judge_usd"])
        print(
            f"maximum cost: ${maximum:.2f} ({count} sessions at ${rule['session_usd']:.2f}, "
            f"{count} replies at ${rule['judge_usd']:.2f})"
        )
    else:
        print(
            f"maximum cost: Grok Build has no cost limit for one session ({rule['turns']} turns). "
            "run starts nothing more when the estimates reach --max-cost"
        )
    sessions, replies = saved(setup, "sessions"), saved(setup, "grades")
    spent = spent_before(setup)
    if spent:
        done = sum(valid(r) for _, r in sessions), sum("points" in r for _, r in replies)
        print(
            f"already spent, also on an ablation without a result: ${spent:.2f}. --max-cost covers it too. "
            f"Saved and not run again: {done[0]} sessions, {done[1]} judge replies"
        )
    try:
        check_committed(root)
    except Stop as warning:
        print(f"run will refuse: {warning}")


def run(root: Path, args: argparse.Namespace) -> None:
    ensure_store(root)
    setup = load(root)
    check_committed(root)
    check_starts(setup)
    setup.store.mkdir(exist_ok=True)
    with open(setup.store / "lock", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Stop("another run of this ablation is going on") from None
        write_text(setup.store / "start", setup.start + "\n")
        names = unfinished(root)
        write_text(root / STORE / "unfinished", "\n".join(dict.fromkeys([*names, setup.id])) + "\n")
        try:
            run_ablation(setup, Money(setup, args.max_cost, args.session_cost))
        except Stop as reason:
            raise Stop(f"{reason}. What ran is saved: the same command runs only what is missing") from None
        card = scorecard(setup)
        write_json(setup.store / "scorecard.json", card)
        write_text(root / STORE / "last", setup.id + "\n")
        (root / STORE / "unfinished").unlink()
    show(card)


def record(root: Path, args: argparse.Namespace) -> None:
    path = root / RECORD_DIR / "record.json"
    files = {name: file_digest(root / name) for name in (relative(root, f) for f in args.files)}
    pointer = root / STORE / "last"
    if args.declined or args.none:
        ablation = {"result": "declined" if args.declined else "none"}
        (root / STORE / "unfinished").unlink(missing_ok=True)
    elif unfinished(root):
        raise Stop("the last ablation has no result yet: finish it with run, or use --declined")
    elif pointer.exists():
        card = read_json(root / STORE / pointer.read_text().strip() / "scorecard.json")
        ablation = {key: card[key] for key in ("result", "registered", "medians", "session_cost")}
    elif path.exists() and read_json(path).get("ablation", {}).get("result") in ("complete", "inconclusive"):
        ablation = read_json(path)["ablation"]
    else:
        raise Stop("there is no complete ablation to record: use --declined or --none")
    write_json(path, {"files": files, "ablation": ablation})
    print(f"recorded {files_of(len(files))}, ablation: {ablation['result']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ablation.py", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("status", help="the text files and what changed since the record")
    add.add_argument("files", nargs="*")
    add.set_defaults(function=status)
    add = commands.add_parser("plan", help="check everything and show the cost; start nothing")
    add.add_argument("--session-cost", type=float)
    add.set_defaults(function=plan)
    add = commands.add_parser("run", help="run the ablation")
    add.add_argument("--max-cost", type=float, required=True)
    add.add_argument("--session-cost", type=float)
    add.set_defaults(function=run)
    add = commands.add_parser("record", help="write .skills-audit/record.json")
    add.add_argument("files", nargs="+")
    choice = add.add_mutually_exclusive_group()
    choice.add_argument("--declined", action="store_true")
    choice.add_argument("--none", action="store_true")
    add.set_defaults(function=record)
    args = parser.parse_args(argv)
    try:
        args.function(repository(), args)
    except Stop as reason:
        print(f"error: {' '.join(str(reason).split())}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
