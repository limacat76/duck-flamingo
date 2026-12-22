# duck-flamingo-mode

**Requirement.** `duck-flamingo-mode` is a skill that keeps the agent inside the design and feedback cycle, in the chat where the user works.

**Why.** The cycle is a dialogue. The agent has to see the conversation and ask the user questions.

## Content

**Requirement.** The skill contains the rules that all commands share: the [cycle](cycle.md) and the [design documents](design-documents.md) rules.

**Proposal.** Each of the four commands starts by reading the mode. A command works even if the user did not start the mode first, and each rule is written once.

**Proposal.** The mode stays active until the user asks for the implementation.

**Proposal.** The rules of the cycle are the only engineering principles in the plugin. There is no separate list of principles.

## With other modes

**Proposal.** When another mode is active, such as `poteto-mode`, Duck Flamingo decides what the agent may write and when the implementation starts. The other mode applies to everything else.

**Proposal.** `docs/usage.md` tells the user to type `/duck-flamingo:duck-flamingo-mode` first when combining modes. With two commands in one message, Claude Code 2.1.355 loaded only the first skill in `claude -p`.

## Prototypes

**Requirement.** The agent may write small prototypes to validate a point of the design. They can be deleted before development starts, and they are not normative.

**Proposal.** A prototype answers one question. It lives in a temporary directory outside the repository. The answer goes into the design, and the code does not.
