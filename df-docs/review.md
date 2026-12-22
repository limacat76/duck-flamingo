# /duck-flamingo:review

**Requirement.** Review reads the design documents with a critical eye. It proposes the parts that should not be left to the implementer.

**Requirement.** The user decides whether to accept the risk of an underspecified part.

## What it looks for

**Proposal.** Review reports a gap only when two implementers could build things that behave differently for the user and looks for documents that contradict each other.

DAVIDE: I removed the other parts because they risked to create elephant-goldfish 2.0 which is "procrastination simulator 9000 big corpo edition".

DAVIDE: Maybe we should document this: the idea of duck flamingo is to have a lean approach to projects: to arrive to an mvp as soon as possible and iterate on design subsequently.

`behavior that no document describes, such as errors, empty input, or existing data`

DAVIDE: This does not spark happyness because it makes the design-feedback reliant on the agent imagining the shape of the errors ahead of writing code, testing and measuring. Empty input and data should be something that an implementer agent should catch. Duck Flamingo should come instead of a "grilling session" and before following the writing-spec/tdd process like obra/superpowers cycle or before using poteto-mode on the implementation.

`a requirement without a Why, when the How depends on it`

DAVIDE: this is more sensible but I feel this is too over-specific and fluff.

`a choice that is expensive to change after the implementation`

DAVIDE: define expensive to change. In 14 years expensive to change means that the manager does not have balls enough to impose their will to redesign the system better pr after pr because the company economics depend on clients paying for change requests. A single woman, Lauren Tan, this year shipped 11000 PRs in one month. Eleven Thousands pr. She has the tokens. I shipped two open source projects in two days. Expensive to change is a pre-2023 concern and fluff for people still embracing the analog-waterfall software development.

DAVIDE: maybe a milder part of my rants here could be the why and could be part in to-document.md

**Proposal.** Review does not report details that the implementer can choose safely, such as internal names.

DAVIDE: ok

## Output

**Proposal.** Review writes the list in the chat and changes no file. Each item says what is missing, what could go wrong, and a proposed answer. The most expensive gaps come first.

For each item the user chooses:

| Choice | Effect |
|---|---|
| Specify it | Design adds the answer, or the question goes to `open-questions.md` |
| Accept the risk | Design adds a requirement that says the implementer chooses this part |
| Hand it off | Runs [handoff](handoff.md) |

DAVIDE: Review should not propose answers, review should propose changes to the df-docs files in the shape of **Proposals** and then on the "ok" write them.

**Requirement.** Review does not raise a topic that was handed off, or a part that a requirement leaves to the implementer.