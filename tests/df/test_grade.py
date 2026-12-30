from __future__ import annotations

import json
import unittest
from pathlib import Path

from tests.df.scripts import ScriptTestCase

CSV, CACHE, COLORS = "SHOP-1-csv-columns.md", "SHOP-2-cache-two-terminals.md", "SHOP-3-colors.md"
RULES = ".duck-flamingo/rules"


def judgment(rule: str, verdict: str = "pass", evidence: str = "todo.py:1", **more: str) -> dict:
    return {"rule": rule, "verdict": verdict, "evidence": evidence, **more}


class GradeTests(ScriptTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.write(
            {
                ".duck-flamingo/review.md": "Review: on\nPrefix: SHOP\n",
                f"{RULES}/{CSV}": "Rule: the CSV has two columns.\n",
                f"{RULES}/{CACHE}": "Rule: no stale list.\n",
            }
        )
        self.commit("rules: add SHOP-1 and SHOP-2")
        self.git("switch", "-q", "-c", "feat/csv")

    def design(self, directory: str = "df-docs") -> None:
        self.write(
            {
                f"{directory}/README.md": "# Design\n",
                f"{directory}/csv.md": "**Requirement.** `export` prints the CSV.\n",
                f"{directory}/rules/{COLORS}": "Rule: colors have a second sign.\n",
            }
        )

    def code(self, text: str = "print('csv')\n") -> str:
        self.write({"todo.py": text})
        return self.commit("feat: export")

    def prepare(self, *args: str) -> str:
        return self.ok("grade.py", "prepare", *args)

    def report(self, **judgments: list) -> str:
        return self.ok("grade.py", "report", text=json.dumps(judgments))

    def review(self, name: str = "feat-csv") -> Path:
        return self.root / ".duck-flamingo/df-grade" / name

    def briefs(self, name: str = "feat-csv") -> list[str]:
        return [path.read_text() for path in sorted((self.review(name) / "materials").glob("reviewer-*.md"))]

    def test_the_materials_of_the_own_branch(self) -> None:
        self.design()
        self.commit("design: csv")
        self.code()
        out = self.prepare("--active", "SHOP-1", CACHE, "SHOP-3")
        self.assertIn("target branch: main\n", out)
        self.assertIn("rules to judge: 3, reviewers: 1\n", out)
        materials = self.review() / "materials"
        diff = (materials / "changes.diff").read_text()
        self.assertIn("+print('csv')", diff)
        self.assertNotIn("df-docs", diff)
        self.assertTrue((materials / "design/csv.md").exists())
        self.assertFalse((materials / "design/rules").exists())
        (brief,) = self.briefs()
        for text in ("two columns", "no stale list", "a second sign", str(self.root)):
            self.assertIn(text, brief)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_the_design_comes_from_the_last_commit_that_has_it(self) -> None:
        self.design()
        self.commit("design: csv")
        self.write({"df-docs/csv.md": "The last text.\n"})
        self.code()
        self.git("rm", "-rq", "df-docs")
        self.commit("chore: remove the design")
        self.code("print('later')\n")
        out = self.prepare("--active", "SHOP-1")
        self.assertRegex(out, r"design: df-docs/ in [0-9a-f]{10}\n")
        self.assertEqual((self.review() / "materials/design/csv.md").read_text(), "The last text.\n")
        self.assertNotIn(COLORS, out)

    def test_an_older_design_of_the_project_does_not_count(self) -> None:
        self.git("switch", "-q", "main")
        self.design()
        self.commit("design: older")
        self.git("rm", "-rq", "df-docs")
        self.commit("chore: remove the design")
        self.git("switch", "-q", "-c", "feat/other")
        self.code()
        self.assertIn("design: none\n", self.prepare("--active", "SHOP-1"))
        self.assertIn("The design: none", self.briefs("feat-other")[0])

    def test_a_design_outside_the_repository(self) -> None:
        outside = self.top / "designs"
        self.write({"README.md": "# Design\n", "csv.md": "CSV.\n", f"rules/{COLORS}": "x\n"}, outside)
        self.code()
        self.prepare("--active", "SHOP-1", "SHOP-3", "--design", str(outside))
        design = self.review() / "materials/design"
        self.assertEqual(sorted(path.name for path in design.iterdir()), ["README.md", "csv.md"])

    def test_changed_and_deleted_rules_keep_the_text_of_the_target(self) -> None:
        self.write({f"{RULES}/{CSV}": "Rule: the CSV has three columns.\n", f"{RULES}/{COLORS}": "Rule: new.\n"})
        self.git("rm", "-q", f"{RULES}/{CACHE}")
        self.code()
        out = self.prepare("--active", "SHOP-1", "SHOP-3")
        for change, file in (("added", COLORS), ("changed", CSV), ("deleted", CACHE)):
            self.assertIn(f"shared rules {change}: {file}\n", out)
        self.assertIn("rules to judge: 4, reviewers: 1\n", out)
        active, before = self.briefs()[0].split(f"## {CSV} (before)")
        self.assertIn("three columns", active)
        self.assertIn("two columns", before)
        self.assertIn("no stale list", before)

    def test_a_rule_that_arrived_in_the_target_is_not_a_deletion(self) -> None:
        self.code()
        self.write({f"{RULES}/{COLORS}": "Rule: mine.\n"})
        self.commit("rules: add SHOP-3")
        self.git("switch", "-q", "main")
        self.write({f"{RULES}/SHOP-3-dates.md": "Rule: theirs.\n"})
        self.commit("rules: add SHOP-3")
        self.git("switch", "-q", "feat/csv")
        out = self.prepare("--active", "SHOP-1")
        self.assertIn("shared rules deleted: none\n", out)
        self.assertRegex(out, r"only in main, .*: SHOP-3-dates\.md\n")
        self.assertIn(f"double number SHOP-3: {COLORS}, SHOP-3-dates.md\n", out)

    def test_the_pull_request_of_another_leaves_the_checkout_alone(self) -> None:
        self.git("rm", "-q", f"{RULES}/{CACHE}")
        self.write({f"{RULES}/{COLORS}": "Rule: from the pull request.\n"})
        head = self.code("print('theirs')\n")
        self.git("switch", "-q", "main")
        out = self.prepare("--head", head, "--name", "pr-42", "--active", "SHOP-1", "SHOP-3")
        self.assertIn(f"shared rules deleted: {CACHE}\n", out)
        (brief,) = self.briefs("pr-42")
        self.assertIn("from the pull request", brief)
        self.assertIn(f"the commit {head}", brief)
        self.assertEqual((self.git("branch", "--show-current"), self.git("status", "--porcelain")), ("main", ""))

    def test_the_personal_text_follows_the_shared_one(self) -> None:
        self.ok("rules.py", "setup", "--personal", "Rules-per-reviewer: 1")
        self.write({f"rules/shop/{CSV}": "Rule: mine has one column.\n"}, self.home)
        self.code()
        self.assertIn("reviewers: 2\n", self.prepare("--active", "SHOP-1", "SHOP-2"))
        first, second = self.briefs()
        self.assertLess(first.index("two columns"), first.index("one column"))
        self.assertIn("no stale list", second)
        self.report(rules=[judgment("SHOP-1", "fail", "SECRET-PROOF"), judgment("SHOP-2", "fail", "todo.py:7")])
        shown = (self.review() / "pull-request.md").read_text()
        self.assertIn("SHOP-1, violated\n", shown)
        self.assertIn("SHOP-2, violated: todo.py:7\n", shown)
        self.assertRegex(shown, r"personal level changes .*: SHOP-1\n")

    def test_a_personal_design_is_not_for_the_pull_request_of_another(self) -> None:
        outside = self.top / "designs"
        self.write({"README.md": "# Mine\n", f"rules/{COLORS}": "x\n"}, outside)
        head = self.code()
        args = ("--head", head, "--name", "pr-42", "--design", str(outside))
        self.assertIn("design: none\n", self.prepare("--active", "SHOP-1", *args))
        self.refused("grade.py", "prepare", "--active", "SHOP-3", *args)

    def test_a_rule_that_changed_after_the_review_can_be_reviewed_again(self) -> None:
        self.code()
        self.prepare("--active", "SHOP-1", "SHOP-2")
        self.write({f"{RULES}/{CSV}": "Rule: the CSV has three columns.\n"})
        self.commit("rules: change SHOP-1")
        self.assertIn("rules to judge: 2, ", self.prepare("--active", "SHOP-1", "SHOP-2", "--only", "SHOP-1"))
        before = judgment(CSV, "fail", reason="pass", reason_evidence="README.md:9")
        self.report(rules=[judgment("SHOP-1"), judgment("SHOP-2")], before=[before])
        self.refused("grade.py", "prepare", "--active", "SHOP-1", "--only", "SHOP-9")

    def test_a_suspension_for_everyone_counts_as_a_deletion(self) -> None:
        self.write({f"{RULES}/{CACHE}": "Rule: no stale list.\nActive: no\n"})
        self.code()
        out = self.prepare("--active", "SHOP-1", "--suspended-for-everyone", "SHOP-2")
        self.assertIn(f"shared rules suspended for everyone: {CACHE}\n", out)
        self.assertIn("rules to judge: 2, ", out)
        out = self.prepare("--active", "SHOP-1", "--suspended-before", "SHOP-2")
        self.assertIn("rules to judge: 1, ", out)

    def test_what_the_pull_request_shows_about_the_rules(self) -> None:
        self.write({f"{RULES}/{COLORS}": "Rule: x\n", f"{RULES}/SHOP-3-dates.md": "Rule: y\n"})
        self.code()
        self.prepare("--active", "SHOP-1")
        self.refused("grade.py", "report", text=json.dumps({"rules": [judgment("SHOP-1")], "contradictions": [{}]}))
        contrast = {"rules": ["SHOP-1", "MINE-1"], "about": "PERSONAL-TEXT"}
        self.assertIn("PERSONAL-TEXT", self.report(rules=[judgment("SHOP-1")], contradictions=[contrast]))
        shown = (self.review() / "pull-request.md").read_text()
        self.assertNotIn("PERSONAL-TEXT", shown)
        for text in ("SHOP-1 and MINE-1 contradict each other", f"adds: {COLORS}, SHOP-3-dates.md", "share: SHOP-3"):
            self.assertIn(text, shown)

    def test_the_target_branch(self) -> None:
        self.code()
        self.assertIn("target branch: main\n", self.prepare("--active", "SHOP-1", "--target", "main"))
        self.git("update-ref", "refs/remotes/origin/main", "main")
        self.assertIn("target branch: origin/main\n", self.prepare("--active", "SHOP-1"))
        self.git("update-ref", "refs/remotes/origin/develop", "main")
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/develop")
        self.assertIn("target branch: origin/develop\n", self.prepare("--active", "SHOP-1"))
        self.refused("grade.py", "prepare", "--active", "SHOP-1", "--target", "missing")

    def test_nothing_to_review(self) -> None:
        self.refused("grade.py", "prepare", "--active", "SHOP-1")
        self.code()
        self.refused("grade.py", "prepare")
        self.refused("grade.py", "prepare", "--active", "SHOP-9")
        self.prepare("--active", "SHOP-1")
        self.refused("grade.py", "prepare", "--active", "SHOP-1", "--suspended", "SHOP-9")
        self.refused("grade.py", "report", "--name", "missing", text="{}")

    def test_an_error_keeps_the_materials_of_the_last_review(self) -> None:
        self.code()
        self.prepare("--active", "SHOP-1")
        self.code("print('later')\n")
        (self.root / RULES / CACHE).write_bytes(b"Rule: caf\xe9.\n")
        self.assertIn("not in UTF-8", self.refused("grade.py", "prepare", "--active", "SHOP-1", "SHOP-2"))
        self.write({"rules/shop/review.md": f"Project: {self.root}\nRules-per-reviewer: many\n"}, self.home)
        self.assertIn("Rules-per-reviewer", self.refused("grade.py", "prepare", "--active", "SHOP-1"))

    def test_uncommitted_changes_are_named(self) -> None:
        self.code()
        self.assertNotIn("uncommitted", self.prepare("--active", "SHOP-1"))
        self.write({"todo.py": "print('not saved')\n"})
        self.assertIn("uncommitted changes: yes", self.prepare("--active", "SHOP-1"))

    def test_the_vote_and_the_saved_result(self) -> None:
        self.git("rm", "-q", f"{RULES}/{CACHE}")
        self.design()
        self.code()
        self.prepare("--active", "SHOP-1", "SHOP-3")
        before = judgment(CACHE, "fail", "todo.py:9", reason="pass", reason_evidence="todo.py:3")
        rules = [judgment("SHOP-1", evidence="todo.py:31"), judgment("SHOP-3", "fail", "todo.py:12")]
        out = self.report(rules=rules, before=[before], design=["`export` prints nothing, todo.py:1"])
        self.assertIn("**1 of 2 rules respected, 1 violated, 0 not verifiable**", out)
        self.assertIn(f"{CSV}, respected: todo.py:31", out)
        self.assertRegex(out, rf"{CACHE}, deleted\n.*violated: todo.py:9\n.*still holds: todo.py:3")
        self.assertIn("`export` prints nothing", out)
        saved = json.loads((self.review() / "result.json").read_text())
        self.assertEqual([item["verdict"] for item in saved["rules"]], ["pass", "fail"])
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_every_rule_needs_one_judgment_with_a_proof(self) -> None:
        self.git("rm", "-q", f"{RULES}/{CACHE}")
        self.code()
        self.prepare("--active", "SHOP-1")
        good = judgment("SHOP-1")
        before = judgment(CACHE, reason="fail", reason_evidence="todo.py:3")
        for name, rules, earlier in (
            ("no judgment", [], [before]),
            ("no earlier judgment", [good], []),
            ("two judgments", [good, good], [before]),
            ("another rule", [good, judgment("SHOP-9")], [before]),
            ("no proof", [judgment("SHOP-1", evidence=" ")], [before]),
            ("another word", [judgment("SHOP-1", "ok")], [before]),
            ("no reason", [good], [judgment(CACHE)]),
        ):
            with self.subTest(name):
                self.refused("grade.py", "report", text=json.dumps({"rules": rules, "before": earlier}))
        self.refused("grade.py", "report", text="not json")
        self.report(rules=[good], before=[before])

    def test_after_a_correction_only_the_violated_rules_go_to_a_reviewer(self) -> None:
        self.code()
        self.prepare("--active", "SHOP-1", "SHOP-2")
        self.report(rules=[judgment("SHOP-1"), judgment("SHOP-2", "fail")])
        self.code("print('fixed')\n")
        self.assertIn("rules to judge: 1, ", self.prepare("--active", "SHOP-1", "SHOP-2", "--only", "SHOP-2"))
        (brief,) = self.briefs()
        self.assertIn("no stale list", brief)
        self.assertNotIn("two columns", brief)
        saved = json.loads((self.review() / "result.json").read_text())
        rules = [saved["rules"][0], judgment("SHOP-2")]
        self.assertIn("**2 of 2 rules respected", self.report(rules=rules))

    def test_the_last_step_and_the_suspended_rules_stay_outside_the_vote(self) -> None:
        self.code()
        out = self.prepare("--active", "SHOP-1", "--last-step", "SHOP-1", "--suspended", "SHOP-2")
        self.assertIn("rules to judge: 0, reviewers: 0\n", out)
        out = self.report(rules=[])
        self.assertIn("0 of 0 rules", out)
        self.assertIn(f"Last step, outside the vote: {CSV}", out)
        self.assertRegex((self.review() / "pull-request.md").read_text(), r"personal level suspends .*: SHOP-2\n")

    def test_any_language(self) -> None:
        name = "दुकान-1-रंग-सूची.md"
        self.write({f"{RULES}/{name}": "नियम: हर रंग\n"})
        self.code()
        self.env["PYTHONIOENCODING"] = "cp1252"
        self.prepare("--active", name)
        self.assertIn("नियम: हर रंग", self.briefs()[0])
        self.assertIn(f"{name}, respected: सूची", self.report(rules=[judgment(name, evidence="सूची")]))


if __name__ == "__main__":
    unittest.main()
