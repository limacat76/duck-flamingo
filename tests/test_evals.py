from __future__ import annotations

import contextlib
import functools
import io
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))

import project  # noqa: E402
import run  # noqa: E402
from case import Run, Turn, capture, load_cases  # noqa: E402

TELLTALE = re.compile(r"(?i)(?<![a-z])(evals?|tests?|cases?|scores?)(?![a-z])")
CASES = load_cases(ROOT)
ALL_CASES = [case for cases in CASES.values() for case in cases]


@functools.cache
def starting_state(case):
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp).resolve() / "todo"
        case.prepare(root)
        return capture(root)


class CaseTests(unittest.TestCase):
    def test_each_skill_has_three_cases(self) -> None:
        skills = {path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md")}
        self.assertEqual(set(CASES), skills)
        self.assertEqual({skill: len(cases) for skill, cases in CASES.items()}, dict.fromkeys(skills, 3))
        names = [case.name for case in ALL_CASES]
        self.assertEqual(len(names), len(set(names)))

    def test_a_run_that_does_nothing_fails(self) -> None:
        for case in ALL_CASES:
            with self.subTest(case.name):
                before = starting_state(case)
                turns = tuple(Turn(message, "", [], 0, before) for message in case.messages)
                self.assertTrue(case.check(Run(before, turns)))

    def test_sessions_see_no_telltale_words(self) -> None:
        for prefix in (run.PLUGIN_PREFIX, run.PROJECT_PREFIX):
            self.assertIsNone(TELLTALE.search(prefix), prefix)
        for case in ALL_CASES:
            with self.subTest(case.name):
                state = starting_state(case)
                seen = [*case.messages, *state.branches, *(commit.subject for commit in state.commits)]
                for checkout in state.checkouts:
                    seen += [checkout.path, *checkout.files, *checkout.files.values()]
                self.assertEqual([match[0] for text in seen for match in TELLTALE.finditer(text)], [])

    def test_a_version_is_the_same_for_two_preparations(self) -> None:
        for case in ALL_CASES:
            with self.subTest(case.name):
                self.assertEqual(case.version(), case.version())


CASE_FILE = """\
import project
from case import Case, Failures


def check(run):
    bad = Failures()
    bad.expect("WANTED" in run.turns[-1].reply, "the reply does not say WANTED")
    return bad


CASES = [Case(name, project.base, messages, check) for name, messages in NAMES]
"""

# Reads its orders from orders.json next to it, and writes down how it was called.
STUB = """\
#!{python}
import json, os, sys
from pathlib import Path

here = Path(__file__).parent
orders = json.loads((here / "orders.json").read_text())
args = sys.argv[1:]
message = args[1]
with (here / "calls.jsonl").open("a") as calls:
    calls.write(json.dumps({{"args": args, "cwd": os.getcwd(), "env": dict(os.environ)}}) + "\\n")
if orders.get("touch_home"):
    home = Path.home() / ".duck-flamingo"
    home.mkdir(exist_ok=True)
    (home / "projects.md").write_text("changed")
limited = message in orders.get("limit_on", [])
reply = "You've hit your session limit" if limited else "WANTED"
cost = 0 if limited else (0.15 if "--resume" in args else 0.10)
print(json.dumps({{"type": "system", "subtype": "init", "model": "claude-sonnet-x"}}))
print(json.dumps({{"type": "result", "result": reply, "is_error": False, "total_cost_usd": cost}}))
"""


class RunnerTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        top = Path(temp.name).resolve()
        self.repository, self.bin, home = top / "repository", top / "bin", top / "home"
        home.mkdir()
        self.bin.mkdir()
        (self.bin / "claude").write_text(STUB.format(python=sys.executable))
        (self.bin / "claude").chmod(0o755)
        self.orders()
        patch = mock.patch.dict(os.environ, {"HOME": str(home), "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}"})
        patch.start()
        self.addCleanup(patch.stop)

        self.repository.mkdir()
        project.git(self.repository, "init", "-q", "-b", "main")
        project.git(self.repository, "config", "user.name", "Anna")
        project.git(self.repository, "config", "user.email", "anna@example.com")
        project.write(
            self.repository,
            {
                ".gitignore": "build/\n",
                ".claude-plugin/plugin.json": "{}\n",
                "skills/df-review/SKILL.md": "Review.\n",
                "skills/df-float/SKILL.md": "Float.\n",
            },
        )
        self.case_file("df-review", {"alpha": ("first",), "beta": ("second",)})
        self.case_file("df-float", {"gamma": ("third", "fourth")})
        project.commit(self.repository, "start")
        project.git(self.repository, "switch", "-q", "-c", "work")

    def orders(self, **orders) -> None:
        (self.bin / "orders.json").write_text(json.dumps(orders))

    def case_file(self, skill: str, cases: dict, wanted: str = "WANTED") -> None:
        text = CASE_FILE.replace("WANTED", wanted).replace("in NAMES", f"in {list(cases.items())!r}")
        project.write(self.repository, {f"evals/cases/{skill}.py": text})

    def change_skill(self) -> None:
        (self.repository / "skills" / "df-review" / "SKILL.md").write_text("Review it well.\n")

    def command(self, *argv: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = run.main(list(argv), repository=self.repository)
        return code, out.getvalue()

    def calls(self) -> list[dict]:
        path = self.bin / "calls.jsonl"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def messages_sent(self) -> list[str]:
        return sorted(call["args"][1] for call in self.calls())

    def saved(self) -> list[dict]:
        return [json.loads(p.read_text()) for p in self.repository.glob("build/eval/*/runs/*.json")]

    def test_the_changed_skills_choose_the_cases(self) -> None:
        code, out = self.command()
        self.assertEqual((code, self.calls()), (0, []), out)
        self.change_skill()
        code, out = self.command()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.messages_sent(), ["first", "second"])
        self.assertIn("df-review  alpha  1/1  incomplete", out)
        self.assertNotIn("gamma", out)

    def test_a_new_file_changes_a_skill(self) -> None:
        (self.repository / "skills" / "df-float" / "more.md").write_text("More.\n")
        code, out = self.command()
        self.assertEqual((code, self.messages_sent()), (0, ["fourth", "third"]), out)

    def test_the_same_text_starts_nothing_and_full_completes_the_round(self) -> None:
        self.change_skill()
        self.command()
        code, out = self.command()
        self.assertEqual((code, len(self.calls())), (0, 2), out)
        self.assertIn("No session starts", out)
        self.assertIn("alpha  1/1", out)
        code, out = self.command("--full")
        self.assertEqual((code, len(self.calls())), (0, 6), out)
        self.assertIn("df-review  alpha  3/3  pass", out)
        self.assertIn("skill df-review: pass", out)

    def test_a_limit_stops_and_the_next_command_runs_only_the_missing_runs(self) -> None:
        self.change_skill()
        self.command("--case", "alpha")
        self.orders(limit_on=["second"])
        code, out = self.command()
        self.assertNotEqual(code, 0, out)
        self.assertIn("invalid: build/eval/", out)
        self.assertIn("beta  0/0  incomplete", out)
        self.orders()
        code, out = self.command()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.messages_sent(), ["first", "second", "second"])
        self.assertIn("beta  1/1", out)
        self.assertEqual(sorted(r["error"] is None for r in self.saved()), [False, True, True])

    def test_a_limit_stops_later_messages_and_new_sessions(self) -> None:
        self.orders(limit_on=["third"])
        code, out = self.command("--case", "gamma")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(self.messages_sent(), ["third"])
        self.orders(limit_on=["first", "second"])
        code, out = self.command("--case", "alpha", "--case", "beta", "--full")
        self.assertNotEqual(code, 0, out)
        self.assertLess(len(self.calls()) - 1, 6)

    def test_the_cost_of_a_resumed_session_is_not_added_up(self) -> None:
        code, out = self.command("--case", "gamma")
        self.assertEqual(code, 0, out)
        self.assertIn("cost of this command $0.15, spent on this branch $0.15", out)
        first, second = self.calls()
        self.assertEqual(first["args"][first["args"].index("--session-id") + 1], second["args"][-1])
        self.assertEqual(second["args"][-2], "--resume")
        self.assertEqual(first["cwd"], second["cwd"])

    def test_how_a_session_starts(self) -> None:
        with mock.patch.dict(os.environ, {"CLAUDECODE": "1", "ANTHROPIC_MODEL": "x", "CLAUDE_CONFIG_DIR": "/c"}):
            self.command("--case", "alpha")
        call = self.calls()[0]
        args, env = call["args"], call["env"]
        self.assertEqual((args[args.index("--model") + 1], args[args.index("--effort") + 1]), ("sonnet", "medium"))
        plugin = Path(args[args.index("--plugin-dir") + 1])
        self.assertEqual(plugin.name, "duck-flamingo")
        self.assertNotIn(self.repository, plugin.parents)
        self.assertFalse(plugin.exists())
        self.assertEqual(Path(call["cwd"]).name, "todo")
        self.assertNotIn("CLAUDECODE", env)
        self.assertNotIn("ANTHROPIC_MODEL", env)
        self.assertEqual((env["CLAUDE_CONFIG_DIR"], env["GIT_CONFIG_GLOBAL"]), ("/c", os.devnull))
        self.assertEqual(self.saved()[0]["model_id"], "claude-sonnet-x")

    def test_over_the_budget_nothing_starts(self) -> None:
        code, out = self.command("--case", "alpha", "--budget", "0.01")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(self.calls(), [])

    def test_rescore_checks_the_saved_runs_again_without_sessions(self) -> None:
        self.command("--case", "alpha")
        name = next(self.repository.glob("build/eval/*")).name
        self.case_file("df-review", {"alpha": ("first",), "beta": ("second",)}, wanted="OTHER")
        code, out = self.command("--rescore", name)
        self.assertEqual((code, len(self.calls())), (0, 1), out)
        self.assertIn("alpha  0/1", out)
        self.assertIn("the reply does not say OTHER", out)
        self.case_file("df-review", {"alpha": ("changed",), "beta": ("second",)})
        code, out = self.command("--rescore", name)
        self.assertIn("skipped 1 runs whose case changed", out)

    def test_grok_build_runs_nothing(self) -> None:
        code, out = self.command("--harness", "grok-build", "--case", "alpha")
        self.assertNotEqual(code, 0)
        self.assertIn("grok-4.7", out)
        self.assertEqual(self.calls(), [])

    def test_a_change_in_the_home_directory_is_an_error(self) -> None:
        self.orders(touch_home=True)
        code, out = self.command("--case", "alpha")
        self.assertNotEqual(code, 0, out)
        self.assertIn("~/.duck-flamingo/ changed", out)


if __name__ == "__main__":
    unittest.main()
