# implement-skills-eval

**Requirement.** `/ddt:implement-skills-eval` checks if a repository of skills has evals, and implements them if it has none. The process is the one that this repository uses, without the parts that serve only this repository.

**Requirement.** The skill runs once in each repository that is a skill or a plugin with skills.

## 1. Check

**Requirement.** The skill finds the skills and the evals of the repository, and then does one of these things:

| What it finds | What it does |
|---|---|
| No skill | Says so, and changes nothing |
| Skills without evals | Continues with step 2 |
| This process, with cases for each skill | Says so, and changes nothing |
| This process, but some skills have no cases | Names these skills, and continues with step 2 only for them |
| Evals of another kind, such as the cases of `claude plugin eval` | Says what they cover, and changes nothing |

**Requirement.** The skill supports these layouts: one `SKILL.md` at the root, `skills/` in a plugin, several plugins in one marketplace, and `.claude/skills/`.

## 2. Propose the cases

**Requirement.** Each skill starts with three cases. The first is the normal use. In the other two, the skill has to hold back, ask, or handle an exception.

**Requirement.** The skill reads each skill in the repository and takes the cases from its rules. If the user names saved sessions, the skill takes the situations from there and writes them again without private text.

**Requirement.** The skill shows one table with the skill, the case, and what the checks look at. Under it, the skill gives the [baseline model](sessions.md#the-baseline-model) and the [estimated cost](sessions.md#the-user-says-yes-first) of one run for each case. On `sonnet`, a run costs about $0.15. Then it waits for the answer of the user, and writes no file before it.

**Why.** The cases say what each skill is expected to do, and the owner of the skills knows that best. One answer covers the cases and the cost.

## 3. Implement

**Requirement.** The skill works on a new branch that follows the convention of the project. It copies the template and writes the parts that depend on the repository:

| File in the repository | Where it comes from |
|---|---|
| `evals/run.py`, `evals/case.py`, `evals/harnesses.py` | The template, without changes |
| `evals/config.py` | Written for the repository: where the skills and their cases are, the baseline model and its effort for each harness, the budget, and the directories in the home of the user that the sessions must leave unchanged |
| `evals/project.py` | Written for the repository: a small starting project that suits its skills, and the helpers for its checks |
| `evals/cases/<skill>.py`, or `evals/<plugin>/<skill>.py` when there are several plugins | Written for the repository |
| `tests/test_evals.py` | The template, in the test directory of the project |
| `docs/EVALS.md` | The template, with the commands and the paths of the project. It goes where the project keeps its documents for developers |
| `AGENTS.md` or `CLAUDE.md` | One section, "After you change a skill", which points to `EVALS.md` |

**Why.** The files that are the same everywhere stay the same, so a correction to the template can be copied without a merge.

**Requirement.** The runner saves its runs in [`ddt-evals/`](evals.md#one-runner-for-two-plugins), so the `.gitignore` of the repository does not change.

**Requirement.** When a skill is not in a plugin, the runner puts its frozen copy in a temporary plugin with a minimal manifest.

## 4. Show that the cases work

**Requirement.** Each case runs once on the current skills. A failure that comes from a skill is reported and not fixed.

**Requirement.** The skill ends with the result of each case, the failed checks, the cost, the branch, and the command to use after the next change to a skill.

**Requirement.** The runner of the template starts sessions in Claude Code and in Grok Build, as [Harnesses](sessions.md#harnesses) says, so all four steps work in both.

***Requirement.** In Grok Build, the frozen plugin goes in the `plugins/` directory of the temporary `GROK_HOME`, and the `config.toml` there enables it.

## What the template contains

**Requirement.** The template keeps these parts of the process:

- cases that come before a change to a skill, as in TDD
- checks in code, with no model that gives a score
- messages and paths that do not tell the session that it is being tested
- a frozen copy of the skills for each round, and sessions without user settings, other plugins, or MCP servers
- the pilot, the full round of three runs, and the threshold of two runs out of three
- the budget of $5 for each branch, at most two full rounds for each skill, and the cases where the agent stops and asks
- evals only for the skills that changed, and only unit tests for an edit that changes no instruction
- the table of the harnesses, with `sonnet` and `medium` effort for Claude Code when the repository has no other baseline

## Files of the skill

**Requirement.** The skill uses progressive disclosure: the agent loads each part when it needs it.

**Requirement.** These are the files:

| File | Content | When the agent reads it |
|---|---|---|
| `SKILL.md` | The four steps, and when to stop and ask | Always |
| `cases.md` | How to choose the three cases, and how to write the messages and the checks | Steps 2 and 3 |
| `adapt.md` | The layouts, `config.py`, and `project.py` | Step 3 |
| `template/` | The files to copy | The agent copies them, and reads only what it adapts |
