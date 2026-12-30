---
name: df-handoff
description: Takes a topic out of a Duck Flamingo design, writes it to a handoff file for later, and stops raising it. Use when the user runs /df:df-handoff or asks Duck Flamingo to hand off a feature or a problem.
---

# /df:df-handoff

Read [df-mode](../df-mode/SKILL.md) first. Its rules apply to every step.

The topic is usually a feature that the user asked for. It can also be a problem that you found, such as a possible bug. If the user does not name the topic, it is the last one you raised.

## Steps

1. Ask where to put the file, and wait for the answer before you change any file. Propose `df-handoff/handoff-<feature>.md` at the project root, and accept any other directory. If the user named the location in the command, use it and do not ask.
2. Write all the requirements of the topic in that file.
3. Remove the topic from the design documents, open questions included. If `rules/` in the design directory has rules about the topic, write their text in the handoff file and delete their files. The rules in `.duck-flamingo/` and in `~/.duck-flamingo/` stay where they are.
4. Link the handoff directory in the `README.md` of the design directory, if the link is not there. Do not describe the topic.
5. Commit the design and the handoff file together, if they are in the same repository. If they are not, commit the design and tell the user that the handoff file is not committed.

## The handoff file

- Focus on the Why and the What. Give the How in broad terms, because the code will have changed when someone resumes the topic.
- If the user did not give a Why, leave it out. Do not ask for it and do not invent it.

## After the handoff

- Do not come back to the topic, and ask no more questions about it. Continue with the rest of the design.
- Remind the user that the handoff directory is there. Recommend moving the files to where the team tracks future work before the pull request.
