---
name: implement-skills-eval
description: Checks if a repository of skills has evals, and implements them if it has none, with three cases for each skill and a runner that starts real agent sessions. Use when the user runs /ddt:implement-skills-eval or asks David's design tools to add evals to a skill or to a plugin with skills.
---

# /ddt:implement-skills-eval

You give a repository of skills its evals. An eval is a real session in which an agent uses a skill, with checks in code on the result. The skill runs once in each repository.

`<skill>` below is the directory of this file.

## 1. Check

Find the skills and the evals of the repository. The skills are in one of these layouts: one `SKILL.md` at the root, `skills/` in a plugin, several plugins in one marketplace, or `.claude/skills/`. Then do one of these things:

| What you find | What you do |
|---|---|
| No skill | Say so, and change nothing |
| Skills without evals | Continue with step 2 |
| This process, with cases for each skill | Say so, and change nothing |
| This process, but some skills have no cases | Name these skills, and continue with step 2 only for them |
| Evals of another kind, such as the cases of `claude plugin eval` | Say what they cover, and change nothing |

This process is in the repository when `evals/run.py`, `evals/case.py`, and `evals/config.py` exist.

## 2. Propose the cases

Read each skill, [cases.md](cases.md), and [sessions.md](sessions.md). Each skill starts with three cases, which come from its rules. If the user names saved sessions, take the situations from there, and write them again without private text.

Write no file in this step. Reply with these parts:

1. One table with the skill, the case, and what the checks look at.
2. The baseline model, and where it comes from.
3. The estimated cost of one run for each case. With no saved sessions, a run on `sonnet` costs about $0.15.
4. A question: are the cases right, and can you start the sessions?

Stop and wait. One answer covers the cases and the cost. The user can also accept the cases and refuse the sessions.

## 3. Implement

Read [adapt.md](adapt.md). Work on a new branch that follows the convention of the project. Copy the files of `<skill>/template/`, and write the parts that depend on the repository:

| File in the repository | Where it comes from |
|---|---|
| `evals/run.py`, `evals/case.py`, `evals/harnesses.py` | The template, without changes |
| `evals/config.py` | You write it: where the skills and their cases are, the models, the budget |
| `evals/project.py` | You write it: a small starting project that suits the skills, and the helpers for its checks |
| `evals/cases/<skill>.py`, or `evals/<plugin>/<skill>.py` when there are several plugins | You write it |
| `tests/test_evals.py` | The template, in the test directory of the project |
| `docs/EVALS.md` | The template, with the commands and the paths of the project. Put it where the project keeps its documents for developers |
| `AGENTS.md` or `CLAUDE.md` | You add one section, "After you change a skill", which points to `EVALS.md` |

Copy the files with `cp`, without reading them. A file that is the same everywhere gets the corrections of the template without a merge. If a copied file does not work in the repository, change `config.py` or `project.py`, not the copy.

Run the unit tests of the project, and fix your files until they pass. Then commit.

If the process was already there, write only the missing cases.

## 4. Show that the cases work

If the user refused the sessions, skip the first two steps, and say that no session ran.

1. Run each case once, with `python3 evals/run.py --case <name>`. Repeat `--case` to run all of them in one command. In Grok Build, add `--harness grok-build`, also to `--rescore`.
2. Read every reply in the saved runs, to find errors in the checks as well as in the skill. When a check is wrong, fix it, and check the saved runs again with `--rescore`, which starts no session. When a skill is wrong, report it, and do not fix it.
3. Commit, and end with the result of each case, the failed checks, the cost, the branch, and the command to use after the next change to a skill.

Stop and ask before you go over the budget, or start again after a usage limit.
