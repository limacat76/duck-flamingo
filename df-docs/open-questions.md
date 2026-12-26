# Open questions

1. Which effort do the evals use on Claude Code? On Sonnet, `high` costs about 15% more than `medium`:

   | | `medium` | `high` |
   |---|---|---|
   | One run | $0.15 | $0.17 |
   | A round of nine runs | $1.30 | $1.50 |
   | The 30 cases, once each | $4.40 | $5.10 |

   The 15% comes from 12 sessions with one message each, on `df-design`, `df-feedback`, and `df-review`: $0.084 a session on `medium` and $0.097 on `high`. The difference was 4% for a review and 24% for a new design. The table applies the 15% to the estimates for `medium`.

   **Proposal.** `medium`. A skill that works on `medium` is expected to work on `high` too, and the estimates in these documents come from runs on `medium`.

Acceptable baseline.

2. Which effort does Grok Build use? The model name sets the context and the speed, and the effort is a separate option.

   **Proposal.** `medium`, as on Claude Code.

As above.