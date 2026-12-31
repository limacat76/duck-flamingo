---
name: df-rules
description: Lists, creates, changes, turns on or off, deletes, and moves the rules that the Duck Flamingo review checks in each pull request. Use when the user runs /df:df-rules or asks for one of these in plain words, such as "deactivate SHOP-2 for me".
---

# /df:df-rules

Read [rule.md](rule.md) first. It says how a rule is written, where it is, and how to call `rules.py`.

The user can write in any language. Translate the name of an operation or a field, such as `disattiva`, and leave free text as the user wrote it.

## Steps

1. Run `rules.py setup`. If it says `rules: off`, propose `/df:df-rules-setup`, which chooses the prefix and the usual level, and stop.
2. Find the design directory, as [rule.md](rule.md#the-script) says, and run `rules.py list --text`.
3. Do what the user asks, as the next sections say. Without a request, show [the list](#the-list).
4. Commit, as [rule.md](rule.md#commits) says.
5. Report each rule that you created, changed, moved, or deleted, complete and in one line, and the files that you wrote.

## The list

Show every rule of the open design and of the two levels: its code, what it says in a few words, and its level. Say which ones are suspended, and for whom. Say also which shared rules the personal level changes, which numbers are double, and which rules contradict each other.

## Turn a rule off or on

The words of the user say for whom:

| The user says | What you do |
|---|---|
| "Deactivate SHOP-2" | Ask if it is only for them or for everyone, and stop |
| "Deactivate SHOP-2 for me" | Write or update the file with the same name in the personal level, with `Active: no` |
| "Deactivate SHOP-2 for everyone" | Add `Active: no` to the shared file |

- `Active: no` is the English form. Write it in the language of the rule.
- A new personal file contains only this line.
- If the rule is only in the personal level or in the design, do not ask. Add the field to its file.
- To turn a rule on again, remove the field. If nothing else is in the personal file, delete that file.

## Create a rule

1. Write the rule as [rule.md](rule.md#how-to-write-a-rule) says. Complete what is missing. If you have to ask, ask in the chat and stop.
2. Add it to the level that the user names. Otherwise, use the `design` level if the design directory exists and has a `README.md`, and the usual level if it does not. `rules.py setup` prints the usual level.
3. Decide if who implements also needs an instruction, and propose its text, as [rule.md](rule.md#a-rule-and-an-instruction) says.

Write only the files of the rules, and the instruction after the user agrees. Do not open a design.

## Change, delete, or move a rule

- Do it at once when the user names the rule. If it is in two levels and the user does not say which one, ask.
- When you delete or move a shared rule, `rules.py` names the personal file that is left. A file with only some fields has no use without the shared rule, so propose to delete it.
- A rule goes from one level to another with `rules.py move`, with the same text.
