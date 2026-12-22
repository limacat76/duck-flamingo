# duck-flamingo-mode

**Requirement.** `duck-flamingo-mode` is a skill that keeps the agent inside the design and feedback cycle, in the chat where the user works.

**Why.** The cycle is a dialogue. The agent has to see the conversation and ask the user questions.

DAVIDE: should we put the terms **Requirement** **Proposal** and **Why** in a table? 

DAVIDE: also as a new requirement the agent should be able to write and interpret the same tags in other languages.

DAVIDE: implementation time requirement: let's test english, italian, chinese, japanese with subagents

## Content

**Requirement.** The skill contains the rules that all commands share: the [cycle](cycle.md) and the [design documents](design-documents.md) rules.

**Proposal.** Each of the four commands starts by reading the mode. A command works even if the user did not start the mode first, and each rule is written once.

DAVIDE: ok

**Proposal.** The mode stays active until the user asks for the implementation.

DAVIDE: ok.
DAVIDE: I expect the user to start a new chat however to save on context tokens and avoid handoffed activities to pollute the context, put this in to-document.md 

**Proposal.** The rules of the cycle are the only engineering principles in the plugin. There is no separate list of principles.

DAVIDE: ok

## With other modes

**Proposal.** When another mode is active, such as `poteto-mode`, Duck Flamingo decides what the agent may write and when the implementation starts. The other mode applies to everything else.

DAVIDE: correct

**Proposal.** `docs/usage.md` tells the user to type `/duck-flamingo:duck-flamingo-mode` first when combining modes. With two commands in one message, Claude Code 2.1.355 loaded only the first skill in `claude -p`.

DAVIDE: Yes, and show also `docs/usage.md` with the separate skills.

## Prototypes

**Requirement.** The agent may write small prototypes to validate a point of the design. They can be deleted before development starts, and they are not normative.

**Proposal.** A prototype answers one question. It lives in a temporary directory outside the repository. The answer goes into the design, and the code does not.

DAVIDE: I think we can delete this proposal, it's too much prescriptive on how the agent will use the skill.