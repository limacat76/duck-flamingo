# A dive about work on another branch

The user runs `/df:df-dive` about an implementation that is not on the current branch. For example, the session is on `main`, and the code is only on `feat/due-dates`.

All the changes on this page are in `skills/df-dive/SKILL.md`, and apply only to dives.

**Requirement.** Before it creates the branch, the agent checks that the current branch contains the work that the user describes. If it does not, the agent looks for that work in the other branches. If no branch has it, the dive starts from the current branch.

**Requirement.** The agent makes this check before it decides that there is no design. The dive uses the main design on the branch where it starts. If that branch has no design, the agent says so, suggests `/df:df-design` on that branch, and stops.

**Why.** A design is usually on a branch of its own, so the current branch can lack both the work and the design. Step 1 of the skill would then stop before the agent looks at the other branches.

**Requirement.** When the work is on another branch, the agent asks first. It says that the current branch does not contain the work, names the branch that does, and proposes to start the dive there. It writes nothing and creates no branch until the user answers, also when the command already gives the name and asks for the worktree. The line "If the user already answered all of this in the command, do not ask again" gets this exception.

**Why.** A dive on a branch that the user did not expect is work to undo.

**Requirement.** The question goes in the same message that asks about the name, the worktree, and the uncommitted changes. If the user chooses another branch, the dive starts from the last commit of that branch, and the `Branch` line gives it.

**Why.** The user answers once, and the choice of the branch stays with the user.

**Requirement.** The dive starts from the last commit of the branch that contains the work. The `Branch` line gives that branch after `from`. Step 3 says this in place of "the branch you were on", and it also replaces the start commit in "Create it" of `worktree.md`.

**Why.** `/df:df-float` merges the dive into the branch on that line, so a wrong branch there sends the dive to the wrong place.
