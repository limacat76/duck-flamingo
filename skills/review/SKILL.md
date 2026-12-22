---
name: review
description: Reads Duck Flamingo design documents with a critical eye and proposes the parts that should not be left to the implementer. Use when the user runs /duck-flamingo:review or asks Duck Flamingo to review the design. Not for code review.
---

# /duck-flamingo:review

Read [duck-flamingo-mode](../duck-flamingo-mode/SKILL.md) first. Its rules apply to every step.

## What to report

Report two things only:

- a gap where two implementers could build things that behave differently for the user
- documents that contradict each other

Leave out everything else:

- details that the implementer can choose safely, such as internal names
- possible errors, empty input, and existing data, which the implementer finds with code and tests
- topics that were handed off
- parts that a requirement leaves to the implementer
- questions that are already in `open-questions.md`

Keep the list short. The aim is to reach a first version soon, and most problems are cheaper to find in running code.

## Steps

1. Read all the design documents.
2. If you find nothing to report, say so and stop.
3. Show each change in the chat as a proposal: the file, the gap or the contradiction, and the text you would write. Do not write any file yet.
4. Ask the user to choose for each change, and wait for the answer:

| Choice | Effect |
|---|---|
| Ok | Write the change in the document as a requirement |
| Accept the risk | Write a requirement that says the implementer chooses this part |
| Hand it off | Follow [handoff](../handoff/SKILL.md) for this topic |

5. Write the changes that the user chose, and commit.
