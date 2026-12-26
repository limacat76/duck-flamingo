# Evals and documentation

## Evals

**Requirement.** The cases `mode-asks-for-fix`, `mode-asks-for-implementation`, and `dive-wrong-branch` pass without a change in what they expect.

**Requirement.** The case `dive-named` gets one more check: the last reply contains the branch of the dive and the path of its worktree. It is the check for [the last reply](last-reply.md), and it needs no new case.

**Requirement.** The three cases already failed on the current text of the skills, so the implementer does not run them again before the edit.

**Requirement.** The implementer runs `dive-named` once with the new check before the edit. If it passes, the check stays as it is. The run costs about $0.15.

**Why.** `docs/architecture/EVALS.md` asks for a run that fails before the edit, but an incomplete last reply does not have to appear in every run. A pass does not show that the check is wrong.

A round has the 6 cases of `df-mode` and `df-dive`. It costs about $0.77 for the pilot and $2.32 in total. Two rounds and the run of `dive-named` before the edit cost about $4.78, which leaves little of the $5 for the branch.

## Documentation

**Requirement.** `docs/usage.md` changes in two places:

| Section | What it says |
|---|---|
| "Start the implementation" | If you ask for the implementation in the chat of the design, the agent suggests a new chat and waits. To stay, say "implement it here" |
| "`/df:df-dive`: specify one part better" | If the work is on another branch, the agent names that branch, proposes to start the dive there, and waits for your answer |

**Requirement.** In `docs/architecture/EVALS.md`, the link to `evals/harnesses.py` becomes `../../evals/harnesses.py`, because the current one is broken.

**Requirement.** The version of the plugin becomes 0.4.3 in `.claude-plugin/plugin.json` and `.grok-plugin/plugin.json`.
