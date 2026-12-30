---
name: df-suggest
description: Writes several alternative Duck Flamingo designs for one request, and asks the user to choose one or to mix them. Use when the user runs /df:df-suggest or asks for more than one design, such as "think of five designs".
---

# /df:df-suggest

Follow [df-design](../df-design/SKILL.md) for everything that this page does not change: the input, the directory, the worktree, the files, the commit, and the summary. It works on a new design, on a design that exists, and on the active [dive](../df-mode/SKILL.md#dives).

The user can say how many alternatives they want. Without a number, write three.

## The alternatives

Two alternatives differ in at least one choice that the user notices when they use the product. A different library or a different name for a file is not enough.

Write what is valid for all the alternatives in the thematic files, as usual. Each alternative is a file in `proposals/`, in the design directory, and contains only what makes it different. The name has a number and the content, such as `2-rules-in-the-project.md`. The file contains these parts, in this order and in the language of the documents:

1. The reminder: `> Do not implement this file. It is an alternative, and the choice is in `open-questions.md`.`
2. The idea, in one or two sentences.
3. The choices, each with the tag Proposal.
4. A section for each scenario that the user named.
5. The limits.

## The choice

The first question in `open-questions.md` is the choice between the alternatives. It has:

- a link to each file
- a table that compares the alternatives on the same criteria
- your recommendation, with the tag Proposal. It can be a mix

The user can choose one, or mix the parts of several. `/df:df-feedback` applies the answer and deletes `proposals/`.

In the `README.md`, link `open-questions.md` as usual, and do not link the files in `proposals/`.

In the summary, give each alternative one line, and your recommendation.
