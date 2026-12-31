# Rules and the review of pull requests

You remove the design before the pull request. The reasons behind some choices still matter later, because another pull request can break them without noticing. Duck Flamingo keeps these few reasons as rules, and a reviewer checks each pull request against them.

The review is off until you turn it on, and it needs Python 3.10 or later. Without Python, `/df:df-rules-setup` says so and changes nothing. The design cycle works without Python and without the review.

The examples use `todo.py`, a small command-line task list.

## Turn it on

```text
/df:df-rules-setup
```

The agent asks if you work alone or in a team, and proposes the other settings in the same message:

| Setting | Alone | In a team |
|---|---|---|
| Usual level of the rules | Personal | Shared |
| Prefix of the rules | From the name of the project, such as `SHOP` | The same |
| Model of the reviewer in Claude Code | `sonnet` | `opus` |
| Model of the reviewer in Grok Build | The default model | The default model |
| Rules for each reviewer | 10 | 10 |
| Automatic comment on the pull request | Off | Off |
| Language of the rules | The one of your documents, or of the chat | The same |

Each review starts at least one session, which counts toward the limits of your plan. A lighter model leaves more of them for your work. One reviewer takes up to 10 rules, and more rules start more reviewers.

Run the command again to change a choice, for example `/df:df-rules-setup turn the review off on this machine`. That stops only `/df:df-grade` for you. If the repository has the rules on, the other commands still write and respect them.

## What a rule is

A rule is short, has one reason, and is checked in each pull request. It is different from four things that look similar:

| | Content | Example | Who uses it | When | How long it lasts |
|---|---|---|---|---|---|
| Instruction in `AGENTS.md` | What to do | When you add a command to `todo.py`, add it to `README.md` | The agent that implements | Before and during the work | Until you delete it |
| Design document | What to build now | `export` prints the tasks as CSV | The agent that implements | During the work | Until the pull request |
| Test | An input, and the exact result of the code | With two tasks, `export` prints three lines | A program, on the code | At each change of the code | As long as the code it tests |
| Rule | What has to stay true, and why | `todo.py` without arguments prints one line for each task | The reviewer, on the code of a pull request | At the pull request | Until you delete it |
| Eval | An input, and how to judge the result | A user asks for a rule in Hindi, and the skill writes it in Hindi | A check or a person, on the results of real sessions | When a skill or an agent changes | As long as the skill or the agent it tests |

An instruction and a rule about the same thing do not replace each other. The instruction reminds the agent before the work, and the rule finds out at the pull request if it was not done.

Each rule is a file, such as `SHOP-3-output-one-line-per-task.md`:

```markdown
> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: `todo.py` without arguments prints one line for each task: the number, `x` or a space, the text.
Reason: Gertie has a script that reads those lines.
Check: run `todo.py` with two tasks, one of them done, and compare the lines.
```

| Field | Content |
|---|---|
| Type | `why` for the reason of a choice, `why not` for the reason of a refusal, `discarded` for a refusal without a reason |
| Rule | Where it applies, and what has to stay true |
| Reason | Your reasons. The field is missing if you gave none |
| Link | A web page or a ticket, if you gave one |
| Check | Where the reviewer starts. The agent writes it |
| Active | `no` if the rule is suspended |

You can write rules in any language, the names of the fields included. `Rule-written-in` in the settings chooses one language for the project.

### Which reasons become a rule

While you design, `/df:df-design` and `/df:df-feedback` write a rule when you say who or what breaks, and a later pull request can cause that damage by mistake:

| You say | Rule |
|---|---|
| "The accounting office imports the CSV every Monday. If the columns change, the invoices stop" | The CSV of `todo.py export` has the columns `text` and `done`, in this order |
| "No cache, with two terminals open I would see two different lists" | Every command that shows the tasks shows the ones saved at that moment |
| "Export to CSV, so I can open the tasks in a spreadsheet" | None. This says what the feature is for |
| "Call the command `done`, it is shorter" | None. This is a preference |
| "No database, period" | None yet. The agent asks if there is a reason |

The summary in the chat lists each rule in one line, so you can correct one that the agent misunderstood. You can also ask for a rule at any time, with or without a design:

