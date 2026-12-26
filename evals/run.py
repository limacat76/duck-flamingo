#!/usr/bin/env python3
"""Runs the evals of the skills that changed on this branch."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from itertools import count
from pathlib import Path

from case import Case, capture, load_cases, run_from, version_of
from harnesses import HARNESSES, Harness

REPOSITORY = Path(__file__).resolve().parents[1]
PILOT_RUNS, FULL_RUNS = 1, 3
RUNS_TO_DECIDE = 2
PARALLEL = 4
TIMEOUT = 900
DEFAULT_BUDGET = 5.0
DEFAULT_RUN_COST = 0.15
# Sessions see these paths, so the names say nothing about their purpose.
PLUGIN_PREFIX, PROJECT_PREFIX = "plugin-", "work-"
TOOLS = "Bash,Read,Write,Edit,Glob,Grep,Skill,EnterWorktree,ExitWorktree,WebSearch,WebFetch"
KEPT_VARIABLES = {"CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CONFIG_DIR"}
LIMIT_REPLY = re.compile(r"\s*(You['’]ve hit your .{0,40}limit|API Error)")
EXIT_CODES = """\
exit code: 0 when the command did its job, even if checks failed. Not 0 for an error:
the budget, a usage limit or another invalid run, the harness, or a change in ~/.duck-flamingo/.
"""


@dataclass(frozen=True)
class Answer:
    reply: str
    tools: list
    cost: float
    model_id: str
    error: str | None = None
    stops_everything: bool = False


class Stop:
    """Set by the first run that shows that no other session can work."""

    def __init__(self) -> None:
        self.event = threading.Event()
        self.reason = ""

    def now(self, reason: str) -> None:
        if not self.event.is_set():
            self.reason = reason
            self.event.set()


def git(repository: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repository, capture_output=True, text=True)


def current_branch(repository: Path) -> str:
    return git(repository, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip() or "HEAD"


def changed_skills(repository: Path) -> list[str]:
    """The skills that differ from the point where the branch left main, uncommitted changes included."""
    for main_branch in ("main", "origin/main"):
        base = git(repository, "merge-base", main_branch, "HEAD")
        if base.returncode == 0:
            break
    else:
        raise SystemExit("error: there is no main or origin/main to compare the skills with")
    changed = git(repository, "diff", "--name-only", "--no-renames", "-z", base.stdout.strip(), "--", "skills")
    added = git(repository, "ls-files", "--others", "--exclude-standard", "-z", "--", "skills")
    names = (changed.stdout + added.stdout).split("\0")
    return sorted({name.split("/")[1] for name in names if name.count("/") >= 2})


def round_name(repository: Path) -> str:
    skills = repository / "skills"
    digest = hashlib.sha256()
    for path in sorted(skills.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and path.name != ".DS_Store":
            content = path.read_bytes()
            digest.update(f"{path.relative_to(skills).as_posix()}\0{len(content)}\0".encode() + content)
    return digest.hexdigest()[:12]


def freeze(repository: Path, round_directory: Path) -> Path:
    """Copy the plugin into the round once. The rename makes an interrupted copy visible as incomplete."""
    plugin = round_directory / "plugin"
    if not plugin.exists():
        partial = round_directory / "plugin.partial"
        for name in (".claude-plugin", "skills"):
            ignored = shutil.ignore_patterns("__pycache__", ".DS_Store")
            shutil.copytree(repository / name, partial / name, ignore=ignored, dirs_exist_ok=True)
        partial.rename(plugin)
    return plugin


def saved_runs(round_directory: Path) -> list[tuple[Path, dict]]:
    return [
        (path, json.loads(path.read_text(encoding="utf-8")))
        for path in sorted((round_directory / "runs").glob("*.json"))
    ]


def all_saved_runs(repository: Path) -> list[dict]:
    return [run for directory in sorted((repository / "build" / "eval").glob("*")) for _, run in saved_runs(directory)]


def spent_on(repository: Path, branch: str) -> float:
    return sum(run["cost"] for run in all_saved_runs(repository) if run["branch"] == branch)


def run_cost(repository: Path, harness: Harness) -> float:
    costs = [
        run["cost"]
        for run in all_saved_runs(repository)
        if not run["error"] and (run["model"], run["effort"]) == (harness.model, harness.effort)
    ]
    return sum(costs) / len(costs) if costs else DEFAULT_RUN_COST


def reusable(run: dict, name: str, version: str, harness_name: str) -> bool:
    harness = HARNESSES[harness_name]
    wanted = (name, version, harness_name, harness.model, harness.effort, None)
    return tuple(run[key] for key in ("case", "version", "harness", "model", "effort", "error")) == wanted


def session_environment() -> dict[str, str]:
    env = {
        key: value
        for key, value in os.environ.items()
        if (not key.startswith("CLAUDE") or key in KEPT_VARIABLES) and key != "ANTHROPIC_MODEL"
    }
    return env | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}


def send(message: str, session: list[str], harness: Harness, plugin: Path, cwd: Path) -> Answer:
    command = ["claude", "-p", message, "--model", harness.model, "--effort", harness.effort]
    command += ["--plugin-dir", str(plugin), "--setting-sources", "project", "--strict-mcp-config"]
    command += ["--output-format", "stream-json", "--verbose", "--permission-mode", "acceptEdits"]
    command += ["--allowedTools", TOOLS, *session]
    timed_out = False
    try:
        done = subprocess.run(
            command,
            cwd=cwd,
            env=session_environment(),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=TIMEOUT,
        )
        output, errors = done.stdout, done.stderr
    except subprocess.TimeoutExpired as expired:
        output, errors, timed_out = expired.stdout or b"", b"", True
    events = []
    for line in output.decode(errors="replace").splitlines():
        if line.startswith("{"):
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                pass  # a line cut by the timeout
    tools = [
        [block["name"], json.dumps(block["input"], ensure_ascii=False)[:400]]
        for event in events
        if event.get("type") == "assistant"
        for block in event["message"]["content"]
        if block["type"] == "tool_use"
    ]
    model_id = next((event["model"] for event in events if event.get("subtype") == "init"), "")
    result = next((event for event in reversed(events) if event.get("type") == "result"), None)
    if timed_out:
        return Answer("", tools, 0, model_id, f"timeout after {TIMEOUT} s")
    if result is None:
        reason = f"claude gave no result: {errors.decode(errors='replace').strip()[-300:]}"
        return Answer("", tools, 0, model_id, reason, stops_everything=True)
    reply = result.get("result") or ""
    cost = result.get("total_cost_usd") or 0
    if result.get("is_error") or LIMIT_REPLY.match(reply):
        reason = f"claude reported: {reply.strip()[:200] or result.get('subtype')}"
        return Answer(reply, tools, cost, model_id, reason, stops_everything=True)
    return Answer(reply, tools, cost, model_id)


def create_run_file(runs: Path, name: str, record: dict) -> Path:
    """Save a new run under the next free number. A saved run is never replaced by another one."""
    for number in count(1):
        path = runs / f"{name}.{number}.json"
        try:
            with path.open("x", encoding="utf-8") as file:
                json.dump(record, file, ensure_ascii=False, indent=1)
            return path
        except FileExistsError:
            pass


def save(path: Path, record: dict) -> None:
    partial = path.with_suffix(".partial")
    partial.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    partial.replace(path)


def run_case(
    skill: str, case: Case, harness_name: str, branch: str, plugin: Path, runs: Path, stop: Stop
) -> tuple[Path, dict] | None:
    """One session with all the messages of the case. Returns None when it did not start."""
    if stop.event.is_set():
        return None
    harness = HARNESSES[harness_name]
    with tempfile.TemporaryDirectory(prefix=PROJECT_PREFIX) as temp:
        root = Path(temp).resolve() / "todo"
        cwd = case.prepare(root)
        before = capture(root)
        session_id = str(uuid.uuid4())
        record = {
            "skill": skill,
            "case": case.name,
            "version": version_of(case.messages, os.path.relpath(cwd, root), before),
            "harness": harness_name,
            "model": harness.model,
            "model_id": "",
            "effort": harness.effort,
            "branch": branch,
            "session_id": session_id,
            "error": "unfinished",
            "cost": 0,
            "before": asdict(before),
            "turns": [],
        }
        path = create_run_file(runs, case.name, record)
        try:
            for number, message in enumerate(case.messages):
                if stop.event.is_set():
                    record["error"] = f"stopped, because another run failed: {stop.reason}"
                    break
                session = ["--resume", session_id] if number else ["--session-id", session_id]
                answer = send(message, session, harness, plugin, cwd)
                # The cost that a session reports includes its earlier messages.
                record["cost"] = answer.cost or record["cost"]
                record["model_id"] = answer.model_id or record["model_id"]
                record["turns"].append(
                    {
                        "message": message,
                        "reply": answer.reply,
                        "tools": answer.tools,
                        "cost": answer.cost,
                        "state": asdict(capture(root)),
                    }
                )
                if answer.error:
                    record["error"] = answer.error
                    if answer.stops_everything:
                        stop.now(answer.error)
                    break
                save(path, record)
            else:
                record["error"] = None
        except Exception as error:
            record["error"] = f"{type(error).__name__}: {error}"
            stop.now(record["error"])
        save(path, record)
    return path, record


def failures(case: Case, record: dict) -> list[str]:
    run = run_from(record)
    found = [f"reply {number} is empty" for number, turn in enumerate(run.turns, 1) if not turn.reply.strip()]
    try:
        return found + list(case.check(run))
    except Exception as error:
        return [*found, f"the check raised {type(error).__name__}: {error}"]


def case_result(passed: int, failed: int) -> str:
    if passed >= RUNS_TO_DECIDE:
        return "pass"
    return "fail" if failed >= RUNS_TO_DECIDE else "incomplete"


def score(
    repository: Path,
    round_directory: Path,
    cases: dict[str, list[Case]],
    runs: dict[str, list[tuple[Path, dict]]],
    printed: list[str],
) -> None:
    """Check the valid runs of each case, write summary.json, and print the cases in `printed`."""
    summary = {"round": round_directory.name, "cases": {}, "skills": {}}
    for skill, skill_cases in cases.items():
        results = []
        for case in skill_cases:
            valid = runs.get(case.name, [])
            failed_runs = {}
            for path, record in valid:
                found = failures(case, record)
                if found:
                    failed_runs[path.relative_to(repository).as_posix()] = found
            passed = len(valid) - len(failed_runs)
            result = case_result(passed, len(failed_runs))
            results.append(result)
            if case.name not in runs:
                continue
            summary["cases"][case.name] = {
                "skill": skill,
                "passed": passed,
                "valid": len(valid),
                "result": result,
                "failed_runs": failed_runs,
            }
            if case.name in printed:
                print(f"{skill}  {case.name}  {passed}/{len(valid)}  {result}")
                for run_path, found in failed_runs.items():
                    print(f"  {run_path}")
                    for failure in found:
                        print(f"    {failure}")
        if any(case.name in runs for case in skill_cases):
            passes = all(result == "pass" for result in results)
            summary["skills"][skill] = "pass" if passes else "fail" if "fail" in results else "incomplete"
    for skill, result in summary["skills"].items():
        if any(case.name in printed for case in cases[skill]):
            print(f"skill {skill}: {result}")
    (round_directory / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")


def rescore(repository: Path, name: str, harness_name: str, cases: dict[str, list[Case]]) -> int:
    rounds = repository / "build" / "eval"
    round_directory = rounds / name
    if not (round_directory / "runs").is_dir():
        saved = ", ".join(sorted(path.name for path in rounds.glob("*")))
        print(f"error: there is no round '{name}'. Saved rounds: {saved or 'none'}")
        return 1
    by_name = {case.name: case for skill_cases in cases.values() for case in skill_cases}
    versions: dict[str, str] = {}
    runs: dict[str, list[tuple[Path, dict]]] = {}
    changed = invalid = 0
    for path, record in saved_runs(round_directory):
        case = by_name.get(record["case"])
        if record["harness"] != harness_name:
            continue
        if record["error"]:
            invalid += 1
        elif case is None or record["version"] != versions.setdefault(case.name, case.version()):
            changed += 1
        else:
            runs.setdefault(case.name, []).append((path, record))
    score(repository, round_directory, cases, runs, list(runs))
    print(f"skipped {changed} runs whose case changed, and {invalid} invalid runs")
    return 0


def home_files() -> dict[str, bytes]:
    home = Path.home() / ".duck-flamingo"
    return {path.relative_to(home).as_posix(): path.read_bytes() for path in home.rglob("*") if path.is_file()}


def argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="evals/run.py",
        description="Run the evals of the skills that changed. Without options, one run for each case (the pilot).",
        epilog=EXIT_CODES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--full", action="store_true", help="complete the round, up to three runs for each case")
    parser.add_argument(
        "--case",
        action="append",
        metavar="NAME",
        help="only this case, also for a skill that did not change; may be repeated",
    )
    parser.add_argument("--rescore", metavar="ROUND", help="check the saved runs of a round again, without sessions")
    parser.add_argument("--harness", choices=sorted(HARNESSES), default="claude-code")
    parser.add_argument("--budget", type=float, default=DEFAULT_BUDGET, help="in USD for this branch (default 5)")
    return parser


def main(argv: list[str] | None = None, repository: Path = REPOSITORY) -> int:
    parser = argument_parser()
    options = parser.parse_args(argv)
    harness = HARNESSES[options.harness]
    if not harness.starts_sessions:
        print(f"{options.harness} runs on {harness.model}, {harness.effort} effort.")
        print("This runner cannot start sessions for it. No evals ran.")
        return 1
    cases = load_cases(repository)
    if options.rescore:
        return rescore(repository, options.rescore, options.harness, cases)

    by_name = {case.name: (skill, case) for skill, skill_cases in cases.items() for case in skill_cases}
    if options.case:
        unknown = [name for name in options.case if name not in by_name]
        if unknown:
            parser.error(f"unknown case {', '.join(unknown)}. The cases are: {', '.join(sorted(by_name))}")
        selected = list(dict.fromkeys(options.case))
    else:
        skills = changed_skills(repository)
        if not skills:
            print("No skill changed on this branch. Nothing to run.")
            return 0
        for skill in skills:
            if skill not in cases:
                print(f"{skill} changed and has no case file in evals/cases/.")
        selected = [case.name for skill in skills for case in cases.get(skill, [])]
        if not selected:
            return 0

    round_directory = repository / "build" / "eval" / round_name(repository)
    runs_directory = round_directory / "runs"
    runs_directory.mkdir(parents=True, exist_ok=True)
    frozen = freeze(repository, round_directory)
    branch = current_branch(repository)

    versions = {name: by_name[name][1].version() for name in selected}
    wanted = FULL_RUNS if options.full else PILOT_RUNS
    saved = saved_runs(round_directory)
    missing = [
        name
        for name in selected
        for _ in range(wanted - sum(reusable(r, name, versions[name], options.harness) for _, r in saved))
    ]
    spent = spent_on(repository, branch)
    estimate = len(missing) * run_cost(repository, harness)
    print(f"round {round_directory.name}: {len(missing)} sessions to start")
    money = f"estimated cost ${estimate:.2f}, spent on this branch ${spent:.2f}"
    print(f"{money}, budget ${options.budget:.2f}", flush=True)

    stop = Stop()
    started: list[tuple[Path, dict]] = []
    home_changed = False
    if not missing:
        print("All these runs are saved already. No session starts.")
    elif spent + estimate > options.budget:
        print("Refused: this goes over the budget. No session started. --budget raises it, after the user agrees.")
        return 1
    else:
        home_before = home_files()
        with tempfile.TemporaryDirectory(prefix=PLUGIN_PREFIX) as temp:
            plugin = Path(temp).resolve() / "duck-flamingo"
            shutil.copytree(frozen, plugin)

            def start(name: str) -> tuple[Path, dict] | None:
                return run_case(*by_name[name], options.harness, branch, plugin, runs_directory, stop)

            with ThreadPoolExecutor(PARALLEL) as executor:
                started = [run for run in executor.map(start, missing) if run]
        home_changed = home_files() != home_before

    saved = saved_runs(round_directory)
    for _, record in saved:
        name = record["case"]
        if name in by_name and name not in versions:
            versions[name] = by_name[name][1].version()
    runs = {
        name: [(path, r) for path, r in saved if reusable(r, name, version, options.harness)]
        for name, version in versions.items()
    }
    score(repository, round_directory, cases, runs, selected)

    invalid = [(path, record) for path, record in started if record["error"]]
    for path, record in invalid:
        print(f"invalid: {path.relative_to(repository).as_posix()}: {record['error']}")
    if stop.event.is_set():
        print(f"error: {stop.reason}")
        print(f"{len(missing) - len(started)} sessions did not start.")
    if home_changed:
        print("error: the files in ~/.duck-flamingo/ changed during the sessions. Check them.")
    cost = sum(record["cost"] for _, record in started)
    print(f"cost of this command ${cost:.2f}, spent on this branch ${spent_on(repository, branch):.2f}")
    return 1 if invalid or stop.event.is_set() or home_changed else 0


if __name__ == "__main__":
    sys.exit(main())
