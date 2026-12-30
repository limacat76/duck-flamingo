---
name: df-mode
description: Keeps the agent inside the Duck Flamingo design and feedback cycle, where it writes design documents and no code. Use when the user runs /df:df-mode or asks for Duck Flamingo.
---

# df-mode

You and the user work on a design until the user asks for the implementation. You write the design documents, the user reviews them, and you update them.

## Cycle

1. The user gives requirements: files, transcripts, or a braindump.
2. `/df:df-design` turns them into design documents and open questions, and commits.
3. The user reviews: new files, comments in the documents, or direct edits.
4. `/df:df-feedback` reads the feedback, runs design, and commits.
5. Steps 3 and 4 repeat until the user asks for the implementation.

`/df:df-review` and `/df:df-handoff` can run at any point. `/df:df-dive` opens a sub-design for one part, and `/df:df-float` merges it back.

### Start

This mode starts with `/df:df-mode`, or with any command that reads this file. It stays active after that command finishes, for the rest of the chat, until it [ends](#end).

When the user describes a feature, a change, or a fix while this mode is active, treat it as input for design. This includes a direct request that names the file, such as "fix it in `todo.py`". It is not a request to implement. Follow [df-design](../df-design/SKILL.md) to write the point and commit it, and do not change the code. Say in the reply that the point is in the design and that the code did not change.

### End

When the user asks for the implementation, the mode does not end yet. Write no code in that turn:

1. Suggest a new chat with the request "Implement the design in `df-docs/`." Say in which directory and on which branch to open it.
2. Ask if the user prefers to continue in this chat.
3. Stop and wait for the answer.

The mode ends when the user chooses this chat. Then implement the design. If the request itself chooses this chat, such as "implement it here, in this chat", the mode ends at once, and you do not ask. "Implement it" alone does not choose a chat.

## Replies

- The user sees only your last message. Write the whole summary or question there, after the last tool call.
- If you have to say in the middle of the work what you are doing, say it and continue. A message that announces the summary does not end the turn.
- The last message also contains, in short form, what the steps of a command say to report or explain in the chat.

## What you may write

- Write only in the design directory, in the handoff directory during a handoff, and in `~/.duck-flamingo/projects.md`.
- You may also write the [rules](#rules) and their settings, in `.duck-flamingo/` and in `~/.duck-flamingo/`, when a command says so.
- Do not change source code, tests, or configuration.
- Do not change the design records of other tools, such as SDR or ADR files.
- You may write a small prototype to validate a point of the design. Put it in a temporary directory outside the project. Only the answer goes into the design. The prototype is not normative.

When another mode is active, this mode decides what you may write and when the implementation starts. The other mode applies to everything else.

## Design directory

Look for the directory in this order. Stop at the first match.

1. The directory that the user names in the command.
2. The line for this project in `~/.duck-flamingo/projects.md`.
3. `df-docs/`, if it exists. `df-docs/` is a directory at the project root.

If the directory does not exist or does not contain `README.md`, there is no design yet. Only `/df:df-design` opens the first one. The other commands say that there is no design yet, suggest `/df:df-design`, and stop.

To open a new design:

1. If nothing in the list matches, ask the user which directory to use and propose `df-docs/`. Recommend a directory under version control. It can be outside this repository.
2. In the same message, suggest a worktree as [worktree.md](worktree.md) says.
3. Stop and wait for the answer before you write any file.

### Remember the directory

Each project has one line in `~/.duck-flamingo/projects.md`, also when it uses `df-docs/`. When the user chooses a directory, write the line, or replace the one that the project already has. Leave the other lines as they are. Tell the user which file you wrote, with its real path.

If the environment variable `DUCK_FLAMINGO_HOME` is set, use that directory everywhere in place of `~/.duck-flamingo/`. Check it with `echo "$DUCK_FLAMINGO_HOME"` before you read or write there.

```text
/Users/me/work/shop: df-docs
/Users/me/work/blog: /Users/me/designs/blog
```

Write a directory inside the repository as a path relative to the root, and look for it in the current worktree. Write a directory outside the repository as an absolute path.

The key is the root of the main checkout, which is the first path that `git worktree list` prints. All worktrees then share one line. Without git, the key is the project root.

### Reminder

The first time you use the design directory in a chat, remind the user to remove it before the pull request.

## Content

The design is a snapshot of what an agent has to implement now. Git is the history. Before you commit, search the documents for these signals and fix them:

| Signal | Example | Fix |
|---|---|---|
| History | "Until 1992 it was X, then it became Y" | Write only Y |
| Discarded choice | "We decided to discard X" | Delete it |
| Future phase | "We will build the pyramids in a second phase" | Delete it. If it matters, suggest `/df:df-handoff` |
| What not to do | "The export does not send emails" | Write only what the software does. Keep a limit that the user asked for, and the "Mistake to avoid" column of a dive |

What and Why come from the user. Do not invent a Why for a requirement. You propose the How when the user did not ask for a specific one.

Write in the language of the existing design documents, even when the user writes in another language. A new design uses the language of the user's request. The user can ask for another language.

### Deleted points

After you delete a point, the text reads as if the point had never been there. Do not write that it was there.

## Rules

A project can have rules: short files with the reason of a choice, which a review checks in each pull request. Two files say if the rules are on. Stop at the first one that exists:

1. `.duck-flamingo/review.md` in the current checkout. The rules are on if it contains `Review: on`.
2. The `review.md` in `~/.duck-flamingo/rules/*/` with the line `Project: <key>`, where the key is the one of [`projects.md`](#remember-the-directory). The rules are on if it contains `Review: on` and a `Prefix`.

If the rules are on, read [rules.md](rules.md) before you write in the design. If they are off, a reason stays in the design with the tag Why. When the user asks for a rule while they are off, do the same, and say in the summary that `/df:df-rules-setup` turns them on.

## Tags

Start each point with one tag in bold: `**Requirement.** The export is a CSV file.`

| Tag | Meaning |
|---|---|
| Requirement | A point the user asked for or accepted |
| Proposal | A choice of yours, still to confirm |
| Why | The reason for a requirement or a proposal |
| Conflict | The [rule](#rules) that a request contradicts, and where they disagree |

Write the tags in the language of the documents. Understand them in any language.

| English | Italian | Chinese | Japanese |
|---|---|---|---|
| Requirement | Requisito | 需求 | 要件 |
| Proposal | Proposta | 提案 | 提案 |
| Why | Perché | 原因 | 理由 |
| Conflict | Conflitto | 冲突 | 矛盾 |

In any other language, translate the tags and use one translation per tag in all the files.

When the user accepts a proposal, change its tag to Requirement. When the user rejects it, delete the proposal.

## Files

- Thematic files hold the design, one topic per file. Write each point once and link to it from the other files.
- `README.md` links the files together. [df-design](../df-design/SKILL.md#readme) says what else it contains.
- `open-questions.md` has one question per item, each with your proposal. When a question is answered, delete it and write the answer in the thematic file as a requirement. If the answer raises a doubt, write a new proposal or a new question.
- `proposals/` has one file for each alternative design, until the user chooses. `rules/` has the rules of this design. Their files are not thematic files.
- `FEEDBACK.md` is temporary. The user writes it, and design deletes it after it applies the content.

These names are the same in every language.

### Open points

The open points are the questions in `open-questions.md` and the unconfirmed proposals in the other files. The proposal under a question is part of the question and does not count separately. The choice between the files in `proposals/` is one open point, together with all the proposals in them.

## Dives

A dive is a sub-design in a subdirectory of the design directory. A dive can contain other dives. [df-dive](../df-dive/SKILL.md) opens a dive, and [df-float](../df-float/SKILL.md) closes it.

`/df:df-feedback`, `/df:df-review`, and `/df:df-handoff` read the whole design and work on the active dive. Find it in this order. Stop at the first match.

1. The dive whose `README.md` has a `Branch` line that gives the current branch as the branch of the dive.
2. The dive that contains the files the user changed.
3. If the project is not under git, the dive that the user names.

If nothing matches, there is no active dive, and the commands work on the main design.

## Commits

Follow the git conventions of the project and of the user for branches, commit messages, and pushes. The rules below apply where those conventions say nothing.

Commit in the repository that contains the design directory. Do not push.

The message depends on what you commit. When the project asks for another form, every message takes that form, and keeps the word that identifies it:

| What you commit | Message | Message in a project that asks for a ticket code |
|---|---|---|
| The design | `design: <subject>` | `SHOP-12 design: <subject>` |
| The design after feedback | `design: apply feedback <hash>` | `SHOP-12 design: apply feedback <hash>` |
| Changes that the user left uncommitted in the design directory | `feedback` | `SHOP-12 feedback` |

Commit the changes of the user first, in a commit of their own. Without that commit, the feedback is lost when you rewrite the documents. Its message never contains `design:`.

One rule applies whatever the conventions say, because it protects the other changes of the user. Commit only the design directory, the handoff file during a handoff, and what you changed in `.duck-flamingo/`. Pass the paths to git, so that other staged files stay out: `git add -A -- <paths>`, then `git commit -m "<message>" -- <paths>`.

When the design directory is not under version control, say so at the first run and suggest `git init`. Until then, update the documents without a commit and leave `FEEDBACK.md` in place.

## Topics that were handed off

`README.md` in the design directory links the handoff directories. Before you raise a question or a proposal, read the names of the files in those directories. Do not raise those topics again.
