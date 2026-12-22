# Cycle

**Requirement.** The main cycle is design, then feedback.

1. The user gives requirements: files, transcripts, or a braindump.
2. `/duck-flamingo:design` turns them into design documents and open questions, and commits.
3. The user reviews. The user adds new files or comments in the existing ones.
4. `/duck-flamingo:feedback` reads the feedback, runs design, and commits.
5. Steps 3 and 4 repeat until the user asks for the implementation.

`/duck-flamingo:review` and `/duck-flamingo:handoff` can run at any point of the cycle.

**Requirement.** The agent does not implement during the cycle. The only code it writes is a [prototype](duck-flamingo-mode.md#prototypes).

**Requirement.** Duck Flamingo works on an empty repository, where the design comes from what the user asks. It also works on existing code, where the design starts from the current state of the code.

**Proposal.** Open questions do not block the user. The user can ask for the implementation while some are open. The agent then lists the open ones once and uses the written proposals.

DAVIDE: Do we need to specify this? I think in that case a user is free to /clear or switch into a new chat and ask "implement /df-docs for me make no mistakes kthxbye".