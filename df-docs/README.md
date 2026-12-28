# Skills that only the user starts

> Remove `df-docs/` before the pull request. These documents are the working design, not the product documentation.

> You can implement this in a new local worktree that starts from `design/disable-model-invocation`. Merge the code back into `design/disable-model-invocation`, and open the pull request from there.

Seven skills of `df` and `ddt` start only when the user types their command. Their frontmatter gets `disable-model-invocation: true`.

Read in this order:

1. [Invocation](invocation.md)
2. [Test, evals, documentation, and versions](release.md)
3. [Open questions](open-questions.md)

## For the implementer

When these documents do not specify something, do not stop to ask the user. Prove that your choice works, or implement the simplest solution. Report each choice at the end.

Eval sessions are the exception: follow `docs/architecture/EVALS.md`, which says when to stop and ask.
