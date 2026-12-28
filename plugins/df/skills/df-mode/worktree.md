# Worktree for a new design

A design is new when the design directory does not exist or does not contain `README.md`, even if `~/.duck-flamingo/projects.md` has a line for the project. A dive also opens a new design.

## Suggest it

Suggest a worktree with a new branch. Show the name of the branch and the path of the worktree. Put the suggestion in the same message that asks for the design directory, so that the user answers once. If you already know the directory, ask only about the worktree. Stop and wait for the answer before you write a file or create a branch.

Do not suggest the worktree in these cases:

| Case | What you do |
|---|---|
| The user already asked for the worktree in the command, or refused it | Follow the command |
| The session is already in a linked worktree, and the design is not a dive | Write there |
| The project is not under git | Write in the directory of the project |
| The design directory is outside the repository | Write in that directory |

The session is in a linked worktree when `git rev-parse --git-dir` and `git rev-parse --git-common-dir` give different directories.

If the user refuses the worktree, follow the conventions of the project in the current checkout.

## Choose the branch and the path

- The name of the branch follows the convention of the project. Without a convention, it is `design/<name>`, such as `design/csv-export`.
- The path is where your environment keeps its worktrees, such as `.claude/worktrees/<name>` in Claude Code. In other environments, it is `../<project>-<name>`.

## Create it

1. Note the last commit of the current branch: `git rev-parse HEAD`.
2. Create the worktree with the tool of your environment, if the tool lets you choose both the name of the branch and that commit as the start. If it does not, run `git worktree add -b <branch> <path> <commit>`, then enter the worktree with the tool. In Claude Code, that is `EnterWorktree` with `path`.
3. Check that `git -C <path> log -1` shows that commit on the new branch.
4. Work only in the worktree from then on. If your environment cannot enter it, use its path in every file name and every git command.

Give the path and the branch in the final summary, because the user has to open the chat for the implementation there.
