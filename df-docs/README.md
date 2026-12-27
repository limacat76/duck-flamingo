# Two plugins: df and ddt

> Remove `df-docs/` before the pull request. These documents are the working design, not the product documentation.

> You can implement this in a new local worktree that starts from `design/ddt-plugin`. Merge the code back into `design/ddt-plugin`, and open the pull request from there.

The requirement is to make this repository hold two plugins: `df` (Duck Flamingo) 0.5.0 and `ddt` (David's design tools) 0.1.0. `ddt` starts with two skills: `/ddt:skills-audit` and `/ddt:implement-skills-eval`.

Read in this order:

1. [Plugins](plugins.md)
2. [skills-audit](skills-audit.md)
3. [The ablation of skills-audit](ablation.md)
4. [implement-skills-eval](implement-skills-eval.md)
5. [Evals of this repository](evals.md)
6. [Documentation](documentation.md)
7. [Open questions](open-questions.md)

## For the implementer

When these documents do not specify something, do not stop to ask the user. Prove that your choice works, or implement the simplest solution. Report each choice at the end.

Eval sessions are the exception: follow `docs/architecture/EVALS.md`, which says when to stop and ask.
