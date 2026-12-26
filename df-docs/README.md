# Duck Flamingo: evals

> Remove `df-docs/` before the pull request. These documents are the working design, not the documentation of the product.

A system of evals for the Duck Flamingo skills: a small set of cases, a runner, and rules that say when to run them and when to stop. The text of the skills does not change.

Read in this order:

1. [Cases](cases.md)
2. [Runner](runner.md)
3. [Rounds, budget, and stop rules](rounds.md)
4. [Documentation](documentation.md)
5. [Open questions](open-questions.md)

## For the implementer

When these documents do not specify something, do not stop to ask the user. Prove that your choice works, or implement the simplest solution. Report each choice at the end.

Eval sessions are the exception: [When the agent stops and asks](rounds.md#when-the-agent-stops-and-asks) lists the cases where you ask first.
