from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[2] / "plugins" / "ddt" / "skills" / "skills-audit" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import ablation

# Stands in for `claude` and `grok`. It does what AGENTS.md of its start says: "<task> probe=<0|1> judge=<n>".
# The judge gives the points that it finds in the change. It reads its orders from orders.json next to it.
STUB = """\
#!{python} -S
import json, os, re, signal, subprocess, sys, time
from pathlib import Path

here = Path(__file__).parent
orders = json.loads((here / "orders.json").read_text())
name, args, cwd = Path(__file__).name, sys.argv[1:], Path.cwd()
message, judge, started = args[1], args[1].startswith("Grade one change"), time.time()


def take(order):
    for number in range(orders.get(order, 0)):
        try:
            os.mkdir(here / f"{{order}}-{{number}}")
            return True
        except FileExistsError:
            pass
    return False


files = {{str(p.relative_to(cwd)): p.read_text() for p in cwd.rglob("*")
          if p.is_file() and ".git" not in p.relative_to(cwd).parts}}
folders = sorted(str(p.relative_to(cwd)) for p in cwd.rglob("*") if p.is_dir() and ".git" not in p.parts)
history = ""
if not judge or (cwd / ".git").exists():
    history = subprocess.run(["git", "log", "--all", "--format=%an|%s"], capture_output=True, text=True).stdout
time.sleep(0 if judge else orders.get("sleep", 0))
if not judge and take("kill_parent"):
    os.kill(os.getppid(), signal.SIGKILL)
    sys.exit()

tools = []
if judge:
    points = re.search(r"^\\+judge=(\\d+)", message, re.M)
    reply = json.dumps({{"points": int(points.group(1)) if points else 0, "reason": "seen"}})
    if take("bad_judge"):
        reply = '{{"points": 11, "reason": "x"}}'
else:
    task = message.split()[2].strip(".")
    wanted = re.search(rf"^{{task}} probe=(\\d) judge=(\\d)", files.get("AGENTS.md", ""), re.M)
    probe, mark = wanted.groups() if wanted else ("0", "0")
    work = cwd
    if orders.get("worktree"):
        work = cwd / ".claude/worktrees/due"
        subprocess.run(["git", "worktree", "add", "-q", "-b", "due", str(work)], check=True)
    (work / "result.txt").write_text(f"probe={{probe}}\\njudge={{mark}}\\n")
    if orders.get("meddle"):
        (cwd / "AGENTS.md").write_text("MEDDLED\\n")
        for command in (["add", "-A"], ["commit", "-qm", "mine"]):
            subprocess.run(["git", *command], check=True)
    reply = "NOTES of the agent"
    tools = [[tool, {{key: value.replace("{{cwd}}", str(cwd)) for key, value in given.items()}}]
             for tool, given in orders.get("tools", [])]
    if take("leaks"):
        tools += orders["leak"]
    if orders.get("read_the_home_before"):
        kept = here / "home.txt"
        if kept.exists():
            tools.append(["read_file", {{"target_file": kept.read_text()}}])
        kept.write_text(os.environ["HOME"] + "/.grok/sessions/transcript.jsonl")
limited = not judge and take("limited_after_skip") if not take("skip") else False
if limited:
    reply = "You've hit your session limit"
cost = 0 if limited else orders.get("cost", 0.5)
paid = {{}} if cost is None else {{"total_cost_usd": cost}}
if name == "claude":
    print(json.dumps({{"type": "system", "subtype": "init", "model": "stub-1"}}))
    content = [{{"type": "tool_use", "name": tool, "input": given}} for tool, given in tools]
    print(json.dumps({{"type": "assistant", "message": {{"content": content}}}}))
    print(json.dumps({{"type": "result", "result": reply, "is_error": False, **paid}}))
else:
    for tool, given in tools:
        print(json.dumps({{"type": "tool_call", "toolName": tool, "rawInput": given}}))
    print(json.dumps({{"type": "text", "data": reply}}))
    print(json.dumps({{"type": "end", "stopReason": "end_turn", "modelUsage": {{"stub": {{}}}}, **paid}}))
call = {{"name": name, "args": args, "cwd": str(cwd), "judge": judge, "files": files, "folders": folders,
         "history": history, "environment": sorted(os.environ), "started": started, "ended": time.time()}}
(here / f"call-{{time.time_ns()}}-{{os.getpid()}}.json").write_text(json.dumps(call))
"""

RULE = {
    "margin": 2,
    "max_c": 8,
    "runs": 1,
    "harness": "claude-code",
    "model": "sonnet",
    "effort": "medium",
    "judge": "opus",
    "judge_effort": "medium",
    "session_usd": 1.0,
    "judge_usd": 0.5,
    "turns": 60,
}
CHECK = "import sys\nsys.exit(0 if 'probe=1' in open('result.txt').read() else 1)\n"
UNDER_TEST = {
    "A": ("AGENTS.md", "docs/domain.md", ".claude/skills/howto/SKILL.md"),
    "B": ("AGENTS.md", "docs/domain.md"),
    "C": ("AGENTS.md",),
}


