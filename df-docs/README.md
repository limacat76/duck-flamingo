# Duck Flamingo

> Remove `/df-docs` before you open the pull request. These documents are the working design, not documentation of the product.

Duck Flamingo is a plugin. The plugin contains the skills for a design and feedback cycle: the agent writes the design, the user reviews it, and the agent updates it until the design is ready to implement.

**Requirement** is a point the user asked for. **Proposal** is a choice still to confirm. The tags are defined in [design documents](design-documents.md#tags).

Read in this order.

1. [Plugin](plugin.md). What the product contains and how the commands are named.
2. [Cycle](cycle.md). Who does what, and when the cycle ends.
3. [Design documents](design-documents.md). The rules for the files in `/df-docs`.
4. [duck-flamingo-mode](duck-flamingo-mode.md)
5. [/duck-flamingo:design](design.md)
6. [/duck-flamingo:feedback](feedback.md)
7. [/duck-flamingo:review](review.md)
8. [/duck-flamingo:handoff](handoff.md)
9. [Open questions](open-questions.md)
10. [To document](to-document.md). What the user documentation has to say.
11. [To test](to-test.md). What to test during the implementation.

## For the implementer

When these documents do not specify something, do not stop to ask the user. Prove that your choice works, or implement the simplest solution. Report each choice at the end.

## Feedback

To give feedback, comment in these files or add a `FEEDBACK.md` here.
