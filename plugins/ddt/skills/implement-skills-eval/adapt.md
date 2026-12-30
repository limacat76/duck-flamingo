# How to adapt the template

## `evals/config.py`

The file holds only constants. This is a repository with one plugin:

```python
"""What the runner has to know about this repository."""

from harnesses import Limits, Model, Plugin

PLUGINS = (Plugin("todo", root=".", files=(".claude-plugin", "skills"), cases="evals/cases"),)
MODELS = {
    "claude-code": Model("sonnet", "medium"),
    "grok-build": Model("grok-4.7", "medium"),
}
MAIN_BRANCH = "main"
LIMITS = Limits(usd=1.0, turns=60)  # for one session: dollars in Claude Code, turns in Grok Build
BUDGET = 5.0  # for each branch, in USD
RUN_COST = 0.15  # the estimate, until there are saved runs
HOME_DIRECTORIES = ()
HOME_VARIABLE = None
PROJECT_NAME = "shop"
UNWATCHED_FILES = ()
```

| Constant | Content |
|---|---|
| `PLUGINS` | One row for each plugin, as the next table says |
| `MODELS` | The baseline model and its effort, for each harness. Without another baseline, `sonnet` and `medium` for Claude Code, and the default model of `grok models` for Grok Build |
| `MAIN_BRANCH` | The default branch of the repository. The runner compares the skills with it |
| `HOME_DIRECTORIES` | Directories in the home of the user that the skills write to, such as `.todo`. The runner reports an error when a session changes one |
| `HOME_VARIABLE` | The environment variable that gives the skills another directory in place of the one in the home, such as `TODO_HOME`, or `None`. Each session gets a temporary directory, which `home_of` in `case.py` returns. A case can write files there in `prepare`, and its checks read them in `state.home` |
| `PROJECT_NAME` | The directory name of the starting project. Sessions see it |
| `UNWATCHED_FILES` | Files that the starting project writes when it runs, which are not work of the agent |

### The layouts

| Layout | `root` | `files` | `cases` |
|---|---|---|---|
| `skills/` in a plugin | `"."` | `(".claude-plugin", "skills")` | `"evals/cases"` |
| Several plugins in one marketplace | `"plugins/todo"`, one row for each plugin | `(".claude-plugin", "skills")` | `"evals/todo"` |
| `.claude/skills/` | `".claude"` | `("skills",)` | `"evals/cases"` |
| One `SKILL.md` at the root | `"."` | `("SKILL.md",)`, and the files and directories that the skill reads | `"evals/cases"` |

- `files` holds everything that a session needs from the plugin. Add `agents`, `hooks`, `commands`, or `scripts` if the skills use them.
- The name of a plugin is the one in its `plugin.json`. The commands are `/<name>:<skill>`.
- In the last two layouts there is no manifest. The runner puts the skills in a temporary plugin, so choose a short name for the row and use it in the messages, such as `/shop:release`. If the texts of the skills name their commands without a prefix, that is not an error.

## `evals/project.py`

Write the smallest project in which the skills make sense: one or two source files, a `README.md`, and a commit. A skill about releases needs a version and a changelog. A skill about documents needs a document.

```python
from pathlib import Path

from case import commit, git, write


def base(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "Anna")
    git(root, "config", "user.email", "anna@example.com")
    write(root, {"shop.py": SHOP, "README.md": README})
    commit(root, "feat: shop")
    return root
```

- The function has to create the same files each time, because the runner recognizes a case from them. Use no dates of today and no random names.
- Use `git`, `write`, and `commit` from `case.py`. They ignore the settings of the user, and they fix the dates.
- Sessions read every text here. It looks like the work of a real user, and has no private text.
- Put here also the helpers that several checks share and that know this project.

## `tests/test_evals.py`

Copy it into the test directory of the project. It looks for `evals/config.py` in the directories above it. If the project runs its tests with another command than `python3 -m unittest`, make sure that the command also finds this file.

If the project is not in Python, keep the file in `tests/`, and add its command to `EVALS.md` and to the CI.

If the project has its own Python module with the name `config`, `case`, `run`, `project`, or `harnesses`, the two collide in one test command. Then put `test_evals.py` in a directory of its own, such as `tests/evals/` without an `__init__.py`, and run it with a separate command.

Python writes `__pycache__/` next to the files that it runs. Do not commit it. If git does not ignore it, add it to the `.gitignore` of the project.

## `docs/EVALS.md`

Copy `template/EVALS.md` to the documents for developers. Then change only these parts:

- the table of the models, from `config.py`
- the paths of the cases and of the starting project
- the command of the unit tests

The sections "When a round passes" and "Budget and when to ask" stay the same.

## The section in `AGENTS.md`

Use `CLAUDE.md` if the repository has no `AGENTS.md`. Correct the path and the command:

```markdown
# After you change a skill

1. Run `python3 -m unittest discover -s tests`. It checks that the evals work.
2. If the behavior of the skill changes, read [docs/EVALS.md](docs/EVALS.md) before you edit the skill or start a session. It says which evals to run, how much they can cost, and when to stop and ask the user.
```