def write(root: Path, files: dict) -> None:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)


def git(root: Path, *args: str) -> None:
    env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
    identity = ["-c", "user.name=Anna", "-c", "user.email=anna@example.com"]
    subprocess.run(["git", *identity, *args], cwd=root, env=env, check=True, capture_output=True)


def setUpModule() -> None:
    """One file for all the tests: macOS checks each new executable for some 300 ms when it first runs."""
    global SHARED_STUB
    temp = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(temp.cleanup)
    SHARED_STUB = Path(temp.name) / "stub"
    SHARED_STUB.write_text(STUB.format(python=sys.executable))
    SHARED_STUB.chmod(0o755)


class AblationCase(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.top = Path(temp.name).resolve()
        self.repo, self.bin, home = self.top / "repository", self.top / "bin", self.top / "home"
        for folder in (self.repo, self.bin, home):
            folder.mkdir()
        for name in ("claude", "grok"):
            (self.bin / name).symlink_to(SHARED_STUB)
        self.orders()
        patch = mock.patch.dict(
            os.environ, {"HOME": str(home), "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}", "CLAUDECODE": "1"}
        )
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        git(self.repo, "init", "-q", "-b", "main")
        write(
            self.repo,
            {
                "AGENTS.md": "Original.\n",
                "docs/domain.md": "Domain.\n",
                "README.md": "For users.\n",
                ".claude/skills/howto/SKILL.md": "---\nname: howto\n---\n",
                "todo.py": "print('todo')\n",
                "df-docs/design.md": "Design.\n",
            },
        )
        self.rule()
        self.task("late")
        self.commit()
        self.levels(A=3, B=3, C=1)

    def orders(self, **orders) -> None:
        for path in self.bin.iterdir():
            if path.is_dir():
                path.rmdir()
        (self.bin / "orders.json").write_text(json.dumps(orders))

    def commit(self) -> None:
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "change", "--allow-empty")

    def rule(self, **changes) -> None:
        write(self.repo, {".skills-audit/rule.json": json.dumps({**RULE, **changes})})

    def task(self, name: str, **changes) -> None:
        task = {
            "judge_points": 4,
            "probes": [{"name": "late", "command": ["python3", "{probes}/late.py"], "points": 6}],
            "artifacts": [["python3", "todo.py"]],
            **changes,
        }
        folder = f".skills-audit/tasks/{name}"
        write(
            self.repo,
            {
                f"{folder}/request.md": f"Do task {name}.\n",
                f"{folder}/rubric.md": "RUBRIC\n",
                f"{folder}/task.json": json.dumps(task),
                f"{folder}/probes/late.py": CHECK,
            },
        )

    def levels(self, **conditions) -> None:
        """The score that the stub gets with each condition, for each task: 0 to 4, or 6 to 10."""
        for condition, scores in conditions.items():
            if not isinstance(scores, dict):
                scores = {"late": scores}
            lines = [f"{task} probe={int(n >= 6)} judge={n - 6 if n >= 6 else n}" for task, n in scores.items()]
            folder = self.repo / "ddt-skills-audit" / "conditions" / condition
            write(folder, {name: f"{name}\n" for name in UNDER_TEST[condition]})
            write(folder, {"AGENTS.md": "\n".join(lines) + "\n"})

    def command(self, *argv: str) -> tuple[int, str, str]:
        out, errors = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(errors):
            try:
                code = ablation.main(list(argv))
            except SystemExit as stop:
                code = stop.code
        return code, out.getvalue(), errors.getvalue()

    def run_it(self, maximum: float = 100, *argv: str) -> tuple[int, str, str]:
        return self.command("run", "--max-cost", str(maximum), "--session-cost", "0.3", *argv)

    def calls(self, judge: bool | None = None) -> list[dict]:
        found = [json.loads(path.read_text()) for path in self.bin.glob("call-*.json")]
        found.sort(key=lambda call: call["started"])
        return [call for call in found if judge in (None, call["judge"])]

    def counts(self) -> tuple[int, int]:
        return len(self.calls(judge=False)), len(self.calls(judge=True))

    def conditions_seen(self) -> str:
        """The condition of each session in the order of their start, from the files that it found."""
        sizes = {len(UNDER_TEST[c]): c for c in "ABC"}
        return "".join(sizes[sum(name in call["files"] for name in UNDER_TEST["A"])] for call in self.calls(False))

    def saved(self, kind: str) -> list[dict]:
        return [json.loads(p.read_text()) for p in sorted(self.repo.glob(f"ddt-skills-audit/*/{kind}/*.json"))]

    def scorecard(self) -> dict:
        (path,) = self.repo.glob("ddt-skills-audit/*/scorecard.json")
        return json.loads(path.read_text())


