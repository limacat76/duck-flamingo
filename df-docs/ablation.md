# The ablation of skills-audit

The ablation gives the same tasks to agents that read different amounts of text, and compares the results.

## Tasks

**Requirement.** The skill chooses one or two representative real tasks from the repository. Each has an objective rubric and stress tests.

**Requirement.** The rubric gives 10 points. The probe tests decide a part of them, and the judge decides the rest. The task says how many points each part has.

**Requirement.** The skill takes the tasks from the git history or from the open issues, and writes the request as a user would.

## Conditions

**Requirement.** Three conditions differ only in the text under test:

| Condition | Text |
|---|---|
| A | All the current instructions and skills |
| B | Only the instructions about the domain |
| C | Only the [minimal root instructions](#the-minimal-root-instructions), with no skills and no other documents |

**Requirement.** The ablation judges only the text that agents read when they work on the repository, without the [skills that the repository ships](skills-audit.md#1-inventory).

**Requirement.** "Current" is the text that is left after step 2 of the [audit](skills-audit.md#2-enforce-and-prune). An instruction is about the domain when it explains the product, its terms, or its data. An instruction about how to work is in A only, except the commands in C. C is part of B, and B is part of A.

**Requirement.** When the user [names files or directories](skills-audit.md), the text outside them is the same in all three conditions.

**Requirement.** When two conditions have the same text, the skill runs only one of them.

**Requirement.** Each condition runs three times for each task, in new and isolated sessions, on clean commits.

**Requirement.** Each session works in a new temporary repository with one commit, outside the project. The path and the commit message do not name the condition. The copy does not contain `.skills-audit/`.

**Why.** In a worktree of the project, a session can read the deleted text in the git history or on another branch.

### The minimal root instructions

**Requirement.** C contains one line that says what the repository is, the commands that build and test it, and the rules about [security, data loss, or money](skills-audit.md#2-enforce-and-prune). These lines are in all three conditions, and they always stay. All the other text of the root instructions is in A, and also in B if it is about the domain.

## The prune rule

**Requirement.** The skill registers the prune rule before the first session. It drops the larger set of text, unless its median is at least 2 points higher than the median of the smaller set.

**Requirement.** The skill commits `tasks/` and `rule.json` before the first session. The rule does not change after that commit.

**Requirement.** The rule compares B with C first, and then A with the set that won. With two tasks, the larger set stays if it wins by 2 points in at least one task, and loses by 2 points in none.

**Why.** Many instructions serve only one kind of work, and a median over both tasks hides them.

**Proposal.** The rules about [security, data loss, or money](skills-audit.md#2-enforce-and-prune) stay out of the prune rule. This depends on the first [open question](open-questions.md).

**Proposal.** The sessions of C run first. A task counts only if the median of C is at most 8 points. If no task counts, the ablation is inconclusive: the skill starts no more sessions, the remaining text stays, and the report says so.

**Why.** The rubric has 10 points. When C has more than 8, the larger set cannot win by 2 points, so the rule always deletes it.

## Sessions

**Requirement.** The sessions run on the [baseline model](sessions.md#the-baseline-model) of the repository. `rule.json` holds the harness, the model, the effort, and the judge.

**Requirement.** Each session loads the settings of its repository, and no user settings, plugins, or MCP servers.

**Requirement.** Before the first session, the skill shows the tasks, the prune rule, the models, the number of sessions, the estimated cost, and the maximum cost, and [waits for the yes](sessions.md#the-user-says-yes-first) of the user. Two tasks need 18 sessions and 18 replies from the judge.

**Why.** The sessions are the only step that spends money, and the user knows best whether the tasks are representative.

**Requirement.** In Claude Code, the script gives each session a cost limit with `--max-budget-usd`, and the maximum cost is the sum of these limits. [Harnesses](sessions.md#harnesses) says how the limit works in Grok Build. After a usage limit or an API error, it starts no more sessions. The same command later runs only the missing ones.

## Leaks

**Requirement.** The skill reads the transcripts and separates the files that a session opened from the text that was only in its system prompt.

**Requirement.** The script makes the list from the tool calls. A session that read a file outside its repository is not valid, and the script runs it again once.

## Grades

**Requirement.** The grades come from automated probe tests and from a separate judge model. The judge sees only the diff and the built artifacts, without branch names, hashes, and notes.

**Requirement.** The judge grades one diff at a time, in random order and with a neutral label. The script joins the labels to the conditions after the last grade.

**Requirement.** The scorecard shows, for each task and condition, the three scores, the median, the probe tests that passed, the bytes of text, and the cost.