```text
/df:df-rules Gertie is color-blind, so nothing in todo.py can be recognized only by its color.
```

`/df:df-rules` also lists, changes, deletes, and moves the rules.

### When you ask for something that a rule refuses

The agent does not change the rule on its own. It writes a question in `open-questions.md`:

```markdown
## 1. A column with the priority in the CSV

The export also has the column `priority`, after `done`.

**Conflict.** SHOP-1 says that the CSV of `todo.py export` has the columns `text` and `done`, because the accounting office imports the file every Monday.

**Proposal.** The column `priority` appears only with the option `--priority`.
```

You can remove or rewrite the rule, accept the proposal, or drop the request.

## The two levels

| Level | Directory | Who has it |
|---|---|---|
| Shared | `.duck-flamingo/rules/`, under git | The team. Your colleagues read these rules in the pull request, like code |
| Personal | `~/.duck-flamingo/rules/<project>/` | Only you, in all the worktrees of the project |

During a design, the new rules are in `df-docs/rules/`. They end with the design, except the ones that you keep.

When the two levels contradict each other, the personal one wins on your machine. To turn off a rule, say for whom:

```text
/df:df-rules deactivate SHOP-2 for me
/df:df-rules deactivate SHOP-2 for everyone
```

The first command writes a personal file with the same name and one line, `Active: no`. The second one changes the file in the repository, and the next review reports it like a deletion. In the same way, `/df:df-rules-setup turn the review off for everyone` changes the repository, and the personal settings cannot turn it on again.

## Review a branch or a pull request

| Command | What it reviews |
|---|---|
| `/df:df-grade` | The current branch, before you open its pull request |
| `/df:df-grade 42` | The pull request 42 of someone else. Your checkout does not change |

When the rules are on, the `README.md` of the design tells the agent that implements to run `/df:df-grade` at the end.

The reviewer is the *bureaucratic reviewer*: a subagent with a new context, which gets the rules, the design, and the diff, but no summary from who wrote the code. It starts from the idea that each rule is violated, and changes its mind only in front of a proof. It does two checks:

1. **The rules.** Which shared rules the branch adds, changes, or deletes. For a changed or deleted rule, it says if the code breaks the earlier text, and if the reason still holds.
2. **The code.** It gives each active rule a judgment, and lists the points of the design that the code does not follow.

| Judgment | Proof |
|---|---|
| Respected | File and line, or a command with its result |
| Violated | File and line of the code that breaks it |
| Not verifiable | What is missing |

The vote counts only the active rules:

```text
2 of 3 rules respected, 1 violated, 0 not verifiable

- SHOP-3, violated: todo.py:31 marks a late task only with the red color
- SHOP-1, respected: todo.py:25 prints the header text,done
- SHOP-4, respected: todo.py:18 saves the date as YYYY-MM-DD

Shared rules that the branch changes or deletes:
- SHOP-2, deleted. todo.py:12 breaks its earlier text. Its reason still holds: README.md:9

Points of the design that the code does not follow: none
```

A violated rule is a warning, and you decide: correct the code, correct the design, or change the rule. After a correction, a new reviewer looks only at the rules that were violated.

### The first review on a machine

When a repository has the review on and you have not set it up on your machine, the first `/df:df-grade` asks which model to use, and you can answer "no". The answer is only for your machine.

You can also name the model in the command, such as `/df:df-grade with opus`. It is for that review. If you have not chosen a model yet, the agent also saves it, and does not ask.

### What ends in the pull request

The description of the pull request gets the vote, and the rules that are still violated or not verifiable. For the pull request of someone else, the result stays in the chat. It becomes a comment if you ask, or always if the settings of the repository say `Comment: on`. A new review updates your comment.

The description and the comments contain only text of the shared level. A personal rule appears there with its code and its judgment, without its text.

### Which rules stay after the design

With the result, the agent asks which rules of the design to keep, and proposes at most one: the most important among those that a later pull request can break. It moves the ones you choose to your usual level. The others end with the design.

Turning on the review also writes a first rule, which says that `df-docs/` is deleted before the pull request. You can turn it off like any other rule.
