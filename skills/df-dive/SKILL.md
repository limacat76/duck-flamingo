---
name: df-dive
description: Opens a sub-design inside a Duck Flamingo design, on its own branch, to specify better a part that the agent did not understand. Use when the user runs /df:df-dive or asks Duck Flamingo to dive into one part of the design.
---

# /df:df-dive

Read [df-mode](../df-mode/SKILL.md) first. Its rules apply to every step.

A dive specifies one part of the design in more detail, usually because an implementation of that part came out wrong. You write the sub-design and no code. The user can ask for the implementation on the branch of the dive, in a new chat.

## Steps

1. Find the [starting branch](#starting-branch), and then the main design on that branch. If that branch has no design, say so, suggest `/df:df-design` on that branch, and stop.
2. Agree on the starting branch, the name, the worktree, and the branch of the dive in one message, as the next two sections say.
3. Create the branch and check that it starts from the last commit of the starting branch. Use that commit also in "Create it" of [worktree.md](../df-mode/worktree.md#create-it), in place of the last commit of the current branch.
4. Read the points of the design and the code that concern this part.
5. Say in the chat what the code does now, and how you understand the behavior that the user wants. If the user did not say what is wrong, ask.
6. Write the sub-design. Follow [df-design](../df-design/SKILL.md) from step 3.

## Starting branch

The dive starts from the branch that contains the work that the user describes. If the project is not under git, skip this section.

1. Check that the current branch contains that work. A design that describes the work is not enough when the user talks about an implementation.
2. If the current branch does not contain it, look for it in the other branches. If no branch has it, the dive starts from the current branch.
3. If another branch has it, ask first, even when the command already gives the name and asks for the worktree. Say that the current branch does not contain the work, name the branch that does, and propose to start the dive there. Write nothing and create no branch until the user answers. If the user chooses another branch in the answer, the dive starts from that one.

## Name, worktree, and branch

- The name is the one that the user gives in the command. If it is missing, ask for it and propose one from the conversation, such as `how-the-skate-rolls`.
- Suggest the worktree as [worktree.md](../df-mode/worktree.md) says, even when the session is already in a worktree. If the user refuses it, or that file says not to suggest it, create only the branch in the current checkout: `git switch -c <branch> <starting branch>`.
- If there are uncommitted changes, list them in the same message and ask what to do with them. Do not commit code on your own. Another worktree inside the checkout is not a change.
- If the user already answered all of this in the command, do not ask again, except when the work is on [another branch](#starting-branch).
- If the project is not under git, there is no branch. Agree only on the name.

## Directory

The dive is a subdirectory with its name: `df-docs/how-the-skate-rolls/`. It goes in the design directory, or in the directory of the active dive if there is one.

It has the same files as the main design: `README.md`, thematic files, and `open-questions.md`. The reminder about the pull request, the [worktree line](../df-design/SKILL.md#worktree-line), and the section for the implementer stay only in the main `README.md`. Link the dive from the `README.md` of the level above.

The `README.md` of the dive has a line with the branch of the dive, then the starting branch, and then where the code goes. For the dive, this line replaces the worktree line of the main `README.md`. Keep the word `Branch` in every language, and write the rest in the language of the documents:

```text
Branch: `design/how-the-skate-rolls`, from `feat/skate-park`. The code stays on this branch, without a pull request: `/df:df-float` merges it.
```

## Content

Write each misunderstanding as a row in a table like this one:

| Correct behavior | Mistake to avoid | How to check it |
|---|---|---|
| The ramp has the same direction as the railing and ends in front of its start | Ramp at 90° to the railing | The skater rides up the ramp, jumps, and lands on the railing |

The implementer starts from zero, so write a check that an agent can run.

If the dive changes a point of the level above, correct that point in the same commit. The level above keeps the general rule and the link. The dive keeps the detail.