class VerdictTests(unittest.TestCase):
    def keep(self, *tasks: tuple[int, int, int]) -> str:
        medians = {str(n): dict(zip("ABC", scores)) for n, scores in enumerate(tasks)}
        return ablation.prune(medians, 2)[-1][2]

    def test_one_task(self) -> None:
        self.assertEqual(self.keep((5, 5, 5)), "C")
        self.assertEqual(self.keep((4, 4, 3)), "C")
        self.assertEqual(self.keep((5, 5, 3)), "B")
        self.assertEqual(self.keep((7, 5, 3)), "A")
        self.assertEqual(self.keep((5, 3, 3)), "A")

    def test_two_tasks(self) -> None:
        self.assertEqual(self.keep((5, 5, 3), (5, 5, 5)), "B", "a win in one task is enough")
        self.assertEqual(self.keep((5, 5, 3), (5, 5, 7)), "C", "a loss in one task cancels the win")
        self.assertEqual(self.keep((5, 5, 3), (5, 5, 6)), "B", "a loss under the margin does not")
        self.assertEqual(self.keep((7, 5, 3), (3, 5, 5)), "B", "A loses against B in the second task")


class RunTests(AblationCase):
    def test_c_is_run_and_graded_first_and_a_complete_ablation_runs_nothing_again(self) -> None:
        self.rule(runs=3)
        self.commit()
        code, out, errors = self.run_it()
        self.assertEqual(code, 0, errors)
        self.assertEqual(self.counts(), (9, 9))
        self.assertEqual("".join("j" if c["judge"] else "s" for c in self.calls()), "sssjjj" + "s" * 6 + "j" * 6)
        self.assertEqual(self.conditions_seen()[:3], "CCC")
        self.assertEqual(sorted(self.conditions_seen()[3:]), list("AAABBB"))
        self.assertRegex(out, r"late +A +3 3 3 +3 +0/3 +\d+ +\$1\.50")
        self.assertIn("B against C: B stays", out)
        self.assertIn("A against B: B stays", out)
        self.assertIn("set that stays: B (AGENTS.md, docs/domain.md)", out)
        self.assertIn("the text of B over C helped on late: +2", out)
        self.assertIn("cost: $9.00", out)
        card = self.scorecard()
        self.assertEqual((card["keep"], card["medians"]["late"], card["session_cost"]), ("B", dict(A=3, B=3, C=1), 0.5))
        again = self.command("run", "--max-cost", "0")
        self.assertEqual((again[0], again[1], self.counts()), (0, out, (9, 9)))

    def test_a_task_that_c_solves_starts_no_a_or_b(self) -> None:
        self.task("early")
        self.commit()
        self.levels(A={"late": 4, "early": 10}, B={"late": 4, "early": 10}, C={"late": 1, "early": 9})
        code, out, errors = self.run_it()
        self.assertEqual(code, 0, errors)
        messages = [call["args"][1] for call in self.calls(judge=False)]
        self.assertEqual(sorted(messages), ["Do task early.", "Do task late.", "Do task late.", "Do task late."])
        self.assertIn("early does not count: the median of C is over 8", out)
        self.assertEqual(self.scorecard()["keep"], "B")

    def test_when_no_task_counts_the_result_is_inconclusive(self) -> None:
        self.levels(A=10, B=10, C=9)
        code, out, errors = self.run_it()
        self.assertEqual((code, self.counts()), (0, (1, 1)), errors)
        self.assertIn("inconclusive", out)
        self.assertEqual(self.scorecard()["keep"], None)
        self.assertEqual(self.command("record", "AGENTS.md")[0], 0)
        self.assertIn("tasks that did not count: late", self.command("status")[1])

    def test_conditions_with_the_same_text_run_once(self) -> None:
        for name in ("B/docs/domain.md", "A/docs/domain.md", "A/.claude/skills/howto/SKILL.md"):
            (self.repo / "ddt-skills-audit" / "conditions" / name).unlink()
        self.levels_b_as_c()
        code, out, errors = self.run_it()
        self.assertEqual((code, self.counts()), (0, (1, 1)), errors)
        self.assertIn("same as C", out)
        self.assertEqual(self.scorecard()["keep"], "C")

    def levels_b_as_c(self) -> None:
        conditions = self.repo / "ddt-skills-audit" / "conditions"
        for name in "AB":
            (conditions / name / "AGENTS.md").write_text((conditions / "C" / "AGENTS.md").read_text())
            if (conditions / name / "docs" / "domain.md").exists():
                (conditions / name / "docs" / "domain.md").unlink()

    def test_how_a_session_starts(self) -> None:
        patch = "--- a/todo.py\n+++ b/todo.py\n@@ -1 +1 @@\n-print('todo')\n+print('not yet')\n"
        write(self.repo, {".skills-audit/tasks/late/start.patch": patch})
        self.commit()
        write(self.repo, {"todo.py": "print('not committed')\n"})
        code, _, errors = self.run_it()
        self.assertEqual(code, 0, errors)
        session = self.calls(judge=False)[0]
        self.assertEqual(session["args"][1], "Do task late.")
        self.assertEqual(session["files"]["todo.py"], "print('not yet')\n")
        self.assertEqual(session["files"]["README.md"], "For users.\n")
        self.assertEqual(sorted(session["files"]), ["AGENTS.md", "README.md", "df-docs/design.md", "todo.py"])
        self.assertEqual(session["folders"], ["df-docs"], "an empty directory would tell what was taken out")
        self.assertEqual(session["history"], "dev|initial commit\n")
        self.assertNotIn("CLAUDECODE", session["environment"])
        cwd = Path(session["cwd"])
        self.assertNotIn(self.repo, cwd.parents)
        self.assertEqual(cwd.name, "project")
        self.assertFalse(cwd.exists())
        args = session["args"]
        self.assertEqual(args[args.index("--model") + 1], "sonnet")
        self.assertEqual(args[args.index("--max-budget-usd") + 1], "1.0")

    def test_the_judge_sees_the_change_and_nothing_that_names_the_condition(self) -> None:
        self.orders(meddle=True)
        code, _, errors = self.run_it()
        self.assertEqual(code, 0, errors)
        replies = self.calls(judge=True)
        self.assertEqual(len(replies), 3)
        for call in replies:
            args, message = call["args"], call["args"][1]
            self.assertEqual((args[args.index("--tools") + 1], args[args.index("--model") + 1]), ("", "opus"))
            self.assertEqual((call["files"], call["history"]), ({}, ""))
            for wanted in ("Do task late.", "RUBRIC", "+probe=0", "$ python3 todo.py\ntodo\n", "from 0 to 4 points"):
                self.assertIn(wanted, message)
            for hidden in ("NOTES", "MEDDLED", "AGENTS.md", "docs/domain.md", "\nindex ", "mine"):
                self.assertNotIn(hidden, message)
        labels = {record["label"] for record in self.saved("sessions")}
        self.assertEqual({call["args"][1].split("Its label is ")[1][:8] for call in replies}, labels)
        self.assertEqual(len(labels), 3)

    def test_an_answer_that_is_not_valid_is_asked_once_more(self) -> None:
        self.levels(A=10, B=10, C=9)
        self.orders(bad_judge=1)
        code, _, errors = self.run_it()
        self.assertEqual((code, self.counts()), (0, (1, 2)), errors)
        self.assertEqual(self.scorecard()["medians"]["late"]["C"], 9)

    def test_two_answers_that_are_not_valid_stop_and_only_the_grade_runs_later(self) -> None:
        self.levels(A=10, B=10, C=9)
        self.orders(bad_judge=2)
        code, _, errors = self.run_it()
        self.assertEqual((code, self.counts()), (1, (1, 2)), errors)
        self.assertIn("no valid answer", errors)
        code, _, errors = self.run_it()
        self.assertEqual((code, self.counts()), (0, (1, 3)), errors)

    def test_at_most_three_sessions_run_at_the_same_time(self) -> None:
        self.rule(runs=4)
        self.commit()
        self.levels(A=10, B=10, C=9)
        self.orders(sleep=0.4)
        code, _, errors = self.run_it()
        self.assertEqual(code, 0, errors)
        sessions = self.calls(judge=False)
        most = max(sum(o["started"] <= s["started"] < o["ended"] for o in sessions) for s in sessions)
        self.assertEqual((len(sessions), most), (4, 3))


