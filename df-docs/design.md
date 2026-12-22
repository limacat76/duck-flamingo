# /duck-flamingo:design

**Requirement.** Design turns files, transcripts, or braindumps into lists of requirements and proposals.

## Input

**Requirement.** The input is what the user passes or says in the chat, the current design documents, and the current code when there is any.

## Steps

1. Find the [design directory](design-documents.md#location). On first use, create it and give the reminder about the pull request.

DAVIDE: this should block on the user decision, right?

2. Read the input and the current documents.
3. Write the What (as requirement) and the Why from the user. Propose the How where the user gave none.
4. Split the content into thematic files and remove duplicates.
5. Update `README.md` and `open-questions.md`.
6. Check the text for history, discarded choices, and future phases.
7. Delete `FEEDBACK.md` and the feedback notes inside the documents.
8. Commit the design.

**Requirement.** Steps 3 to 8 are part of every design run.

**Requirement.** The commit contains only the design directory. It goes on the current branch, with no push. The message is `design: <subject>`, or `design: apply feedback <hash>` after feedback.

**Requirement.** The agent ends with a short summary: what changed, and which questions are open.
