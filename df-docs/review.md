# /duck-flamingo:review

**Requirement.** Review reads the design documents with a critical eye. It proposes the parts that should not be left to the implementer.

**Requirement.** The user decides whether to accept the risk of an underspecified part.

## What it looks for

**Proposal.** Review reports a gap only when two implementers could build things that behave differently for the user. It looks for:

- behavior that no document describes, such as errors, empty input, or existing data
- documents that contradict each other
- a requirement without a Why, when the How depends on it
- a choice that is expensive to change after the implementation

**Proposal.** Review does not report details that the implementer can choose safely, such as internal names.

## Output

**Proposal.** Review writes the list in the chat and changes no file. Each item says what is missing, what could go wrong, and a proposed answer. The most expensive gaps come first.

For each item the user chooses:

| Choice | Effect |
|---|---|
| Specify it | Design adds the answer, or the question goes to `open-questions.md` |
| Accept the risk | Design adds a requirement that says the implementer chooses this part |
| Hand it off | Runs [handoff](handoff.md) |

**Requirement.** Review does not raise a topic that was handed off, or a part that a requirement leaves to the implementer.
