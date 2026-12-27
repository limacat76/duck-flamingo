# Sessions that cost money

Both skills of `ddt` start agent sessions: `/ddt:skills-audit` for its [ablation](ablation.md), and `/ddt:implement-skills-eval` for the [cases](implement-skills-eval.md#4-show-that-the-cases-work). These rules apply to both.

## The user says yes first

**Requirement.** Before the first session, a skill does these steps in this order:

1. Research: it reads the repository, and finds the tasks or the cases, and the [baseline model](#the-baseline-model).
2. Calculation: it multiplies the number of sessions by the cost of one session.
3. Estimate: it shows the sessions, the model, and the estimated cost.
4. Answer: it waits, and starts the sessions only after the user says yes.

**Why.** On a paid plan, such as Claude Pro, the sessions use the limits of the plan. Evals without an end leave the user with no usage for other work.

**Requirement.** After the yes, the budget of $5 for each branch limits the evals that agents run later. It is a limit on usage, in list prices, also when the plan of the user has a fixed price.

**Requirement.** The cost of one session comes from the saved sessions of the repository on the same model. If there are none, the skill calculates it from the list price of the model and the size of the text and of the task. The estimate says which of the two it uses.

## The baseline model

**Requirement.** The skill finds the model that the repository uses as the baseline for its regressions. For example, this repository uses Sonnet, and another one can use Haiku. If the skill finds none, it asks the user.

**Requirement.** The skill looks in the configuration of the evals, the root instructions and the documents for developers, the CI, and the project settings of the harness, in this order. The estimate says where the model comes from.

**Requirement.** When the skill has to ask in Claude Code, it proposes `sonnet` with `medium` effort, and `opus` as the judge of the ablation.

**Requirement.** In a harness with other models, the skill reads the list of models, for example with `grok models`. It proposes the default model of the harness with `medium` effort, and as the judge the most capable other model in the list.

**Requirement.** The question about the model is in the same message as the estimate, which uses the proposed model. The user answers once.

## Harnesses

**Requirement.** The sessions run in the harness where the user runs the skill, Claude Code or Grok Build.

**Why.** Each harness loads different files and has different models, so a result from one says little about the other.

**Requirement.** The scripts start the sessions in this way:

| | Claude Code | Grok Build |
|---|---|---|
| Command | `claude -p` | `grok -p` |
| Only the settings of the repository | `--setting-sources project --strict-mcp-config` | A temporary `HOME` and `GROK_HOME`, with the login of the user and with the temporary repository as a trusted folder |
| Tool calls and cost | `--output-format stream-json` | `--output-format streaming-json` |
| Limit for one session | `--max-budget-usd` | `--max-turns` |

**Requirement.** In Grok Build, the script also adds up the cost after each session, and starts no more sessions when the total reaches the maximum cost. If a session reports no cost, the script counts the estimated one.

**Why.** Grok Build reports the cost of a session in dollars, but it has no option that stops a session at an amount. The usage limit of the plan still applies.

**Requirement.** In any other harness, the skills do the steps that need no sessions, and say that no sessions ran.
