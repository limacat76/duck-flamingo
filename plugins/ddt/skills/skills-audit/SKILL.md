---
name: skills-audit
description: Audits the text that agents read in a repository, such as AGENTS.md, skills, rules, and architecture documents. Replaces what a machine can enforce with checks, and measures which of the remaining text helps. Use when the user runs /ddt:skills-audit or asks David's design tools to audit the instructions of a repository.
---

# /ddt:skills-audit

You audit the unstructured text that agents read in a repository. You replace as much of it as possible with code, types, lints, and tests. Then you measure which of the remaining text earns its place in the context.

The user can name files or directories. Then change and delete text only there. Otherwise, audit the whole repository.

`<skill>` below is the directory of this file. Run the script from the repository that you audit: `python3 <skill>/scripts/ablation.py <command>`.

## Before you start

If the repository has no `.skills-audit/` at its root, this is the first run. Show this disclaimer, ask if the user agrees, and stop. Change nothing until the user agrees, not even on a new branch:

> - I delete text from the instructions, the skills, and the documents of this repository. I work on a new branch, so you can review each deletion in the diff.
> - I add the directory `.skills-audit/` to the repository, under git. It holds what the next audit needs.
> - At the end, I can measure the remaining text with an ablation. It starts agent sessions that cost money. Before that, I show you the estimated cost and ask you again.

If `.skills-audit/` exists, read [the record](#the-record) first.

Work on a new branch that follows the convention of the project. Make one commit for each group of changes.

## 1. Inventory

Run `ablation.py status`. It lists the Markdown files, the `.mdc` rules, and the files of the last audit, with their size in bytes. Add the other files that agents read, such as `.cursorrules`, and leave out these:

- the pages for users, such as `README.md`
- working design directories, such as `df-docs/`
- the files that git ignores

The inventory includes `AGENTS.md`, `CLAUDE.md`, `.claude/rules/`, skills, Cursor rules, and documents about architecture or specifications.

The skills that the repository ships to other people, such as the ones in `plugins/` or in `skills/` next to a plugin manifest, get only steps 1 and 2. An agent that works on this repository does not use them, so an ablation finds them useless.

Read [classify.md](classify.md), and classify each claim, not each file:

| Class | What you do |
|---|---|
| Repeats code or types | Delete the claim |
| A machine can enforce it | Turn it into a check, then delete the claim |
| Needs judgment | Keep it as a candidate, in few words |

## 2. Enforce and prune

1. Write the checks first, with the tools that the project already has. If a check needs a new dependency, ask the user before you add it.
2. Break each new check on purpose, and see it fail. Then restore the code.
3. Delete the claims that the checks replace, and the claims that repeat the code.
4. Leave in the root instructions only what the checks cannot catch.

### Protected rules

A rule about security, data loss, or money becomes a check where possible. The text can go only when the check covers the whole rule. When a check covers a part of it, the text keeps the whole rule, and the check is an addition. You can use fewer words, but the rule covers the same cases. No score removes a protected rule.

Keep every other copy of a protected rule too, and list the copies in the [report](#4-report).

### Shipped skills

Delete a claim from a shipped skill only if something in the same plugin replaces it, such as a script that the skill runs or another text that it reads. The checks of this repository do not exist where the skill runs.

## 3. Ablation

The ablation gives the same tasks to agents that read different amounts of text. Every instruction or skill that is left goes through it, except the shipped skills, the protected rules, and the minimal root instructions: what the repository is, and the commands that build and test it.

If nothing else is left, go to the [report](#4-report). Do not offer an ablation.

Otherwise, read [ablation.md](ablation.md) and follow it. It stops for a second yes of the user, after an estimate of the cost. If the user says no, the text stays, and you go to the report.

## 4. Report

Delete every set of text that fails the prune rule. When the same failure repeats in several sessions, turn it into a test or a lint, not into new text.

Write [the record](#the-record), and commit. The report is your last message in the chat:

- the scorecard, or the reason why no ablation ran
- the documents and skills that no session opened. A file that no session opened stays when its set passes the prune rule, and the user decides about it
- where extra text helped, and where it hurt
- the protected rules that stayed as text, and their duplicates
- the bytes before and after, the cost, and the branch

A duplicate is a protected rule that is in two texts, or in a text and a check. Give the file and the line of every copy, and say which cases only the text covers:

```text
Never print the API token
  AGENTS.md:12                 the whole rule
  docs/architecture/api.md:40  the whole rule
  tests/test_token.py:8        only the `login` command. Other commands: only the text
```

The person who works on the branch decides which copy to remove, because two copies can start to say different things.

## The record

`.skills-audit/` is under git, and holds only what the next audit reads:

| File | Content |
|---|---|
| `tasks/<name>/` | The task, its rubric, and its probe tests |
| `rule.json` | The prune rule, the models, and the effort |
| `record.json` | The hash of each audited file, and the result of the last ablation |

Write `record.json` only with the script. Name every file of the inventory that still exists:

- `ablation.py record <files>` after an ablation
- `ablation.py record <files> --declined` when the user said no to the sessions
- `ablation.py record <files> --none` when there was nothing to measure

The next audit starts with `ablation.py status`:

- If no file changed, and the tasks and the rule are the same, say so and stop. Change no file, create no branch, and show no disclaimer.
- If files changed or are new, classify only those.
- Use the same tasks and the same rule, so that the scores can be compared. Run the ablation only if the remaining text, the tasks, the rule, or the model changed.
- If the user said no to the last ablation, offer it again, also when nothing changed.
- If a task did not count in the last ablation, replace it with a harder one, and offer the ablation again, also when nothing changed.

A new file in the output of `status` can be a page for users that the last audit left out. It is not a change.
