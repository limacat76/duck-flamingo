# Evals

The evals show whether a change to a skill breaks its behavior. Each eval is a real session in which an agent uses the skill, so it costs money. This page says when to run them, how much they can cost, and when to stop.

## When to run the evals

| Your change | What you run |
|---|---|
| A new skill, or a different behavior | [The steps](#the-steps) below, which start from the cases |
| A typo, a link, a renamed heading, or another edit that changes no instruction | Only `python3 -m unittest discover -s tests`. Say in your report that you ran no evals, and why |

The repository has two plugins, `df` and `ddt`. A round belongs to one of them, so a change to `ddt` does not make the saved runs of `df` useless. When the cases of both run, there is one round for each, and one budget for the branch.

Only the skills that changed are tested. A skill changed when a file in its directory differs from the commit where the branch left `main`, uncommitted changes included. When `df-mode` or `df-dialogue-mode` changes, only the cases of that mode run, not the ones of the commands that read it.

A change in `plugins/df/scripts/` selects no case. The unit tests in `tests/df/` cover the scripts. If the change can affect a session, name the cases of the skills that use the script, with `--case`.

Each harness runs its own evals, on the model and the effort that [`evals/config.py`](../../evals/config.py) gives it:

| Harness | Model | Effort |
|---|---|---|
| Claude Code | `sonnet` | `medium` |
| Grok Build | `grok-4.7[fast=false,context=256k]` | `medium` |

On Claude Code the evals run only on Sonnet. Opus is expected to perform better, at a higher cost.

`df` and `ddt` are skills for Sonnet and the models above it. Do not change the text of a skill to correct a failure on Haiku.

### The two harnesses

A result from one harness says little about the other, because each one loads different files and has different models. Run the evals in the harness where you work, and do not report its results as results of the other one.

| | Claude Code | Grok Build |
|---|---|---|
| Command | `python3 evals/run.py` | `python3 evals/run.py --harness grok-build` |
| What a session loads | The frozen plugin and the settings of the starting project | The same, in a temporary home that has only the login of the user |
| What stops a long session | An amount in dollars | A number of turns |
| Cost | What the harness reports | What the harness reports, or the estimated cost of a run if it reports none |

In any other harness, run the unit tests, and say in your report that no evals ran.

## Commands

```text
python3 evals/run.py                     pilot of the skills that changed
python3 evals/run.py --full              complete the round, up to three runs for each case
python3 evals/run.py --case <name>       only this case, also for a skill that did not change
python3 evals/run.py --rescore <round>   run the checks again on saved runs, without sessions
python3 evals/run.py --harness <name>    `claude-code`, the default, or `grok-build`
python3 evals/run.py --budget <usd>      raise the budget, after the user agrees
```

You can repeat `--case`, and combine it with `--full`.

The runner saves each round in `ddt-evals/<plugin>-<hash>/`. The hash comes from the text of the skills of that plugin, so the pilot and the full round of one text share a directory. Git ignores `ddt-evals/`. Do not delete it while you work on the branch, because the runner reads from there what the branch has spent and which runs are complete.

If a case already has all its runs on the same text, the runner starts nothing.

## The steps

A round is the runs of the cases of one plugin on one text of its skills.

1. Add or change the case, and run it once with `--case` before you edit the skill. It has to fail. If it passes, the case does not show the change, so fix the case.
2. Change the skill.
3. Run the pilot, which is one run for each case. Read every reply in the saved runs, to find errors in the checks as well as in the skill.
4. Complete the round with `--full`. The pilot runs count.
5. If the round does not pass, read the failed runs. Make one edit for the cause they share, and start a new round. If the last edit looks worse, go back to the text that you tested before.
6. Report the result of each case, every failed run, the cost, and any change you made after the last round.

## When a round passes

- A case passes when at least two of its three runs pass. A round passes when all its cases pass.
- Do not change this threshold after the first session of a round. Without a fixed threshold, every failure asks for another edit. If all nine runs had to pass, a skill that is right 95% of the time would fail about 37% of the rounds. With two out of three, it fails about 2% of them.
- Report a failed run in a round that passes. Do not edit the skill for it.
- When two texts both pass, a difference of one or two runs is inconclusive. Keep the text that is already tested, or the shorter one if both are.
- When a check is wrong, fix it and run `--rescore`. It costs nothing. Say in your report which check you changed.

## Budget and when to ask

The budget is $5 for each branch, in list prices. It is a limit on usage, also when the plan of the user has a fixed price: without it, the evals can use up the limits of the plan. A run costs about $0.15, so a round of three cases costs about $1.30. The runner prints the expected cost before the first session, and refuses a round that would go over the budget. The cost of runs that did not finish counts too.

A skill gets at most two full rounds without a go-ahead from the user. If the second wording fails too, the cause is probably not the wording.

Stop and ask the user before you do one of these things:

| Before | What you show |
|---|---|
| You go over the budget | What you spent, what you want to run, and the expected cost |
| You start a third round for the same skill | The failed runs of both rounds, and what you think the cause is |
| You change what a case expects, after a run failed it | The reply, the check, and the new expectation |
| You start again after a usage limit | Which runs are missing |

In every other case, continue without asking. These rules apply even when a design or a mode tells you not to ask.

After a usage limit or an API error, the runner starts no more sessions. The runs that did not finish count neither as passed nor as failed, and the same command later runs only those.

## How to write a case

Each skill starts with three cases. The first one is the normal use. In the other two, the skill has to hold back, ask, or handle an exception, because most rules in the skills say what not to do. Three cases should be enough. The design of a more complex skill can propose another one.

The cases of a skill are in `evals/<plugin>/<skill>.py`. A case has these parts:

| Part | Content |
|---|---|
| `name` | A name that no other case has |
| `prepare` | A function that creates the starting project and returns the directory of the session. It starts from the `todo.py` in `evals/project.py`. Each session has a temporary directory in place of `~/.duck-flamingo/`: `home_of` in `evals/case.py` returns it, and the checks read its files in `state.home` |
| `messages` | What the user writes, in order, in one session |
| `check` | A function that receives the run and returns the failed checks, in plain words |
| `words` | Only for a skill that is about evals or tests, such as the ones of `ddt`: the telltale words that the case may use |

- Write the messages, the directories, and the files as a real user would. Words such as `eval`, `test`, `case`, or `score` can tell the agent that it is being tested. A unit test looks for them.
- Take a situation from real work, but write it again for `todo.py`. Real sessions contain private text.
- `df-mode` and `df-dialogue-mode` show their rules only inside a command, so test them through the commands that read them.
- Check files, commits, worktrees, and what a reply contains. Accept every wording that follows the skill.
- Include at least one check that fails when the agent does nothing. The unit tests run every case on empty replies and expect a failure.
- Finish the checks before the first session of a round.

What code cannot check, such as whether a question is useful, you read in the replies and report.

### An error in a check, or a new expectation

When a run fails a check, compare the reply with the text of the skill:

- If the reply follows the skill, the check has an error. Fix the check.
- If the reply does not follow the skill, the check is right. Fix the skill, or [ask the user](#budget-and-when-to-ask) if you think that the case should expect something else.

## The files that are the same as the template

`/ddt:implement-skills-eval` copies this process into other repositories, from `plugins/ddt/skills/implement-skills-eval/template/`. These files are identical to the ones in the template:

- `evals/run.py`
- `evals/case.py`
- `evals/harnesses.py`
- `tests/test_evals.py`

When you change one, copy it to the template in the same commit. `tests/ddt/test_template.py` compares them, and also compares "When a round passes" and "Budget and when to ask" on this page with the `EVALS.md` of the template. What is specific to this repository is in `evals/config.py` and `evals/project.py`.
