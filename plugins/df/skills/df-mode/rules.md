# Rules in a design

Read this file only when the rules are on. [rule.md](../df-rules/rule.md) says how a rule is written, where it is, and which script writes it. Read it before you write or change one.

During a design, a new rule goes in `rules/` in the design directory. The rules of a dive go in the `rules/` of the main design. A rule in `rules/` ends with the design, and the user decides at the end which one to keep.

If the user says for whom a rule is, such as "this is for everyone" or "only for me", the rule still goes in `rules/`. Add the level to the second [line for the implementer](#the-lines-for-the-implementer), such as "The user wants SHOP-4 in the shared level."

## Before you write a proposal or a question

Run `rules.py list` and read the file names. Leave out of the design what a rule already refused. Open a rule only if its keywords are about the request, or to change it.

The text of a refusal is only in the rule. The documents of the design say only what to do.

## What creates a rule

A reason of the user becomes a rule when both points are true:

- It says who or what breaks. The user named this damage, not you.
- A later pull request can cause the damage without noticing it.

If the user asks for a rule, write it. Keep the rules few. When in doubt, the reason stays in the design, with the tag Why.

These reasons create a rule:

| The user says | Type | Rule |
|---|---|---|
| "The accounting office imports the CSV every Monday. If the columns change, the invoices stop" | why | The CSV that `todo.py export` writes has the columns `text` and `done`, in this order |
| "No cache, with two terminals open I would see two different lists" | why not | Every command of `todo.py` that shows the tasks shows the ones saved at that moment |
| "Add due dates, but `todo.py` without arguments stays as it is: Gertie has a script that reads those lines" | why | `todo.py` without arguments prints one line for each task: the number, `x` or a space, the text |

These do not:

| The user says | What happens |
|---|---|
| "No database, period" | A question in `open-questions.md` proposes the rule "The tasks stay in `tasks.json`", and asks if there is a reason |
| "Export to CSV, so I can open the tasks in a spreadsheet" | The reason stays in the design: it says what the feature is for |
| "Call the command `done`, it is shorter" | The reason stays in the design: it is a preference |
| "Not now, we will talk about it" | It is a handoff |
| "No, print it on the screen and not in a file" | The new requirement says everything |
| "ok" under a proposal, with a reason of yours or without one | The proposal becomes a requirement. Your reason stays in the design |
| "This time, let another agent try the export too" | You do it once |

If the user has to choose, such as between a wide and a narrower rule, write the question in `open-questions.md` with the complete rule as the proposal. Create the rule after the answer.

## When a request or a feedback contradicts a rule

The user may not remember the rule. Do not change the rule, and do not write the request as a requirement. Write a question in `open-questions.md`, with the tag Conflict that names the rule and says where the two disagree. If you can, add a proposal that respects the rule:

```markdown
## 1. A column with the priority in the CSV

The export also has the column `priority`, after `done`.

**Conflict.** SHOP-1 says that the CSV of `todo.py export` has the columns `text` and `done`, because the accounting office imports the file every Monday.

**Proposal.** The column `priority` appears only with the option `--priority`.
```

| The user answers | What changes |
|---|---|
| Remove the rule | Delete the rule. The request becomes a requirement |
| Accept the alternative | The proposal becomes a requirement. The rule stays |
| Drop the request | Delete the question. The rule stays |
| Rewrite the rule | Change the rule. The request becomes a requirement |

Change or delete a rule at once, without this question, only in two situations: the user names the rule, such as "delete SHOP-2", or says that the reason is gone, such as "the accounting office does not import the CSV any more".

## The lines for the implementer

Add these points to the section for the implementer in the main `README.md`, in the language of the documents and with the names of the directories in this project. Write the personal one with `~` when it is in the home of the user:

1. "Do not read the rules before the end of the implementation. If a choice looks strange or something seems to be missing, look for the reason in the file names of the rules, in `df-docs/rules/`, `.duck-flamingo/rules/`, and `~/.duck-flamingo/rules/shop/`. Open only the file that answers your question, and name its code in your answer."
2. "Before you remove `df-docs/` and open the pull request, run `/df:df-grade` and ask the user which rules to keep and where. Propose to keep at most the most important one."

If `rules.py setup` says that the review is off on this machine, the second point is: "Before you remove `df-docs/` and open the pull request, ask the user which rules of `df-docs/rules/` to keep and where. Propose to keep at most the most important one. `/df:df-rules` moves it."

## Summary and commit

- In the summary in the chat, list the rules that you created, changed, and deleted, each complete and in one line, so that the user can correct one that you misunderstood.
- The commit of the design also contains the rules that you changed in `rules/` and in `.duck-flamingo/`. For `~/.duck-flamingo/`, see [Commits](../df-rules/rule.md#commits).