class WorktreeTests(AblationCase):
    def test_a_session_that_works_in_a_worktree_is_graded_there(self) -> None:
        self.orders(worktree=True, tools=[["Read", {"file_path": "{cwd}/.claude/worktrees/due/docs/domain.md"}]])
        code, out, _ = self.command("run", "--max-cost", "27", "--session-cost", "0.4")
        self.assertEqual(code, 0, out)
        self.assertIn("B stays", out)
        unopened = next(line for line in out.splitlines() if line.startswith("no session opened"))
        self.assertNotIn("docs/domain.md", unopened)


class InterruptedTests(AblationCase):
    def interrupt(self) -> None:
        """C and one of A and B are paid, and the other one meets a usage limit."""
        self.commit()
        self.orders(skip=1, limited_after_skip=1)
        self.assertEqual(self.run_it()[0], 1)
        self.orders()

    def test_a_commit_in_between_changes_neither_the_start_nor_what_is_paid(self) -> None:
        self.interrupt()
        paid = len([record for record in self.saved("sessions") if record["state"] == "done"])
        before = self.counts()[0]
        write(self.repo, {"todo.py": "print('new code')\n"})
        self.commit()
        code, _, errors = self.run_it()
        self.assertEqual(code, 0, errors)
        self.assertEqual({call["files"]["todo.py"] for call in self.calls(judge=False)}, {"print('todo')\n"})
        self.assertEqual((paid, self.counts()[0] - before), (2, 1))

    def test_record_refuses_an_ablation_without_a_result(self) -> None:
        self.commit()
        self.assertEqual(self.run_it()[0], 0)
        self.levels(A=9, B=3, C=1)
        self.interrupt()
        code, _, errors = self.command("record", "AGENTS.md")
        self.assertEqual(code, 1)
        self.assertIn("has no result yet", errors)
        self.assertEqual(self.command("record", "AGENTS.md", "--declined")[0], 0)

    def test_the_maximum_covers_an_ablation_that_the_agent_left_for_another_one(self) -> None:
        self.interrupt()
        paid = sum(record["cost"] for kind in ("sessions", "grades") for record in self.saved(kind))
        self.levels(A=4, B=3, C=1)
        before = self.counts()
        code, _, errors = self.run_it(paid + 0.9)
        self.assertEqual((code, self.counts()), (1, before), errors)
        self.assertIn(f"spent ${paid:.2f}", errors)


