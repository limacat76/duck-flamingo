"""Runs the evals of the skills that changed on this branch."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from itertools import count
from pathlib import Path

import config
from case import Case, capture, home_of, load_cases, run_from, version_of
from harnesses import HARNESSES, Plugin, open_session

REPOSITORY = Path(__file__).resolve().parents[1]
ROUNDS = "ddt-evals"
PILOT_RUNS, FULL_RUNS = 1, 3
RUNS_TO_DECIDE = 2
PARALLEL = 4
# Sessions see these paths, so the names say nothing about their purpose.
PLUGIN_PREFIX, PROJECT_PREFIX = "plugin-", "work-"
IGNORED = ("__pycache__", ".DS_Store")
EXIT_CODES = """\
exit code: 0 when the command did its job, even if checks failed. Not 0 for an error:
the budget, a usage limit or another invalid run, or a change in a watched directory of your home.
"""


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
    return subprocess.run(["git", *args], cwd=repository, check=False, capture_output=True, text=True)


def current_branch(repository: Path) -> str:
    return git(repository, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip() or "HEAD"


def skills_of(repository: Path, plugin: Plugin) -> set[str]:
    """A root that lists SKILL.md is one skill, with the name of the plugin. In other layouts, skills/ holds them."""
    root = repository / plugin.root
    if "SKILL.md" in plugin.files:
        return {plugin.name} if (root / "SKILL.md").is_file() else set()
    return {path.parent.name for path in root.glob("skills/*/SKILL.md")}


def frozen_path(plugin: Plugin, path: Path) -> Path:
    """Where the frozen copy has a file, given its path relative to the root of the plugin."""
    return Path("skills", plugin.name, path) if "SKILL.md" in plugin.files else path


def changed_skills(repository: Path) -> list[tuple[Plugin, str]]:
    """The skills that differ from the point where the branch left main, uncommitted changes included."""
    for main_branch in (config.MAIN_BRANCH, f"origin/{config.MAIN_BRANCH}"):
        base = git(repository, "merge-base", main_branch, "HEAD")
        if base.returncode == 0:
            break
    else:
        raise SystemExit(
            f"error: there is no {config.MAIN_BRANCH} branch to compare the skills with, see evals/config.py"
        )
    found = []
    for plugin in config.PLUGINS:
        paths = [(Path(plugin.root) / entry).as_posix() for entry in plugin.files]
        changed = git(repository, "diff", "--name-only", "--no-renames", "-z", base.stdout.strip(), "--", *paths)
        added = git(repository, "ls-files", "--others", "--exclude-standard", "-z", "--", *paths)
        names = [name for name in (changed.stdout + added.stdout).split("\0") if name]
        parts = [frozen_path(plugin, Path(name).relative_to(plugin.root)).parts for name in names]
        touched = {part[1] for part in parts if len(part) > 2 and part[0] == "skills"}
        found += [(plugin, skill) for skill in sorted(touched & skills_of(repository, plugin))]
    return found


def copy_plugin(repository: Path, plugin: Plugin, target: Path) -> None:
    for entry in plugin.files:
        source = repository / plugin.root / entry
        destination = target / frozen_path(plugin, Path(entry))
        if source.is_dir():
            shutil.copytree(source, destination, ignore=shutil.ignore_patterns(*IGNORED), dirs_exist_ok=True)
        elif source.is_file():
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
    manifest = target / ".claude-plugin" / "plugin.json"
    if not manifest.exists():
        manifest.parent.mkdir(parents=True, exist_ok=True)
        manifest.write_text(json.dumps({"name": plugin.name}) + "\n", encoding="utf-8")


def text_hash(plugin_copy: Path) -> str:
    """The hash of a frozen copy without its manifest, so a new version number keeps the round."""
    digest = hashlib.sha256()
    for path in sorted(plugin_copy.rglob("*")):
        name = path.relative_to(plugin_copy)
        if path.is_file() and name.parts[0] != ".claude-plugin":
            content = path.read_bytes()
            digest.update(f"{name.as_posix()}\0{len(content)}\0".encode() + content)
    return digest.hexdigest()[:12]


def freeze(repository: Path, plugin: Plugin) -> Path:
    """The round of the current text, with its copy of the plugin. The rename hides an incomplete copy."""
    rounds = repository / ROUNDS
    rounds.mkdir(exist_ok=True)
    (rounds / ".gitignore").write_text("*\n", encoding="utf-8")
    partial = Path(tempfile.mkdtemp(prefix=".partial-", dir=rounds))
    try:
        copy_plugin(repository, plugin, partial)
        round_directory = rounds / f"{plugin.name}-{text_hash(partial)}"
        (round_directory / "runs").mkdir(parents=True, exist_ok=True)
        if not (round_directory / "plugin").exists():
            partial.rename(round_directory / "plugin")
    finally:
        shutil.rmtree(partial, ignore_errors=True)
    return round_directory


def saved_runs(round_directory: Path) -> list[tuple[Path, dict]]:
    return [
        (path, json.loads(path.read_text(encoding="utf-8")))
        for path in sorted((round_directory / "runs").glob("*.json"))
    ]


def all_saved_runs(repository: Path) -> list[dict]:
    return [run for directory in sorted((repository / ROUNDS).glob("*")) for _, run in saved_runs(directory)]


def spent_on(repository: Path, branch: str) -> float:
    return sum(run["cost"] for run in all_saved_runs(repository) if run["branch"] == branch)


def run_cost(repository: Path, harness: str) -> float:
    model = config.MODELS[harness]
    costs = [
        run["cost"]
        for run in all_saved_runs(repository)
        if not run["error"]
        and not run.get("cost_estimated")
        and (run["model"], run["effort"]) == (model.name, model.effort)
    ]
    return sum(costs) / len(costs) if costs else config.RUN_COST


def reusable(run: dict, name: str, version: str, harness: str) -> bool:
    model = config.MODELS[harness]
    wanted = (name, version, harness, model.name, model.effort, None)
    return tuple(run[key] for key in ("case", "version", "harness", "model", "effort", "error")) == wanted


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
    skill: str, case: Case, harness: str, branch: str, plugin: Path, runs: Path, stop: Stop, estimate: float
) -> tuple[Path, dict] | None:
    """One session with all the messages of the case. Returns None when it did not start."""
    if stop.event.is_set():
        return None
    model = config.MODELS[harness]
    with tempfile.TemporaryDirectory(prefix=PROJECT_PREFIX) as temp:
        root = Path(temp).resolve() / config.PROJECT_NAME
        cwd = case.prepare(root)
        before = capture(root)
        record = {
            "skill": skill,
            "case": case.name,
            "version": version_of(case.messages, os.path.relpath(cwd, root), before),
            "harness": harness,
            "model": model.name,
            "model_id": "",
            "effort": model.effort,
            "branch": branch,
            "session_id": "",
            "error": "unfinished",
            "cost": 0,
            "before": asdict(before),
            "turns": [],
        }
        path = create_run_file(runs, case.name, {**record, "cost": estimate, "cost_estimated": True})
        answer = None
        try:
            home_of(root).mkdir(exist_ok=True)
            variables = {config.HOME_VARIABLE: str(home_of(root))} if config.HOME_VARIABLE else {}
            with open_session(
                harness, model, config.LIMITS, cwd, root=root, plugin=plugin, variables=variables
            ) as session:
                record["session_id"] = session.session_id
                for message in case.messages:
                    if stop.event.is_set():
                        record["error"] = f"stopped, because another run failed: {stop.reason}"
                        break
                    answer = session.send(message)
                    record["cost"] = record["cost"] if answer.session_cost is None else answer.session_cost
                    record["model_id"] = answer.model_id or record["model_id"]
                    tools = [[name, json.dumps(value, ensure_ascii=False)[:400]] for name, value in answer.tools]
                    record["turns"].append(
                        {
                            "message": message,
                            "reply": answer.reply,
                            "tools": tools,
                            "cost": answer.session_cost,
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
        except (OSError, RuntimeError) as error:
            record["error"] = f"{type(error).__name__}: {error}"
            stop.now(record["error"])
        finally:
            if answer and answer.session_cost is None:
                record["cost"] = max(record["cost"], estimate)
                record["cost_estimated"] = True
            save(path, record)
    return path, record


def failures(case: Case, record: dict) -> list[str]:
    run = run_from(record)
    found = [f"reply {number} is empty" for number, turn in enumerate(run.turns, 1) if not turn.reply.strip()]
    return found + list(case.check(run))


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
    rounds = repository / ROUNDS
    round_directory = rounds / name
    if not (round_directory / "runs").is_dir():
        saved = ", ".join(sorted(path.name for path in rounds.glob("*-*")))
        print(f"error: there is no round '{name}'. Saved rounds: {saved or 'none'}")
        return 1
    if not any(record["harness"] == harness_name for _, record in saved_runs(round_directory)):
        print(f"error: the round '{name}' has no runs of {harness_name}. --harness chooses the other one.")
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


def all_cases(repository: Path) -> list[tuple[Plugin, str, Case]]:
    return [
        (plugin, skill, case)
        for plugin in config.PLUGINS
        for skill, cases in load_cases(repository / plugin.cases).items()
        for case in cases
    ]


def cases_of(cases: list[tuple[Plugin, str, Case]], plugin_name: str) -> dict[str, list[Case]]:
    """The cases of one plugin, by skill."""
    found: dict[str, list[Case]] = {}
    for plugin, skill, case in cases:
        if plugin.name == plugin_name:
            found.setdefault(skill, []).append(case)
    return found


def home_files() -> dict[Path, bytes]:
    return {
        path: path.read_bytes()
        for name in config.HOME_DIRECTORIES
        for path in (Path.home() / name).rglob("*")
        if path.is_file()
    }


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
    parser.add_argument("--harness", choices=HARNESSES, default="claude-code")
    parser.add_argument(
        "--budget", type=float, default=config.BUDGET, help=f"in USD for this branch (default {config.BUDGET:g})"
    )
    return parser


def main(argv: list[str] | None = None, repository: Path = REPOSITORY) -> int:
    parser = argument_parser()
    options = parser.parse_args(argv)
    cases = all_cases(repository)
    if options.rescore:
        plugin_name = options.rescore.rsplit("-", 1)[0]
        return rescore(repository, options.rescore, options.harness, cases_of(cases, plugin_name))

    by_name = {case.name: (plugin, skill, case) for plugin, skill, case in cases}
    if options.case:
        unknown = [name for name in options.case if name not in by_name]
        if unknown:
            parser.error(f"unknown case {', '.join(unknown)}. The cases are: {', '.join(sorted(by_name))}")
        selected = list(dict.fromkeys(options.case))
    else:
        changed = changed_skills(repository)
        if not changed:
            print("No skill changed on this branch. Nothing to run.")
            return 0
        selected = []
        for plugin, skill in changed:
            found = [case.name for case in cases_of(cases, plugin.name).get(skill, [])]
            if not found:
                print(f"{skill} changed and has no case file in {plugin.cases}/.")
            selected += found
        if not selected:
            return 0

    plugins = [plugin for plugin in config.PLUGINS if any(by_name[name][0] == plugin for name in selected)]
    rounds = {plugin.name: freeze(repository, plugin) for plugin in plugins}
    round_of = {name: rounds[by_name[name][0].name] for name in selected}
    branch = current_branch(repository)

    versions = {name: by_name[name][2].version() for name in selected}
    wanted = FULL_RUNS if options.full else PILOT_RUNS
    missing = []
    for name in selected:
        saved = saved_runs(round_of[name])
        missing += [name] * (wanted - sum(reusable(r, name, versions[name], options.harness) for _, r in saved))
    spent = spent_on(repository, branch)
    one_run = run_cost(repository, options.harness)
    estimate = len(missing) * one_run
    for round_directory in rounds.values():
        sessions = sum(round_of[name] == round_directory for name in missing)
        print(f"round {round_directory.name}: {sessions} sessions to start")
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
            copies = {
                name: shutil.copytree(directory / "plugin", Path(temp).resolve() / name)
                for name, directory in rounds.items()
            }

            def start(name: str) -> None:
                # Sessions can cost more than the estimate, and Grok Build has no limit in USD for one session.
                if spent + sum(record["cost"] for _, record in started) >= options.budget:
                    return
                plugin, skill, case = by_name[name]
                runs = round_of[name] / "runs"
                run = run_case(skill, case, options.harness, branch, copies[plugin.name], runs, stop, one_run)
                if run:
                    started.append(run)

            with ThreadPoolExecutor(PARALLEL) as executor:
                list(executor.map(start, missing))
        home_changed = home_files() != home_before

    for plugin in plugins:
        saved = saved_runs(rounds[plugin.name])
        own = cases_of(cases, plugin.name)
        recorded = {record["case"] for _, record in saved}
        runs = {}
        for case in (case for skill_cases in own.values() for case in skill_cases):
            if case.name in recorded or case.name in selected:
                version = versions.get(case.name) or case.version()
                runs[case.name] = [(path, r) for path, r in saved if reusable(r, case.name, version, options.harness)]
        score(repository, rounds[plugin.name], own, runs, selected)

    invalid = [(path, record) for path, record in started if record["error"]]
    for path, record in invalid:
        print(f"invalid: {path.relative_to(repository).as_posix()}: {record['error']}")
    unstarted = len(missing) - len(started)
    if stop.event.is_set():
        print(f"error: {stop.reason}")
    elif unstarted:
        print("error: the cost reached the budget.")
    if unstarted:
        print(f"{unstarted} sessions did not start.")
    if home_changed:
        watched = ", ".join(f"~/{name}/" for name in config.HOME_DIRECTORIES)
        print(f"error: the files in {watched} changed during the sessions. Check them.")
    cost = sum(record["cost"] for _, record in started)
    print(f"cost of this command ${cost:.2f}, spent on this branch ${spent_on(repository, branch):.2f}")
    return 1 if invalid or unstarted or stop.event.is_set() or home_changed else 0


if __name__ == "__main__":
    sys.exit(main())
