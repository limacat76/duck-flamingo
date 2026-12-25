---
name: df-design
description: Turns files, transcripts, or a braindump into Duck Flamingo design documents with requirements, proposals, and open questions. Use when the user runs /df:df-design or asks Duck Flamingo to write or update the design.
---

# /df:df-design

Read [df-mode](../df-mode/SKILL.md) first. Its rules apply to every step.

The input is what the user passes or says in the chat, the current design documents, and the current code if there is any.

If `df-braindump/braindump.md` exists at the root of the current checkout, it is input too. When two ideas in it contradict each other, the last one counts. A choice that the user left to you becomes a proposal. Do not read `df-braindump/open-questions.md`. The questions of the braindump stay out of the design, also when you remember them from the chat, because the user chose not to answer them. Where the design needs one of those answers, write a proposal in the thematic file.

## Steps

1. Find the design directory. If the design is new, ask for the directory and suggest a worktree in one message, as [df-mode](../df-mode/SKILL.md#design-directory) says, and wait for the answer. Then create the directory.
2. Read the input and the current documents. If the project has code, read the parts that the input touches, and start the design from what the code does now. Do not describe behavior that stays the same.
3. Write the What from the user as requirements, with the Why that the user gave. Propose the How where the user gave none.
4. Split the content into thematic files and remove duplicates.
5. Update `README.md` and `open-questions.md`.
6. Check the text for history, discarded choices, and future phases.
7. Delete `FEEDBACK.md` and the feedback notes inside the documents. Rewrite each note first as a requirement, a proposal, or a specification block such as a table.
8. Commit the design.

Run steps 3 to 8 every time.

End with a short summary in the chat: what changed, and all the [open points](../df-mode/SKILL.md#open-points). If you created a worktree, give its path and its branch. If you read a braindump, warn that it exists only in this checkout, and that it is lost when the worktree is removed.

If there are no open points and the design has at least four thematic files, without counting `README.md` and `open-questions.md`, suggest `/df:df-review` in the last line of the summary. Write one sentence in the language of the chat:

```text
There are no open points and the design has 5 files: if you want, `/df:df-review` looks for gaps and contradictions before the implementation.
```

Do not wait for an answer, and do not start the review yourself. Do not repeat the suggestion if the review already ran in this chat and no requirement has changed since then.

## README

The `README.md` of the design directory contains these parts, in the language of the documents. For the `README.md` of a dive, see [df-dive](../df-dive/SKILL.md#directory).

- A reminder at the top to remove the design directory before the pull request.
- One or two sentences about what the product or the change is.
- Links to all the other files, in reading order.
- A section for the implementer that says: "When these documents do not specify something, do not stop to ask the user. Prove that your choice works, or implement the simplest solution. Report each choice at the end."
- A link to the handoff directory, if there is one. Do not describe the topics in it.
