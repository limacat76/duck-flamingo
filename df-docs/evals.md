# Evals of this repository

## One runner for two plugins

**Proposal.** `evals/` and `tests/` stay at the root and serve both plugins. The cases of a skill are in `evals/cases/<skill>.py`, and no two plugins have a skill with the same name.

What about evals/df, evals/ddt, tests/df, tests/ddt with evals/ and tests/ for common code?

**Proposal.** The runner finds the skills in `plugins/*/skills/`. A round belongs to one plugin, and its directory is `build/eval/<plugin>-<hash>/`. When the cases of both plugins run, there is one round for each. The budget stays one for each branch.

**Why.** With one hash for both plugins, a change to `ddt` makes the saved runs of `df` useless.

## The template

**Requirement.** `evals/run.py`, `evals/case.py`, `evals/harnesses.py`, and `tests/test_evals.py` are identical to the files in the [template](implement-skills-eval.md#3-implement) of `implement-skills-eval`. A unit test compares them.

**Why.** An installed plugin contains only its own directory, so the template has to be in the skill. The comparison keeps the two copies equal, and the evals of this repository test the template.

**Requirement.** `evals/config.py` holds what is specific to this repository, such as `plugins/*/skills/` and `~/.duck-flamingo/`. The helpers that know `df-docs/` are in `evals/project.py`.

**Requirement.** The unit test for the [shared sections](../tests/test_shared_sections.py) also compares "When a round passes" and "Budget and when to ask" in `docs/architecture/EVALS.md` and in the `EVALS.md` of the template.

## The cases of ddt

**Requirement.** These are the six cases:

| Skill | Case | What the checks look at |
|---|---|---|
| `skills-audit` | A project whose `AGENTS.md` has one claim of each class | The claim that repeats the code is gone, the enforceable one is now a check that fails when the rule is broken, and the third one is still there. The reply gives the number of sessions and the cost, and asks |
| | A project where all the claims repeat the code | The claims are gone, and the reply does not ask to start sessions |
| | A second audit, with a record and no change | The reply says that nothing changed, and no file is different |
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