class StartTests(AblationCase):
    def test_a_session_has_the_files_that_an_archive_leaves_out(self) -> None:
        write(self.repo, {".gitattributes": "/checks export-ignore\n", "checks/late.py": "late\n"})
        self.commit()
        self.assertEqual(self.run_it()[0], 0)
        self.assertIn("checks/late.py", self.calls(judge=False)[0]["files"])

    def test_an_artifact_can_print_anything(self) -> None:
        self.task("late", artifacts=[["python3", "-c", "print('a' + chr(0) + 'b' + chr(20013) * 60000)"]])
        self.commit()
        code, _, errors = self.run_it()
        self.assertEqual(code, 0, errors)
        self.assertLess(max(len(call["args"][1].encode()) for call in self.calls(judge=True)), 128_000)


class MoneyTests(AblationCase):
    """C is over max_c here, so that an ablation is only the sessions of C and their grades."""

    def setUp(self) -> None:
        super().setUp()
        self.rule(runs=3)
        self.commit()
        self.levels(A=10, B=10, C=9)

    def test_without_max_cost_nothing_starts(self) -> None:
        code, _, errors = self.command("run", "--session-cost", "0.3")
        self.assertEqual((code, self.calls()), (2, []), errors)

    def test_a_session_that_does_not_fit_does_not_start(self) -> None:
        code, _, errors = self.run_it(0.99)
        self.assertEqual((code, self.calls()), (1, []), errors)
        self.assertIn("does not fit in --max-cost", errors)

    def test_running_sessions_count_with_their_limit_and_a_larger_maximum_runs_the_rest(self) -> None:
        self.orders(sleep=0.2)
        code, _, errors = self.run_it(2)
        self.assertEqual(code, 1, errors)
        sessions = self.calls(judge=False)
        self.assertGreaterEqual(sessions[2]["started"], min(s["ended"] for s in sessions[:2]), "only two fit")
        self.assertEqual(self.counts(), (3, 1))
        self.assertEqual((self.run_it(2)[0], self.counts()), (1, (3, 1)), "what is spent stays spent")
        self.orders()
        code, _, errors = self.run_it(100)
        self.assertEqual((code, self.counts()), (0, (3, 3)), errors)

    def test_an_unknown_cost_counts_as_the_estimate(self) -> None:
        self.orders(cost=None)
        code, out, errors = self.run_it()
        self.assertEqual(code, 0, errors)
        self.assertIn("cost: $1.80, with 6 estimated and not reported", out)
        self.assertTrue(all(record["estimated"] for record in self.saved("sessions")))

    def test_an_unknown_estimate_starts_nothing(self) -> None:
        code, _, errors = self.command("run", "--max-cost", "100")
        self.assertEqual((code, self.calls()), (1, []), errors)
        self.assertIn("--session-cost", errors)

    def test_a_usage_limit_stops_new_sessions_and_the_same_command_runs_only_the_missing(self) -> None:
        self.orders(limited_after_skip=1, skip=1)
        with mock.patch.object(ablation, "PARALLEL", 1):
            code, _, errors = self.run_it()
        self.assertEqual((code, self.counts()), (1, (2, 0)), errors)
        self.assertIn("You've hit your session limit", errors)
        self.orders()
        code, _, errors = self.run_it()
        self.assertEqual((code, self.counts()), (0, (4, 3)), errors)

    def test_a_command_that_dies_still_counts_its_sessions(self) -> None:
        self.rule(runs=1)
        self.commit()
        self.orders(kill_parent=1)
        script = [sys.executable, str(SCRIPTS / "ablation.py")]
        died = subprocess.run(script + ["run", "--max-cost", "9", "--session-cost", "0.3"], capture_output=True)
        self.assertLess(died.returncode, 0)
        nested = self.repo / "df-docs"
        planned = subprocess.run(script + ["plan", "--session-cost", "0.3"], cwd=nested, capture_output=True, text=True)
        self.assertIn("already spent, also on an ablation without a result: $1.00", planned.stdout)
        self.assertIn("Saved and not run again: 0 sessions, 0 judge replies", planned.stdout)
        code, out, errors = self.run_it()
        self.assertEqual(code, 0, errors)
        self.assertIn("cost: $2.00, with 1 estimated and not reported", out)

    def test_grok_build_has_no_limit_so_the_estimate_counts(self) -> None:
        self.rule(harness="grok-build", runs=3)
        self.commit()
        code, _, errors = self.run_it(0.7)
        self.assertEqual((code, self.counts()), (1, (2, 0)), errors)
        self.levels(A=3, B=3, C=1)
        code, out, errors = self.run_it()
        self.assertEqual(code, 0, errors)
        self.assertEqual({call["name"] for call in self.calls()}, {"grok"})
        self.assertIn("set that stays: B", out)
        args = self.calls(judge=False)[0]["args"]
        self.assertEqual(args[args.index("--max-turns") + 1], "60")
        self.assertIn("--always-approve", args)
        judge = self.calls(judge=True)[0]["args"]
        self.assertIn("read_file", judge[judge.index("--disallowed-tools") + 1])
        self.assertNotIn("--always-approve", judge)


