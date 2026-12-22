# /duck-flamingo:review

**Requirement.** Review reads the design documents with a critical eye. It proposes the parts that should not be left to the implementer.

**Requirement.** The user decides whether to accept the risk of an underspecified part.

## What it looks for

**Requirement.** Review reports two things only:

- a gap where two implementers could build things that behave differently for the user
- documents that contradict each other

**Requirement.** Review does not report details that the implementer can choose safely, such as internal names. It does not list possible errors, empty input, or existing data. The implementer finds those with code and tests.

**Why.** Review keeps the design short enough to reach an MVP soon. A long list of possible problems delays the first version, and most of them are cheaper to find in running code.

**Requirement.** Review does not raise a topic that was handed off, or a part that a requirement leaves to the implementer.

## Output

**Requirement.** Review proposes changes to the files in the design directory, each written as a **Proposal**. It shows them in the chat and writes them only after the user says ok.

For each change the user chooses:

| Choice | Effect |
|---|---|
| Ok | The change goes into the document |
| Accept the risk | The document gets a requirement that says the implementer chooses this part |
| Hand it off | Runs [handoff](handoff.md) |

**Proposal.** After the ok, the change is written as a requirement, because the user accepted it. Review then commits, as [design](design.md) does.

Davide: OK

**Proposal.** When review finds nothing, it says so and stops.

Davide: OK