# A dive about work on another branch

The user runs `/df:df-dive` about an implementation that is not on the current branch. For example, the session is on `main`, and the code is only on `feat/due-dates`.

What the agent does in this situation is an [open question](open-questions.md). The points below hold for both answers. They are in `skills/df-dive/SKILL.md`, and apply only to dives.

**Requirement.** Before it creates the branch, the agent checks that the current branch contains the work that the user describes. If it does not, the agent looks for that work in the other branches. If no branch has it, the dive starts from the current branch.

**Requirement.** The dive starts from the last commit of the branch that contains the work. The `Branch` line gives that branch after `from`. Step 3 says this in place of "the branch you were on", and it also replaces the start commit in "Create it" of `worktree.md`.

**Why.** `/df:df-float` merges the dive into the branch on that line, so a wrong branch there sends the dive to the wrong place.
