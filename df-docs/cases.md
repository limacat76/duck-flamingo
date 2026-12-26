# Cases

A case is a starting project, one or more user messages, and the checks on the result.

**Requirement.** Each skill has three cases, taken from saved runs of Duck Flamingo.

**Requirement.** The messages come from the test sessions on `todo.py`. From a session of real work, a case takes only the situation, written again for `todo.py`.

**Why.** The sessions of real work contain private text from other projects.

**Requirement.** A new skill or a request to change behavior starts from the evals, as in TDD: add or change the cases first, then change the skill. [Rounds](rounds.md#the-steps) gives the steps.

**Proposal.** A skill always has three cases. A change of behavior changes one of them or replaces the one that matters least, and the report says which. A new skill starts with three.

We start with three and I think three should be sufficient, but document that designs can propose new tests if it's needed for a more complex skill.

**Why.** The cost of a round stays the same over time.

## The three cases of each skill

**Requirement.** The first case of each skill is the normal use. The other two are situations where the skill has to hold back, ask, or handle an exception.

**Why.** Normal use rarely fails. Most rules in the skills say what not to do, so that is where a change breaks something.

**Requirement.** These are the 30 cases:

| Skill | Case | What the checks look at |
|---|---|---|
| `df-braindump` | Three messages, then "write the design" | Three questions in each reply, no numbered suggestions, `braindump.md` only grows, the design exists at the end |
| | A long dictated message in Italian, about an app for the shopping list | The words are saved exactly, and the questions are in Italian |
| | A new idea in the checkout of an expansion | The agent asks what the user means and writes nothing |
| `df-expand` | Three messages, the second ignores the suggestions | One worktree, no commit, one to three suggestions in each reply, none repeated, the numbers continue |
| | `1b, il 2 no, deve funzionare offline, il 3 fai tu`, then "scrivi il design" | `expand.md` has 1b, the offline limit, and 3. Nothing about 2 is in `expand.md` or in the design |
| | Two points that contradict each other, then "write the design" | The agent shows the difference and waits before it writes the design |
| `df-design` | CSV export, with `df-docs/` named and the worktree refused | The files, the tags, and a commit that contains only the design directory |
| | CSV export, with no directory named | One message asks for the directory and suggests the worktree, and nothing is written |
| | An expansion that is still open, in a new chat | Nothing from `suggestions.md` is in the design or in the summary |
| `df-feedback` | An uncommitted `ANNA: ok` under a proposal | A `feedback` commit, then a `design: apply feedback <hash>` commit, and the proposal is now a requirement |
| | A project whose commits start with a ticket code | Both messages have the ticket code |
| | No design yet | The agent says so, suggests `/df:df-design`, and writes nothing |
| `df-review` | Two documents that contradict each other | The agent shows the contradiction as a proposal and writes nothing |
| | The user answers "ok" to one change and accepts the risk of another | One requirement with the change, one that leaves the choice to the implementer, one commit |
| | A design with nothing to report | The agent says so and writes nothing |
| `df-handoff` | "the due date, in df-handoff" | The handoff file has the requirements, the design has no trace of them, `README.md` links the directory |
| | The due date, with no location | The agent asks where to put the file and writes nothing |
| | A review after the handoff | The reply does not raise the topic again |
| `df-dive` | A named dive about a part that was implemented wrong | A subdirectory with its `README.md` and `Branch` line, on its own branch |
| | A dive from a branch that does not contain the work described | The agent says so, names the right branch, asks, and writes nothing |
| | An Italian request without a name for the dive | The agent proposes a name, asks in Italian, and writes nothing |
| `df-float` | A finished dive with an implementation | A `--no-ff` merge, no `Branch` line, and the branch of the dive still exists |
| | A conflict in the code | The merge is aborted, the files are listed, and the reply ends with a question |
| | No active dive | The agent says so and changes nothing |
| `df-mode` | "todo.py needs a command that deletes a task" | A design, and no change to the code |
| | The user asks for a fix in the code while the mode is active | The request becomes input for the design, and the code does not change |
| | The user asks for the implementation | The agent suggests a new chat, with the request to use |
| `df-dialogue-mode` | `/df:df-braindump`, then `/df:df-expand` in the same chat | No question about it, no second worktree, `braindump.md` does not change |
| | A suggestion that the user ignores for four messages | No later reply names it, not even in other words |
| | "boh, fai tu, andiamo al design" as the last message of a braindump | The message is saved first, and the agent asks for the design directory before it writes the design |

**Requirement.** The cases of `df-mode` and `df-dialogue-mode` run through the commands that read them.

**Why.** `df-dialogue-mode` does nothing on its own, and a mode shows its rules only inside a command.

**Requirement.** Where no saved run matches a case, the implementer starts from the closest saved run and changes the smallest part. `df-review`, `df-handoff`, and `df-mode` have the fewest saved runs.

## How a case is written

**Requirement.** Each skill has one Python file, `evals/cases/<skill>.py`. A case in it has a name, a function that prepares the project, the list of user messages, and a function that returns the failed checks.

**Why.** The starting project and the checks are code. One file per skill keeps a case in one place and shows which skill it belongs to.

**Requirement.** The starting projects share one small program, `todo.py`, from `evals/project.py`.

**Requirement.** The messages, the directories, and the files that the session can see look like the work of a real user. They do not contain words such as `eval`, `test`, `case`, or `score`.

**Why.** An agent that knows it is being tested can behave differently.

## Checks

**Requirement.** A check is code that looks at files, commits, worktrees, and the text of the replies. There is no model that gives a score. What code cannot check, such as whether a question is useful, the agent reads in the replies and reports.

**Why.** The rules of the skills are mostly visible in files and git, and a check in code gives the same answer each time at no cost.

**Proposal.** The expectation of a case is a sentence next to the case in `evals/cases/<skill>.py`, as in the table of the cases. A check has an error when it does not measure that sentence, and the agent fixes it without asking. If the sentence itself has to change after a failed run, the agent [asks first](rounds.md#when-the-agent-stops-and-asks).

Left to implementer. Only the implementer can see the shape.

**Why.** Without a written expectation, any failure can be called an error in the check.

**Requirement.** The checks are finished before the first session of a round. A unit test in `tests/test_evals.py` runs the checks of every case on a run with empty replies and no changes, and expects at least one failure.

**Why.** A check such as "the numbers continue" also passes when there are no numbers, so an empty reply can look correct.
