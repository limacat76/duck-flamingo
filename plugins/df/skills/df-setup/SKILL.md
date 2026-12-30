---
name: df-setup
description: Chooses the directory where Duck Flamingo keeps the design documents of a project, and remembers it. Use when the user runs /df:df-setup or asks to set up Duck Flamingo or to change its design directory.
---

# /df:df-setup

This command writes one line, and nothing else. It creates no design and turns on no review.

## Steps

1. Find the line of the project, as the next section says, and show the current directory. If there is no line, say so.
2. If the user did not name a directory, ask which one to use, and stop. Propose `df-docs/`, at the root of the project, or the current one if there is a line. Recommend a directory under version control. It can be outside this repository.
3. Write the line.
4. End with the path of the file and the directory. If a design exists in the old directory, say that it stays there. Say in one sentence that `/df:df-rules-setup` turns on the review of the pull requests, for who wants it.

### Remember the directory

Each project has one line in `~/.duck-flamingo/projects.md`, also when it uses `df-docs/`. When the user chooses a directory, write the line, or replace the one that the project already has. Leave the other lines as they are. Tell the user which file you wrote, with its real path.

If the environment variable `DUCK_FLAMINGO_HOME` is set, use that directory everywhere in place of `~/.duck-flamingo/`. Check it with `echo "$DUCK_FLAMINGO_HOME"` before you read or write there.

```text
/Users/me/work/shop: df-docs
/Users/me/work/blog: /Users/me/designs/blog
```

Write a directory inside the repository as a path relative to the root, and look for it in the current worktree. Write a directory outside the repository as an absolute path.

The key is the root of the main checkout, which is the first path that `git worktree list` prints. All worktrees then share one line. Without git, the key is the project root.
