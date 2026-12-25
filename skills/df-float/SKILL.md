---
name: df-float
description: Closes a finished Duck Flamingo dive and merges its branch back into the branch it came from, with the implementation if there is one. Use when the user runs /df:df-float or asks Duck Flamingo to bring a dive back.
---

# /df:df-float

Read [df-mode](../df-mode/SKILL.md) first. Its rules apply to every step.

The dive is finished because the user runs this command. Do not ask for a confirmation. If the user runs it again after a merge, close the dive that is active now, which is the one of the level above.

## Steps

1. Find the [active dive](../df-mode/SKILL.md#dives), and the branch it comes from in its `Branch` line. If there is no active dive, say so and stop.
2. Run `git status`. If the design directory has uncommitted changes, commit them as [df-mode](../df-mode/SKILL.md#commits) says for feedback. If there are uncommitted changes outside it, list them and stop.
3. List the points of the dive that are still open. They do not block the merge, and they stay in the files of the dive.
4. Merge, as the next section says.
5. End with the summary.

The files of the dive stay in their subdirectory after the merge. Do not move them into another document, and do not write a status in them.

## Merge

Use `--no-ff`, so that the history shows the dive as one unit. If the project has another convention, such as squash or a pull request, follow it.

1. Find the checkout of the branch the dive comes from with `git worktree list`. If another worktree has it, merge there with `git -C <path>`. If no worktree has it, run `git switch` in the current checkout.
2. If that checkout has uncommitted changes, say so and stop. Another worktree inside the checkout is not a change.
3. Run `git merge --no-ff --no-commit <branch of the dive>`.
4. Resolve the conflicts in the design documents. If a conflict touches any other file, run `git merge --abort`, list the files, and end your reply with a question that asks the user how to proceed. Do not resolve it yourself, because that is writing code. The dive stays active.
5. Delete the `Branch` line from the `README.md` of the dive in that checkout, and add the file with `git add`.
6. Commit the merge with `git commit -m "design: lesson learned from <dive>"`. Pass no paths, because git refuses them during a merge. The merge keeps all the changes of the dive, code included.

From then on, work in that checkout. If its branch belongs to another dive, that dive is now the active one.

## Summary

- Say which branch received the merge, and list the open points.
- Do not delete the branch and the worktree of the dive. Give the commands to do it: `git worktree remove <path>` and `git branch -d <branch>`. Leave out the first one if the dive had no worktree of its own.
- Always recommend `/df:df-review`, and then the implementation in a new chat, even when the conditions in [df-design](../df-design/SKILL.md) for suggesting the review are not met. Say in which directory and on which branch to open that chat.
