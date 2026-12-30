# Foundation

This file explains the ideas behind the Duck Flamingo skills. Read it when you refine the design of Duck Flamingo in df-mode. It does not describe single features: the skills do that, and working designs are removed before the pull request.

## Three levels of input

```text
input  ->  expansion (optional)  ->  design
```

| Level | What it contains | Command |
|---|---|---|
| 1. Input | A braindump, a text file, or a free request | `/df:df-braindump`, or none |
| 2. Expansion | A concept, with the alternatives and details that the user accepted | `/df:df-expand` |
| 3. Design | Requirements, proposals, and open questions | `/df:df-design` |

The path goes in one direction. When the user seems to go back, the agent asks what they mean.

## Principles

1. **The user leads.** In a free chat, the agent does not press the user, repeat an ignored point, or propose to close.
2. **What is refused disappears.** The agent deletes a refused idea and does not note the refusal. A note about it returns in the context and pollutes it, even after `/compact`. The cost is that the agent can propose the idea again. When the review is on, the reason of a refusal goes in a rule. Only the reviewer reads it, and whoever looks for the reason of a choice.
3. **The design says only what to do.** A line about what not to do puts that idea in front of the implementer, who can then build it.
4. **What is ignored does not become design.** A point without an answer is not a decision.
5. **Only the user makes a requirement.** A choice left to the agent becomes a proposal, so that the next review can see it.
6. **One idea, one place.** Each braindump leads to one design, on its own branch. The agent does not search other worktrees or branches for older ideas.
7. **Working files are temporary.** Git is the history.
8. **A file says when to ignore it.** When the later phases must not use a file, its first line is a reminder that says so. `suggestions.md` of the expansion and `open-questions.md` of the braindump have one. The skills of the later phases do not repeat it.
9. **A mode mentions only the skills that call it.** A mode is a skill with rules that other skills share, such as `df-mode` and `df-dialogue-mode`. There is no cross-pollution between modes.
