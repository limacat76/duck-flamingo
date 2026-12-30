"""Finds, writes, moves, and deletes the rules of a project, and shows or writes its settings.

The text of a rule can be in any language, so this file never reads it: it is one block that passes through whole.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import unicodedata
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

HIDDEN = ".duck-flamingo"
SETTINGS = "review.md"
DESIGN, SHARED, PERSONAL = "design", "shared", "personal"
LEVELS = (DESIGN, SHARED, PERSONAL)
RULE_FILE = re.compile(r"(?P<prefix>.+?)-(?P<number>[0-9]+)-(?P<title>.+)\.md")
NOT_IN_A_FILE_NAME = re.compile(r'[/\\:*?"<>|\x00-\x1f]')
SETTING = re.compile(r"(?P<key>[A-Za-z][A-Za-z-]*):[ \t]*(?P<value>.*?)[ \t]*")
MODEL = "Model-"
DEFAULT_RULES_PER_REVIEWER = 10


class Problem(Exception):
    """One sentence for the user. No file changed."""


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise Problem(f"{message}. See {self.prog} --help.")


def same(text: str) -> str:
    """One form for text that can be written with different Unicode characters, such as a name typed on a Mac."""
    return unicodedata.normalize("NFC", text)


@dataclass(frozen=True)
class RuleName:
    file: str
    prefix: str
    number: int

    @property
    def code(self) -> str:
        return f"{self.prefix}-{self.number}"

    @staticmethod
    def parse(file: str) -> RuleName | None:
        file = same(file)
        match = RULE_FILE.fullmatch(file)
        return RuleName(file, match["prefix"], int(match["number"])) if match else None

    @staticmethod
    def build(prefix: str, number: int, title: str) -> RuleName:
        words = "-".join(same(title).split()).strip("-")
        name = RuleName.parse(f"{same(prefix)}-{number}-{words}.md")
        if not words or NOT_IN_A_FILE_NAME.search(words) or name is None or name.prefix != same(prefix):
            raise Problem(f"'{title}' cannot be the title of a rule. Use a few keywords")
        return name


@dataclass(frozen=True)
class Rule:
    name: RuleName
    level: str
    path: Path
    data: bytes

    @property
    def text(self) -> str:
        try:
            return self.data.decode("utf-8")
        except UnicodeDecodeError:
            raise Problem(f"{self.path} is not in UTF-8") from None


@dataclass(frozen=True)
class Found:
    rules: tuple[Rule, ...]
    other_files: tuple[Path, ...]

    def by_file(self) -> dict[str, list[Rule]]:
        """The rules with the same file name are one rule: the personal file changes the shared one."""
        grouped: dict[str, list[Rule]] = {}
        for rule in self.rules:
            grouped.setdefault(rule.name.file, []).append(rule)
        return grouped

    def resolve(self, wanted: str) -> str:
        """The file name of a rule, from its file name or its code."""
        wanted = same(wanted)
        files = sorted({r.name.file for r in self.rules if wanted in (r.name.file, r.name.code)})
        if wanted in files:
            return wanted
        if len(files) != 1:
            choices = (
                f"There are {', '.join(files)}. Use the file name" if files else "The command 'list' shows the rules"
            )
            raise Problem(f"{'More than one rule is' if files else 'There is no rule'} {wanted}. {choices}")
        return files[0]


def double_numbers(names: Iterable[RuleName]) -> dict[str, list[str]]:
    files: dict[str, set[str]] = {}
    for name in names:
        files.setdefault(name.code, set()).add(name.file)
    return {code: sorted(found) for code, found in sorted(files.items()) if len(found) > 1}


def git(cwd: Path, *args: str) -> bytes | None:
    """The output of a git command, or None if it fails."""
    try:
        done = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=cwd, check=False, capture_output=True)
    except FileNotFoundError:
        return None
    return done.stdout if done.returncode == 0 else None


def git_line(cwd: Path, *args: str) -> str | None:
    output = git(cwd, *args)
    return None if output is None else os.fsdecode(output).strip("\n")


def git_names(cwd: Path, *args: str) -> list[str]:
    """The names that a git command prints with -z."""
    return [os.fsdecode(name) for name in (git(cwd, *args) or b"").split(b"\0") if name]


def write(path: Path, data: bytes, *, replace: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if replace:
        partial = path.with_name(f"{path.name}.partial")
        partial.write_bytes(data)
        partial.replace(path)
        return
    try:
        with path.open("xb") as file:
            file.write(data)
    except FileExistsError:
        raise Problem(f"{path} exists already, and it stays as it is") from None


def on_or_off(value: str) -> str | None:
    return value.lower() if value.lower() in ("on", "off") else None


def positive_number(value: str) -> str | None:
    return value if re.fullmatch(r"[1-9][0-9]*", value) else None


def usable_prefix(value: str) -> str | None:
    name = RuleName.parse(f"{value}-1-x.md")
    usable = (
        name and name.prefix == same(value) and not NOT_IN_A_FILE_NAME.search(value) and not re.search(r"\s", value)
    )
    return same(value) if usable else None


def any_text(value: str) -> str | None:
    return value or None


TEAM_SETTINGS = {
    "Review": (on_or_off, "on or off"),
    "Prefix": (usable_prefix, "a word such as SHOP"),
    "Rule-written-in": (any_text, "a language"),
    "Comment": (on_or_off, "on or off"),
}
HOME_SETTINGS = {**TEAM_SETTINGS, "Rules-per-reviewer": (positive_number, "a number from 1")}


def checked(key: str, value: str, allowed: dict, where: str) -> str:
    if key.startswith(MODEL) and allowed is HOME_SETTINGS:
        check, expected = any_text, "the name of a model"
    elif key in allowed:
        check, expected = allowed[key]
    else:
        names = ", ".join([*allowed, *([f"{MODEL}<harness>"] if allowed is HOME_SETTINGS else [])])
        raise Problem(f"{where} has no setting '{key}'. The settings are: {names}")
    result = check(value)
    if result is None:
        raise Problem(f"'{key}' in {where} must be {expected}, not '{value}'")
    return result


def lines_of(path: Path) -> list[str]:
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []
    except UnicodeDecodeError:
        raise Problem(f"{path} is not in UTF-8") from None


def raw_settings(path: Path) -> dict[str, str]:
    return {match["key"]: match["value"] for line in lines_of(path) if (match := SETTING.fullmatch(line))}


def settings_in(path: Path, allowed: dict) -> dict[str, str]:
    known = {k: v for k, v in raw_settings(path).items() if k in allowed or k.startswith(MODEL)}
    return {key: checked(key, value, HOME_SETTINGS, str(path)) for key, value in known.items()}


def home_directory() -> Path:
    return Path(os.path.abspath(Path(os.environ.get("DUCK_FLAMINGO_HOME") or "~/.duck-flamingo").expanduser()))


def personal_directory(home: Path, key: str) -> Path:
    """The directory whose settings name this project, or a free one. Two projects can have the same name."""
    rules = home / "rules"
    for file in sorted(rules.glob(f"*/{SETTINGS}")):
        if same(raw_settings(file).get("Project", "")) == same(key):
            return file.parent
    name = Path(key).name
    number = 1
    while (directory := rules / (name if number == 1 else f"{name}-{number}")) and (directory / SETTINGS).exists():
        number += 1
    return directory


@dataclass(frozen=True)
class Project:
    root: Path
    key: str
    under_git: bool
    design: Path
    personal: Path

    @staticmethod
    def find(design: str = "df-docs") -> Project:
        here = Path.cwd()
        top = git_line(here, "rev-parse", "--show-toplevel")
        root = Path(top) if top else here
        listed = git_line(root, "worktree", "list", "--porcelain") if top else None
        key = listed.splitlines()[0].removeprefix("worktree ") if listed else str(root)
        directory = Path(os.path.realpath(root / Path(design).expanduser()))
        return Project(root, key, bool(top), directory, personal_directory(home_directory(), key))

    @property
    def shared_settings(self) -> Path:
        return self.root / HIDDEN / SETTINGS

    @property
    def personal_settings(self) -> Path:
        return self.personal / SETTINGS

    def directory(self, level: str) -> Path:
        shared = self.root / HIDDEN / "rules"
        return {DESIGN: self.design / "rules", SHARED: shared, PERSONAL: self.personal}[level]

    def in_repository(self, path: Path) -> str | None:
        """The path as git names it, or None when it is outside this checkout."""
        root = Path(os.path.realpath(self.root))
        path = Path(os.path.realpath(path))
        return path.relative_to(root).as_posix() if path.is_relative_to(root) else None

    def files(self, level: str, at: str | None) -> list[tuple[Path, bytes]]:
        directory = self.directory(level)
        if not at or level == PERSONAL:
            if not directory.is_dir():
                return []
            paths = [path for path in sorted(directory.iterdir()) if path.is_file()]
            return [(path, path.read_bytes()) for path in paths]
        inside = self.in_repository(directory)
        if inside is None:
            return []
        names = git_names(self.root, "ls-tree", "-z", "--name-only", at, f"{inside}/")
        return [(self.root / name, git(self.root, "show", f"{at}:{name}") or b"") for name in names]

    def rules(self, at: str | None = None) -> Found:
        """The rules of every level. `at` reads the design and the shared level from a commit."""
        rules, others = [], []
        for level in LEVELS:
            for path, data in self.files(level, at):
                name = RuleName.parse(path.name)
                if name:
                    rules.append(Rule(name, level, path, data))
                elif path.name != SETTINGS and not path.name.startswith("."):
                    others.append(path)
        return Found(tuple(sorted(rules, key=lambda r: (r.name.prefix, r.name.number, r.name.file))), tuple(others))

    def settings(self) -> Settings:
        return Settings(
            settings_in(self.shared_settings, TEAM_SETTINGS), settings_in(self.personal_settings, HOME_SETTINGS)
        )


@dataclass(frozen=True)
class Settings:
    shared: dict[str, str]
    personal: dict[str, str]

    def get(self, key: str) -> str | None:
        return self.personal.get(key, self.shared.get(key))

    @property
    def usual_level(self) -> str:
        return SHARED if self.shared.get("Review") == "on" else PERSONAL

    @property
    def rules(self) -> str:
        """The repository decides for everyone, if it says something. `off` at home stops only the review there."""
        return self.shared.get("Review") or (self.personal.get("Review", "off") if self.get("Prefix") else "off")

    @property
    def review_here(self) -> str:
        return self.personal.get("Review", "ask") if self.rules == "on" else "off"

    @property
    def rules_per_reviewer(self) -> int:
        return int(self.get("Rules-per-reviewer") or DEFAULT_RULES_PER_REVIEWER)


def create_personal_directory(project: Project) -> None:
    """The line `Project` ties the directory to the project, so it exists before any rule in it."""
    if not project.personal_settings.exists():
        write(project.personal_settings, f"Project: {project.key}\n".encode())


def command_list(project: Project, options: argparse.Namespace) -> None:
    if options.at and git(project.root, "rev-parse", "-q", "--verify", f"{options.at}^{{commit}}") is None:
        raise Problem(f"There is no commit {options.at} in this repository")
    found = project.rules(options.at)
    for level in LEVELS:
        print(f"{level}: {project.directory(level)}")
    print()
    for file, rules in found.by_file().items():
        if not options.text:
            print(f"{file}  {', '.join(rule.level for rule in rules)}")
        for rule in rules if options.text else ():
            print(f"--- {file} ({rule.level})\n{rule.text.rstrip()}\n")
    if not found.rules:
        print("There are no rules.")
    for code, files in double_numbers(rule.name for rule in found.rules).items():
        print(f"double number {code}: {', '.join(files)}")
    for path in found.other_files:
        print(f"not a rule, because the name is not <prefix>-<number>-<title>.md: {path}")


def command_add(project: Project, options: argparse.Namespace) -> None:
    prefix = project.settings().get("Prefix")
    if not prefix:
        raise Problem("The settings of this project have no Prefix. Run /df:df-rules-setup first")
    if options.level == DESIGN and not project.design.is_dir():
        raise Problem(f"There is no design in {project.design}")
    data = sys.stdin.buffer.read()
    try:
        empty = not data.decode("utf-8").strip()
    except UnicodeDecodeError:
        raise Problem("The text of the rule is not in UTF-8") from None
    if empty:
        raise Problem("The text of the rule is empty. Pass it on standard input")
    used = {rule.name.number for rule in project.rules().rules if rule.name.prefix == prefix}
    number = next(number for number in range(1, len(used) + 2) if number not in used)
    path = project.directory(options.level) / RuleName.build(prefix, number, options.title).file
    if options.level == PERSONAL:
        create_personal_directory(project)
    write(path, data)
    print(f"wrote {path}")


def rule_in(project: Project, wanted: str, level: str) -> Rule:
    in_level = Found(tuple(rule for rule in project.rules().rules if rule.level == level), ())
    try:
        file = in_level.resolve(wanted)
    except Problem as problem:
        raise Problem(f"In the {level} level: {problem}") from None
    return next(rule for rule in in_level.rules if rule.name.file == file)


def print_other_levels(project: Project, rule: Rule) -> None:
    others = [other for other in project.rules().by_file().get(rule.name.file, []) if other.path != rule.path]
    for other in others:
        print(f"the {other.level} level still has {other.path}")


def command_delete(project: Project, options: argparse.Namespace) -> None:
    rule = rule_in(project, options.rule, options.level)
    rule.path.unlink()
    print(f"deleted {rule.path}")
    print_other_levels(project, rule)


def command_move(project: Project, options: argparse.Namespace) -> None:
    if options.source == options.target:
        raise Problem("The two levels are the same")
    rule = rule_in(project, options.rule, options.source)
    path = project.directory(options.target) / rule.name.file
    if options.target == PERSONAL:
        create_personal_directory(project)
    if not (path.is_file() and path.read_bytes() == rule.data):
        write(path, rule.data)
    rule.path.unlink()
    print(f"moved {rule.path} to {path}")


def changed_lines(path: Path, changes: Sequence[str], allowed: dict) -> list[str]:
    lines = lines_of(path)
    for change in changes:
        match = SETTING.fullmatch(change)
        if not match:
            raise Problem(f"'{change}' is not a setting. Write it as 'Review: on'")
        key, value = match["key"], match["value"]
        value = checked(key, value, allowed, path.as_posix()) if value else ""
        new = [f"{key}: {value}"] if value else []
        at = [i for i, line in enumerate(lines) if (old := SETTING.fullmatch(line)) and old["key"] == key]
        position = at[0] if at else len(lines)
        kept = [line for i, line in enumerate(lines) if i not in at]
        lines = kept[:position] + new + kept[position:]
    return lines


def command_setup(project: Project, options: argparse.Namespace) -> None:
    planned = []
    if options.shared is not None:
        path = project.shared_settings
        planned.append((path, changed_lines(path, options.shared, TEAM_SETTINGS)))
    if options.personal is not None:
        path = project.personal_settings
        lines = changed_lines(path, options.personal, HOME_SETTINGS)
        if "Project" not in raw_settings(path):
            lines.insert(0, f"Project: {project.key}")
        planned.append((path, lines))
    for path, lines in planned:
        if lines != lines_of(path):
            write(path, "".join(f"{line}\n" for line in lines).encode(), replace=True)
            print(f"wrote {path}\n")
    settings = project.settings()
    print(f"project: {project.key}")
    print(f"rules: {settings.rules}")
    print(f"review on this machine: {settings.review_here}")
    if settings.rules == "on":
        print(f"usual level of the rules: {settings.usual_level}")
    for path in (project.shared_settings, project.personal_settings):
        lines = lines_of(path)
        print(f"\n{path}" + ("\n" + "\n".join(lines) if lines else " does not exist"))


def argument_parser() -> argparse.ArgumentParser:
    parser = Parser(prog="rules.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, run, text: str) -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        added.add_argument("--design", default="df-docs", metavar="DIRECTORY", help="the design directory")
        added.set_defaults(run=run)
        return added

    listing = command("list", command_list, "list the rules of the design and of the two levels")
    listing.add_argument("--text", action="store_true", help="add the whole text of each rule")
    listing.add_argument("--at", metavar="COMMIT", help="read the design and the shared rules from this commit")

    add = command("add", command_add, "write a new rule with the first free number. The text comes from standard input")
    add.add_argument("title", help="a few keywords, such as cache-two-terminals")
    add.add_argument("--level", choices=LEVELS, required=True)

    delete = command("delete", command_delete, "delete a rule from one level")
    delete.add_argument("rule", help="the file name, or the code such as SHOP-2")
    delete.add_argument("--level", choices=LEVELS, required=True)

    move = command("move", command_move, "move a rule to another level, with the same text")
    move.add_argument("rule", help="the file name, or the code such as SHOP-2")
    move.add_argument("--from", dest="source", choices=LEVELS, required=True)
    move.add_argument("--to", dest="target", choices=LEVELS, required=True)

    setup = command("setup", command_setup, "show the settings, or write lines such as 'Review: on'")
    text = "lines for the file of the {}. A line without a value removes the setting"
    setup.add_argument("--shared", nargs="*", metavar="LINE", help=text.format("repository"))
    setup.add_argument("--personal", nargs="*", metavar="LINE", help=text.format("home of the user"))
    return parser


def run_command(parser: argparse.ArgumentParser, argv: Sequence[str] | None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        options = parser.parse_args(argv)
        options.run(Project.find(options.design), options)
    except (Problem, OSError) as problem:
        print(f"{str(problem).rstrip('.')}.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(run_command(argument_parser(), None))
