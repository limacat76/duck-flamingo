# Rounds, budget, and stop rules

A round is the runs of the three cases of a skill on one frozen text.

## The steps

**Requirement.** The process keeps these practices: a pilot before the full round, reading the failures before an edit, going back to the tested text when the last edit looks worse, and reporting failures and untested changes openly.

**Requirement.** A change of behavior follows these steps:

1. Add or change the case, and run it once on the text that has not changed. It has to fail. If it passes, the case does not show the change, so fix the case.
2. Change the skill.
3. Run the pilot: one run for each of the three cases. Read every reply, to find errors in the checks as well as in the skill.
4. Complete the round, up to three runs for each case. The pilot runs count.
5. If the round does not pass, read the failed runs, make one edit for the cause they share, and start a new round.
6. Report the result for each case, every failed run, the cost, and any change made after the last round.

**Requirement.** An edit that does not change behavior, such as a typo, a link, or a renamed heading, runs only the unit tests. The agent says in its report that it ran no evals and why.

**Why.** A session costs money and time, and it cannot show a difference for an edit that changes no instruction.

## When a round passes

**Requirement.** A case passes when at least two of its three runs pass. A round passes when all three cases pass. This threshold does not change after the first session of a round.

**Why.** If all nine runs had to pass, a skill that is right 95% of the time would fail about 37% of the rounds. With two out of three for each case, it fails about 2% of them, and a skill that is right half of the time still fails about 88%.

**Requirement.** A failed run in a round that passes is reported, and does not lead to an edit.

**Requirement.** When two texts both pass, a difference of one or two runs is inconclusive. Keep the text that is already tested, or the shorter one if both are.

**Requirement.** An error in a check is fixed and the saved runs are scored again, without new sessions. The report says which check changed.

## Budget

**Requirement.** The budget is $5 for each branch, in the list prices that Claude Code reports. A run costs about $0.15 on Sonnet at `medium` effort, so a round of nine runs costs about $1.30, and the budget covers about three rounds.

**Requirement.** On the branch that adds the evals, each of the 30 cases runs once on the current skills, to show that the cases work. This costs about $4.40, and the budget of that branch is $8. A failure that comes from a skill is reported and not fixed.

**Why.** No skill changes on that branch, so no case would run. The cost is paid once.

**Requirement.** The three cases of a skill get at most two full rounds without a go-ahead from the user.

**Why.** If the second wording fails too, the cause is probably not the wording.

## When the agent stops and asks

**Requirement.** The agent stops and asks the user before it does one of these things:

| Before | What the agent shows |
|---|---|
| It goes over the budget | What it spent, what it wants to run, and the expected cost |
| It starts a third round for the same skill | The failed runs of both rounds, and what it thinks the cause is |
| It changes what a case expects, after a run failed it | The reply, the check, and the new expectation |
| It starts again after a usage limit | Which runs are missing |

In every other case the agent continues without asking.

**Why.** The implementer section of a design says not to stop and ask, and some agent modes start evals without asking. Without an exception, nothing ends a loop of edits and rounds.
