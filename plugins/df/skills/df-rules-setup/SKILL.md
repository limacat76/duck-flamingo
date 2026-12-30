---
name: df-rules-setup
description: Turns on, turns off, and configures the rules and the review of pull requests of Duck Flamingo for a project. Use when the user runs /df:df-rules-setup or asks to set up the rules or the review.
---

# /df:df-rules-setup

Read [rule.md](../df-rules/rule.md) first. It says what a rule is, where the rules are, and how to call `rules.py`.

## Steps

1. Run `python3 --version`. If Python is missing or older than 3.10, say that the review needs it, change nothing, and stop.
2. Run `rules.py setup` to see the current settings.
3. Ask in one message for everything that the user did not say, with a proposal for each point, as [What to ask](#what-to-ask) says. Then stop and wait for the answer. If the user already answered or accepted your proposals in the command, do not ask.
4. Write the settings, as [The two files](#the-two-files) says.
5. If the review is new in this project, write [the first rule](#the-first-rule).
6. Commit, as [rule.md](../df-rules/rule.md#commits) says. The message for the repository is such as `rules: turn on the review`.
7. End with the real path of each file that you wrote, and what is on now.

When the project already has settings, show them and change only what the user asks for. Do not ask again for the other points, and do not touch the other lines.

## What to ask

The first question is if the user works alone or in a team. The answer chooses the column of the proposals, so show both:

| Point | Alone | In a team |
|---|---|---|
| Usual level of the rules | Personal: only on this machine | Shared: in the repository |
| Prefix of the rules | From the name of the project, such as `SHOP` | The same |
| Model of the reviewer in Claude Code | `sonnet` | `opus` |
| Model of the reviewer in Grok Build | The default model | The default model |
| Rules for each reviewer | 10 | 10 |
| Automatic comment on the pull request | Off | Off |
| Language of the rules | The one that the project asks for in its documents, or the one of the chat | The same |

- If your environment has a tool for questions, show the table first, and then propose the prefix with the tool.
- Show only the model of the harness that you run in.
- Say that a review starts sessions that count toward the limits of the plan.
- If `~/.duck-flamingo/` is not under git, propose `git init` there: without it, a personal rule that is written over is lost.

## The two files

```text
python3 <plugin>/scripts/rules.py setup --shared "Review: on" "Prefix: SHOP" "Rule-written-in: English" "Comment: off"
python3 <plugin>/scripts/rules.py setup --personal "Review: on" "Rules-per-reviewer: 10" "Model-claude-code: opus"
```

- In a team, run both commands. For who works alone, pass all the lines to `--personal`, and nothing goes in the repository.
- The names of the settings, `on`, and `off` are always in English. The model has one line for each harness, `Model-claude-code` or `Model-grok-build`, and you write only the one that you run in.
- A line replaces the one with the same name. A line without a value, such as `"Prefix:"`, removes it. When the user goes from alone to a team, remove from `--personal` the lines that move to `--shared`, because the personal level wins.

| The user wants to turn the review off | Command |
|---|---|
| On this machine | `--personal "Review: off"` |
| For everyone, when the repository has it on | `--shared "Review: off"` |

`Review: off` in the repository is for everyone, also for who has `Review: on` in the personal file. If the repository has the review on, `Review: off` in the personal file stops only `/df:df-grade` on this machine. The other commands still write and respect the rules.

## The first rule

Every project with a design directory in its repository gets this rule, in the usual level. Write it with `rules.py add`, with the title `df-docs-before-pull-request`, in the language of the rules and with the real name of the design directory:

```markdown
> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: `df-docs/` is deleted before the pull request.
Reason: its documents describe what the user wanted before the code existed, and they mislead whoever reads them later.
Check: list the files of the branch under `df-docs/`, such as with `git ls-files df-docs`. The list is empty.
```

The design directory of the project is in `~/.duck-flamingo/projects.md`, on the line with the path of the main checkout. Without a line, it is `df-docs/`. If the directory is outside the repository, skip this rule.
