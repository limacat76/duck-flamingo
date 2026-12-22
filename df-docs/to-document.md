# To document

What the user documentation has to say. `README.md` is the entry point. `docs/usage.md` has the details.

## README.md

**Requirement.** Duck Flamingo is the opposite of a full design up front, of a long interview with direct questions, and of specs committed in the repository. Its practices are closer to those of pstack.

**Requirement.** After the implementation, the user can start fresh and let the architecture speak for itself. This is why `/df-docs` is removed before the pull request, and why it is better not to keep old design documents.

## docs/usage.md

**Requirement.** Show each skill separately, with its full command name.

**Proposal.** Each skill has one real example: what the user types, and what changes in `/df-docs`.

DAVIDE: ok

**Requirement.** Start the implementation in a new chat. It saves context tokens, and the topics that were handed off do not pollute the context.

**Proposal.** Show the request for the new chat: "Implement the design in `/df-docs`."

DAVIDE: ok

**Requirement.** Uncommitted feedback is committed before the agent applies it, with the message `feedback`.

**Requirement.** Explain the `/df-handoff` directory: what a handoff file contains, that another directory works too, and what to do with it before the pull request.

**Requirement.** When combining modes, type `/duck-flamingo:duck-flamingo-mode` first.

**Proposal.** Explain how to give feedback: comments in the documents, `FEEDBACK.md`, or direct edits. Explain where the plugin remembers a different design directory, and how to change it.

DAVIDE: ok