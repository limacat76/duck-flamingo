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

If the [rules](../df-mode/SKILL.md#rules) are on, a point can also create, change, or delete a rule, answer a question with the tag Conflict, or contradict a rule. [rules.md](../df-mode/rules.md) says what to do.

## The choice between alternatives

When `proposals/` exists, the first question in `open-questions.md` asks the user to choose between its files. Apply the answer, delete `proposals/`, and remove the question, all in the commit of this feedback:

| Answer | What changes |
|---|---|
| One alternative, such as "the 2" | Its choices become requirements in the thematic files |
| A mix, such as "the 3, with the levels of the 4" | The chosen parts become requirements. If two parts contradict each other, the contrast becomes a question |
| An alternative for later, such as "hand off the 5" | Follow [df-handoff](../df-handoff/SKILL.md) for that alternative, and apply the rest of the answer |
| None, with a reason | The reason becomes a requirement. Propose a new `/df:df-suggest` |

- If the answer is only about some of the alternatives, keep in `proposals/` the files that are still in play, and update the question.
- If the rules are on, the reason why the user left an alternative can become a rule, as [rules.md](../df-mode/rules.md#what-creates-a-rule) says. If the user excludes it without a reason, propose the rule in `open-questions.md`.

## After the implementation

Feedback that arrives after the implementation follows the same steps. It changes the design, not the code.
