# Design documents

## Location

**Requirement.** The default directory is `/df-docs` at the project root. The user can choose another directory.

**Requirement.** The documentation recommends a directory under version control, so that the design keeps its history. It can be outside the target repository.

**Requirement.** Everything in that directory is the working design.

**Requirement.** Duck Flamingo writes only in that directory, and in the handoff directory for [handoff](handoff.md). It does not touch the SDR or ADR files of other providers, such as `obra/superpowers` or `mattpocock/skills`.

**Requirement.** At the first interaction with `/df-docs`, the agent reminds the user to remove it before the pull request. The top-level `README.md` of the directory says the same.

## Content

**Requirement.** The design is a snapshot of what an agent has to implement now. It contains no history and no future phases. Git is the history.

The agent checks its text for these signals before it commits:

| Signal | Example | Fix |
|---|---|---|
| History | "Until 1992 it was X, then it became Y" | Write only Y |
| Discarded choice | "We decided to discard X" | Delete it |
| Future phase | "We will build the pyramids in a second phase" | Delete it. If it matters, the user runs handoff |

**Requirement.** The documents separate What and Why from How. What and Why come from the user. The agent proposes the How when the user did not ask for a specific one.

**Requirement.** Each point is marked. **Requirement** is a point the user asked for. **Proposal** is a choice still to confirm.

**Proposal.** When the user accepts a proposal, it becomes a requirement. When the user rejects it, the proposal is deleted.

## Files

**Requirement.** The design is split into thematic files without duplicates.

**Requirement.** `README.md` links the files together.

**Requirement.** `open-questions.md` contains the open questions.

**Proposal.** `open-questions.md` has one question per item, each with the agent's proposal. A closed question leaves the file, and its answer goes into the thematic file.

DAVIDE: Correct. Maybe we should express that the answer goes into the thematic file ", as a Requirement." unless it creates some doubt where the requirement spawns a new proposal or a question.

**Requirement.** `FEEDBACK.md` is temporary. Design deletes it after it applies the content.

DAVIDE: remember to delete also the feedback notes like this one inside the design. The feedback needs to be reformulated as a requirement, proposal or a specification block (like the table above). 