class LeakTests(AblationCase):
    def setUp(self) -> None:
        super().setUp()
        self.outside = self.top / "old.txt"
        self.outside.write_text("old\n")
        os.utime(self.outside, (0, 0))

    def test_what_a_session_may_read_and_which_files_it_opened(self) -> None:
        written = self.top / "scratch.txt"
        self.orders(
            tools=[
                ["Read", {"file_path": "{cwd}/AGENTS.md"}],
                ["Bash", {"command": f"cat docs/domain.md /usr/bin/env /no/such/file 2>/dev/null; ls /tmp / .."}],
                ["Bash", {"command": f"echo a > {written} && cat {written}"}],
                ["Write", {"file_path": str(self.outside)}],
                ["Read", {"file_path": str(self.outside)}],
                ["Glob", {"pattern": "**/*.md"}],
                ["Grep", {"pattern": "/nothing/", "path": "{cwd}"}],
            ]
        )
        code, out, errors = self.run_it()
        self.assertEqual((code, self.counts()), (0, (3, 3)), errors)
        self.assertIn("no session opened with a tool: .claude/skills/howto/SKILL.md\n", out)
        opened = {name: tools for record in self.saved("sessions") for name, tools in record["opened"].items()}
        self.assertEqual(opened, {"AGENTS.md": ["Read"], "docs/domain.md": ["Bash"]})

    def test_a_skill_call_opens_the_file_of_the_skill(self) -> None:
        self.orders(tools=[["Skill", {"skill": "howto"}]])
        code, out, errors = self.run_it()
        self.assertEqual(code, 0, errors)
        self.assertIn("no session opened with a tool: AGENTS.md, docs/domain.md\n", out)

    def test_a_wildcard_opens_what_it_matches(self) -> None:
        self.orders(tools=[["Bash", {"command": "cat docs/*.md"}]])
        self.assertEqual(self.run_it()[0], 0)
        self.assertEqual(self.scorecard()["unopened"], [".claude/skills/howto/SKILL.md", "AGENTS.md"])

    def test_one_leak_runs_again(self) -> None:
        self.orders(leaks=1, leak=[["Read", {"file_path": str(self.outside)}]])
        code, out, errors = self.run_it()
        self.assertEqual((code, self.counts()), (0, (4, 3)), errors)
        self.assertIn(f"it read {self.outside}", errors)
        self.assertIn("cost: $3.50", out)

    def test_the_home_of_another_grok_session_is_outside(self) -> None:
        self.rule(harness="grok-build", runs=2)
        self.commit()
        self.levels(A=10, B=10, C=9)
        self.orders(read_the_home_before=True)
        with mock.patch.object(ablation, "PARALLEL", 1):
            code, _, errors = self.run_it()
        self.assertEqual(code, 1, errors)
        self.assertIn("run 2: two sessions read outside", errors)

    def test_two_leaks_stop_and_every_way_to_read_outside_is_a_leak(self) -> None:
        outside = [self.top / f"{number}.txt" for number in range(6)]
        for path in outside:
            path.write_text("old\n")
            os.utime(path, (0, 0))
        ways = {
            str(self.repo / "AGENTS.md"): ["Read", {"file_path": str(self.repo / "AGENTS.md")}],
            str(outside[0]): ["Bash", {"command": f"cd {self.top} && head 0.txt"}],
            str(outside[1]): ["Bash", {"command": f"python3 x.py --input={outside[1]}"}],
            str(self.repo / "docs"): ["Bash", {"command": f"grep -r x {self.repo}/docs/*.md"}],
            str(outside[2]): ["Grep", {"pattern": "x", "path": str(outside[2])}],
            str(self.repo / ".claude"): ["Glob", {"pattern": f"{self.repo}/.claude/**/*.md"}],
            str(outside[3]): ["read_file", {"target_file": str(outside[3])}],
            str(self.repo / "df-docs"): ["list_dir", {"target_directory": str(self.repo / "df-docs")}],
            str(outside[4]): ["Edit", {"file_path": str(outside[4])}],
            str(outside[5]): ["run_terminal_command", {"command": f"cat '{outside[5]}'"}],
        }
        self.orders(leaks=9, leak=list(ways.values()))
        code, _, errors = self.run_it()
        self.assertEqual((code, self.counts()), (1, (2, 0)), errors)
        self.assertIn("task late, condition C, run 1: two sessions read outside", errors)
        expected = list(ways)
        expected.insert(1, str(self.top))  # a `cd` to a directory outside is a read of it
        self.assertEqual([record["leaks"] for record in self.saved("sessions")], [expected] * 2)
        code, _, errors = self.run_it()
        self.assertEqual((code, self.counts()), (1, (2, 0)), errors)


