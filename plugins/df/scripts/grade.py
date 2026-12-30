"""Prepares the materials of a review for the reviewers, and turns their judgments into the result.

A rule and a proof are free text for this file. It reads only the names of the rules, the settings, and three words.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

from rules import (
    HIDDEN,
    PERSONAL,
    SHARED,
    Found,
    Parser,
    Problem,
    Project,
    RuleName,
    double_numbers,
    git,
    git_line,
    git_names,
    run_command,
    same,
    write,
)

SHARED_RULES = f"{HIDDEN}/rules"
MARKER = "<!-- duck-flamingo: df-grade -->"
WORDS = {"pass": "respected", "fail": "violated", "unverifiable": "not verifiable"}
REASONS = {"pass": "still holds", "fail": "no longer holds", "unverifiable": "not verifiable"}
CHANGES = {"A": "added", "D": "deleted"}


@dataclass(frozen=True)
class Task:
    """A rule to judge. `text` is None for an active rule, and the earlier text for a changed or deleted one."""

    rule: str
    levels: tuple[str, ...]
    change: str | None = None
    text: str | None = None

    @property
    def code(self) -> str:
        return RuleName.parse(self.rule).code

    @property
    def public(self) -> bool:
        """Only a rule that the repository holds, without a personal change, can show its text to other people."""
        return self.levels == (SHARED,)


def names_in(tasks: list[Task], wanted: str) -> list[Task]:
    """The tasks of a rule, from its file name or its code. A rule that the branch changed has two."""
    return [task for task in tasks if same(wanted) in (task.rule, task.code)]


def commit_of(root: Path, name: str) -> str | None:
    return git_line(root, "rev-parse", "-q", "--verify", f"{name}^{{commit}}")


def target_branch(root: Path, wanted: str | None) -> tuple[str, str]:
    """The name and the commit of the branch that receives the pull request. The remote one is the most recent."""
    main = git_line(root, "symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD")
    names = [f"origin/{wanted}", wanted] if wanted else [main, "origin/main", "origin/master", "main", "master"]
    for name in names:
        commit = commit_of(root, name) if name else None
        if commit:
            return name, commit
    raise Problem(f"There is no branch {wanted}" if wanted else "The main branch is unknown. Name it with --target")


def design_commit(root: Path, design: str, base: str, head: str) -> str | None:
    """The last commit of the branch that has the README.md of the design. Older designs of the project do not count."""
    commits = [*(git_line(root, "rev-list", "--topo-order", f"{base}..{head}") or "").split(), base]
    asked = "".join(f"{commit}:{design}/README.md\n" for commit in commits).encode()
    done = subprocess.run(["git", "cat-file", "--batch-check"], cwd=root, input=asked, check=True, capture_output=True)
    answers = done.stdout.splitlines()
    return next((commit for commit, answer in zip(commits, answers) if not answer.endswith(b" missing")), None)


def copy_design(project: Project, base: str, head: str, target: Path, *, own: bool) -> str | None:
    """Copy the documents without `rules/`, because each reviewer gets its own rules. Returns where they come from."""
    inside = project.in_repository(project.design)
    if inside is None:
        if not own or not (project.design / "README.md").is_file():
            return None
        rules = project.design / "rules"
        shutil.copytree(
            project.design,
            target,
            ignore=lambda folder, names: [n for n in names if n == ".git" or Path(folder, n) == rules],
        )
        return str(project.design)
    commit = design_commit(project.root, inside, base, head)
    if commit is None:
        return None
    for name in git_names(project.root, "ls-tree", "-r", "-z", "--name-only", commit, f"{inside}/"):
        document = Path(name).relative_to(inside)
        if document.parts[0] != "rules":
            write(target / document, git(project.root, "show", f"{commit}:{name}") or b"")
    return f"{inside}/ in {commit[:10]}"


def shared_changes(root: Path, base: str, head: str) -> dict[str, str]:
    """What the branch did to each shared rule."""
    fields = git_names(root, "diff", "--name-status", "--no-renames", "-z", base, head, "--", SHARED_RULES)
    changes = zip(fields[1::2], fields[::2])
    return {Path(name).name: CHANGES.get(status, "changed") for name, status in changes if RuleName.parse(name)}


def shared_names(root: Path, commit: str) -> set[str]:
    names = git_names(root, "ls-tree", "-z", "--name-only", commit, f"{SHARED_RULES}/")
    return {Path(name).name for name in names if RuleName.parse(Path(name).name)}


def earlier_text(root: Path, target: str, base: str, file: str) -> str:
    for commit in (target, base):
        data = git(root, "show", f"{commit}:{SHARED_RULES}/{file}")
        if data is not None:
            return data.decode("utf-8", errors="replace")
    raise Problem(f"The earlier text of {file} is missing")


def review_name(project: Project, options: argparse.Namespace) -> str:
    branch = git_line(project.root, "symbolic-ref", "--short", "-q", "HEAD") or "detached"
    return re.sub(r"[^\w.-]+", "-", options.name or branch).strip(".-") or "review"


def review_directory(project: Project, name: str) -> Path:
    return project.root / HIDDEN / "df-grade" / name


def task_text(task: Task, rules: Found) -> str:
    if task.text is not None:
        return f"## {task.rule} (before)\n\nThe branch has {task.change} this rule. Earlier text:\n\n{task.text.rstrip()}\n"
    parts = [f"## {task.rule}\n"]
    texts = rules.by_file()[task.rule]
    for rule in texts:
        if rule.level == PERSONAL and len(texts) > 1:
            parts.append("The user changes these fields of the rule above, and the other fields stay the same:\n")
        parts.append(f"{rule.text.rstrip()}\n")
    return "\n".join(parts)


def command_prepare(project: Project, options: argparse.Namespace) -> None:
    root = project.root
    if not project.under_git:
        raise Problem("The review needs a project under git")
    head = commit_of(root, options.head or "HEAD")
    if head is None:
        raise Problem(f"There is no commit {options.head or 'HEAD'} in this repository")
    target_name, target = target_branch(root, options.target)
    base = git_line(root, "merge-base", target, head)
    if base is None:
        raise Problem(
            f"The branch and {target_name} have no commit in common. The clone may lack a part of the history"
        )
    if base == head:
        raise Problem(f"The branch has no commit that {target_name} does not have")

    rules = project.rules(head if options.head else None)
    by_file = rules.by_file()
    changes = shared_changes(root, base, head)
    for name in options.suspended_for_everyone:
        if changes.get(rules.resolve(name)) == "changed":
            changes[rules.resolve(name)] = "suspended for everyone"
    ignored = {same(name) for name in options.suspended_before}
    earlier = {f: c for f, c in changes.items() if c != "added" and not {f, RuleName.parse(f).code} & ignored}
    suspended = [rules.resolve(name) for name in options.suspended]
    last_step = rules.resolve(options.last_step) if options.last_step else None
    active = [file for file in dict.fromkeys(rules.resolve(name) for name in options.active) if file != last_step]
    tasks = [Task(file, tuple(rule.level for rule in by_file[file])) for file in active]
    tasks += [Task(file, (SHARED,), change, earlier_text(root, target, base, file)) for file, change in earlier.items()]
    if not tasks and not last_step:
        raise Problem("There are no active rules, and the branch changes or deletes none")
    chosen = tasks
    if options.only:
        unknown = [name for name in options.only if not names_in(tasks, name)]
        if unknown:
            raise Problem(f"The review has no rule {', '.join(unknown)}")
        chosen = [task for task in tasks if any(names_in([task], name) for name in options.only)]
    # An error in a rule or in a setting shows up here, before the materials of the last review are deleted.
    size = project.settings().rules_per_reviewer
    texts = [task_text(task, rules) for task in chosen]
    groups = [texts[start : start + size] for start in range(0, len(texts), size)]

    name = review_name(project, options)
    directory = review_directory(project, name)
    materials = directory / "materials"
    write(root / HIDDEN / "df-grade" / ".gitignore", b"*\n", replace=True)
    if materials.exists():
        shutil.rmtree(materials)
    materials.mkdir(parents=True)
    design = copy_design(project, base, head, materials / "design", own=not options.head)
    inside = project.in_repository(project.design)
    paths = [".", f":(exclude,literal){inside}"] if inside else ["."]
    diff = git(root, "diff", "--no-ext-diff", "--no-color", base, head, "--", *paths) or b""
    write(materials / "changes.diff", diff)

    checks_design = design is not None and not options.only
    if not groups and checks_design:
        groups = [[]]
    if options.head:
        code = f"the commit {head}, in the repository {root}. Read it with git, such as `git show {head[:10]}:<file>`"
        code += f" and `git grep <text> {head[:10]}`. The checkout has other files. Do not run this code"
    else:
        code = f"the checkout {root}"
    briefs = []
    for number, group in enumerate(groups, 1):
        with_design = checks_design and number == 1
        brief = [
            "# Materials\n",
            f"- The code: {code}.",
            f"- The changes of the branch: {materials / 'changes.diff'}",
            f"- The design: {materials / 'design'}" if design else "- The design: none",
            f"- Points of the design: {'check them too' if with_design else 'another reviewer checks them'}"
            if design
            else "- Points of the design: none",
            "\n# Rules\n",
            *group,
        ]
        path = materials / f"reviewer-{number}.md"
        write(path, "\n".join(brief).encode())
        briefs.append(path)
    here = [rule.name for rule in rules.rules]
    arrived = sorted(shared_names(root, target) - shared_names(root, base) - {name.file for name in here})
    doubles = double_numbers([*here, *map(RuleName.parse, arrived)])
    review = {
        "name": name,
        "head": head,
        "target": target_name,
        "tasks": [{key: value for key, value in asdict(task).items() if key != "text"} for task in tasks],
        "last_step": last_step,
        "suspended": suspended,
        "added": [file for file, change in changes.items() if change == "added"],
        "double_numbers": list(doubles),
    }
    write(directory / "review.json", json.dumps(review, ensure_ascii=False, indent=1).encode(), replace=True)

    print(f"review: {directory}")
    print(f"target branch: {target_name}")
    print(f"design: {design or 'none'}")
    for change in ("added", "changed", "suspended for everyone", "deleted"):
        files = [file for file, found in changes.items() if found == change]
        print(f"shared rules {change}: {', '.join(files) or 'none'}")
    if arrived:
        print(f"shared rules only in {target_name}, read them with git show: {', '.join(arrived)}")
    for code, files in doubles.items():
        print(f"double number {code}: {', '.join(files)}")
    if not options.head and git(root, "status", "--porcelain"):
        print("uncommitted changes: yes. They are in the checkout that the reviewers read, and not in the diff")
    if last_step:
        print(f"last step, outside the vote: {last_step}")
    print(f"rules to judge: {len(chosen)}, reviewers: {len(briefs)}")
    for path in briefs:
        print(path)


def proof(item: dict, key: str, rule: str) -> str:
    text = item.get(key)
    if not isinstance(text, str) or not text.strip():
        raise Problem(f"{rule} has no '{key}'")
    return " ".join(text.split())


def word(item: dict, key: str, rule: str) -> str:
    if item.get(key) not in WORDS:
        raise Problem(f"The '{key}' of {rule} must be {', '.join(WORDS)}")
    return item[key]


def judged(tasks: list[Task], items: object, key: str) -> list[tuple[Task, dict]]:
    """Each task with its judgment. Every rule has one, and there is none for another rule."""
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        raise Problem(f"'{key}' must be a list of judgments")
    found: dict[str, dict] = {}
    for item in items:
        name = same(str(item.get("rule")))
        files = [task.rule for task in names_in(tasks, name)]
        if len(files) != 1:
            raise Problem(f"'{key}' has a judgment for {name}, which is not one rule of this review")
        if files[0] in found:
            raise Problem(f"'{key}' has two judgments for {files[0]}")
        judgment = {"verdict": word(item, "verdict", name), "evidence": proof(item, "evidence", name)}
        if key == "before":
            judgment |= {"reason": word(item, "reason", name)}
            judgment |= {"reason_evidence": proof(item, "reason_evidence", name)}
        found[files[0]] = judgment
    missing = [task.rule for task in tasks if task.rule not in found]
    if missing:
        raise Problem(f"'{key}' has no judgment for {', '.join(missing)}")
    return [(task, found[task.rule]) for task in tasks]


def contradictions_in(items: object) -> list[dict]:
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        raise Problem("'contradictions' must be a list of objects with 'rules' and 'about'")
    for item in items:
        codes = item.get("rules")
        if not isinstance(codes, list) or len(codes) < 2 or not all(isinstance(code, str) for code in codes):
            raise Problem("Each contradiction must name two rules")
        proof(item, "about", " and ".join(codes))
    return items


def result_text(
    review: dict,
    active: list[tuple[Task, dict]],
    before: list[tuple[Task, dict]],
    contradictions: list[dict],
    design: list[str],
    *,
    public: bool,
) -> str:
    counts = {name: sum(judgment["verdict"] == name for _, judgment in active) for name in WORDS}
    vote = f"{counts['pass']} of {len(active)} rules respected, {counts['fail']} violated"
    lines = [MARKER, ""] if public else []
    lines += [f"**{vote}, {counts['unverifiable']} not verifiable**", ""]
    for name in ("fail", "unverifiable") if public else WORDS:
        for task, judgment in active:
            if judgment["verdict"] == name:
                evidence = f": {judgment['evidence']}" if task.public or not public else ""
                lines.append(f"- {task.code if public else task.rule}, {WORDS[name]}{evidence}")
    overridden = [task.rule for task, _ in active if {SHARED, PERSONAL} <= set(task.levels)]
    for title, files in (("suspends", review["suspended"]), ("changes", overridden)):
        if files:
            codes = ", ".join(RuleName.parse(file).code for file in files)
            lines += ["", f"Shared rules that the personal level {title} on this machine: {codes}"]
    if review["added"]:
        lines += ["", f"Shared rules that the branch adds: {', '.join(review['added'])}"]
    if review["double_numbers"]:
        lines += ["", f"Numbers that two rules share: {', '.join(review['double_numbers'])}"]
    for item in contradictions:
        about = "" if public else f": {item['about']}"
        lines += ["", f"{' and '.join(item['rules'])} contradict each other{about}"]
    if before:
        lines += ["", "Shared rules that the branch changes or deletes:", ""]
    for task, judgment in before:
        lines.append(f"- {task.rule}, {task.change}")
        lines.append(f"  - Earlier text {WORDS[judgment['verdict']]}: {judgment['evidence']}")
        lines.append(f"  - Reason {REASONS[judgment['reason']]}: {judgment['reason_evidence']}")
    if design:
        lines += ["", "Points of the design that the code does not follow:", "", *(f"- {point}" for point in design)]
    if review["last_step"] and not public:
        lines += ["", f"Last step, outside the vote: {review['last_step']}"]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).rstrip() + "\n"


def command_report(project: Project, options: argparse.Namespace) -> None:
    directory = review_directory(project, review_name(project, options))
    try:
        review = json.loads((directory / "review.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Problem(f"There is no review in {directory}. Run 'prepare' first") from None
    try:
        judgments = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    except ValueError as error:
        raise Problem(f"The judgments are not valid JSON: {error}") from None
    if not isinstance(judgments, dict):
        raise Problem("The judgments must be an object with 'rules', 'before', 'contradictions', and 'design'")
    tasks = [Task(task["rule"], tuple(task["levels"]), task["change"]) for task in review["tasks"]]
    active = judged([task for task in tasks if task.change is None], judgments.get("rules", []), "rules")
    before = judged([task for task in tasks if task.change], judgments.get("before", []), "before")
    contradictions = contradictions_in(judgments.get("contradictions", []))
    design = judgments.get("design", [])
    if not isinstance(design, list) or not all(isinstance(point, str) for point in design):
        raise Problem("'design' must be a list of sentences")

    saved = {
        **{key: review[key] for key in ("name", "head", "target", "last_step", "suspended")},
        "rules": [{"rule": task.rule, **judgment} for task, judgment in active],
        "before": [{"rule": task.rule, **judgment} for task, judgment in before],
        "contradictions": contradictions,
        "design": design,
    }
    text = result_text(review, active, before, contradictions, design, public=False)
    write(directory / "result.json", json.dumps(saved, ensure_ascii=False, indent=1).encode(), replace=True)
    write(directory / "result.md", text.encode(), replace=True)
    shown = result_text(review, active, before, contradictions, design, public=True)
    write(directory / "pull-request.md", shown.encode(), replace=True)
    print(text)
    print(f"saved: {directory / 'result.json'}")
    print(f"for the pull request, without personal text: {directory / 'pull-request.md'}")


def argument_parser() -> argparse.ArgumentParser:
    parser = Parser(prog="grade.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, run, text: str) -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        added.add_argument("--design", default="df-docs", metavar="DIRECTORY", help="the design directory")
        added.add_argument("--name", help="the name of the review, such as pr-42. Without it, the current branch")
        added.set_defaults(run=run)
        return added

    prepare = command("prepare", command_prepare, "write the diff, the design, and the task of each reviewer")
    prepare.add_argument("--active", nargs="*", default=[], metavar="RULE", help="the rules that are not suspended")
    prepare.add_argument(
        "--suspended", nargs="*", default=[], metavar="RULE", help="the shared rules that the personal level suspends"
    )
    prepare.add_argument(
        "--suspended-for-everyone", nargs="*", default=[], metavar="RULE", help="the shared rules that are suspended"
    )
    prepare.add_argument(
        "--suspended-before",
        nargs="*",
        default=[],
        metavar="RULE",
        help="changed or deleted rules that were already suspended in the target branch, which nobody judges",
    )
    prepare.add_argument("--last-step", metavar="RULE", help="an active rule to report outside the vote")
    prepare.add_argument("--only", nargs="*", metavar="RULE", help="give the reviewers only these rules")
    prepare.add_argument("--target", metavar="BRANCH", help="the branch that receives the pull request")
    prepare.add_argument("--head", metavar="COMMIT", help="review this commit, and not the current checkout")

    command("report", command_report, "check the judgments in JSON on standard input, count them, and save the result")
    return parser


if __name__ == "__main__":
    sys.exit(run_command(argument_parser(), None))
