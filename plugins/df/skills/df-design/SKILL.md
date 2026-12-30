---
name: df-design
description: Turns files, transcripts, or a braindump into Duck Flamingo design documents with requirements, proposals, and open questions. Use when the user runs /df:df-design or asks Duck Flamingo to write or update the design.
---

# /df:df-design

Read [df-mode](../df-mode/SKILL.md) first. Its rules apply to every step.

The input is what the user passes or says in the chat, the current design documents, and the current code if there is any.

## Steps

1. Find the design directory. If the design is new, ask for the directory and suggest a worktree in one message, as [df-mode](../df-mode/SKILL.md#design-directory) says, and wait for the answer. Then create the directory, and write the line of the project in `projects.md` if [it is missing](../df-mode/SKILL.md#remember-the-directory).
2. Read the input and the current documents. Look at whether the [rules](../df-mode/SKILL.md#rules) are on. If the project has code, read the parts that the input touches, and start the design from what the code does now. Do not describe behavior that stays the same.
3. Write the What from the user as requirements, with the Why that the user gave. Propose the How where the user gave none. If the rules are on, [rules.md](../df-mode/rules.md) says which reasons become a rule, and what to do with a request that contradicts one.
4. Split the content into thematic files and remove duplicates.
5. Update `README.md` and `open-questions.md`.
6. Check the text for history, discarded choices, future phases, and what not to do.
7. Delete `FEEDBACK.md` and the feedback notes inside the documents. Rewrite each note first as a requirement, a proposal, or a specification block such as a table.
8. Commit the design.

Run steps 3 to 8 every time.

End with a short summary in the chat: what changed, and all the [open points](../df-mode/SKILL.md#open-points). If you created a worktree, give its path and its branch. If you wrote the line in `projects.md` for the first time, say in one sentence that `/df:df-rules-setup` turns on the review of the pull requests, for who wants it. The summary covers only the design directory. Do not say which input you used, left out, or did not find.

If there are no open points and the design has at least four thematic files, without counting `README.md`, `open-questions.md`, `proposals/`, and `rules/`, suggest `/df:df-review` in the last line of the summary. Write this line in the language of the chat:

```text
There are no open points and the design has 5 files. To look for gaps and contradictions before the implementation, type `/df:df-review`.
```

Do not wait for an answer, and do not start the review yourself. Do not repeat the suggestion if the review already ran in this chat and no requirement has changed since then.

## README

The `README.md` of the design directory contains these parts, in this order and in the language of the documents. For the `README.md` of a dive, see [df-dive](../df-dive/SKILL.md#directory).

1. A reminder to remove the design directory before the pull request.
2. The [worktree line](#worktree-line), if the design has a branch of its own.
3. One or two sentences about what the product or the change is.
4. Links to all the other files, in reading order. Leave out the files in `rules/` and `proposals/`.
5. A section for the implementer that says: "When these documents do not specify something, do not stop to ask the user. Prove that your choice works, or implement the simplest solution. Report each choice at the end." If the rules are on, add [the lines for the implementer](../df-mode/rules.md#the-lines-for-the-implementer).
6. A link to the handoff directory, if there is one. Do not describe the topics in it.

### Worktree line

One line tells the implementer that they can work in a new local worktree, and where the code goes. Write it directly under the reminder, with the name of the current branch:

```markdown
> Remove `df-docs/` before the pull request. These documents are the working design, not the product documentation.

> You can implement this in a new local worktree that starts from `design/csv-export`. Merge the code back into `design/csv-export`, and open the pull request from there.
```

Leave the line out in these cases, because the design has no branch of its own:

- The design is on the main branch of the project.
- The design directory is outside the repository.
- The project is not under git.

If the branch has a new name, correct the line. If the current branch is the branch of a [dive](../df-mode/SKILL.md#dives), leave the line as it is.
