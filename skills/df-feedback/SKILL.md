---
name: df-feedback
description: Reads the user's feedback on Duck Flamingo design documents, from a commit or from uncommitted changes, and then updates the design. Use when the user runs /df:df-feedback, with or without a commit hash, or asks Duck Flamingo to apply feedback.
---

# /df:df-feedback

Read [df-mode](../df-mode/SKILL.md) first. Its rules apply to every step.

The user can pass the hash of the commit that contains the feedback: `/df:df-feedback 88a0333`.

## Find the feedback

1. Run `git log --format=%s -5`, and read again what the project says about commit messages. Both commits below take that form, such as `SHOP-12 feedback` and `SHOP-12 design: apply feedback <hash>`. See [Commits](../df-mode/SKILL.md#commits).
2. If the design directory has uncommitted changes, commit them alone, with the message `feedback`.
3. If the user passed a hash, read the diff of that commit, and of the commit from step 2 if you made one.
4. Without a hash, read the diff of the last commit that changed the design directory. If its message contains `design:`, in any position, it is a commit of yours and not feedback.
5. If you find no feedback, say so and stop.

When the design directory is not under version control, read `FEEDBACK.md` and the notes in the documents. Skip the points that the design already contains.

Every kind of change in the diff counts: `FEEDBACK.md`, an answer under a question, a note with the user's name such as `ANNA: ok`, or text that the user rewrote or deleted.

## Steps

1. Read the feedback and the documents it refers to.
2. Report each point in the chat, with what it changes.
3. If the feedback asks for a test, run it and report the result.
4. Follow [df-design](../df-design/SKILL.md) from step 3. The commit message is `design: apply feedback <hash>`, with the short hash of the feedback commit.

Do not wait for a go-ahead between these steps. If a point is unclear or contradicts another one, write it as an open question and apply the rest. The question describes the choice that is open. It does not quote the feedback or say who asked for what.

Feedback that arrives after the implementation follows the same steps. It changes the design, not the code.
