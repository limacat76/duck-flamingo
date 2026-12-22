# /duck-flamingo:feedback

**Requirement.** Feedback reviews the user's feedback and then runs [design](design.md).

**Requirement.** The user can pass a commit hash.

```text
/duck-flamingo:feedback 88a0333
```

## Input

**Requirement.** Feedback is new files or comments in existing files.

**Proposal.** The agent reads the diff, so every kind of change counts: `FEEDBACK.md`, an answer under a question, a note with the user's name such as `ANNA: ok`, or text the user rewrote or deleted.

DAVIDE: ok

**Proposal.** Without a hash, the agent reads the uncommitted changes in the design directory. If there are none, it reads the last commit that changed the directory, unless that commit is a design commit by the agent. If it finds no feedback, it says so and stops.

DAVIDE: ok

## Steps

1. Read the feedback and the documents it refers to.
2. Report each point in the chat, with what it changes.
3. If the feedback asks for a test, run it and report the result.
4. Run design.

**Requirement.** The agent does not wait for a go-ahead between steps 2 and 4. A point that is unclear or contradicts another one becomes an open question, and the rest is applied.

**Requirement.** Uncommitted feedback is committed first, with the message `feedback`. Design deletes `FEEDBACK.md`, so without this commit the feedback would be lost.

**Requirement.** Feedback that arrives after the implementation follows the same steps. It changes the design, not the code.
