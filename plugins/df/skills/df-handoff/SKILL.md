---
name: df-handoff
description: Writes a topic to a handoff file for later, and stops raising it. In the design phase of Duck Flamingo, it also takes the topic out of the design and starts df-mode, which writes no code. Use when the user runs /df:df-handoff or asks to hand off a feature or a problem, such as "write this as a handoff".
---

# /df:df-handoff

The topic is usually a feature that the user asked for. It can also be a problem that you found, such as a possible bug. If the user does not name the topic, it is the last one you raised.

## Find the situation

Do this before you read [df-mode](../df-mode/SKILL.md). Reading that file starts a mode that writes no code, and the user may want to continue other work in this chat.

Look for the design directory in this order. Stop at the first match:

1. The directory that the user names as the one of the design.
2. The line for this project in `~/.duck-flamingo/projects.md`. If the environment variable `DUCK_FLAMINGO_HOME` is set, use that directory in place of `~/.duck-flamingo/`. The line starts with the first path that `git worktree list` prints, or with the project root if there is no git.
3. `df-docs/` at the project root.

There is a design if that directory contains `README.md`.

| Situation | How you recognize it | What you do |
|---|---|---|
| The topic is in the design | The documents contain it. If df-mode is active in this chat, it is enough that the topic is about the design, such as one more option for a command of the design | Take the topic out of the design, and write the file |
| The topic is not in the design | There is no design, or it says nothing about the topic | Write only the file |

A problem in the code is not in the design, also when it is about a function that the design asks for.

Then choose the rules to follow:

- If the topic is in the design and this chat is not writing code, read [df-mode](../df-mode/SKILL.md). Its rules apply to every step.
- Otherwise, do not read it. Follow only this page, also when df-mode is already active. An active mode stays active after the handoff.

## Steps

1. Ask where to put the file, and wait for the answer before you change any file. Propose `df-handoff/handoff-<feature>.md` at the project root, and accept any other directory. If the user named the location in the command, use it and do not ask.
2. Write all the requirements of the topic in that file.
3. Continue with the section for your situation.

### The topic is in the design

1. Remove the topic from the design documents, open questions included. Remove its proposals too. If `rules/` in the design directory has rules about the topic, write their text in the handoff file and delete their files. The rules in `.duck-flamingo/` and in `~/.duck-flamingo/` stay where they are.
2. Link the handoff directory in the `README.md` of the design directory, if the link is not there. Do not describe the topic.
3. Commit the design and the handoff file together, if they are in the same repository. If they are not, commit the design and tell the user that the handoff file is not committed. The commit contains only these files, also when other files are staged: `git add -A -- <paths>`, then `git commit -m "<message>" -- <paths>`. Write the message as the project writes its own, or as `design: <topic>`. Do not push.
4. If the part that leaves the design already has code or tests, leave them as they are. Name those files in the reply, and ask the user what to do with them.

### The topic is not in the design

Change no other file, and do not commit. Say in the reply:

- the path of the handoff file, and that it is not in a commit
- that the design did not change, if there is one

## The handoff file

- Focus on the Why and the What. Give the How in broad terms, because the code will have changed when someone resumes the topic.
- If the user did not give a Why, leave it out. Do not ask for it and do not invent it.
- Start each point with one tag in bold: `**Requirement.** The export is a CSV file.` A Requirement is only what the user asked for or accepted. Everything else is a Proposal, such as a cause or a solution that you suggested. A Why is a reason.
- Write the file and its tags in the language of the design documents if the topic is in the design. Otherwise, use the language of the user's request.

## After the handoff

- Do not come back to the topic, and ask no more questions about it. Continue with the rest of the design, or with the work that was in progress in this chat.
- Remind the user that the handoff directory is there. Recommend moving the files to where the team tracks future work before the pull request.
- If the file is outside git, or in a directory that git ignores, remind the user that it is not under version control.
