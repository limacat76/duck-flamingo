# Open questions

1. Which saved runs can the cases come from? Most are test sessions on `todo.py`. The sessions of real work are few, and they contain private text from other projects.

   **Proposal.** Take the messages from the test sessions. From the sessions of real work, take only the situation, and write it again for `todo.py`.

Yes.

2. When `df-mode` or `df-dialogue-mode` changes, do the commands that read it count as changed? Six commands read `df-mode` directly, so counting them would mean 21 cases and about $9.20 for a full round.

   **Proposal.** No. Only the three cases of the mode run.

Yes.

3. This work changes no skill, so no case would run. Do the new cases run once, to show that they work?

   **Proposal.** Yes. Each of the 30 cases runs once on the current skills, for about $4.40. The budget of this branch is $8, to leave room for errors in the cases. A failure that comes from a skill is reported and not fixed.

Yes. It's a price that we pay once.