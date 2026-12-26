# Duck Flamingo: rules that the evals found broken

> Remove `df-docs/` before the pull request. These documents are the working design, not the documentation of the product.

The text of `df-mode` and `df-dive` changes, so that the agent writes no code during the design, waits before the implementation, asks before a dive from another branch, and always ends with its full reply.

Read in this order:

1. [When df-mode is active](active-mode.md)
2. [A dive about work on another branch](dive-branch.md)
3. [The last reply](last-reply.md)
4. [Evals and documentation](evals-and-docs.md)
5. [Open questions](open-questions.md)

## For the implementer

When these documents do not specify something, do not stop to ask the user. Prove that your choice works, or implement the simplest solution. Report each choice at the end.

Eval sessions are the exception: follow `docs/architecture/EVALS.md`, which says when to stop and ask.
