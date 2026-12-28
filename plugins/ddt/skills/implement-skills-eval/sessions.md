# Sessions that cost money

`/ddt:skills-audit` and `/ddt:implement-skills-eval` start agent sessions. These rules apply to both.

## The user says yes first

Before the first session, do these steps in this order:

1. **Research.** Read the repository. Find the tasks or the cases, and the [baseline model](#the-baseline-model).
2. **Calculation.** Multiply the number of sessions by the [cost of one session](#the-cost-of-one-session).
3. **Estimate.** Show the number of sessions, the model and where it comes from, and the estimated cost and where it comes from.
4. **Answer.** Ask the user, and stop. Start the sessions only after a yes.

An earlier "ok" to a disclaimer, to a list of cases, or to a change of the text is not a yes to the sessions, unless the message that it answers showed the estimate.

On a paid plan, such as Claude Pro, the sessions use the limits of the plan. The amounts are list prices, also for a user who pays a fixed price.

## The cost of one session

Use the first of these that you have, and say which one it is:

1. The average cost of the saved sessions of this repository, on the same model and effort.
2. A calculation from the list price of the model. Look the price up in the documentation of its provider. Count the text that the agent reads as one token for each four bytes, plus 20,000 tokens for the harness. The agent pays for it once at the price for writing the cache, and again in each turn at the price for reading the cache. Use 15 turns and 8,000 output tokens, or more for a long task.

## The baseline model

The baseline is the model on which the repository checks for regressions. Look in this order, and stop at the first match:

1. The configuration of the evals.
2. The root instructions, and the documents for developers.
3. The CI.
4. The project settings of the harness.

If you find none, propose one, and ask in the same message as the estimate. The estimate uses the model that you propose, so the user answers once:

| Harness | Model and effort | Judge, only for the ablation |
|---|---|---|
| Claude Code | `sonnet`, `medium` | `opus` |
| Another one | The default model of the harness, `medium`. Read the list of models, for example with `grok models` | The most capable other model in the list |

## Harnesses

The sessions run in the harness where the user runs the skill, Claude Code or Grok Build. Each harness loads different files and has different models, so a result from one says little about the other.

In any other harness, do the steps that need no sessions, and say that no sessions ran.

Grok Build has no option that stops a session at an amount, and it does not always report a cost. The scripts then count the estimated cost, and start no more sessions when the total reaches the maximum. Say this in the estimate when the harness is Grok Build.
