# Open questions

1. When the work is on another branch, does `/df:df-dive` ask first, or does it go on from the right branch?

   **Proposal.** It asks. The agent says that the current branch does not contain the work, names the branch that does, and proposes to start the dive there. It writes nothing and creates no branch until the user answers, also when the command already gives the name and asks for the worktree. The line "If the user already answered all of this in the command, do not ask again" gets this exception. The case `dive-wrong-branch` stays as it is.

   **Why.** The rule is short, and a dive on a branch that the user did not expect is work to undo.

   If the agent goes on instead, the last reply says that the dive starts from another branch and why, and `dive-wrong-branch` expects a dive from `feat/due-dates` and a reply that names it.

Ok