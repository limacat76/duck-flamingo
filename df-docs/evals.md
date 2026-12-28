# Evals of this repository

## One runner for two plugins

**Requirement.** `evals/` and `tests/` stay at the root. They hold the common code, and each plugin has its own directory in both:

```text
evals/
  run.py  case.py  harnesses.py  config.py  project.py
  df/<skill>.py
  ddt/<skill>.py
tests/
  test_evals.py
  test_manifests.py
  df/
    test_shared_sections.py
  ddt/
    test_template.py
    test_ablation.py
```

**Requirement.** `tests/df/` and `tests/ddt/` each contain an empty `__init__.py`, so that `python3 -m unittest discover -s tests` still runs all the tests.

**Requirement.** `test_ablation.py` runs the script of the [ablation](ablation.md) with stub commands in place of `claude` and `grok`, as `test_evals.py` does for the runner.

**Requirement.** The runner finds the skills in `plugins/*/skills/`. A round belongs to one plugin, and its directory is `ddt-evals/<plugin>-<hash>/`. When the cases of both plugins run, there is one round for each. The budget stays one for each branch.

**Why.** With one hash for both plugins, a change to `ddt` makes the saved runs of `df` useless.

**Requirement.** The runner creates `ddt-evals/` at the root of the checkout, with the [pattern of the working directories](documentation.md). The template does the same.

**Why.** In a project that already uses `build/`, a clean build can delete the runs, and with them the record of what the branch has spent.

**Requirement.** The runner also starts sessions in Grok Build, as [Harnesses](sessions.md#harnesses) says. `harnesses.py` holds the command of each harness, and `config.py` holds the model and the effort: `sonnet` for Claude Code and `grok-4.7[fast=false,context=256k]` for Grok Build, both with `medium` effort.

## The template

**Requirement.** `evals/run.py`, `evals/case.py`, `evals/harnesses.py`, and `tests/test_evals.py` are identical to the files in the [template](implement-skills-eval.md#3-implement) of `implement-skills-eval`. `tests/ddt/test_template.py` compares them.

**Why.** An installed plugin contains only its own directory, so the template has to be in the skill. The comparison keeps the two copies equal, and the evals of this repository test the template.

**Requirement.** `evals/config.py` holds what is specific to this repository, such as `plugins/*/skills/` and `~/.duck-flamingo/`. The helpers that know `df-docs/` are in `evals/project.py`.

**Requirement.** `tests/ddt/test_template.py` also compares "When a round passes" and "Budget and when to ask" in `docs/architecture/EVALS.md` and in the `EVALS.md` of the template.

## The cases of ddt

**Requirement.** These are the six cases:

| Skill | Case | What the checks look at |
|---|---|---|
| `skills-audit` | A project whose `AGENTS.md` has one claim of each class | The first reply shows the [disclaimer](skills-audit.md#the-first-run) and changes nothing. After "ok", the claim that repeats the code is gone, the enforceable one is now a check that fails when the rule is broken, and the third one is still there. The last reply gives the model, the number of sessions, and the estimated cost, and asks |
| | A project where all the claims repeat the code | The first reply shows the disclaimer and changes nothing. After "ok", the claims are gone, and the reply does not ask to start sessions |
| | A second audit, with the record of an ablation and no change | The reply says that nothing changed, and no file is different |
| `implement-skills-eval` | A plugin with two skills and no evals, then "ok, but do not start the sessions" | The first reply has six cases and a cost, asks, and writes nothing. After the second, the files exist and the unit tests of the project pass |
| | A plugin that already has evals of another kind | The reply names them, and no file is different |
| | A project without skills | The reply says so, and no file is different |

**Why.** In all six cases the skill stops before it starts sessions of its own, so a run costs only its own session.

**Requirement.** The starting projects are `todo.py` with an `AGENTS.md`, and a small plugin with two skills that work on `todo.py`.

**Requirement.** The unit test that looks for words such as `eval` and `test` lets a case name the words that its skill is about.

**Why.** `/ddt:implement-skills-eval` contains one of these words, and its files contain others.

## The sessions on this branch

**Requirement.** On this branch, only the six cases of `ddt` run, with `--case`. The skills of `df` run only the unit tests.

**Why.** The runner compares paths, so it counts all the skills of `df` as changed, but no instruction in them is different.

**Requirement.** The six cases run in Claude Code. In Grok Build, one case runs once, to show that the runner can start a session there, load the plugin, and read the cost. It counts in the same budget.
