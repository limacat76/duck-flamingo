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

ROOT = next(path for path in Path(__file__).resolve().parents if (path / "evals" / "config.py").is_file())
sys.path.insert(0, str(ROOT / "evals"))

import config
import run
from case import Run, Turn, capture, home_of, version_of
from harnesses import Limits, Model, Plugin

TELLTALE = re.compile(r"(?i)(?<![a-z])(evals?|tests?|cases?|scores?)(?![a-z])")
CASES = run.all_cases(ROOT)


@functools.cache
def starting_point(case):
    """The directory of the session in the starting project, and the state of the project."""
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp).resolve() / config.PROJECT_NAME
        cwd = case.prepare(root)
        return os.path.relpath(cwd, root), capture(root)


def telltale(texts, allowed=()):
    return [match[0] for text in texts for match in TELLTALE.finditer(text) if match[0].lower() not in allowed]


class CaseTests(unittest.TestCase):
    def test_each_skill_has_at_least_three_cases(self) -> None:
        skills = {(plugin.name, skill) for plugin in config.PLUGINS for skill in run.skills_of(ROOT, plugin)}
        counts = dict.fromkeys(skills, 0)
        for plugin, skill, _ in CASES:
            counts[plugin.name, skill] = counts.get((plugin.name, skill), 0) + 1
        self.assertEqual(set(counts), skills)
        self.assertEqual({skill: count for skill, count in counts.items() if count < 3}, {})
        names = [case.name for _, _, case in CASES]
        self.assertEqual(len(names), len(set(names)))

    def test_a_run_that_does_nothing_fails(self) -> None:
        for _, _, case in CASES:
            with self.subTest(case.name):
                before = starting_point(case)[1]
                turns = tuple(Turn(message, "", [], 0, before) for message in case.messages)
                self.assertTrue(case.check(Run(before, turns)))

    def test_sessions_see_no_telltale_words(self) -> None:
        names = [run.PLUGIN_PREFIX, run.PROJECT_PREFIX, config.PROJECT_NAME]
        self.assertEqual(telltale(names), [])
        for _, _, case in CASES:
            with self.subTest(case.name):
                state = starting_point(case)[1]
                seen = [*case.messages, *state.branches, *(commit.subject for commit in state.commits)]
                seen += [home_of(Path("/")).name, *state.home, *state.home.values()]
                for checkout in state.checkouts:
                    seen += [checkout.path, *checkout.files, *checkout.files.values()]
                self.assertEqual(telltale(seen, case.words), [])

    def test_a_version_is_the_same_for_two_preparations(self) -> None:
        for _, _, case in CASES:
            with self.subTest(case.name):
                self.assertEqual(case.version(), version_of(case.messages, *starting_point(case)))


CASE_FILE = """\
from case import Case, Failures, commit, git, home_of, write


def prepare(root):
    write(home_of(root), {"projects.md": f"{root}: notes"})
    root.mkdir(parents=True)
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Anna")
    git(root, "config", "user.email", "anna@example.com")
    write(root, {"list.txt": "milk", ".gitignore": "state.json"})
    commit(root, "start")
    return root


def check(run):
    bad = Failures()
    bad.expect("WANTED" in run.turns[-1].reply, "the reply does not say WANTED")
    bad.expect(run.before.home == {"projects.md": "<project>: notes"}, "the home is not the prepared one")
    return bad


CASES = [Case(name, prepare, messages, check) for name, messages in NAMES]
"""

