> For the reviewer of a pull request, and for whoever looks for the reason of a choice. Do not copy this text into the design.

Type: why
Rule: the code that implements a Duck Flamingo design is on the branch of that design, and the pull request starts from there.
Reason: the user was surprised to find the work and the pull request on a new branch instead of the one of the design.
Check: read the line about the worktree at the top of `df-docs/README.md`. If the branch already removed that file, find the commit with `git log -1 --diff-filter=D --format=%h <base>..HEAD -- df-docs/README.md` and read it with `git show <commit>^:df-docs/README.md`. The branch in that line is the one of the pull request. Without a design in the history of the branch, the rule is respected.
