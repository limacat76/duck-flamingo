# Open questions

## Do we run eval sessions for this change?

The change touches the files of eight skills, so `python3 evals/run.py` would start a pilot of 24 sessions, about $3.60. A full round would go over the budget of $5. Every case starts with a typed command, which works in the same way with the flag.

**Proposal.** Run only the unit tests, with no sessions, and say so in the report.

Yeah.