STUB = """\
#!{python}
import json, os, sys
from pathlib import Path

here = Path(sys.argv[0]).parent
orders = json.loads((here / "orders.json").read_text())
name, args = Path(sys.argv[0]).name, sys.argv[1:]
message, resumed = args[1], "--resume" in args
env = dict(os.environ)


def files(top):
    return {{p.relative_to(top).as_posix(): p.read_text() for p in sorted(Path(top).rglob("*")) if p.is_file()}}


call = {{"harness": name, "args": args, "cwd": os.getcwd(), "env": env}}
if "--plugin-dir" in args:
    plugin = Path(args[args.index("--plugin-dir") + 1])
    call |= {{"plugin": str(plugin), "plugin_files": files(plugin)}}
if "WATCHED_HOME" in env:
    call["watched_home"] = files(env["WATCHED_HOME"])
if name == "grok":
    call["grok_home"] = files(env["GROK_HOME"])
with (here / "calls.jsonl").open("a") as calls:
    calls.write(json.dumps(call) + "\\n")
if orders.get("touch_home"):
    home = Path.home() / ".watched"
    home.mkdir(exist_ok=True)
    (home / "notes.md").write_text("changed")
limited = message in orders.get("limit_on", [])
full = message in orders.get("full_on", [])
reply = "You've hit your session limit" if limited else "WANTED"
cost = 0 if limited else orders.get("cost", 0.15 if resumed else 0.10)
if message in orders.get("no_cost_on", []):
    cost = None
if name == "claude":
    events = [
        {{"type": "system", "subtype": "init", "model": "claude-x"}},
        {{"type": "result", "result": reply, "is_error": False, "total_cost_usd": cost}},
    ]
    if full:
        events[-1]["subtype"] = "error_max_budget_usd"
else:
    end = {{"type": "end", "stopReason": "max_turns" if full else "end_turn", "modelUsage": {{"grok-x": {{}}}}}}
    if cost is not None:
        end["total_cost_usd"] = orders.get("cost", 0.05)
    events = [
        {{"type": "text", "data": "Reading."}},
        {{"type": "tool_call", "toolName": "read_file", "rawInput": {{"path": "list.txt"}}}},
        {{"type": "text", "data": reply}},
        end,
    ]
for event in events:
    print(json.dumps(event))
"""

PLUGINS = (
    Plugin("one", root="plugins/one", files=(".claude-plugin", "skills"), cases="evals/one"),
    Plugin("two", root="plugins/two", files=(".claude-plugin", "skills"), cases="evals/two"),
)
CONSTANTS = {
    "MAIN_BRANCH": "main",
    "PLUGINS": PLUGINS,
    "MODELS": {"claude-code": Model("sonnet", "medium"), "grok-build": Model("grok-x", "low")},
    "LIMITS": Limits(usd=1.0, turns=60),
    "BUDGET": 5.0,
    "RUN_COST": 0.15,
    "HOME_DIRECTORIES": (".watched",),
    "HOME_VARIABLE": "WATCHED_HOME",
    "PROJECT_NAME": "shop",
    "UNWATCHED_FILES": ("state.json",),
}


class RunnerTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        top = Path(temp.name).resolve()
        self.repository, self.bin, self.home = top / "repository", top / "bin", top / "home"
        self.home.mkdir()
        self.bin.mkdir()
        for name in ("claude", "grok"):
            (self.bin / name).write_text(STUB.format(python=sys.executable))
            (self.bin / name).chmod(0o755)
        self.orders()
        environment = {"HOME": str(self.home), "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}"}
        for patch in (mock.patch.dict(os.environ, environment), mock.patch.multiple(config, **CONSTANTS)):
            patch.start()
            self.addCleanup(patch.stop)
        for name in ("GROK_HOME", "GROK_AUTH_PATH"):
            os.environ.pop(name, None)

        self.repository.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Anna")
        self.git("config", "user.email", "anna@example.com")
        self.write(
            {
                ".gitignore": "__pycache__/\n",
                "plugins/one/.claude-plugin/plugin.json": '{"name": "one"}\n',
                "plugins/one/skills/review/SKILL.md": "Review.\n",
                "plugins/one/skills/float/SKILL.md": "Float.\n",
                "plugins/two/.claude-plugin/plugin.json": '{"name": "two"}\n',
                "plugins/two/skills/sort/SKILL.md": "Sort.\n",
            }
        )
        self.case_file("evals/one/review.py", {"alpha": ("first",), "beta": ("second",)})
        self.case_file("evals/one/float.py", {"gamma": ("third", "fourth")})
        self.case_file("evals/two/sort.py", {"delta": ("fifth",)})
        self.commit()
        self.git("switch", "-q", "-c", "work")

    def git(self, *args: str) -> str:
        return run.git(self.repository, *args).stdout

    def commit(self) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "start")

    def write(self, files: dict) -> None:
        for name, text in files.items():
            path = self.repository / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)

    def orders(self, **orders) -> None:
        (self.bin / "orders.json").write_text(json.dumps(orders))

    def case_file(self, path: str, cases: dict, wanted: str = "WANTED") -> None:
        self.write({path: CASE_FILE.replace("WANTED", wanted).replace("in NAMES", f"in {list(cases.items())!r}")})

    def change_skill(self) -> None:
        self.write({"plugins/one/skills/review/SKILL.md": "Review it well.\n"})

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
        return [json.loads(p.read_text()) for p in sorted(self.repository.glob("ddt-evals/*/runs/*.json"))]

    def rounds(self) -> list[str]:
        return sorted(path.name for path in (self.repository / "ddt-evals").iterdir() if path.is_dir())

    def test_the_changed_skills_choose_the_cases(self) -> None:
        code, out = self.command()
        self.assertEqual((code, self.calls()), (0, []), out)
        self.write({"plugins/one/README.md": "Read.\n", "plugins/one/skills/notes.md": "Notes.\n"})
        self.write({"plugins/one/skills/draft/notes.md": "No SKILL.md here.\n"})
        code, out = self.command()
        self.assertEqual((code, self.calls()), (0, []), out)
        self.change_skill()
        self.commit()
        code, out = self.command()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.messages_sent(), ["first", "second"])
        self.assertIn("review  alpha  1/1  incomplete", out)
        self.assertNotIn("gamma", out)
        self.assertNotIn("delta", out)

    def test_a_new_file_changes_a_skill(self) -> None:
        self.write({"plugins/two/skills/sort/more.md": "More.\n"})
        code, out = self.command()
        self.assertEqual((code, self.messages_sent()), (0, ["fifth"]), out)

    def test_each_plugin_has_its_own_round_and_git_ignores_them(self) -> None:
        code, out = self.command("--case", "alpha", "--case", "delta")
        self.assertEqual(code, 0, out)
        first = self.rounds()
        self.assertEqual([name.rsplit("-", 1)[0] for name in first], ["one", "two"])
        self.assertEqual((self.repository / "ddt-evals" / ".gitignore").read_text(), "*\n")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.write({"plugins/two/skills/sort/SKILL.md": "Sort well.\n"})
        self.write({"plugins/one/.claude-plugin/plugin.json": '{"name": "one", "version": "2"}\n'})
        code, out = self.command("--case", "alpha", "--case", "delta")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.messages_sent(), ["fifth", "fifth", "first"], out)
        self.assertEqual(len(self.rounds()), 3)
        self.assertIn(first[0], self.rounds())

    def test_one_budget_covers_both_plugins(self) -> None:
        code, out = self.command("--case", "alpha", "--case", "delta", "--budget", "0.2")
        self.assertNotEqual(code, 0, out)
        self.assertIn("estimated cost $0.30", out)
        self.assertEqual(self.calls(), [])
        self.command("--case", "alpha", "--budget", "0.15")
        code, out = self.command("--case", "delta", "--budget", "0.15")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(self.messages_sent(), ["first"])

    def test_no_session_starts_after_the_cost_reaches_the_budget(self) -> None:
        self.orders(cost=0.5)
        with mock.patch.object(run, "PARALLEL", 1):
            code, out = self.command(
                "--harness", "grok-build", "--case", "alpha", "--case", "beta", "--case", "delta", "--budget", "0.6"
            )
        self.assertNotEqual(code, 0, out)
        self.assertEqual(self.messages_sent(), ["first", "second"])
        self.assertIn("1 sessions did not start", out)

    def test_the_same_text_starts_nothing_and_full_completes_the_round(self) -> None:
        self.change_skill()
        self.command()
        code, out = self.command()
        self.assertEqual((code, len(self.calls())), (0, 2), out)
        self.assertIn("No session starts", out)
        self.assertIn("alpha  1/1", out)
        code, out = self.command("--full")
        self.assertEqual((code, len(self.calls())), (0, 6), out)
        self.assertIn("review  alpha  3/3  pass", out)
        self.assertIn("skill review: pass", out)

    def test_a_copy_without_a_manifest_gets_a_minimal_one(self) -> None:
        layouts = {
            "bare": Plugin("bare", root="plugins/bare", files=(".claude-plugin", "skills"), cases="evals/bare"),
            "local": Plugin("local", root=".claude", files=("skills",), cases="evals/local"),
            "solo": Plugin("solo", root=".", files=("SKILL.md", "extra.md", "absent.md"), cases="evals/solo"),
        }
        self.write({"plugins/bare/skills/bare/SKILL.md": "Bare.\n", ".claude/skills/local/SKILL.md": "Local.\n"})
        self.write({"SKILL.md": "Solo.\n", "extra.md": "Extra.\n"})
        for name in layouts:
            self.case_file(f"evals/{name}/{name}.py", {f"{name}-case": (name,)})
        with mock.patch.object(config, "PLUGINS", tuple(layouts.values())):
            code, out = self.command()
        self.assertEqual((code, self.messages_sent()), (0, ["bare", "local", "solo"]), out)
        for call in self.calls():
            name = call["args"][1]
            with self.subTest(name):
                self.assertEqual(Path(call["plugin"]).name, name)
                copy = call["plugin_files"]
                self.assertEqual(json.loads(copy.pop(".claude-plugin/plugin.json")), {"name": name})
                extra = {"skills/solo/extra.md"} if name == "solo" else set()
                self.assertEqual(set(copy), {f"skills/{name}/SKILL.md"} | extra)

    def test_a_limit_stops_and_the_next_command_runs_only_the_missing_runs(self) -> None:
        self.change_skill()
        self.command("--case", "alpha")
        self.orders(limit_on=["second"])
        code, out = self.command()
        self.assertNotEqual(code, 0, out)
        self.assertIn("invalid: ddt-evals/", out)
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

    def test_a_session_that_reaches_its_own_limit_does_not_stop_the_others(self) -> None:
        for harness in ("claude-code", "grok-build"):
            with self.subTest(harness), mock.patch.object(run, "PARALLEL", 1):
                self.orders(full_on=["first"])
                code, out = self.command("--harness", harness, "--case", "alpha", "--case", "beta")
                self.assertNotEqual(code, 0, out)
                self.assertIn("beta  1/1", out)
                self.assertNotIn("did not start", out)

    def test_the_cost_of_a_resumed_claude_session_is_not_added_up(self) -> None:
        code, out = self.command("--case", "gamma")
        self.assertEqual(code, 0, out)
        self.assertIn("cost of this command $0.15, spent on this branch $0.15", out)
        first, second = self.calls()
        self.assertEqual(first["args"][first["args"].index("--session-id") + 1], second["args"][-1])
        self.assertEqual(second["args"][-2], "--resume")
        self.assertEqual(first["cwd"], second["cwd"])

    def test_the_cost_of_a_resumed_grok_session_is_added_up(self) -> None:
        code, out = self.command("--harness", "grok-build", "--case", "gamma")
        self.assertEqual(code, 0, out)
        self.assertIn("cost of this command $0.10", out)
        record = self.saved()[0]
        self.assertEqual(record["session_id"], self.calls()[1]["args"][-1])
        self.assertEqual((record["model_id"], record["turns"][-1]["reply"]), ("grok-x", "WANTED"))
        self.assertEqual(record["turns"][0]["tools"], [["read_file", '{"path": "list.txt"}']])

    def test_a_session_without_a_cost_counts_the_estimate_and_stays_out_of_the_average(self) -> None:
        self.orders(no_cost_on=["first"])
        code, out = self.command("--case", "alpha")
        self.assertEqual(code, 0, out)
        self.assertIn("spent on this branch $0.15", out)
        self.assertEqual((self.saved()[0]["cost"], self.saved()[0]["cost_estimated"]), (0.15, True))
        self.orders(cost=0.4)
        self.command("--case", "beta")
        self.assertNotIn("cost_estimated", self.saved()[1])
        self.assertEqual(run.run_cost(self.repository, "claude-code"), 0.4)

    def test_how_a_claude_session_starts(self) -> None:
        with mock.patch.dict(os.environ, {"CLAUDECODE": "1", "ANTHROPIC_MODEL": "x", "CLAUDE_CONFIG_DIR": "/c"}):
            self.command("--case", "alpha")
        call = self.calls()[0]
        args, env = call["args"], call["env"]
        self.assertEqual(call["harness"], "claude")
        self.assertEqual((args[args.index("--model") + 1], args[args.index("--effort") + 1]), ("sonnet", "medium"))
        self.assertEqual(args[args.index("--setting-sources") + 1], "project")
        self.assertIn("--strict-mcp-config", args)
        self.assertEqual(args[args.index("--max-budget-usd") + 1], "1.0")
        plugin = Path(call["plugin"])
        self.assertEqual(plugin.name, "one")
        self.assertIn("skills/review/SKILL.md", call["plugin_files"])
        self.assertNotIn(self.repository, plugin.parents)
        self.assertFalse(plugin.exists())
        self.assertEqual(Path(call["cwd"]).name, "shop")
        self.assertNotIn("CLAUDECODE", env)
        self.assertNotIn("ANTHROPIC_MODEL", env)
        self.assertEqual((env["CLAUDE_CONFIG_DIR"], env["GIT_CONFIG_GLOBAL"]), ("/c", os.devnull))
        self.assertEqual(self.saved()[0]["model_id"], "claude-x")

    def test_how_a_grok_session_starts(self) -> None:
        with mock.patch.dict(os.environ, {"GROK_SANDBOX": "x", "XDG_CONFIG_HOME": "/x", "CLAUDECODE": "1"}):
            self.command("--harness", "grok-build", "--case", "alpha")
        call = self.calls()[0]
        args, env, grok_home = call["args"], call["env"], call["grok_home"]
        self.assertEqual(call["harness"], "grok")
        self.assertEqual((args[args.index("--model") + 1], args[args.index("--effort") + 1]), ("grok-x", "low"))
        self.assertEqual(args[args.index("--max-turns") + 1], "60")
        self.assertNotEqual(env["HOME"], str(self.home))
        self.assertFalse(Path(env["HOME"]).exists())
        self.assertEqual(env["GROK_AUTH_PATH"], str(self.home / ".grok" / "auth.json"))
        self.assertEqual([name for name in ("GROK_SANDBOX", "XDG_CONFIG_HOME", "CLAUDECODE") if name in env], [])
        self.assertIn('enabled = ["one"]', grok_home["config.toml"])
        self.assertIn("plugins/one/skills/review/SKILL.md", grok_home)
        self.assertIn(json.dumps(call["cwd"]), grok_home["trusted_folders.toml"])

    def test_a_session_uses_the_home_that_the_case_prepared(self) -> None:
        for harness in ("claude-code", "grok-build"):
            with self.subTest(harness):
                code, out = self.command("--harness", harness, "--case", "alpha")
                self.assertEqual(code, 0, out)
                self.assertIn("alpha  1/1", out)
                call = self.calls()[-1]
                self.assertEqual(call["watched_home"], {"projects.md": f"{call['cwd']}: notes"})
                self.assertNotIn(str(self.home), call["env"]["WATCHED_HOME"])
        with mock.patch.object(config, "HOME_VARIABLE", None):
            self.command("--case", "beta")
        self.assertNotIn("WATCHED_HOME", self.calls()[-1]["env"])

    def test_over_the_budget_nothing_starts(self) -> None:
        code, out = self.command("--case", "alpha", "--budget", "0.01")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(self.calls(), [])

    def test_rescore_checks_the_saved_runs_again_without_sessions(self) -> None:
        self.command("--case", "alpha")
        name = self.rounds()[0]
        self.case_file("evals/one/review.py", {"alpha": ("first",), "beta": ("second",)}, wanted="OTHER")
        code, out = self.command("--rescore", name)
        self.assertEqual((code, len(self.calls())), (0, 1), out)
        self.assertIn("alpha  0/1", out)
        self.assertIn("the reply does not say OTHER", out)
        self.case_file("evals/one/review.py", {"alpha": ("changed",), "beta": ("second",)})
        code, out = self.command("--rescore", name)
        self.assertIn("skipped 1 runs whose case changed", out)

    def test_a_change_in_the_home_directory_is_an_error(self) -> None:
        self.orders(touch_home=True)
        code, out = self.command("--case", "alpha")
        self.assertNotEqual(code, 0, out)
        self.assertIn("~/.watched/ changed", out)


if __name__ == "__main__":
    unittest.main()
