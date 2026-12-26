# Runner

**Requirement.** The runner is a custom harness in this repository.

**Requirement.** The runner is `evals/run.py`, in Python with only the standard library, as the existing tests.

```text
python3 evals/run.py                     pilot of the skills that changed
python3 evals/run.py --full              complete the round, up to three runs for each case
python3 evals/run.py --case <name>       only this case, also for a skill that did not change
python3 evals/run.py --rescore <round>   run the checks again on saved runs, without sessions
python3 evals/run.py --harness <name>    use the row of this harness, `claude-code` by default
```

## What it runs

**Requirement.** Only the skills that changed are tested.

**Requirement.** A skill changed when a file in its directory differs from the point where the branch left `main`, uncommitted changes included. `worktree.md` belongs to `df-mode`.

**Requirement.** When `df-mode` or `df-dialogue-mode` changes, only the three cases of that mode run. The commands that read it do not count as changed.

**Requirement.** Each round runs on a frozen copy of the skills.

**Requirement.** The runner copies the plugin into the directory of the round and identifies the copy by a hash of `skills/`. If a case already has all its runs for the same hash, the same version of the case, and the same model and effort, the runner says so and starts nothing.

**Why.** Running the same text again adds cost and no new information.

**Requirement.** The version of a case covers its messages and its starting project, not its checks. When only the checks change, the saved runs stay valid and are [scored again](rounds.md#when-a-round-passes).

**Why.** Otherwise each fix to a check makes the saved runs useless, and the same sessions are paid for again.

## Harnesses

**Requirement.** Each harness runs its own evals, on the model and the effort that this table gives it:

| Harness | Model | Effort |
|---|---|---|
| Claude Code | `sonnet` | `medium` |
| Grok Build | `grok-4.7[fast=false,context=256k]` | `medium` |

**Why.** A skill that works on `medium` is expected to work on `high` too, and on Sonnet `high` costs about 15% more.

**Requirement.** The table is a dictionary in `evals/harnesses.py`. The runner has no option for the model or the effort. It saves the harness, the exact model ID, and the effort with each run.

**Requirement.** The runner starts sessions only for Claude Code. Grok Build has only its row in the table.

**Requirement.** `--harness <name>` chooses the row, and the default is `claude-code`. With `grok-build`, the runner prints the model of the row, says that it cannot start sessions for that harness, and exits with an error.

**Why.** An agent in Grok Build then knows that no evals ran, and does not report the results of another harness as its own.

**Proposal.** In Grok Build, the agent writes the case, changes the skill, and runs the unit tests. It does not use the row of another harness. It reports that the evals have not run, and gives the command to run in Claude Code.

Acceptable risk to leave this uncovered right now and test this stream only on claude code for this PR (requirement).

**Why.** [The steps](rounds.md#the-steps) need sessions, and the runner cannot start them for Grok Build.

## Sessions

**Requirement.** Each run is a new `claude -p` session, in a new temporary repository outside this project. It loads the frozen copy with `--plugin-dir`, and no user settings, other plugins, or MCP servers. The later messages of a case resume the same session.

**Requirement.** Before the sessions start, the runner copies `.claude-plugin/` and `skills/` from the frozen copy to a temporary directory with a neutral name. The sessions load the plugin from there. The copy in `build/eval/<round>/` is the record of the round.

**Why.** Claude Code shows each session the path of the skill, and [that path must not contain words such as `eval`](cases.md#how-a-case-is-written).

**Requirement.** The runner compares `~/.duck-flamingo/` before and after each round, and reports any change as an error.

**Why.** The skills can write `projects.md` there, and the sessions run with the real home directory of the user.

## Cost and limits

**Requirement.** Before the first session, the runner prints the number of sessions, the estimated cost, and what the branch has spent. The estimate uses the average of the saved runs, or $0.15 a run when there are none.

**Requirement.** The runner refuses a round that would go over the [budget](rounds.md#budget). `--budget <usd>` raises it, and the agent uses it only after the user agrees.

**Requirement.** The cost of a run is the cost that the last message of each session reports.

**Why.** The cost of a resumed session already includes the earlier messages. Adding them up counts them twice.

**Requirement.** At the first reply that reports a usage limit or an API error, the runner starts no more sessions. It marks the runs that did not finish as invalid. They count neither as passed nor as failed, and the next command runs only those.

## Output

**Requirement.** The temporary files of the evals go in `build/eval/`, one directory for each round: `build/eval/<round>/`. `.gitignore` contains `build/`.

**Requirement.** The directory of a round holds the frozen copy, one JSON file for each run, and `summary.json`. A run holds the messages, the replies, the tools used, and the files and git state after each message.

**Requirement.** The agent does not delete `build/eval/` while it works on the branch.

**Why.** The runner reads from there what the branch has spent and which runs are already complete.

**Requirement.** In the chat, the runner prints one line for each case, the failed checks, the cost, and the paths of the failed runs. It does not print whole replies.

**Why.** Whole replies fill the context of the agent, and most of them passed.