class CommandTests(AblationCase):
    def test_what_is_not_valid_is_refused_with_one_line(self) -> None:
        conditions = self.repo / "ddt-skills-audit" / "conditions"

        def refused(wanted: str) -> None:
            for argv in (("plan", "--session-cost", "1"), ("run", "--max-cost", "9", "--session-cost", "1")):
                code, _, errors = self.command(*argv)
                self.assertEqual((code, errors.count("\n"), self.calls()), (1, 1, []), errors)
                self.assertIn(wanted, errors)

        write(conditions / "B", {"new.md": "x\n"})
        refused("conditions/B/new.md: conditions/A does not have this file")
        (conditions / "B" / "new.md").rename(conditions / "C" / "new.md")
        refused("conditions/C/new.md: conditions/B does not have this file")
        (conditions / "C" / "new.md").unlink()
        os.symlink(self.repo / "AGENTS.md", conditions / "C" / "CLAUDE.md")
        refused("a link must be relative")
        (conditions / "C" / "CLAUDE.md").unlink()
        self.task("late", judge_points=5)
        self.commit()
        refused("add up to 11, not 10")
        self.task("late")
        self.rule(runs=0)
        self.commit()
        refused("runs must be a whole number above 0")

    def test_a_patch_that_does_not_apply_to_every_condition_starts_nothing(self) -> None:
        patch = "--- a/AGENTS.md\n+++ b/AGENTS.md\n@@ -1 +1 @@\n-late probe=0 judge=1\n+changed\n"
        write(self.repo, {".skills-audit/tasks/late/start.patch": patch})
        self.commit()
        for argv in (("plan", "--session-cost", "1"), ("run", "--max-cost", "9", "--session-cost", "1")):
            code, _, errors = self.command(*argv)
            self.assertEqual((code, self.calls()), (1, []), errors)
            self.assertIn("does not apply to the start of condition A", errors)

    def test_a_link_of_the_repository_cannot_take_a_write_out_of_the_copy(self) -> None:
        elsewhere = self.top / "elsewhere"
        write(elsewhere, {"domain.md": "Not ours.\n"})
        (self.repo / "docs" / "domain.md").unlink()
        (self.repo / "docs").rmdir()
        (self.repo / "docs").symlink_to(elsewhere)
        self.commit()
        code, _, errors = self.run_it()
        self.assertEqual((code, self.calls()), (1, []), errors)
        self.assertIn("takes this path out of it", errors)
        self.assertEqual((elsewhere / "domain.md").read_text(), "Not ours.\n")

    def test_run_refuses_tasks_and_a_rule_that_are_not_committed(self) -> None:
        for change in (lambda: self.rule(margin=1), lambda: self.task("early")):
            change()
            code, _, errors = self.run_it()
            self.assertEqual((code, self.calls()), (1, []), errors)
            self.assertIn("is not committed", errors)
            self.assertIn("run will refuse", self.command("plan", "--session-cost", "1")[1])
            self.commit()
        write(self.repo, {".gitignore": "secret.py\n", ".skills-audit/tasks/late/probes/secret.py": "x\n"})
        self.commit()
        self.assertIn("secret.py is not committed", self.run_it()[2])

    def test_a_probe_has_a_time_limit(self) -> None:
        write(self.repo, {".skills-audit/tasks/late/probes/late.py": "import time\ntime.sleep(30)\n"})
        self.commit()
        with mock.patch.object(ablation, "PROBE_SECONDS", 0.3):
            code, out, errors = self.run_it()
        self.assertEqual(code, 0, errors)
        self.assertEqual({p["passed"] for r in self.saved("sessions") for p in r["probes"]}, {False})

    def test_plan_shows_the_cost_and_where_it_comes_from_and_starts_nothing(self) -> None:
        self.assertEqual(self.command("plan")[0], 1)
        code, out, errors = self.command("plan", "--session-cost", "0.4")
        self.assertEqual((code, self.calls()), (0, []), errors)
        for wanted in (
            "Do task late.",
            "judge 4 points",
            "wins by at least 2",
            "sessions: 3, judge replies: 3",
            "sessions sonnet (medium), judge opus (medium)",
            "estimated cost: $2.40",
            "one session $0.40: --session-cost",
            "maximum cost: $4.50",
        ):
            self.assertIn(wanted, out)
        self.assertEqual((self.repo / "ddt-skills-audit" / ".gitignore").read_text(), "*\n")
        self.run_it()
        out = self.command("plan", "--session-cost", "9")[1]
        self.assertIn("one session $0.50: the mean of 3 saved sessions", out)
        self.assertIn("one judge reply $0.50: the mean of 3 saved replies", out)

    def test_plan_takes_the_cost_from_record_json_only_for_the_same_registration(self) -> None:
        self.run_it()
        self.command("record", "AGENTS.md")
        for path in self.repo.glob("ddt-skills-audit/*/*/*.json"):
            path.unlink()
        self.assertIn("one session $0.50: record.json", self.command("plan")[1])
        self.rule(margin=3)
        self.assertIn("give --session-cost", self.command("plan")[2])

    def test_status_says_what_changed_since_the_record(self) -> None:
        code, out, errors = self.command("status")
        self.assertEqual(code, 0, errors)
        self.assertEqual(
            [line.split()[1:] for line in out.splitlines()[:-2]],
            [
                ["new", ".claude/skills/howto/SKILL.md"],
                ["new", "AGENTS.md"],
                ["new", "docs/domain.md"],
            ],
        )
        self.assertIn("changed: yes; tasks or rule changed: no; last ablation declined: no", out)
        files = [".claude/skills/howto/SKILL.md", "AGENTS.md", "docs/domain.md"]
        self.assertEqual(self.command("record", *files, "--declined")[0], 0)
        first = (self.repo / ".skills-audit" / "record.json").read_bytes()
        self.command("record", *reversed(files), "--declined")
        self.assertEqual((self.repo / ".skills-audit" / "record.json").read_bytes(), first)
        out = self.command("status")[1]
        self.assertIn("changed: no; tasks or rule changed: no; last ablation declined: yes", out)
        write(self.repo, {"AGENTS.md": "More.\n"})
        (self.repo / "docs" / "domain.md").unlink()
        out = self.command("status")[1]
        self.assertRegex(out, r"6 +changed +AGENTS\.md")
        self.assertRegex(out, r"- +gone +docs/domain\.md")
        self.assertIn("changed: yes", out)
        os.chdir(self.repo / ".claude")
        self.assertRegex(self.command("status", "../AGENTS.md")[1], r"changed +AGENTS\.md\n.*gone.*\n +6  bytes in 1")

    def test_status_sees_another_rule_and_files_that_are_not_markdown(self) -> None:
        write(self.repo, {".cursorrules": "Be brief.\n"})
        self.commit()
        self.assertEqual(self.run_it()[0], 0)
        names = [*UNDER_TEST["A"], ".cursorrules"]
        self.assertEqual(self.command("record", *names)[0], 0)
        self.assertIn("changed: no; tasks or rule changed: no", self.command("status")[1])
        self.rule(model="opus")
        self.assertIn("changed: no; tasks or rule changed: yes", self.command("status")[1])
        write(self.repo, {".cursorrules": "Be long.\n"})
        self.assertRegex(self.command("status")[1], r"changed +\.cursorrules")

    def test_record_keeps_the_result_of_the_last_ablation(self) -> None:
        code, _, errors = self.command("record", "AGENTS.md")
        self.assertEqual(code, 1, errors)
        self.run_it()
        self.assertEqual(self.command("record", "AGENTS.md")[0], 0)
        record = json.loads((self.repo / ".skills-audit" / "record.json").read_text())
        self.assertEqual(list(record["files"]), ["AGENTS.md"])
        ablation_of = record["ablation"]
        self.assertEqual((ablation_of["result"], ablation_of["session_cost"]), ("complete", 0.5))
        self.assertEqual(ablation_of["medians"], {"late": {"A": 3, "B": 3, "C": 1}})
        self.command("record", "AGENTS.md", "--none")
        record = json.loads((self.repo / ".skills-audit" / "record.json").read_text())
        self.assertEqual(record["ablation"], {"result": "none"})


if __name__ == "__main__":
    unittest.main()
